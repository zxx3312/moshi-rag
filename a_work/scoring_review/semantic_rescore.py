"""Apply explicitly transcribed, user-confirmed semantic review decisions.

The frozen B evaluator and strict EM outputs are never modified. Unreviewed
claims retain their B decisions. Reviewed correctness and evidence support are
separate, and semantic unit accuracy is not called exact match.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import statistics

import adopt_report
import review_tools as io
from evaluator.b_work.eval.score import citation_support

REVIEW_ORIGINS = {'user_confirmed_review', 'user_delegated_adjudication'}


def key(row):
    return row["run_id"], row["record_index"], row["claim_index"]


def validate_decision(d):
    if d["claim_correct"] is not None and type(d["claim_correct"]) is not bool:
        raise ValueError("Claim correctness must be true, false or null")
    if d["unit_credit"] not in (0, 1, None):
        raise ValueError("Unit credit must be 0, 1 or null")
    if d["support_mode"] not in ("gold_path", "reviewed_citations", "unsupported", "unresolved"):
        raise ValueError("Unknown support mode")
    if d["claim_correct"] is False and d["unit_credit"] == 1:
        raise ValueError("An incorrect claim cannot completely answer a unit")


def apply_decision(score, decision, record, units, groups_in_record):
    """Preserve strict fields and apply the review, including text/value conflicts."""
    validate_decision(decision)
    uid = decision["gold_unit_id"]
    if uid is not None and uid not in units:
        raise ValueError("Unknown reviewed gold unit")
    claim = record["claim_spans"][score["claim_index"]]
    citations = set(claim["cited_evidence_ids"])
    visible = set(record["evidence_snapshot_ids"])
    if not citations <= visible:
        raise ValueError("Reviewed claim cites invisible evidence")
    final = decision.get('final_adjudication')
    if final is not None:
        if (uid != final['gold_unit_id']
                or citations != set(final['expected_cited_evidence_ids'])
                or not set(final['required_context_evidence_ids']) <= visible):
            raise ValueError('Final adjudication does not match the cited and visible context')
    mode = decision["support_mode"]
    if mode == "gold_path":
        if uid is None:
            raise ValueError("Gold support requires a mapped unit")
        evidence = citation_support(uid, units, visible, citations)
    elif mode == "reviewed_citations":
        # The source review explicitly judges these citations, not future events.
        # Exact-payload transfer preserves the cited texts and full visible context.
        if not citations:
            raise ValueError("Explicit citation support needs actual citations")
        evidence = True
    else:
        evidence = False if mode == "unsupported" else None
    correct = decision["claim_correct"]
    credit = decision["unit_credit"]
    if not set(decision.get("requires_groups", [])) <= groups_in_record:
        credit = None  # A member alone cannot receive the whole set's credit.
    grounded = False if correct is False or evidence is False else (
        True if correct is True and evidence is True else None)
    result = dict(score)
    result.update(semantic_gold_unit_id=uid, semantic_claim_correct=correct,
                  semantic_unit_credit=credit, semantic_evidence_supported=evidence,
                  semantic_label={True: "SUPPORTED", False: "UNSUPPORTED", None: "NEEDS_REVIEW"}[grounded],
                  verdict_origin=decision.get("verdict_origin", "user_confirmed_review"), review_group_id=decision["group_id"],
                  review_case_id=decision["case_id"], review_ids=decision["review_ids"],
                  review_report_group_ids=decision.get("report_group_ids", [decision["group_id"]]),
                  reviewed_analysis=decision["analysis"], coverage_scope=decision["coverage_scope"],
                  support_mode=mode)
    if 'final_adjudication' in decision:
        result['final_adjudication'] = decision['final_adjudication']
    return result


def retain_automatic(score):
    result = dict(score)
    known = score["label"] != "NEEDS_REVIEW"
    result.update(semantic_gold_unit_id=score["gold_unit_id"],
                  semantic_claim_correct=(score["em"] == 1) if known else None,
                  semantic_unit_credit=score["em"] if known else None,
                  # For a mismatching value, B's final label alone does not
                  # independently establish whether its citations support it.
                  semantic_evidence_supported=(score["label"] == "SUPPORTED")
                  if known and score["em"] == 1 else None,
                  semantic_label=score["label"], verdict_origin="B_automatic_unchanged",
                  review_group_id=None, review_case_id=None, review_ids=[], coverage_scope="original_B")
    return result


def aggregate_run(original, claims, units):
    necessary = {uid for uid, unit in units.items() if unit["necessary"]}
    unresolved_conflicts, resolved_conflicts = [], []
    for reason in original["review_reasons"]:
        if reason.startswith("conflicting_values_for_unit:"):
            uid = reason.split(":", 1)[1]
            attempts = [c for c in claims if c["semantic_gold_unit_id"] == uid]
            # Explicitly accepted aliases or jointly expressed set members are
            # not contradictory values. Do not choose a later correct answer
            # when an earlier wrong answer still needs run-level adjudication.
            if attempts and all(c["verdict_origin"] in REVIEW_ORIGINS
                                and c["semantic_claim_correct"] is True
                                and c["semantic_unit_credit"] == 1 for c in attempts):
                resolved_conflicts.append(reason)
                continue
        unresolved_conflicts.append(reason)
    correctness_pending = any(c["semantic_claim_correct"] is None or
                              (c["semantic_gold_unit_id"] is not None and c["semantic_unit_credit"] is None)
                              for c in claims)
    # Maintain B's conservative run-level review gate; do not silently discard
    # ambiguous intermediate claims. Citation uncertainty is reported separately.
    accuracy = answer_complete = grounded_complete = None
    if not correctness_pending and not unresolved_conflicts:
        credits = {uid: max([c["semantic_unit_credit"] for c in claims
                            if c["semantic_gold_unit_id"] == uid] or [0]) for uid in necessary}
        accuracy = sum(credits.values()) / len(necessary)
        answer_complete = all(v == 1 for v in credits.values())
        if not answer_complete:
            grounded_complete = False
        elif not any(c["semantic_label"] == "NEEDS_REVIEW" for c in claims):
            grounded = {c["semantic_gold_unit_id"] for c in claims
                        if c["semantic_label"] == "SUPPORTED" and c["semantic_unit_credit"] == 1}
            grounded_complete = necessary <= grounded
    total = len(claims)
    unsupported = sum(c["semantic_label"] == "UNSUPPORTED" for c in claims)
    pending = sum(c["semantic_label"] == "NEEDS_REVIEW" for c in claims)
    return {**{k: original[k] for k in ("run_id", "trace_id", "sample_id", "policy", "status")},
            "strict_unit_em": original["unit_em"], "strict_grounded_complete": original["grounded_complete"],
            "reviewed_unit_accuracy": accuracy, "reviewed_answer_complete": answer_complete,
            "reviewed_grounded_complete": grounded_complete, "claims_total": total,
            "reviewed_supported_claims": total - unsupported - pending,
            "reviewed_unsupported_claims": unsupported, "reviewed_pending_claims": pending,
            "reviewed_ucr": unsupported / total if total and not pending else None,
            "reviewed_ucr_bounds": [unsupported / total, (unsupported + pending) / total] if total else None,
            "review_reasons": unresolved_conflicts, "resolved_review_reasons": resolved_conflicts,
            "correctness_pending": correctness_pending}


def summarize(runs):
    n = len(runs)
    complete = sum(r["reviewed_grounded_complete"] is True for r in runs)
    unknown = sum(r["reviewed_grounded_complete"] is None for r in runs)
    values = [r["reviewed_unit_accuracy"] for r in runs if r["reviewed_unit_accuracy"] is not None]
    claims = sum(r["claims_total"] for r in runs)
    bad = sum(r["reviewed_unsupported_claims"] for r in runs)
    pending = sum(r["reviewed_pending_claims"] for r in runs)
    return {"runs": n, "questions": len({r["sample_id"] for r in runs}),
            "complete": complete, "known_incomplete": n - complete - unknown, "unknown": unknown,
            "unit_accuracy_scored_mean": statistics.mean(values) if values else None,
            "unit_accuracy_scored_runs": len(values),
            "unit_accuracy_all_run_bounds": [sum(values) / n, (sum(values) + n - len(values)) / n],
            "complete_all_run_bounds": [complete / n, (complete + unknown) / n],
            "unsupported_claims": bad, "pending_claims": pending, "all_claims": claims,
            "ucr_bounds": [bad / claims, (bad + pending) / claims] if claims else None,
            "run_conflicts": sum(bool(r["review_reasons"]) for r in runs)}


def merge_bound_review(existing, incoming):
    """Merge duplicate report references only when the actual decisions agree."""
    fields = ("case_id", "gold_unit_id", "group_id", "claim_correct", "unit_credit",
              "support_mode", "coverage_scope", "requires_groups", "source_analysis",
              "verdict_origin", "final_adjudication")
    if any(existing.get(k) != incoming.get(k) for k in fields):
        raise ValueError("Conflicting semantic decisions for identical review cases")
    merged = dict(existing)
    for name in ("review_ids", "report_group_ids"):
        merged[name] = sorted(set(existing.get(name, [])) | set(incoming.get(name, [])))
    return merged


def run(packet, report_path, decisions_path, strict_root, out):
    manifest = io.verify(packet)
    decisions_document = json.loads(decisions_path.read_text())
    if io.digest(report_path.read_bytes()) != decisions_document["source_report_sha256"]:
        raise ValueError("Semantic decisions belong to a different review report")
    if not decisions_document.get("user_confirmation"):
        raise ValueError("User confirmation is required")
    source = strict_root / "inputs"
    for rel, info in manifest["sources"].items():
        if io.digest((source / rel).read_bytes()) != info["sha256"]:
            raise ValueError("Original scoring input changed: " + rel)
    # Verify both the reference results and the frozen evaluator, which remain untouched.
    for rel, expected in json.loads((strict_root / "checksums.json").read_text()).items():
        if io.digest((strict_root / rel).read_bytes()) != expected:
            raise ValueError("Strict reference result changed: " + rel)
    evaluator = Path(__file__).parent / "evaluator"
    provenance = json.loads((evaluator / "provenance.json").read_text())
    for rel, expected in provenance["files"].items():
        if io.digest((evaluator / rel).read_bytes()) != expected:
            raise ValueError("Frozen B evaluator changed")
    traces = {r["trace_id"]: r for r in io.rows(source / "common/traces.jsonl")}
    gold = {r["sample_id"]: {u["unit_id"]: u for u in r["units"]}
            for r in io.rows(source / "common/gold.jsonl")}
    reports = io.rows(report_path)
    grouped = defaultdict(list)
    for r in reports:
        grouped[r["group_id"]].append(r)
    decisions = {d["group_id"]: d for d in decisions_document["groups"]}
    if len(decisions) != len(decisions_document["groups"]) or set(decisions) != set(grouped):
        raise ValueError("Every review group needs one explicit semantic transcription")
    cases = {c["case_id"]: c for p in sorted((packet / "batches").glob("*.jsonl")) for c in io.rows(p)}
    occurrences = io.rows(packet / "organizer/occurrences.jsonl")
    occurrence_index = {(r["version"], *key(r)): r for r in occurrences if "claim_index" in r}
    logs = {}
    for version in io.EXPERIMENTS:
        logs[version] = defaultdict(list)
        for r in io.rows(source / version / "policy_log.jsonl"):
            logs[version][r["run_id"]].append(r)
    case_decisions = {}
    for row in reports:
        occurrence = occurrence_index[(row["experiment_version"], *key(row))]
        case = cases[occurrence["case_id"]]
        record = logs[row["experiment_version"]][row["run_id"]][row["record_index"]]
        adopt_report.validate_row(row, occurrence, case, record, traces[row["trace_id"]])
        decision = decisions[row["group_id"]]
        validate_decision(decision)
        if decision["source_analysis"] != row["analysis"]:
            raise ValueError("Transcribed decision does not preserve the original reviewed analysis")
        bound = {**decision, "case_id": case["case_id"], "gold_unit_id": row["proposed_gold_unit_id"],
                 "group_id": decision.get("canonical_group_id", decision["group_id"]),
                 "report_group_ids": [row["group_id"]],
                 "analysis": row["analysis"], "review_ids": [r["review_id"] for r in grouped[row["group_id"]]]}
        cid = case["case_id"]
        case_decisions[cid] = merge_bound_review(case_decisions[cid], bound) if cid in case_decisions else bound
    by_occurrence = {}
    record_groups = defaultdict(set)
    for occurrence in occurrences:
        if occurrence["case_id"] not in case_decisions:
            continue
        identity = (occurrence["version"], *key(occurrence))
        by_occurrence[identity] = case_decisions[occurrence["case_id"]]
        record_groups[identity[:-1]].add(case_decisions[occurrence["case_id"]]["group_id"])
    io.new_directory(out)
    io.write_json(out / "confirmed_semantic_decisions.json", decisions_document)
    summary = {}
    validation = {}
    for version in io.EXPERIMENTS:
        strict_claims = io.rows(strict_root / version / "b_eval/claim_scores.jsonl")
        strict_runs = io.rows(strict_root / version / "b_eval/run_scores.jsonl")
        scored_claims, by_run = [], defaultdict(list)
        for score in strict_claims:
            identity = (version, *key(score))
            record = logs[version][score["run_id"]][score["record_index"]]
            if identity in by_occurrence:
                events = {e["evidence_id"]: e for e in traces[record["trace_id"]]["events"]}
                if any(events[e]["visible_time_s"] > record["decision_time_s"]
                       for e in record["evidence_snapshot_ids"]):
                    raise ValueError("Original snapshot includes future evidence")
                new = apply_decision(score, by_occurrence[identity], record,
                                     gold[score["sample_id"]], record_groups[identity[:-1]])
            else:
                new = retain_automatic(score)
            # No semantic annotation may rewrite original scores or utterances.
            assert all(new[k] == value for k, value in score.items())
            scored_claims.append(new)
            by_run[new["run_id"]].append(new)
        scored_runs = []
        for original in strict_runs:
            if original["status"] != "ok":
                raise ValueError("Invalid/missing runs require explicit handling")
            scored_runs.append(aggregate_run(original, by_run[original["run_id"]], gold[original["sample_id"]]))
        io.write_rows(out / version / "claim_scores.jsonl", scored_claims)
        io.write_rows(out / version / "run_scores.jsonl", scored_runs)
        io.write_rows(out / version / "unresolved_claims.jsonl", [c for c in scored_claims
            if c["semantic_label"] == "NEEDS_REVIEW" or c["semantic_claim_correct"] is None
            or (c["semantic_gold_unit_id"] is not None and c["semantic_unit_credit"] is None)])
        io.write_rows(out / version / "unresolved_runs.jsonl", [r for r in scored_runs
            if r["reviewed_grounded_complete"] is None or r["reviewed_unit_accuracy"] is None])
        summary[version] = {policy: summarize([r for r in scored_runs if r["policy"] == policy])
                            for policy in sorted({r["policy"] for r in scored_runs})}
        validation[version] = {"runs": len(scored_runs), "claims": len(scored_claims),
            "human_review_occurrences_applied": sum(c["verdict_origin"] == "user_confirmed_review" for c in scored_claims),
            "delegated_adjudication_occurrences_applied": sum(c["verdict_origin"] == "user_delegated_adjudication" for c in scored_claims),
            "strict_fields_preserved": True,
            "label_transitions": dict(Counter(c["label"] + " -> " + c["semantic_label"] for c in scored_claims
                                              if c["verdict_origin"] in REVIEW_ORIGINS))}
    io.write_json(out / "summary.json", summary)
    io.write_json(out / "provenance.json", {"source_report": str(report_path),
        "source_report_sha256": io.digest(report_path.read_bytes()), "strict_reference": str(strict_root),
        "decisions_sha256": io.digest(decisions_path.read_bytes()), "evaluator": provenance,
        "metric": "Automatic B scores supplemented by user-confirmed semantic review; not strict EM",
        "final_adjudications_sha256": decisions_document.get('final_adjudications_sha256'),
        "scope": "Only reviewed original pending cases and exact-context duplicates; not full human re-evaluation",
        "unique_confirmed_cases": len(case_decisions), "validation": validation})
    print(json.dumps(validation, ensure_ascii=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("packet", "report", "decisions", "strict-root", "out"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    run(a.packet, a.report, a.decisions, a.strict_root, a.out)
