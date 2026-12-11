"""Final decisions must remain bound to their source and available evidence."""
import copy
import hashlib
import json
import unittest

from transcribe_expanded_review import apply_final_adjudications
from semantic_rescore import apply_decision


class FinalAdjudicationTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(review_id='P_test', group_id='G_test', analysis='Undecided alias.')
        self.data = dict(source_report_sha256='source-hash', annotation_origin='Review.',
                         groups=[dict(group_id='G_test', support_mode='unresolved')])
        entry = dict(review_id='P_test', group_id='G_test',
                     source_row_sha256=hashlib.sha256(json.dumps(self.row, ensure_ascii=False, sort_keys=True).encode()).hexdigest(),
                     claim_correct=True, unit_credit=1, support_mode='reviewed_citations',
                     coverage_scope='complete_unit', rationale='The cited sentence establishes the alias.')
        self.document = dict(user_authorization='Resolve this case.', source_report_sha256='source-hash',
                             expected_review_ids=['P_test'], decisions=[entry])

    def test_delegated_origin_is_recorded_separately_from_human_review(self):
        original = copy.deepcopy(self.document)
        result = apply_final_adjudications(self.data, [self.row], self.document)
        self.assertEqual(result['groups'][0]['verdict_origin'], 'user_delegated_adjudication')
        self.assertEqual(self.document, original)

    def test_changed_source_row_or_report_is_rejected(self):
        for field in ('source_report_sha256', 'source_row_sha256'):
            document = copy.deepcopy(self.document)
            target = document if field == 'source_report_sha256' else document['decisions'][0]
            target[field] = 'different'
            with self.subTest(field=field), self.assertRaises(ValueError):
                apply_final_adjudications(copy.deepcopy(self.data), [self.row], document)

    def test_no_authority_or_incomplete_scope_is_rejected(self):
        for field, value in [('user_authorization', ''), ('expected_review_ids', ['P_other'])]:
            document = copy.deepcopy(self.document)
            document[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                apply_final_adjudications(copy.deepcopy(self.data), [self.row], document)

    def test_undecided_values_cannot_be_published_as_final(self):
        self.document['decisions'][0]['claim_correct'] = None
        with self.assertRaises(ValueError):
            apply_final_adjudications(self.data, [self.row], self.document)

    def test_previous_definite_decisions_cannot_be_overwritten(self):
        self.data['groups'][0]['support_mode'] = 'unsupported'
        with self.assertRaises(ValueError):
            apply_final_adjudications(self.data, [self.row], self.document)

    def test_available_context_cannot_substitute_for_actual_citation(self):
        score = dict(claim_index=0)
        decision = dict(gold_unit_id='g1', final_adjudication=dict(gold_unit_id='g1',
                        expected_cited_evidence_ids=['e1'], required_context_evidence_ids=['e2']))
        units = {'g1': {}}
        for cited, visible in [(['e3'], ['e1', 'e2', 'e3']), (['e1'], ['e1'])]:
            record = dict(claim_spans=[dict(cited_evidence_ids=cited)], evidence_snapshot_ids=visible)
            complete = dict(decision, claim_correct=True, unit_credit=1, support_mode='reviewed_citations')
            with self.subTest(cited=cited, visible=visible), self.assertRaises(ValueError):
                apply_decision(score, complete, record, units, set())


if __name__ == '__main__':
    unittest.main()
