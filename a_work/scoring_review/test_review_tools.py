"""Check review provenance and the human-approval boundary with fictional data."""
import json
from pathlib import Path
import tempfile
import unittest

import review_tools as tools


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.packet = self.root / "packet"
        self.case = {"case_id": "case_test", "payload_sha256": "payload_hash", "kind": "claim_mapping",
                     "question": "Where was fictional artist Mira born?", "gold_units": [{"unit_id": "u1"}],
                     "pending_reason": "claim_mapping_required", "context": {"text": "Mira was born in the wrong city."}}
        self.review = {"case_id": "case_test", "payload_sha256": "payload_hash", "review_status": "human_approved",
                       "proposed_decision": "map_to_gold", "proposed_gold_unit_id": "u1", "reviewer": "fictional_tester",
                       "reviewed_at": "2026-11-29", "reason": "The relation is birthplace even though the value is wrong."}

    def prepare(self):
        tools.write_rows(self.packet / "batches/batch_001.jsonl", [self.case])
        tools.write_rows(self.packet / "organizer/occurrences.jsonl", [{"case_id": "case_test", "version": "legacy_text",
            "run_id": "fictional_run", "record_index": 0, "claim_index": 0, "source_log_sha256": "source_hash"}])
        tools.write_json(self.packet / "manifest.json", {})
        tools.write_json(self.packet / "checksums.json", {str(p.relative_to(self.packet)): tools.digest(p.read_bytes())
            for p in self.packet.rglob("*") if p.is_file()})
        path = self.root / "reviews.jsonl"
        tools.write_rows(path, [self.review])
        return path

    def test_drafts_do_not_become_reviews(self):
        self.review["review_status"] = "model_proposed"
        tools.export_approved(self.packet, self.prepare(), self.root / "out")
        self.assertEqual(tools.rows(self.root / "out/legacy_text/claim_reviews.jsonl"), [])

    def test_wrong_value_can_still_map_without_changing_value(self):
        tools.export_approved(self.packet, self.prepare(), self.root / "out")
        row = tools.rows(self.root / "out/legacy_text/claim_reviews.jsonl")[0]
        self.assertEqual(row["gold_unit_id"], "u1")
        self.assertEqual(row["source_log_sha256"], "source_hash")
        self.assertNotIn("value", row)

    def test_human_identity_is_required(self):
        self.review["reviewer"] = ""
        with self.assertRaises(ValueError):
            tools.export_approved(self.packet, self.prepare(), self.root / "out")

    def test_case_hash_is_required(self):
        self.review["payload_sha256"] = "wrong_hash"
        with self.assertRaises(ValueError):
            tools.export_approved(self.packet, self.prepare(), self.root / "out")

    def test_unspoken_value_cannot_be_repaired_by_mapping(self):
        self.case["pending_reason"] = "value_not_found_in_claim_text"
        tools.export_approved(self.packet, self.prepare(), self.root / "out")
        self.assertEqual(tools.rows(self.root / "out/legacy_text/claim_reviews.jsonl"), [])
        self.assertEqual(len(tools.rows(self.root / "out/needs_b_adjudication.jsonl")), 1)

    def test_unknown_gold_unit_is_rejected(self):
        self.review["proposed_gold_unit_id"] = "u999"
        with self.assertRaises(ValueError):
            tools.export_approved(self.packet, self.prepare(), self.root / "out")


if __name__ == "__main__":
    unittest.main()
