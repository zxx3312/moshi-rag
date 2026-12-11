"""A duplicate report citation must neither change a verdict nor lose provenance."""
import copy
import unittest
from semantic_rescore import merge_bound_review


class ExpandedBindingTests(unittest.TestCase):
    def setUp(self):
        self.old = dict(case_id='case_fictional', gold_unit_id='g1', group_id='G_pair',
                        claim_correct=True, unit_credit=1, support_mode='gold_path',
                        coverage_scope='complete_unit', requires_groups=[],
                        source_analysis='The fictional university name is an alias.',
                        review_ids=['L_old'], report_group_ids=['G_pair'])
        self.new = dict(self.old, review_ids=['P_new'], report_group_ids=['E_repeat'])

    def test_merge_preserves_all_references_without_mutating_sources(self):
        original = copy.deepcopy(self.old)
        merged = merge_bound_review(self.old, self.new)
        self.assertEqual(merged['review_ids'], ['L_old', 'P_new'])
        self.assertEqual(merged['report_group_ids'], ['E_repeat', 'G_pair'])
        self.assertEqual(merged['group_id'], 'G_pair')
        self.assertEqual(self.old, original)

    def test_different_fact_or_evidence_judgments_cannot_be_merged(self):
        for field, value in [('claim_correct',False), ('support_mode','unsupported'),
                             ('gold_unit_id','g2'), ('unit_credit',None)]:
            with self.subTest(field=field):
                bad=dict(self.new, **{field:value})
                with self.assertRaises(ValueError):
                    merge_bound_review(self.old,bad)

    def test_set_dependency_cannot_disappear_during_deduplication(self):
        bad=dict(self.new,requires_groups=['G_pair','G_other_member'])
        with self.assertRaises(ValueError):
            merge_bound_review(self.old,bad)


if __name__=='__main__':
    unittest.main()
