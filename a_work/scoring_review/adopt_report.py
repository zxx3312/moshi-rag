"""Bind a user-confirmed review report to frozen cases; never infer approval.

The confirmation is supplied explicitly by the operator. Original model-proposed
rows remain unchanged. This imports relation mappings, not semantic score overrides.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

import review_tools as tools


def validate_row(row, occurrence, case, record, trace):
    if row["source_log_sha256"] != occurrence["source_log_sha256"]:
        raise ValueError("Review belongs to another source log")
    for key in ("run_id", "sample_id", "trace_id", "policy"):
        if row[key] != record[key]:
            raise ValueError("Review record identity mismatch: " + key)
    claim = record["claim_spans"][row["claim_index"]]
    for key in ("text", "value", "controller_unit_id", "cited_evidence_ids"):
        if row[key] != claim[key]:
            raise ValueError("Review changes original claim: " + key)
    if row["gold_units"] != case["gold_units"] or row["question"] != case["question"]:
        raise ValueError("Review uses another question or gold")
    if row["original_reason"] != case["pending_reason"]:
        raise ValueError("Review pending reason mismatch")
    uid = row["proposed_gold_unit_id"]
    if uid is not None and uid not in {u["unit_id"] for u in case["gold_units"]}:
        raise ValueError("Review maps to an unknown gold unit")
    events = {e["evidence_id"]: e for e in trace["events"]}
    visible = set(record["evidence_snapshot_ids"])
    if not set(claim["cited_evidence_ids"]).issubset(visible):
        raise ValueError("Claim cites evidence outside its original snapshot")
    if any(events[e]["visible_time_s"] > record["decision_time_s"] for e in visible):
        raise ValueError("Original snapshot includes future evidence")


def merge_case(case, report_rows, reviewer, confirmed_at, confirmation):
    targets = {r["proposed_gold_unit_id"] for r in report_rows}
    if len(targets) != 1:
        raise ValueError("Conflicting mappings for the same frozen case")
    uid = targets.pop()
    return {
        "case_id": case["case_id"], "payload_sha256": case["payload_sha256"],
        "review_status": "human_approved", "proposed_gold_unit_id": uid,
        "proposed_decision": "map_to_gold" if uid is not None else "needs_b_adjudication",
        "reviewer": reviewer, "reviewed_at": confirmed_at,
        "reason": "\n".join(dict.fromkeys(r["analysis"] for r in report_rows)),
        "model_name": "existing auxiliary report; model identity not recorded",
        "approval_basis": "Project owner confirmed completed review in conversation",
        "confirmation": confirmation,
        "source_review_ids": [r["review_id"] for r in report_rows],
        "scope": "Relation mapping only; no changes to values, gold, citations or scoring rules",
    }


def adopt(packet, report, out, reviewer, confirmed_at, confirmation):
    if not all(s.strip() for s in (reviewer, confirmed_at, confirmation)):
        raise ValueError("Explicit reviewer, confirmation date and confirmation are required")
    manifest = tools.verify(packet)
    # Verify the published report if its checksum list is available.
    checksum_path = report.parent / "checksums.json"
    if checksum_path.exists():
        checksums = json.loads(checksum_path.read_text())
        if report.name in checksums and tools.digest(report.read_bytes()) != checksums[report.name]:
            raise ValueError("Published report checksum mismatch")
    cases = {c["case_id"]: c for p in sorted((packet / "batches").glob("*.jsonl")) for c in tools.rows(p)}
    occurrences = {}
    for r in tools.rows(packet / "organizer/occurrences.jsonl"):
        if "claim_index" not in r:
            continue
        key = (r["version"], r["run_id"], r["record_index"], r["claim_index"])
        if key in occurrences:
            raise ValueError("Duplicate original occurrence")
        occurrences[key] = r

    def read_source(relative):
        raw = gzip.decompress((packet / "sources" / (relative + ".gz")).read_bytes())
        if tools.digest(raw) != manifest["sources"][relative]["sha256"]:
            raise ValueError("Original source hash mismatch")
        return [json.loads(line) for line in raw.splitlines() if line.strip()]

    report_rows = tools.rows(report)
    traces = {r["trace_id"]: r for r in read_source("common/traces.jsonl")}
    logs = {}
    for version in {r["experiment_version"] for r in report_rows}:
        logs[version] = defaultdict(list)
        for r in read_source(version + "/policy_log.jsonl"):
            logs[version][r["run_id"]].append(r)
    grouped, links, seen = defaultdict(list), [], set()
    for row in report_rows:
        key = (row["experiment_version"], row["run_id"], row["record_index"], row["claim_index"])
        if key in seen:
            raise ValueError("Duplicate reviewed occurrence")
        seen.add(key)
        occurrence = occurrences[key]
        case = cases[occurrence["case_id"]]
        record = logs[key[0]][key[1]][key[2]]
        validate_row(row, occurrence, case, record, traces[row["trace_id"]])
        grouped[case["case_id"]].append(row)
        links.append({"review_id": row["review_id"], **occurrence,
                      "original_decision_time_s": record["decision_time_s"],
                      "original_evidence_snapshot_ids": record["evidence_snapshot_ids"]})
    adopted = [merge_case(cases[cid], rs, reviewer, confirmed_at, confirmation)
               for cid, rs in sorted(grouped.items())]
    tools.new_directory(out)
    tools.write_rows(out / "confirmed_case_reviews.jsonl", adopted)
    tools.write_rows(out / "report_to_original_occurrences.jsonl", links)
    tools.write_json(out / "adoption_manifest.json", {
        "report_path": str(report), "report_sha256": tools.digest(report.read_bytes()),
        "packet_checksums_sha256": tools.digest((packet / "checksums.json").read_bytes()),
        "reviewer": reviewer, "confirmed_at": confirmed_at, "confirmation": confirmation,
        "original_report_statuses": dict(Counter(r["review_status"] for r in report_rows)),
        "report_occurrences": len(report_rows), "confirmed_cases": len(adopted),
        "scope": "User-confirmed relation mappings; explanatory prose is not a score override",
        "visibility": "Recovered original decision time and snapshot; future evidence rejected",
        "original_report_modified": False,
    })
    print(json.dumps({"report_occurrences": len(report_rows), "confirmed_cases": len(adopted)}))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("packet", "report", "out"):
        p.add_argument("--" + name, required=True, type=Path)
    for name in ("reviewer", "confirmed-at", "confirmation"):
        p.add_argument("--" + name, required=True)
    a = p.parse_args()
    adopt(a.packet, a.report, a.out, a.reviewer, a.confirmed_at, a.confirmation)


if __name__ == "__main__":
    main()
