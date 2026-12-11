"""Explicit transcription of the 2026-11-30 user-confirmed expanded review.

Every assignment below follows the individual analysis, not its coarse category.
Undecided acceptance/citation boundaries remain undecided. Original report stays intact.
"""
import argparse
from collections import defaultdict, Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path


def apply_final_adjudications(data, rows, document):
    """Bind delegated decisions to exact source rows; never infer a verdict from a category."""
    from semantic_rescore import validate_decision
    if not document.get('user_authorization'):
        raise ValueError('Explicit delegated adjudication authorization is required')
    if document['source_report_sha256'] != data['source_report_sha256']:
        raise ValueError('Final adjudications belong to a different report')
    expected = set(document['expected_review_ids'])
    entries = document['decisions']
    if len(expected) != len(entries) or {d['review_id'] for d in entries} != expected:
        raise ValueError('Final adjudication scope must match the declared review IDs')
    by_review = {r['review_id']: r for r in rows}
    groups = {d['group_id']: d for d in data['groups']}
    seen_groups = set()
    for entry in entries:
        source = by_review[entry['review_id']]
        source_hash = hashlib.sha256(json.dumps(source, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if source_hash != entry['source_row_sha256'] or source['group_id'] != entry['group_id']:
            raise ValueError('Final adjudication source identity changed')
        gid = entry['group_id']
        if gid in seen_groups:
            raise ValueError('Duplicate final group')
        seen_groups.add(gid)
        decision = groups[gid]
        if decision['support_mode'] != 'unresolved':
            raise ValueError('Final adjudication may only replace an unresolved decision')
        if (entry['claim_correct'] is None or entry['unit_credit'] is None
                or entry['support_mode'] == 'unresolved' or not entry.get('rationale')):
            raise ValueError('A final adjudication must contain a definite verdict and reason')
        validate_decision(entry)
        for name in ('claim_correct', 'unit_credit', 'support_mode', 'coverage_scope'):
            decision[name] = entry[name]
        decision['transcription_note'] = entry['rationale']
        decision['verdict_origin'] = 'user_delegated_adjudication'
        decision['final_adjudication'] = deepcopy(entry)
    data['final_adjudications'] = deepcopy(document)
    data['annotation_origin'] += ' Six remaining decisions adjudicated by assistant under explicit user delegation; not independent human annotation.'
    return data


def transcribe(report, prior, out, final_adjudications=None):
    rows = [json.loads(l) for l in report.read_text().splitlines() if l.strip()]
    groups = defaultdict(list)
    for row in rows:
        groups[row['group_id']].append(row)
    old = json.loads(prior.read_text())
    assigned = {d['group_id']: deepcopy(d) for d in old['groups']}
    by_analysis = {d['source_analysis']: d for d in old['groups']}
    for gid, items in groups.items():
        assert len({r['analysis'] for r in items}) == 1
        analysis = items[0]['analysis']
        if gid in assigned:
            assert assigned[gid]['source_analysis'] == analysis
        elif analysis in by_analysis:
            original = by_analysis[analysis]
            assigned[gid] = dict(deepcopy(original), group_id=gid,
                                 canonical_group_id=original['group_id'],
                                 reuse_source_group_id=original['group_id'])

    def add(ids, correct, credit, support, scope, note):
        for gid in ids.split():
            assert gid not in assigned, 'Duplicate '+gid
            assigned[gid] = dict(group_id=gid, claim_correct=correct, unit_credit=credit,
                support_mode=support, coverage_scope=scope, requires_groups=[],
                source_analysis=groups[gid][0]['analysis'], transcription_note=note)

    add('E007 E013 E019 E022 E036 E037 E039 E040 E044 E046 E047 E053 E054 E059 E065 E077 E079 E085 E093 E094 E103 E104 E113 E117 E118 E121 E123 E132 E136 E138 E142 E143 E144 E145 E148 E149 E154 E155 E166 E169 E179 E180 E181 E188 E189 E190 E192 E194 E200 E202 E205',
        False, 0, 'unsupported', 'wrong_answer',
        'Apply confirmed errors in entity, relation, comparison, requested coverage, or overstatement; a valid mapping does not make an answer correct.')
    add('E015 E020 E119', False, 0, 'unsupported', 'no_answer',
        'The utterance does not express the target answer; retain the recorded answer attempt and do not credit an unanswered item.')
    add('E006 E032 E038 E041 E049 E051 E052 E055 E056 E058 E060 E061 E063 E064 E066 E067 E069 E070 E073 E076 E081 E083 E084 E086 E087 E088 E089 E091 E092 E095 E097 E099 E101 E108 E109 E110 E111 E112 E114 E116 E120 E122 E126 E127 E129 E137 E141 E158 E159 E171 E177 E178 E191 E193 E196 E197 E201 E204 E211',
        True, 1, 'gold_path', 'complete_unit',
        'Apply confirmed same-entity expansions, synonyms, spoken answers, or relation mappings; validate citations independently against the original snapshot and frozen gold path.')
    add('E004', True, 0, 'unsupported', 'partial_unit',
        'Director is only part of the shared occupation set, and the citation covers one entity; the review establishes neither complete coverage nor sufficient support.')
    add('E017', True, 1, 'unsupported', 'complete_unit',
        'Vocalist and singer are equivalent here, but the reviewed occupational evidence covers only one person and does not support the shared relation.')
    add('E043', True, 0, 'gold_path', 'partial_unit',
        'Director is a correct member but other shared occupations are missing; do not award full gold-list credit, and check citations at the original decision time.')
    add('E009', None, None, 'unsupported', 'unresolved_scope',
        'The review leaves historical flag-type identification unresolved and establishes that the bridge citation is not the required flag evidence.')
    add('E042', True, None, 'gold_path', 'acceptance_boundary',
        'Retain the unresolved W001/W002/W003 boundary for producer/film producer and set acceptance; approximate agreement does not establish a final criterion.')
    add('E072 E074 E124', None, None, 'unresolved', 'unresolved_scope',
        'The confirmed review explicitly leaves namesake identity, area units, or breed scope for adjudication; confirmation does not turn an unresolved field into approval.')
    add('E096', True, 1, 'unsupported', 'complete_unit',
        'The spoken yes matches the target, but the shared-vodka explanation conflicts with the citations; keep answer correctness separate from support.')
    add('E100 E147', True, None, 'reviewed_citations', 'acceptance_boundary',
        'The review confirms the list or derived age and its evidence, but substitution for a gold count or lifespan interval still needs a projection criterion; unit credit remains unresolved.')
    add('E107 E146 E151 E152 E153 E156 E161', True, 0, 'reviewed_citations', 'partial_unit',
        'The reviewed year or date endpoint is a correct but coarse or partial projection; its citation supports that subfact, not a full date or lifespan interval.')
    add('E131 E173 E182', True, None, 'reviewed_citations', 'outside_gold',
        'The review supports a reverse or intermediate relation outside the gold schema; retain an empty gold_unit_id rather than invent target-unit coverage.')
    add('E133 E134 E135', True, None, 'reviewed_citations', 'acceptance_boundary',
        'The cited occupational detail is supported, but its acceptance under the scope and nationality qualifier of American musician remains unresolved.')
    add('E139 E140', True, None, 'gold_path', 'acceptance_boundary',
        'The city fact is correct; whether it covers the more specific gold location near an airport still requires the reviewed granularity decision.')
    add('E150 E207 E209', True, 1, 'unresolved', 'complete_unit',
        'The answer or synonym is confirmed, but the report leaves alternative-citation acceptance for review; possible support is not approved support.')
    add('E208', True, 1, 'unsupported', 'complete_unit',
        'The answer yes is correct, but the reviewed firefighting and joint civil-military citations do not sufficiently establish passenger service.')
    add('E203', False, None, 'unsupported', 'outside_gold',
        'The intermediate non-gold fact overstates one or two as one; do not map it to a different entity.')
    missing = set(groups)-set(assigned)
    extra = set(assigned)-set(groups)
    if missing or extra:
        raise ValueError(f'Missing={sorted(missing)} extra={sorted(extra)}')
    assert len(rows)==759 and len(groups)==388
    data = dict(source_report=str(report), source_report_sha256=hashlib.sha256(report.read_bytes()).hexdigest(),
        user_confirmation='2026-11-30: The owner explicitly confirmed that the records had been reviewed and should be used for exact scoring. This includes the additional 389 occurrences; the earlier 370 confirmations remain valid.',
        annotation_origin='Explicit transcription of all user-confirmed review prose; no new independent human annotation; undecided judgments remain null.',
        evidence_rule=old['evidence_rule'], semantic_metric=old['semantic_metric'],
        prior_decisions=str(prior), prior_decisions_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),
        groups=[assigned[g] for g in groups])
    if final_adjudications is not None:
        apply_final_adjudications(data, rows, json.loads(final_adjudications.read_text()))
        data['final_adjudications_path'] = str(final_adjudications)
        data['final_adjudications_sha256'] = hashlib.sha256(final_adjudications.read_bytes()).hexdigest()
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():raise ValueError('Output exists')
    out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(groups=len(groups), report_rows=len(rows),
        exact_analysis_reuses=sum('canonical_group_id' in d for d in assigned.values()),
        correctness=dict(Counter(str(d['claim_correct']) for d in assigned.values()))),ensure_ascii=False))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('report','prior','out'):p.add_argument('--'+key,required=True,type=Path)
    p.add_argument('--final-adjudications',type=Path)
    a=p.parse_args();transcribe(a.report,a.prior,a.out,a.final_adjudications)
