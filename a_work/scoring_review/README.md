# Scoring and semantic review

This directory contains reproducible scoring tools. Run inputs, claim lists,
and display reports belong in the ignored results directory, not alongside
the implementation. The original strict evaluator is frozen at B commit
`ea390574eadd301354d5de46f0d28d328cca5bad` in `evaluator/`.

## Workflow

1. Verify the input packet and its hashes.
2. Reproduce the frozen evaluator's original scores.
3. Bind confirmed semantic decisions to the original claim, question,
   relation, and decision-time evidence snapshot.
4. Rescore correctness, necessary-unit coverage, and citation support while
   retaining the original strict fields.
5. Report effective denominators, unresolved cases, and the specified
   exclusion view separately.

```bash
python3 a_work/scoring_review/review_tools.py verify --packet /path/to/packet
python3 a_work/scoring_review/review_tools.py rescore \
  --packet /path/to/packet --out a_work/results/analysis/original_scores
python3 a_work/scoring_review/transcribe_expanded_review.py --help
python3 a_work/scoring_review/semantic_rescore.py --help
python3 a_work/scoring_review/summarize_expanded_scores.py --help
python3 -m unittest discover -s a_work/scoring_review -p 'test_*.py'
```

Use fresh output directories. These commands need Python's standard library;
no GPU or model service is required. Reproducing actual results also requires
the original local packet, approved decisions, and source result bundles.
An offline unit-test pass does not prove that those datasets are available.

## Files

| File | Purpose |
| --- | --- |
| `review_tools.py` | Packet verification, strict rescoring, and approved mapping export |
| `adopt_report.py` | Explicit semantic decisions bound to original source records |
| `transcribe_expanded_review.py` | Confirmed-review conversion and equivalent-context binding |
| `semantic_rescore.py` | Correctness, coverage, support, and completion supplement |
| `summarize_expanded_scores.py` | Validation, exclusion accounting, and summary generation |
| `test_*.py` | Fictional unit tests for mapping, provenance, coverage, and conflict handling |
| `evaluator/` | Frozen reference implementation and its provenance |

The local archive is `a_work/results/scoring_review_archive/`:

- `claims/`: original structured claim lists and manifests.
- `reports/`: historical per-claim records and their display exports.
- `adjudications/`: the six final Prompt decisions and their explanation.
- `review_inventory.json`: packet inventory and checksum information.

The `--report` and `--final-adjudications` options accept explicit paths, so
moving these artifacts does not change the scorer or require a compatibility
copy. The original published reports are also preserved in repository history.

## Review provenance

The owner confirmed 759 report occurrences. Some identical semantic contexts
are reused across schedules and configurations; those occurrences are not
independent questions. Initial analysis used model assistance. Six remaining
Prompt decisions were explicitly delegated and retain the distinct
`user_delegated_adjudication` origin. This was not independent double-blind
human annotation. Original decision text and hashes remain unchanged.

The final supplement changes only approved semantic judgments and equivalent
contexts. It does not change gold, original answers, strict EM/F1, or the
original evidence snapshot. A valid relation mapping does not imply a correct
answer. Supported partial facts do not automatically receive full necessary-unit
credit. Later evidence cannot justify earlier speech.

## Final reviewed quality

Source: `a_work/results/analysis/scoring_after_prompt_final_adjudication_20261130_v1/`.
Each policy has 900 replays from 300 questions under three evidence schedules.

| Policy | Semantic unit accuracy / scorable runs | Supported completions / 900 | Completion pending | Unsupported / retained claims | Retained UCR |
| --- | ---: | ---: | ---: | ---: | ---: |
| Wait-All / Fixed Progress | 65.89% / 859 | 566 | 41 | 352/958 | 36.74% |
| Time-Only | 58.19% / 861 | 402 | 39 | 523/952 | 54.94% |
| First-Evidence | 50.52% / 863 | 238 | 37 | 694/946 | 73.36% |
| Prompt | 73.56% / 885 | 559 | 17 | 238/1172 | 20.31% |
| LoRA | 82.62% / 869 | 631 | 33 | 247/1277 | 19.34% |
| Oracle | 100% / 900 | 900 | 0 | 0/1476 | 0% |

This is the Piper quality view with the previously specified
G008/G026/G060/G067 exclusions: nine LoRA occurrences and two Prompt
occurrences. The retained claims have no unresolved UCR labels; full-claim
and run-completion uncertainty remain separate. All six final decisions
remain in the denominator. Serial and concurrent semantic copies do not
constitute additional independent experiments.

These scores are neither official dataset answer accuracy nor a comprehensive
assessment of every fact in the audio. The text timing study uses a separate
scoring version. See the [experiment specification](../../docs/experiment_spec.md)
for definitions, timing results, assumptions, and limitations.
