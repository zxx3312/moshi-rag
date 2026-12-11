"""Fictional semantic review tests: acceptance, evidence and set coverage."""
import copy
import unittest

from semantic_rescore import apply_decision, aggregate_run, retain_automatic


class SemanticReviewTests(unittest.TestCase):
    def setUp(self):
        self.units = {"g1": {"unit_id": "g1", "necessary": True, "depends_on": [],
                             "support_sets": [["e1"]], "expected_answer": "public"}}
        self.score = {"run_id": "r1", "record_index": 0, "claim_index": 0,
                      "text": "Mira College is a public college.", "value": "yes",
                      "gold_unit_id": "g1", "em": 0.0, "f1": 0.0,
                      "label": "UNSUPPORTED", "reason": "wrong_gold_value"}
        self.record = {"claim_spans": [{"text": self.score["text"], "value": "yes",
                                        "cited_evidence_ids": ["e1"]}], "evidence_snapshot_ids": ["e1"]}
        self.decision = {"claim_correct": True, "unit_credit": 1, "support_mode": "gold_path",
                         "gold_unit_id": "g1", "group_id": "G_test", "case_id": "c_test",
                         "review_ids": ["L_test"], "analysis": "The actual text correctly says public.",
                         "coverage_scope": "complete_unit", "requires_groups": []}
        self.run = {"run_id": "r1", "trace_id": "t1", "sample_id": "s1", "policy": "test",
                    "status": "ok", "review_reasons": [], "unit_em": 0.0, "grounded_complete": False}

    def apply(self, groups=()):
        return apply_decision(self.score, self.decision, self.record, self.units, set(groups))

    def test_human_semantics_override_strict_mismatch_without_rewriting_source(self):
        result = self.apply()
        self.assertEqual(result["semantic_label"], "SUPPORTED")
        self.assertEqual(result["value"], "yes")
        self.assertEqual(result["em"], 0.0)
        self.assertEqual(result["label"], "UNSUPPORTED")
        run = aggregate_run(self.run, [result], self.units)
        self.assertEqual(run["reviewed_unit_accuracy"], 1.0)
        self.assertTrue(run["reviewed_grounded_complete"])

    def test_correct_answer_does_not_invent_citation_support(self):
        self.record["claim_spans"][0]["cited_evidence_ids"] = []
        result = self.apply()
        self.assertTrue(result["semantic_claim_correct"])
        self.assertEqual(result["semantic_label"], "UNSUPPORTED")
        run = aggregate_run(self.run, [result], self.units)
        self.assertEqual(run["reviewed_unit_accuracy"], 1.0)
        self.assertFalse(run["reviewed_grounded_complete"])

    def test_reviewed_wrong_answer_stays_wrong(self):
        self.decision.update(claim_correct=False, unit_credit=0, support_mode="unsupported")
        self.assertEqual(self.apply()["semantic_label"], "UNSUPPORTED")

    def test_explicitly_undecided_boundary_is_not_a_zero_or_a_one(self):
        self.decision["unit_credit"] = None
        result = self.apply()
        self.assertEqual(result["semantic_label"], "SUPPORTED")
        self.assertIsNone(aggregate_run(self.run, [result], self.units)["reviewed_unit_accuracy"])

    def test_extra_true_fact_does_not_answer_a_gold_unit(self):
        self.decision.update(gold_unit_id=None, unit_credit=None,
                             support_mode="reviewed_citations", coverage_scope="outside_gold")
        result = self.apply()
        self.assertEqual(result["semantic_label"], "SUPPORTED")
        run = aggregate_run(self.run, [result], self.units)
        self.assertEqual(run["reviewed_unit_accuracy"], 0.0)
        self.assertFalse(run["reviewed_grounded_complete"])

    def test_partial_true_fact_does_not_receive_full_unit_credit(self):
        self.decision.update(unit_credit=0, support_mode="reviewed_citations", coverage_scope="partial_unit")
        result = self.apply()
        run = aggregate_run(self.run, [result], self.units)
        self.assertEqual(result["semantic_label"], "SUPPORTED")
        self.assertEqual(run["reviewed_unit_accuracy"], 0.0)
        self.assertEqual(run["reviewed_ucr"], 0.0)

    def test_joint_set_requires_both_reviewed_members_in_same_record(self):
        self.decision["requires_groups"] = ["G_member1", "G_member2"]
        self.assertIsNone(self.apply(["G_member1"])["semantic_unit_credit"])
        self.assertEqual(self.apply(["G_member1", "G_member2"])["semantic_unit_credit"], 1)

    def test_genuine_wrong_then_right_conflict_remains_unresolved(self):
        self.run["review_reasons"] = ["conflicting_values_for_unit:g1"]
        first = self.apply()
        second = copy.deepcopy(first)
        second.update(semantic_claim_correct=False, semantic_unit_credit=0, semantic_label="UNSUPPORTED")
        run = aggregate_run(self.run, [first, second], self.units)
        self.assertEqual(run["review_reasons"], ["conflicting_values_for_unit:g1"])
        self.assertIsNone(run["reviewed_unit_accuracy"])

    def test_confirmed_joint_members_resolve_false_conflict(self):
        self.run["review_reasons"] = ["conflicting_values_for_unit:g1"]
        run = aggregate_run(self.run, [self.apply(), self.apply()], self.units)
        self.assertEqual(run["review_reasons"], [])
        self.assertEqual(run["resolved_review_reasons"], ["conflicting_values_for_unit:g1"])

    def test_unreviewed_claim_retains_automatic_result(self):
        result = retain_automatic(self.score)
        self.assertFalse(result["semantic_claim_correct"])
        self.assertEqual(result["verdict_origin"], "B_automatic_unchanged")
        self.assertIsNone(result["semantic_evidence_supported"])

    def test_invisible_citation_rejected(self):
        self.record["evidence_snapshot_ids"] = []
        with self.assertRaises(ValueError):
            self.apply()

    def test_unknown_citation_support_does_not_erase_known_correctness(self):
        self.decision["support_mode"] = "unresolved"
        run = aggregate_run(self.run, [self.apply()], self.units)
        self.assertEqual(run["reviewed_unit_accuracy"], 1.0)
        self.assertIsNone(run["reviewed_grounded_complete"])


if __name__ == "__main__":
    unittest.main()
