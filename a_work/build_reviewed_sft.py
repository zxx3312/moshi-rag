"""Build reviewed gold, document-arrival traces and judge supervision; never read reserved data."""
import argparse
from collections import Counter
from dataclasses import asdict
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import subprocess
import sys
from turntaking import judge, schema

ROOT = Path(__file__).resolve().parents[1]
VERSION = 'sft-decomposed-reviewed-v1'

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read_jsonl(p):
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]

def write_jsonl(p, rows):
    with p.open('w') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False)+'\n')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--b-root',type=Path,default=ROOT.parent/'moshi-rag-b')
    ap.add_argument('--batches',type=Path,default=ROOT/'a_work/sft_decomposed_v1/review_batches')
    ap.add_argument('--out',type=Path,default=ROOT/'a_work/sft_decomposed_v1/training_v1')
    args=ap.parse_args()
    if args.out.exists():raise ValueError('Output exists; use a fresh directory to preserve reviewed artifacts')
    # Import reusable pure functions only. The legacy main() reads reserved data and is NEVER called.
    legacy_path=args.b_root/'b_work/step4/build_sft.py'
    spec=importlib.util.spec_from_file_location('legacy_sft_helpers',legacy_path)
    legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy);legacy.DATA_VERSION=VERSION
    candidate_path=args.b_root/'b_work/step4/prepared/samples_sft_candidates.jsonl'
    candidates={r['sample_id']:r for r in read_jsonl(candidate_path)}
    sources=[candidate_path,legacy_path,Path(__file__),ROOT/'a_work/turntaking/judge.py',ROOT/'a_work/turntaking/schema.py',args.b_root/'b_work/step3/build_traces.py',args.b_root/'b_work/step3/build_gold.py',args.b_root/'b_work/step2/prepare_step2.py']
    original_split={}
    for split in ('train','dev'):
        path=args.b_root/f'b_work/step4/sft/sft_{split}.jsonl';sources.append(path)
        for row in read_jsonl(path):
            sid=row['metadata']['sample_id']
            if sid in original_split:assert original_split[sid]==split
            original_split[sid]=split
    reviewed=[]
    for b in range(1,11):
        path=args.batches/f'batch_{b:02d}/batch_{b:02d}.json';sources.append(path)
        rows=json.loads(path.read_text())['records'];assert len(rows)==30
        reviewed.extend(rows)
    assert len({r['sample_id'] for r in reviewed})==300
    assert {r['sample_id'] for r in reviewed}==set(original_split)
    golds=[];null_units=[]
    for r in reviewed:
        sid=r['sample_id'];sample=candidates[sid]
        assert r['status']=='reviewed' and r['split']==original_split[sid]==sample['project_split']
        assert r['question']==sample['question']
        ev={f'd{i}s{j}' for i,(_,ss) in enumerate(sample['context'],1) for j in range(len(ss))}
        seen=set()
        for u in r['units']:
            assert u['unit_id'] not in seen and set(u['depends_on'])<=seen
            seen.add(u['unit_id']);assert isinstance(u['necessary'],bool)
            assert isinstance(u['expected_answer'],str) or u['expected_answer'] is None
            for field in ('support_sets','presupposition_sets'):
                for group in u.get(field,[]):
                    assert set(group)<=ev
                    if not group:assert field=='support_sets' and u['depends_on']
            if u['expected_answer'] is None:
                assert not u['support_sets'] and not u.get('presupposition_sets')
                null_units.append({'sample_id':sid,'unit_id':u['unit_id']})
        assert any(u['necessary'] for u in r['units'])
        golds.append({'schema_version':'1.0','data_version':VERSION,'sample_id':sid,'split':r['split'],
                      'question':r['question'],'question_type':r['question_type'],'source_type':sample['type'],
                      'units':r['units']})
    hashes={str(p):digest(p) for p in sources}
    traces={s:[] for s in ('train','dev')};snapshots={s:[] for s in traces};sft={s:[] for s in traces}
    counts=Counter();full_unresolved=[];oracle_checks=0
    for g in golds:
        sid=g['sample_id'];split=g['split'];sample=dict(candidates[sid],data_version=VERSION);rng=random.Random('42:'+sid)
        docs=list(range(1,len(sample['context'])+1));orders=[]
        while len(orders)<min(3,math.factorial(len(docs))):
            order=docs[:];rng.shuffle(order)
            if order not in orders:orders.append(order)
        units=tuple(schema.Unit(u['unit_id'],u['description'],u['necessary'],tuple(u['depends_on'])) for u in g['units'])
        oracle=judge.OracleJudge([g]);seen=set();changed=[];unchanged=[];final=None
        for k,order in enumerate(orders,1):
            trace=legacy.training_trace(sample,order,'sftorder'+str(k));traces[split].append(trace);previous=None
            for step in range(1,len(order)+1):
                events=[e for e in trace['events'] if e['visible_time_s']<=step]
                evidence=tuple(schema.Evidence(e['evidence_id'],e['text'],e['visible_time_s'],e['source']) for e in events)
                visible=frozenset(e.evidence_id for e in evidence)
                targets=legacy.label_units(g['units'],visible)
                obs=schema.Observation(sid,g['question'],float(step),evidence,units,step==len(order))
                actual=oracle.judge(obs)
                for t in targets:
                    a=asdict(actual[t['unit_id']]);a['citations']=list(a['citations'])
                    assert a=={key:value for key,value in t.items() if key!='unit_id'},(sid,t,a)
                    assert set(t['citations'])<=visible
                    if t['label']=='SUPPORTED':assert t['value'] is not None and t['citations']
                    else:assert t['value'] is None and t['citations']==[]
                oracle_checks+=1
                labels={t['unit_id']:t['label'] for t in targets}
                full=all(labels[u.unit_id]=='SUPPORTED' for u in units if u.necessary)
                suff='full' if full else 'partial' if 'SUPPORTED' in labels.values() else 'insufficient'
                snap={'sample_id':sid,'split':split,'trace_id':trace['trace_id'],'time_s':float(step),
                      'visible_evidence_ids':[e.evidence_id for e in evidence],'document_order':order[:step],
                      'retrieval_done':step==len(order),'units':targets,'sufficiency':suff}
                snapshots[split].append(snap)
                blocked=[t['label']=='UNRESOLVED' and any(ss and set(ss)<=visible for ss in u['support_sets']) for u,t in zip(g['units'],targets)]
                signature=[t['label'] for t in targets]+blocked
                if visible not in seen:
                    seen.add(visible)
                    if step==len(order):final=(snap,obs)
                    elif signature!=previous and (previous is not None or 'SUPPORTED' in labels.values() or any(blocked)):changed.append((snap,obs))
                    else:unchanged.append((snap,obs))
                previous=signature
        assert final is not None
        if final[0]['sufficiency']!='full':full_unresolved.append({'sample_id':sid,'split':split,'units':[u.unit_id for u in units if u.necessary and next(t for t in final[0]['units'] if t['unit_id']==u.unit_id)['label']!='SUPPORTED']})
        rng.shuffle(unchanged);chosen=changed+unchanged[:2];rng.shuffle(chosen)
        chosen=sorted(chosen[:9],key=lambda v:(v[0]['trace_id'],v[0]['time_s']))+[final]
        for snap,obs in chosen:
            # Current A prompt, no old prompt reference, no duplicate extension or few-shot targets.
            messages=judge.judge_messages(obs,with_examples=False)
            assert len(messages)==2 and [m['role'] for m in messages]==['system','user']
            payload=messages[1]['content'].split('Units:\n',1)[1].split('\n\nEvidence received so far:',1)[0]
            public=json.loads(payload)
            assert all(not set(u)&{'expected_answer','support_sets','presupposition_sets','aliases'} for u in public)
            reply={'units':snap['units']}
            record={'messages':messages+[{'role':'assistant','content':json.dumps(reply,ensure_ascii=False)}],
                    'metadata':{'data_version':VERSION,'sample_id':sid,'split':split,'question_type':g['question_type'],
                                'trace_id':snap['trace_id'],'time_s':snap['time_s'],'document_order':snap['document_order'],
                                'labels':{t['unit_id']:t['label'] for t in snap['units']}}}
            legacy.check_record(record,judge.JUDGE_SCHEMA,schema.LABELS);sft[split].append(record)
            counts.update(t['label'] for t in snap['units'])
    assert all(digest(Path(p))==h for p,h in hashes.items())
    stats={'version':VERSION,'seed':42,'orders':3,'max_per_question':10,'max_unchanged':2,'few_shot_examples':False,
           'splits':{s:{'questions':sum(g['split']==s for g in golds),'traces':len(traces[s]),'snapshots':len(snapshots[s]),'sft_examples':len(sft[s])} for s in traces},
           'target_labels':dict(counts),'oracle_checks':oracle_checks,'oracle_disagreements':0,'null_answer_units':null_units,'full_context_incomplete_questions':full_unresolved,
           'source_sha256':hashes,'a_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
           'b_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=args.b_root,text=True).strip(),
           'reserved_data_accessed':False,'model_training_run':False}
    args.out.mkdir(parents=True)
    write_jsonl(args.out/'gold_sft.jsonl',golds)
    for s in traces:
        write_jsonl(args.out/f'traces_{s}.jsonl',traces[s]);write_jsonl(args.out/f'supervision_{s}.jsonl',snapshots[s]);write_jsonl(args.out/f'sft_{s}.jsonl',sft[s])
    (args.out/'manifest.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:stats[k] for k in ('splits','target_labels','oracle_checks','null_answer_units','full_context_incomplete_questions')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
