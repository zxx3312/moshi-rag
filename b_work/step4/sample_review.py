"""Write a review sheet for a sample of SFT questions (standard library only).

The sample first takes one question per special case (presupposition_sets, by_omission, a necessary
unit no evidence supports), then fills the rest round-robin over dataset x source type, all with a
fixed seed. With --flagged it instead takes every question, in either split, whose annotation notes
ask for review (REVIEW_NOTE). For each question the sheet shows the gold units with their cited
sentences, every context document, and the SFT examples built from it, followed by a review checklist.
"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_gold_sft import supported_when_all_visible  # noqa: E402

# Note wording that asks a reviewer to decide something (the review checklist in README.md).
REVIEW_NOTE = re.compile(r"review|flag for|borderline|open point|caveat|unclear|weakest|may prefer|mismatch|may decide",
                         re.IGNORECASE)
CHECKLIST = [
    "Structure: one unit per hop, fact and conclusion units for comparisons, and correct depends_on links",
    "Descriptions: derive from the question without answers; use {u1} for bridge entities",
    "Answers: normalize expected_answer; include original forms and variants in aliases",
    "Evidence: each citation explicitly states the value, without inference or speculation",
    "Alternative evidence: check all ten documents, including distractors, for other explicit support",
    "Exceptions: use by_omission and presupposition_sets only where the rules permit",
    "SFT labels: SUPPORTED and UNRESOLVED must match evidence visible at each snapshot",
]


def evidence_text(sample, evidence_id):
    document, sentence = evidence_id[1:].split("s")
    title, sentences = sample["context"][int(document) - 1]
    return title, sentences[int(sentence)].strip()


def flags(gold):
    units = gold["units"]
    result = []
    if any(u.get("presupposition_sets") for u in units):
        result.append("presupposition")
    if any(u.get("by_omission") for u in units):
        result.append("by_omission")
    if not {u["unit_id"] for u in units if u["necessary"]} <= supported_when_all_visible(units):
        result.append("unreachable")
    return result


def choose(golds, samples, count, split, seed):
    rng = random.Random(seed)
    pool = [g for g in golds if samples[g["sample_id"]]["project_split"] == split]
    rng.shuffle(pool)
    chosen = []
    for flag in ["presupposition", "by_omission", "unreachable"]:
        match = next((g for g in pool if flag in flags(g) and g not in chosen), None)
        if match and len(chosen) < count:
            chosen.append(match)
    groups = defaultdict(list)
    for gold in pool:
        if gold not in chosen:
            sample = samples[gold["sample_id"]]
            groups[(sample["dataset"], sample["type"])].append(gold)
    while len(chosen) < count and any(groups.values()):
        for key in sorted(groups):
            if groups[key] and len(chosen) < count:
                chosen.append(groups[key].pop())
    return chosen


def section(number, gold, sample, annotation, examples, reason=None):
    cited = set()
    lines = ["## Question " + str(number) + ": `" + gold["sample_id"] + "`", "",
             "- Dataset / type: " + sample["dataset"] + " / " + sample["type"] + "(unit construction type " + gold["question_type"] + ")",
             "- Split: " + sample["project_split"] + "; special cases: " + (", ".join(flags(gold)) or "none"),
             "- Question: " + sample["question"], "- Source answer: " + sample["answer"], ""]
    review_notes = [note for note in annotation.get("notes", []) if REVIEW_NOTE.search(note)]
    if reason or review_notes:
        lines += ["### Reasons for review", ""] + (["**" + reason + "**", ""] if reason else [])
        lines += ["> " + note for note in review_notes] + [""]
    lines += ["### Gold units", "",
             "| unit | description | necessary | answer (aliases) | dependencies |", "|---|---|---|---|---|"]
    for unit in gold["units"]:
        answer = unit["expected_answer"] + (" (" + "; ".join(unit["aliases"]) + ")" if unit.get("aliases") else "")
        answer += " **[by_omission]**" if unit.get("by_omission") else ""
        lines.append("| " + unit["unit_id"] + " | " + unit["description"] + " | " + str(unit["necessary"]).lower()
                     + " | " + answer + " | " + (", ".join(unit["depends_on"]) or "—") + " |")
    lines.append("")
    for unit in gold["units"]:
        lines.append("**" + unit["unit_id"] + " evidence**")
        if unit["support_sets"] == [[]]:
            lines.append("- `[[]]`: conclusion follows from dependency units")
        elif not unit["support_sets"]:
            lines.append("- `[]`: no explicit statement in the source")
        for kind, sets in [("support", unit["support_sets"]), ("presupposition", unit.get("presupposition_sets", []))]:
            for index, inner in enumerate(s for s in sets if s):
                lines.append("- " + kind + " set " + str(index + 1) + ":")
                for evidence_id in inner:
                    cited.add(evidence_id)
                    title, text = evidence_text(sample, evidence_id)
                    lines.append("  - `" + evidence_id + "` (" + title + ") " + text)
        lines.append("")
    lines += ["**Annotation notes**", ""] + ["- " + note for note in annotation.get("notes", [])] + [""]
    lines += ["### All documents (`*` = sentence cited by gold)", ""]
    for document, (title, sentences) in enumerate(sample["context"], start=1):
        lines.append("**d" + str(document) + ": " + title + "**")
        for index, text in enumerate(sentences):
            evidence_id = "d" + str(document) + "s" + str(index)
            lines.append("- " + ("*" if evidence_id in cited else "") + "`" + evidence_id + "` " + text.strip())
        lines.append("")
    lines += ["### SFT examples generated from this question (" + str(len(examples)) + " examples)", "",
              "| time | arrived documents (in order) | unit labels (value / citations) |", "|---|---|---|"]
    for example in sorted(examples, key=lambda e: (e["metadata"]["trace_id"], e["metadata"]["time_s"])):
        reply = json.loads(example["messages"][-1]["content"])["units"]
        labels = "; ".join(u["unit_id"] + " " + ("✅ " + str(u["value"]) + " ← " + ",".join(u["citations"])
                                                 + (" [presup]" if u["by_presupposition"] else "")
                                                 if u["label"] == "SUPPORTED" else "—") for u in reply)
        lines.append("| " + example["metadata"]["trace_id"].rsplit("_", 1)[1] + " t=" + str(int(example["metadata"]["time_s"]))
                     + " | " + ", ".join("d" + str(n) for n in example["metadata"]["document_order"]) + " | " + labels + " |")
    lines += ["", "### Review checklist", ""] + ["- [ ] " + item for item in CHECKLIST]
    lines += ["", "Review outcome (accept / revise / reject): ", "", "Issues: ", "", "---", ""]
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", type=Path, default=HERE / "prepared" / "samples_sft_candidates.jsonl")
    parser.add_argument("--gold", type=Path, default=HERE / "gold_sft.jsonl")
    parser.add_argument("--annotations", type=Path, nargs="+", default=sorted((HERE / "drafts").glob("annotations_batch_*.json")))
    parser.add_argument("--sft", type=Path, default=HERE / "sft")
    parser.add_argument("--split", default="train", choices=["train", "dev"])
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--flagged", action="store_true",
                        help="every question (train and dev) whose notes ask for review; ignores --split/--count/--seed")
    parser.add_argument("--reasons", type=Path, help="optional JSON {sample_id: one-line reason} shown per question")
    parser.add_argument("--out", type=Path, default=HERE / "review" / "sample_review_train_10.md")
    args = parser.parse_args()

    samples = {json.loads(line)["sample_id"]: json.loads(line)
               for line in args.candidates.read_text(encoding="utf-8").splitlines()}
    golds = [json.loads(line) for line in args.gold.read_text(encoding="utf-8").splitlines()]
    annotations = {r["sample_id"]: r for path in args.annotations
                   for r in json.loads(path.read_text(encoding="utf-8"))["records"]}
    examples = defaultdict(list)
    for split in (["train", "dev"] if args.flagged else [args.split]):
        for line in (args.sft / ("sft_" + split + ".jsonl")).read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            examples[record["metadata"]["sample_id"]].append(record)
    reasons = json.loads(args.reasons.read_text(encoding="utf-8")) if args.reasons else {}

    if args.flagged:
        chosen = sorted((g for g in golds if any(REVIEW_NOTE.search(n) for n in annotations[g["sample_id"]].get("notes", []))),
                        key=lambda g: (reasons.get(g["sample_id"], "~"), g["sample_id"]))
        title = "# Questions requiring review (" + str(len(chosen)) + " questions, train and dev)"
        intro = ("Generated by `sample_review.py --flagged`: all questions whose annotation notes request review"
                 " (matching review, flag for, borderline, open point, or caveat), grouped by review reason.")
    else:
        chosen = choose(golds, samples, args.count, args.split, args.seed)
        title = "# SFT sample review (" + args.split + ", " + str(len(chosen)) + " questions)"
        intro = ("Generated by `sample_review.py --split " + args.split + " --count " + str(args.count) + " --seed " + str(args.seed)
                 + "`; one question per special case (presupposition, by_omission, unreachable), then round-robin by dataset and type.")
    lines = [title, "", intro, "", "| # | sample_id | Dataset / type | Split | special cases | Reasons for review |", "|---|---|---|---|---|---|"]
    for number, gold in enumerate(chosen, start=1):
        sample = samples[gold["sample_id"]]
        lines.append("| " + str(number) + " | `" + gold["sample_id"] + "` | " + sample["dataset"] + " / " + sample["type"]
                     + " | " + sample["project_split"] + " | " + (", ".join(flags(gold)) or "—")
                     + " | " + reasons.get(gold["sample_id"], "—") + " |")
    lines += ["", "---", ""]
    for number, gold in enumerate(chosen, start=1):
        lines += section(number, gold, samples[gold["sample_id"]], annotations[gold["sample_id"]], examples[gold["sample_id"]],
                         reasons.get(gold["sample_id"]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines), encoding="utf-8")
    print("wrote " + str(len(chosen)) + " questions to " + str(args.out))


if __name__ == "__main__":
    main()
