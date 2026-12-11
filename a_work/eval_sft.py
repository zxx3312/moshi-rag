"""Score a judge on B's SFT dev set: every record's request against its target labels.

    python a_work/eval_sft.py --base-url URL --model NAME --dev sft_dev.jsonl --out DIR [--no-examples]

Used to select the LoRA judge and to baseline the prompt judge on data it was not tuned on.
Replies go through the same validation as at runtime (normalize_reply + resolve_dependencies).
"""
import argparse
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from turntaking.judge import JUDGE_SCHEMA, normalize_reply, resolve_dependencies, sufficiency_state  # noqa: E402
from turntaking.llm import ChatClient  # noqa: E402
from turntaking.preview import norm  # noqa: E402
from turntaking.schema import LABELS, SUPPORTED, UnitJudgment, Unit  # noqa: E402


def parse_request(text):
    """(question, units without necessary flags, visible evidence ids) from a judge request."""
    question = text.split("\n", 1)[0].removeprefix("Question: ")
    raw_units = json.loads(re.search(r"Units:\n(\[.*?\])\n\nEvidence", text, re.S).group(1))
    units = [Unit(u["unit_id"], u["description"], False, tuple(u["depends_on"])) for u in raw_units]
    visible = re.findall(r"^\[([^\]]+)\]", text.split("Evidence received so far:\n", 1)[1], re.M)
    return question, units, visible


def score(rows, targets):
    """Per unit-step and per-record measures from (record metadata, predicted labels, target labels)."""
    conf = Counter()
    groups = defaultdict(list)
    for row in rows:
        for uid, want in row["target"].items():
            got = row["pred"].get(uid, "UNRESOLVED")
            conf[(want, got)] += 1
            groups[row["question_type"]].append((want, got))
    return conf, groups


