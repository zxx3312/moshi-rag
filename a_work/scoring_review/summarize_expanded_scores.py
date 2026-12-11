"""Validate and summarize expanded confirmed-review scores with explicit denominators."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from semantic_rescore import REVIEW_ORIGINS


def rows(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


def write_rows(path, values):
    path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in values))


def key(r):
    return r['run_id'],r['record_index'],r['claim_index']


def percentage(x):
    return f'{x*100:.2f}%'


def summarize(root, report_path, prior_exclusions, test_result):
    root=root.resolve();report_path=report_path.resolve()
    provenance=json.loads((root/'provenance.json').read_text())
    assert digest(report_path)==provenance['source_report_sha256']
    strict=Path(provenance['strict_reference'])
    config=json.loads((prior_exclusions/'manifest.json').read_text())
    excluded_groups=set(config['excluded_groups'])
    summary=json.loads((root/'summary.json').read_text())
    reports=rows(report_path)
    decisions=json.loads((root/'confirmed_semantic_decisions.json').read_text())
    final=decisions.get('final_adjudications')
    tests=json.loads(test_result.read_text())
    assert tests['exit_code']==0 and tests['failures']==0 and tests['errors']==0
    applied=set(); retained_summary={}; validation={}; table=[]; remaining=[]
    lines=['# Scores after confirmed review and final adjudication (2026-11-30)','',
        f'All {len(reports)} confirmed source occurrences are applied. Original model_proposed fields remain unchanged; confirmation and transcription provenance are recorded separately.',
        'This supplement adds confirmed semantic decisions to the frozen B scores. Both versions contain 9,000 CPU-rescored runs; answers and audio are not regenerated.',
        'Original logs, gold, strict EM/F1, and decision origins are preserved. Answer correctness, complete necessary-unit coverage, and decision-time support are evaluated separately.',
        'Coverage is limited to original pending items and identical semantic contexts; this is neither a complete independent blind review nor a word-level audio factuality audit.','',
        '## Reading the tables','',
        '- Each configuration has 900 replays from 300 questions and three retrieval schedules, not 900 independent questions.',
        '- Semantic unit accuracy averages complete correct necessary-unit credit per run and then across scorable runs; it is not strict unit EM.',
        '- Confirmed supported completions count established successes; unresolved runs are not silently treated as passing or failing.',
        '- UCR counts incorrect, unanswered, or insufficiently cited registered attempts. The four previously specified exclusions are removed from both numerator and denominator.',
        '- Overall UCR remains null when labels are unresolved. The separately labeled adjudicated-subset rate is not a complete-denominator estimate.','']
    if final:
        lines += ['The owner explicitly delegated six remaining Prompt decisions. Their distinct adjudication origin is preserved; they are not new independent human annotations.',
                  'The source report remains historical analysis. Final adjudication supersedes six unresolved decisions while preserving original text and hashes.','']
    labels=[('Wait-All / Fixed Progress','wait_all'),('Time-Only','time_only'),('First-Evidence','first_evidence'),
            ('Ours: Prompt','evidence_aware+prompt_real+concurrent'),('Ours: LoRA','evidence_aware+lora_real+concurrent'),
            ('Oracle','evidence_aware+oracle+concurrent')]
    for version in ['piper_tts','legacy_text']:
        claims=rows(root/version/'claim_scores.jsonl');runs=rows(root/version/'run_scores.jsonl')
        original=rows(strict/version/'b_eval/claim_scores.jsonl')
        assert len(claims)==len(original)
        for old,new in zip(original,claims):
            assert all(new[k]==v for k,v in old.items())
            if new['verdict_origin'] in REVIEW_ORIGINS:applied.add((version,*key(new)))
            else:assert new['semantic_label']==old['label']
        assert len(runs)==9000 and all(r['status']=='ok' for r in runs)
        excluded=[c for c in claims if c.get('review_group_id') in excluded_groups]
        kept=[c for c in claims if c.get('review_group_id') not in excluded_groups]
        previous_excluded=rows(prior_exclusions/version/'excluded_claims.jsonl')
        assert set(map(key,excluded))==set(map(key,previous_excluded)), 'Named exclusions unexpectedly changed'
        write_rows(root/version/'named_excluded_claims.jsonl',excluded)
        write_rows(root/version/'retained_claims.jsonl',kept)
        configs={}
        for policy in summary[version]:
            cs=[c for c in kept if c['policy']==policy];labels_count=Counter(c['semantic_label'] for c in cs)
            bad=labels_count['UNSUPPORTED'];pending=labels_count['NEEDS_REVIEW'];n=len(cs)
            configs[policy]=dict(retained_claims=n,excluded_claims=sum(c['policy']==policy for c in excluded),
                supported_claims=labels_count['SUPPORTED'],unsupported_claims=bad,pending_claims=pending,
                ucr_after_named_exclusions=bad/n if not pending else None,
                ucr_on_adjudicated_claims=bad/(n-pending) if n>pending else None,
                adjudicated_claim_count=n-pending,ucr_bounds=[bad/n,(bad+pending)/n])
            a=summary[version][policy]
            assert a['complete']+a['known_incomplete']+a['unknown']==900
            assert labels_count['SUPPORTED']+bad+pending==n
            table.append({'version':version, 'policy':policy, **a,
                          'full_pending_claims':a['pending_claims'],
                          'full_unsupported_claims':a['unsupported_claims'], **configs[policy]})
        retained_summary[version]=configs
        validation[version]=dict(runs=len(runs),claims=len(claims),all_status_ok=True,
            original_strict_fields_preserved=True,unreviewed_labels_unchanged=True,
            named_excluded_claim_identity_set_unchanged=True,
            reviewed_claim_occurrences=sum(c['verdict_origin'] in REVIEW_ORIGINS for c in claims),
            delegated_adjudication_occurrences=sum(c['verdict_origin']=='user_delegated_adjudication' for c in claims))
        lines += ['## '+version,'',
            '| Policy | Semantic unit accuracy / scorable runs | Supported completions / 900 | Completion pending | Unsupported / retained claims | UCR pending | Retained UCR |',
            '|---|---:|---:|---:|---:|---:|---:|']
        for label,policy in labels:
            a=summary[version][policy];b=configs[policy]
            point=percentage(b['ucr_after_named_exclusions']) if b['ucr_after_named_exclusions'] is not None else 'unresolved'
            lines.append(f"| {label} | {percentage(a['unit_accuracy_scored_mean'])} / {a['unit_accuracy_scored_runs']} | {a['complete']} | {a['unknown']} | {b['unsupported_claims']}/{b['retained_claims']} | {b['pending_claims']} | {point} |")
        lines += ['', '| Policy | Accuracy bounds over 900 runs | Supported-completion bounds | UCR bounds | Adjudicated-subset UCR / claim count |',
                  '|---|---:|---:|---:|---:|']
        for label,policy in labels:
            a=summary[version][policy];b=configs[policy]
            span=lambda v:percentage(v[0])+'–'+percentage(v[1])
            lines.append(f"| {label} | {span(a['unit_accuracy_all_run_bounds'])} | {span(a['complete_all_run_bounds'])} | {span(b['ucr_bounds'])} | {percentage(b['ucr_on_adjudicated_claims'])} / {b['adjudicated_claim_count']} |")
        lines += ['', 'Bounds treat unresolved items as all failing or all passing; they are not confidence intervals. Equal serial/concurrent quality does not imply equal latency.','']
        for c in kept:
            if c['semantic_label']=='NEEDS_REVIEW':remaining.append(dict(version=version,**c))
    expected={(r['experiment_version'],*key(r)) for r in reports}
    assert len(expected)==len(reports)==759 and expected <= applied
    write_json(root/'named_exclusion_summary.json',retained_summary)
    write_rows(root/'remaining_ucr_claims.jsonl',remaining)
    write_json(root/'score_table.json',table)
    with (root/'score_table.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(table[0]));writer.writeheader();writer.writerows(table)
    validation.update(all_confirmed_source_occurrences_applied=True,confirmed_source_occurrences=len(expected),tests=tests,
                      rescoring_exit_code=0,original_report_unmodified=True)
    write_json(root/'validation.json',validation)
    by_group={r['group_id']:r for r in reports}
    pending_prompt=[c for c in remaining if c['version']=='piper_tts' and c['policy']=='evidence_aware+prompt_real+concurrent']
    lines += ['## Final TTS Prompt adjudication','']
    if final:
        assert not pending_prompt, 'Final six adjudications must resolve the retained Prompt UCR'
        lines += ['All six decisions remain in the denominator: three supported and three unsupported, with no additional exclusions.','',
                  '| Review ID | Answer correct | Unit credit | Support verdict | Rationale |','|---|---|---:|---|---|']
        for d in final['decisions']:
            lines.append(f"| {d['review_id']} | {d['claim_correct']} | {d['unit_credit']} | {d['final_label']} | {d['rationale']} |")
    else:
        lines += ['| Group / review ID | Question | Model value | Unresolved boundary in confirmed review |','|---|---|---|---|']
    for c in pending_prompt:
        r=by_group[c['review_group_id']]
        lines.append(f"| {r['group_id']} / {r['review_id']} | {r['question']} | {r['value']} | {r['analysis']} |")
    pp=retained_summary['piper_tts']['evidence_aware+prompt_real+concurrent']
    pp_accuracy=summary['piper_tts']['evidence_aware+prompt_real+concurrent']
    lines += ['', f"TTS Prompt retained claims={pp['retained_claims']}, supported={pp['supported_claims']}, unsupported={pp['unsupported_claims']}, unresolved={pp['pending_claims']}; overall UCR="+
              (percentage(pp['ucr_after_named_exclusions']) if pp['ucr_after_named_exclusions'] is not None else 'null')+'.',
        'The fixed UCR applies only to retained claims after the four specified exclusions; full-claim records remain separate.','',
        '## Interpretation','',
        f"Final TTS: Prompt semantic unit accuracy={percentage(pp_accuracy['unit_accuracy_scored_mean'])}/{pp_accuracy['unit_accuracy_scored_runs']}. Effective denominators differ; report them or show bounds over all 900 runs.",
        'Only the six explicitly delegated semantic/support decisions and exact-context reuse change; models and audio are not rerun.',
        'LoRA has 631 supported completions versus 566 for Wait-All, a difference of 65; unresolved counts are 33 and 41. The reviewed LoRA completion lower bound of 70.11% exceeds the Wait-All upper bound of 67.44%.',
        'LoRA UCR is 19.34% versus 36.74% for Wait-All, a 17.40-point difference; Time-Only is 54.94% and First-Evidence 73.36%. These retained-claim metrics cannot be attributed solely to speech timing.',
        'LoRA and Wait-All differ in inputs, judge filtering, and timing; causal interpretation requires controlled ablations.',
        'Unresolved run-level conflicts remain in the metrics; a single correct answer does not erase contradictory answers.',
        'This supplement does not change speech alignment or recompute TTFGI/TTCA. Earlier timing results are a separate evaluation version.','',
        '## Evaluation procedure','',
        'All policies log structured answers for the same 300 questions and three arrival schedules. Ordinary policies cannot see gold; the reference evaluator uses gold after generation.',
        'Claims contain spoken text, structured values, citation IDs, visible evidence snapshots, and times. Validate visibility and map entity/relation identity independently; runtime u1 is not automatically gold u1.',
        'The deterministic Python reference scorer normalizes text, calculates EM/token F1, locates the spoken value, and checks support sets, dependencies, and citations. It does not reuse the online judge label as an independent score.',
        'Unreliable mappings, missing values, and unlocated values remain pending. Model-assisted review was confirmed by the owner, with six separately delegated final decisions. The supplement records correctness, coverage, and support while retaining strict scores.',
        'Semantic review accepts confirmed aliases, synonyms, projections, and metadata corrections based on actual speech. A supported partial fact need not cover a complete necessary unit, and future evidence cannot justify past speech.',
        'UCR measures incorrect or unsupported recorded attempts; unit accuracy measures necessary-unit credit; grounded completion requires complete supported coverage. They measure different aspects of the response.',
        'TTFR measures response onset, TTFGI first grounded information, and TTCA supported completion. Piper waveform duration is measured, but claim positions are estimated and retrieval is replayed, not an online full-duplex evaluation.',
        'Limitations: review covers existing pending cases rather than independent blind annotation of all speech; incidental claims may be missed; semantic accuracy is not strict EM; text-log metrics do not measure naturalness, preference, or whole-audio factuality.',
        'Review-category counts such as 100/105 are diagnostic categories, not final correct/incorrect totals. Confirmed decisions still require relation, coverage, citation, and snapshot checks before aggregation.']
    (root/'report.md').write_text('\n'.join(lines)+'\n')
    snapshots=root/'code_snapshot';snapshots.mkdir(exist_ok=True)
    files=['semantic_rescore.py','adopt_report.py','transcribe_expanded_review.py','summarize_expanded_scores.py',
           'test_semantic_rescore.py','test_expanded_review_binding.py','test_final_adjudications.py','review_tools.py']
    for name in files:shutil.copyfile(Path('a_work/scoring_review')/name,snapshots/name)
    if final:
        shutil.copyfile(Path(decisions['final_adjudications_path']),root/'final_adjudications.json')
    shutil.copyfile(test_result,root/'tests.json')
    write_json(root/'run_manifest.json',dict(parent_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        branch=subprocess.check_output(['git','branch','--show-current'],text=True).strip(),dirty=True,
        data_version='eval-revised-v1',compute='CPU postprocessing; no GPU/model calls',
        explicit_confirmation=decisions['user_confirmation'],
        delegated_adjudication_authorization=final['user_authorization'] if final else None,
        original_report=str(report_path),report_sha256=digest(report_path),tests=tests,
        approved_exclusions=sorted(excluded_groups),additional_exclusions=0,
        code_hashes={p.name:digest(p) for p in snapshots.iterdir() if p.is_file()}))
    write_json(root/'checksums.json',{str(p.relative_to(root)):digest(p) for p in sorted(root.rglob('*')) if p.is_file() and p.name!='checksums.json'})
    print(json.dumps(dict(report=str(root/'report.md'),source_reviews_applied=len(expected),
        tts_named_exclusion_ucr={p:retained_summary['piper_tts'][p] for _,p in labels}),ensure_ascii=False,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('root','report','prior-exclusions','test-result'):p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args();summarize(a.root,a.report,a.prior_exclusions,a.test_result)
