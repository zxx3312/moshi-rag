"""Prepare and export an auditable, human-approved claim-mapping review.

Only standard library. Preparing a packet never calls a model or changes scores.
The packet is final-evaluation material, not training or prompt-development data.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys


EXPERIMENTS = {
    "legacy_text": "main_eval_revised_v1_20261118",
    "piper_tts": "main_eval_piper_20261128_v1",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def rows(path):
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_rows(path, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"".join(canonical(x) + b"\n" for x in values))


def new_directory(path):
    if path.exists():
        raise ValueError(f"Output already exists: {path}")
    path.mkdir(parents=True)


def build(repo, out):
    new_directory(out)
    sources, cases, occurrences, experiment_info = {}, {}, [], {}

    def save_source(source, relative):
        raw = source.read_bytes()
        dest = out / "sources" / (relative + ".gz")
        dest.parent.mkdir(parents=True, exist_ok=True)
        compressed = gzip.compress(raw, mtime=0)
        dest.write_bytes(compressed)
        sources[relative] = {"path": str(source), "sha256": digest(raw),
                             "gzip_sha256": digest(compressed), "bytes": len(raw)}

    def add_case(payload, occurrence):
        # Only identical semantic inputs share a review. Evidence snapshots are part of the hash.
        fingerprint = digest(canonical(payload))
        case_id = "case_" + fingerprint[:20]
        case = {"case_id": case_id, "payload_sha256": fingerprint, **payload}
        if case_id in cases and cases[case_id] != case:
            raise ValueError("Case hash collision")
        cases[case_id] = case
        occurrences.append({"case_id": case_id, "payload_sha256": fingerprint, **occurrence})

    for version, name in EXPERIMENTS.items():
        root = repo / "a_work/results/analysis" / name
        manifest = json.loads((root / "manifest.json").read_text())
        bundle = json.loads((Path(manifest["bundle"]) / "manifest.json").read_text())
        config = json.loads((root / "b_eval/evaluation_config.json").read_text())
        for original in config["inputs"]:
            if digest(Path(original["path"]).read_bytes()) != original["sha256"]:
                raise ValueError("Frozen evaluation input changed: " + original["path"])
        traces = {r["trace_id"]: r for r in rows(bundle["trace"])}
        gold = {r["sample_id"]: r for r in rows(bundle["gold"])}
        logs = defaultdict(list)
        for r in rows(root / "policy_log.jsonl"):
            logs[r["run_id"]].append(r)
        decompositions = {}
        decomp_sources = []
        for path in sorted(Path(bundle["results"]).glob("shard_*/q*/main/decomposition.json")):
            sid = json.loads((path.parent / "status.json").read_text())["sample_id"]
            decomp = json.loads(path.read_text())
            if sid in decompositions:
                raise ValueError("Duplicate decomposition")
            decompositions[sid] = decomp["units"]
            decomp_sources.append({"sample_id": sid, "source": str(path), "sha256": digest(path.read_bytes()), **decomp})
        if len(decompositions) != 300:
            raise ValueError("Expected 300 frozen decompositions")
        write_rows(out / "organizer" / version / "decompositions.jsonl", decomp_sources)
        pending = rows(root / "b_eval/review_queue.jsonl")
        scores = rows(root / "b_eval/run_scores.jsonl")
        score_by_id = {r["run_id"]: r for r in scores}
        log_hash = digest((root / "policy_log.jsonl").read_bytes())

        def record_context(record):
            trace = traces[record["trace_id"]]
            events = {e["evidence_id"]: e for e in trace["events"]}
            visible = record["evidence_snapshot_ids"]
            evidence = []
            for eid in visible:
                event = events[eid]
                if event["visible_time_s"] > record["decision_time_s"] + 1e-6:
                    raise ValueError("A snapshot contains future evidence")
                evidence.append({k: event[k] for k in ["evidence_id", "text", "source"]})
            return {"action": record["action"], "text": record["text"],
                    "visible_evidence": sorted(evidence, key=lambda x: x["evidence_id"]),
                    "claims": [{k: c.get(k) for k in ["controller_unit_id", "value", "cited_evidence_ids", "text", "value_in_text"]}
                               for c in record["claim_spans"]]}

        for item in pending:
            record = logs[item["run_id"]][item["record_index"]]
            claim = record["claim_spans"][item["claim_index"]]
            if claim["value"] != item["value"] or claim["text"] != item["text"]:
                raise ValueError("Pending claim does not match original log")
            sid = record["sample_id"]
            is_real = "_real" in record["policy"]
            payload = {"kind": "claim_mapping", "question": traces[record["trace_id"]]["question"],
                       "gold_units": gold[sid]["units"],
                       "controller_units": decompositions[sid] if is_real else [],
                       "context": record_context(record), "claim_index": item["claim_index"],
                       "pending_reason": item["reason"]}
            add_case(payload, {"version": version, "run_id": item["run_id"], "policy": item["policy"],
                               "sample_id": sid, "trace_id": item["trace_id"],
                               "record_index": item["record_index"], "claim_index": item["claim_index"],
                               "reason": item["reason"], "source_log_sha256": log_hash})
        # Some unknown runs have conflicting values, even when no claim is pending.
        for score in scores:
            if not score.get("review_reasons"):
                continue
            run = logs[score["run_id"]]
            sid = score["sample_id"]
            payload = {"kind": "run_adjudication", "question": traces[score["trace_id"]]["question"],
                       "gold_units": gold[sid]["units"],
                       "controller_units": decompositions[sid] if "_real" in score["policy"] else [],
                       "contexts": [record_context(r) for r in run], "reasons": score["review_reasons"]}
            add_case(payload, {"version": version, "run_id": score["run_id"], "policy": score["policy"],
                               "sample_id": sid, "trace_id": score["trace_id"],
                               "source_log_sha256": log_hash, "reason": "run_adjudication"})

        policy_info = {}
        for policy in sorted({r["policy"] for r in scores}):
            subset = [r for r in scores if r["policy"] == policy]
            reasons = Counter(r["reason"] for r in pending if r["policy"] == policy)
            policy_info[policy] = {"runs": len(subset), "completion_unknown": sum(r["grounded_complete"] is None for r in subset),
                                   "pending_claims": sum(reasons.values()), "pending_reasons": dict(reasons),
                                   "run_adjudications": sum(bool(r.get("review_reasons")) for r in subset)}
        experiment_info[version] = {"run_name": name, "evaluator_commit": manifest["source_commit"],
                                     "runner_parent_commit": manifest["runner_parent_commit"],
                                     "source_log_sha256": log_hash, "policies": policy_info}
        for rel in ["policy_log.jsonl", "manifest.json", "b_eval/evaluation_config.json", "b_eval/review_queue.jsonl",
                    "b_eval/run_scores.jsonl", "b_eval/claim_scores.jsonl", "b_eval/summary.json", "b_eval/summary.md"]:
            save_source(root / rel, version + "/" + rel)
        if version == "legacy_text":
            save_source(Path(bundle["trace"]), "common/traces.jsonl")
            save_source(Path(bundle["gold"]), "common/gold.jsonl")
        else:
            for key in ["trace", "gold"]:
                relative = "common/" + ("traces" if key == "trace" else "gold") + ".jsonl"
                if digest(Path(bundle[key]).read_bytes()) != sources[relative]["sha256"]:
                    raise ValueError("Experiments do not share frozen inputs")

    ordered = sorted(cases.values(), key=lambda c: c["case_id"])
    random.Random(20261129).shuffle(ordered)
    for index in range(0, len(ordered), 25):
        write_rows(out / "batches" / f"batch_{index // 25 + 1:03d}.jsonl", ordered[index:index + 25])
    write_rows(out / "organizer/occurrences.jsonl", occurrences)
    write_rows(out / "review_form.jsonl", [{"case_id": c["case_id"], "payload_sha256": c["payload_sha256"],
        "review_status": "pending", "proposed_decision": None, "proposed_gold_unit_id": None,
        "reason": "", "model_name": None, "reviewer": "", "reviewed_at": ""} for c in ordered])
    write_json(out / "manifest.json", {"scope": "Frozen final-evaluation review; no model tuning or automatic scoring overrides",
        "experiments": experiment_info, "unique_cases": len(cases), "occurrences": len(occurrences),
        "kinds": dict(Counter(c["kind"] for c in cases.values())), "batch_size": 25,
        "sources": sources, "deduplication": "Exact canonical semantic payload, including evidence snapshot; times/policy names excluded"})
    files = {str(p.relative_to(out)): digest(p.read_bytes()) for p in sorted(out.rglob("*")) if p.is_file()}
    write_json(out / "checksums.json", files)
    print(json.dumps({"unique_cases": len(cases), "occurrences": len(occurrences), "compressed_source_bytes":
                      sum(p.stat().st_size for p in (out / 'sources').rglob('*.gz'))}))


def verify(packet):
    checks = json.loads((packet / "checksums.json").read_text())
    for rel, expected in checks.items():
        if digest((packet / rel).read_bytes()) != expected:
            raise ValueError("Packet changed: " + rel)
    return json.loads((packet / "manifest.json").read_text())


def export_approved(packet, review_path, out):
    verify(packet)
    cases = {c["case_id"]: c for p in sorted((packet / "batches").glob("*.jsonl")) for c in rows(p)}
    occurrences = defaultdict(list)
    for r in rows(packet / "organizer/occurrences.jsonl"):
        occurrences[r["case_id"]].append(r)
    accepted, unresolved, seen = defaultdict(list), [], set()
    for review in rows(review_path):
        cid = review["case_id"]
        if cid in seen or cid not in cases:
            raise ValueError("Unknown or duplicate case_id")
        seen.add(cid)
        case = cases[cid]
        if review.get("payload_sha256") != case["payload_sha256"]:
            raise ValueError("Review does not match frozen case")
        if review.get("review_status") != "human_approved":
            continue
        if not all(isinstance(review.get(k), str) and review[k].strip() for k in ["reviewer", "reviewed_at", "reason"]):
            raise ValueError("Human approval requires reviewer, date and reason")
        uid = review.get("proposed_gold_unit_id")
        if case["kind"] != "claim_mapping" or review.get("proposed_decision") != "map_to_gold":
            unresolved.append({"case_id": cid, "reason": "Needs B adjudication beyond mapping", "review": review})
            continue
        if uid not in {u["unit_id"] for u in case["gold_units"]}:
            raise ValueError("Mapping names an unknown gold unit")
        if case["pending_reason"] in ["missing_claim_value", "value_not_found_in_claim_text"]:
            unresolved.append({"case_id": cid, "reason": "A mapping alone cannot repair missing/unspoken values", "review": review})
            continue
        for occurrence in occurrences[cid]:
            accepted[occurrence["version"]].append({k: occurrence[k] for k in ["run_id", "record_index", "claim_index", "source_log_sha256"]} |
                {"gold_unit_id": uid, "reviewer": review["reviewer"], "reviewed_at": review["reviewed_at"],
                 "reason": review["reason"], "assistance": review.get("model_name"), "case_id": cid,
                 "review_status": "human_approved"})
    new_directory(out)
    for version in EXPERIMENTS:
        write_rows(out / version / "claim_reviews.jsonl", accepted[version])
    write_rows(out / "needs_b_adjudication.jsonl", unresolved)
    write_json(out / "export_manifest.json", {"packet_checksums_sha256": digest((packet / 'checksums.json').read_bytes()),
        "review_file_sha256": digest(review_path.read_bytes()), "exported": {k: len(v) for k, v in accepted.items()},
        "reviewed_cases_submitted": len(seen), "total_cases": len(cases), "requires_b_adjudication": len(unresolved),
        "note": "No values, citations, gold or scores modified. Unapproved cases remain pending."})
    print(json.dumps({"exported": {k: len(v) for k, v in accepted.items()}, "needs_b_adjudication": len(unresolved)}))


def unpack(packet, out):
    manifest = verify(packet)
    new_directory(out)
    for rel, info in manifest["sources"].items():
        raw = gzip.decompress((packet / "sources" / (rel + ".gz")).read_bytes())
        if digest(raw) != info["sha256"]:
            raise ValueError("Decompressed source hash mismatch")
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    print("Original frozen scoring inputs unpacked; hashes verified.")


def rescore(packet, out, approved=None):
    """Run the unchanged pinned B evaluator; retain the original evaluation alongside it."""
    verify(packet)
    new_directory(out)
    unpack(packet, out / "inputs")
    evaluator = Path(__file__).resolve().parent / "evaluator"
    provenance = json.loads((evaluator / "provenance.json").read_text())
    for rel, expected in provenance["files"].items():
        if digest((evaluator / rel).read_bytes()) != expected:
            raise ValueError("Pinned evaluator changed: " + rel)
    for version in EXPERIMENTS:
        source = out / "inputs" / version
        config = json.loads((source / "b_eval/evaluation_config.json").read_text())
        command = [sys.executable, "-m", "b_work.eval.run_eval", "--logs", str(source / "policy_log.jsonl"),
                   "--traces", str(out / "inputs/common/traces.jsonl"), "--gold", str(out / "inputs/common/gold.jsonl"),
                   "--timing-kind", config["timing_kind"], "--runner-commit", config["runner_commit"],
                   "--expected-seed", str(config["expected_seed"]), "--out", str(out / version / "b_eval")]
        if config["allow_value_match"]:
            command.append("--allow-value-match")
        for policy in config["aligned_policies"]:
            command += ["--aligned-policy", policy]
        command += ["--expected-policies", *config["expected_policies"]]
        if approved is not None:
            review_path = approved / version / "claim_reviews.jsonl"
            source_hash = digest((source / "policy_log.jsonl").read_bytes())
            for review in rows(review_path):
                if review.get("source_log_sha256") != source_hash or review.get("review_status") != "human_approved":
                    raise ValueError("Reviews must be human-approved and bound to this original log")
            command += ["--reviews", str(review_path)]
        subprocess.run(command, cwd=evaluator, check=True)
        if approved is None:
            for name in ["run_scores.jsonl", "claim_scores.jsonl", "review_queue.jsonl", "validation_issues.jsonl"]:
                original = source / "b_eval" / name
                # Validation issues are not needed for reconstruction and may not be archived.
                if original.exists() and (out / version / "b_eval" / name).read_bytes() != original.read_bytes():
                    raise ValueError("Baseline scoring was not reproduced byte-for-byte: " + version + "/" + name)
    print("Scoring finished with original values, citations and gold unchanged.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("build")
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    for name in ["verify", "unpack", "export-approved", "rescore"]:
        p = sub.add_parser(name)
        p.add_argument("--packet", type=Path, required=True)
        if name != "verify":
            p.add_argument("--out", type=Path, required=True)
        if name == "export-approved":
            p.add_argument("--reviews", type=Path, required=True)
        if name == "rescore":
            p.add_argument("--approved", type=Path)
    args = parser.parse_args()
    if args.command == "build":
        build(args.repo, args.out)
    elif args.command == "verify":
        manifest = verify(args.packet)
        print(json.dumps({"unique_cases": manifest["unique_cases"], "occurrences": manifest["occurrences"]}))
    elif args.command == "unpack":
        unpack(args.packet, args.out)
    elif args.command == "rescore":
        rescore(args.packet.resolve(), args.out.resolve(), args.approved.resolve() if args.approved else None)
    else:
        export_approved(args.packet, args.reviews, args.out)


if __name__ == "__main__":
    main()