def target_diagnostics(targets, predicted, visible):
    """Agreement with the SFT target, not a semantic test of all valid citation alternatives."""
    counts = Counter()
    for uid, target in targets.items():
        got = predicted[uid]
        if got.label == SUPPORTED:
            counts["predicted_supported"] += 1
            counts["predicted_supported_with_invisible_citation"] += int(not set(got.citations) <= set(visible))
        if target["label"] != SUPPORTED:
            continue
        counts["target_supported"] += 1
        if got.label != SUPPORTED:
            continue
        counts["both_supported"] += 1
        exact_value = bool(norm(target["value"])) and norm(got.value) == norm(target["value"])
        exact_cites = set(got.citations) == set(target["citations"])
        counts["exact_value_when_both_supported"] += int(exact_value)
        counts["target_citation_set_match_when_both_supported"] += int(exact_cites)
        counts["joint_label_value_citation_target_match"] += int(exact_value and exact_cites)
    return counts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dev", type=Path, required=True)
    ap.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    ap.add_argument("--model", required=True)
    ap.add_argument("--judge-model", default=None, help="Served name of a LoRA adapter; default --model.")
    ap.add_argument("--no-examples", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    records = [json.loads(l) for l in args.dev.read_text(encoding="utf-8").splitlines() if l.strip()][:args.limit]
    if not records:
        ap.error("evaluation input is empty")
    if args.out.exists() and any(args.out.iterdir()):
        ap.error("output must be new or empty")
    client = ChatClient(args.base_url, args.judge_model or args.model,
                        extra_body={"chat_template_kwargs": {"enable_thinking": False}})
    rows, errors, omission, presupposition, values = [], 0, Counter(), Counter(), Counter()
    diagnostics = Counter()
    for rec in records:
        request = rec["messages"][:-1]
        if args.no_examples:
            request = request[:1] + request[-1:]
        question, units, visible = parse_request(request[-1]["content"])
        target_reply = {u["unit_id"]: u for u in json.loads(rec["messages"][-1]["content"])["units"]}
        try:
            raw = client.chat_json(request, purpose="judge", schema=JUDGE_SCHEMA)
        except (ValueError, OSError):
            raw, errors = {}, errors + 1
        out, downgraded = normalize_reply(raw, units, visible, question)
        out = resolve_dependencies(units, out)
        diagnostics.update(target_diagnostics(target_reply, out, visible))
        for uid, t in target_reply.items():
            if t["by_omission"]:
                omission[out[uid].by_omission] += 1
            if t["by_presupposition"]:
                presupposition[out[uid].label == SUPPORTED] += 1
            if t["label"] == SUPPORTED and out[uid].label == SUPPORTED:
                values[norm(out[uid].value) == norm(t["value"]) or norm(t["value"]) in norm(out[uid].value)] += 1
        # All necessary flags are unknown here, so states use the unit the question ends on (the last unit).
        rows.append({"sample_id": rec["metadata"]["sample_id"], "question_type": rec["metadata"]["question_type"],
                     "time_s": rec["metadata"]["time_s"], "target": {u: t["label"] for u, t in target_reply.items()},
                     "pred": {u: j.label for u, j in out.items()},
                     "values": {u: j.value for u, j in out.items()},
                     "citations": {u: list(j.citations) for u, j in out.items()},
                     "targets_full": target_reply, "raw_reply": raw, "downgraded": downgraded,
                     "visible_evidence_ids": visible})

    conf, groups = score(rows, None)
    total = sum(conf.values())
    agree = sum(n for (w, g), n in conf.items() if w == g)
    not_sup = sum(n for (w, _), n in conf.items() if w != SUPPORTED)
    sup = total - not_sup
    false_sup = sum(n for (w, g), n in conf.items() if w != SUPPORTED and g == SUPPORTED)
    missed = sum(n for (w, g), n in conf.items() if w == SUPPORTED and g != SUPPORTED)
    final = sum(r["pred"].get(max(r["target"]), "") == r["target"][max(r["target"])] for r in rows)
    lat = [c.latency_s for c in client.calls]
    latency_mean = statistics.mean(lat) if lat else None
    latency_median = statistics.median(lat) if lat else None
    latency_p90 = sorted(lat)[int(0.9 * (len(lat) - 1))] if lat else None
    timing = (f"mean {latency_mean:.2f} s, median {latency_median:.2f} s, p90 {latency_p90:.2f} s"
              if lat else "unknown (no completed calls)")
    lines = ["# SFT dev evaluation", "", f"model `{args.judge_model or args.model}`, few-shot={not args.no_examples}, "
             f"records {len(rows)}, errors {errors}", "",
             f"- label agreement: {agree}/{total} ({agree / total:.1%})",
             f"- false SUPPORTED: {false_sup}/{not_sup} ({false_sup / max(1, not_sup):.1%})",
             f"- missed SUPPORTED: {missed}/{sup} ({missed / max(1, sup):.1%})",
             f"- final unit label correct: {final}/{len(rows)} ({final / max(1, len(rows)):.1%})",
             f"- value matches when both SUPPORTED: {values[True]}/{sum(values.values())}",
             f"- by_omission found: {omission[True]}/{sum(omission.values())}; "
             f"by_presupposition units supported: {presupposition[True]}/{sum(presupposition.values())}",
             f"- latency per call: {timing}", "",
             "| question type | unit-steps | agreement | false SUPPORTED | missed SUPPORTED |", "|---|---|---|---|---|"]
    for qt, pairs in sorted(groups.items()):
        n = len(pairs)
        lines.append(f"| {qt} | {n} | {sum(w == g for w, g in pairs) / n:.1%} "
                     f"| {sum(w != SUPPORTED and g == SUPPORTED for w, g in pairs)} "
                     f"| {sum(w == SUPPORTED and g != SUPPORTED for w, g in pairs)} |")
    report = "\n".join(lines) + "\n"
    summary = {"model": args.judge_model or args.model, "few_shot": not args.no_examples,
               "records": len(rows), "questions": len({r["sample_id"] for r in rows}), "errors": errors,
               "unit_steps": total, "label_agreement": agree / total,
               "false_supported": false_sup, "target_not_supported": not_sup,
               "false_supported_rate": false_sup / not_sup if not_sup else None,
               "missed_supported": missed, "target_supported": sup,
               "missed_supported_rate": missed / sup if sup else None,
               "diagnostics": dict(diagnostics),
               "latency_mean_s": latency_mean, "latency_median_s": latency_median,
               "limits": ["SFT development agreement, not held-out final accuracy",
                          "Citation diagnostics compare the target's chosen set, not every valid evidence path",
                          "Runtime normalization and dependency checks are applied; no evidence-rule changes"]}
    report += "\nCitation diagnostics compare the supplied target set; alternative valid citations may differ.\n"
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "summary.md").write_text(report, encoding="utf-8")
    (args.out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "llm_calls.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in client.tape),
                                           encoding="utf-8")
    with open(args.out / "dev_rows.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(report)
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
