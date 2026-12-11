# Final evaluation data

This directory preserves the original draft batches and the separately revised
300-question evaluation set. Reserved questions, gold, traces, and reviews are
for final evaluation and reproducibility; they are excluded from development,
training, prompt tuning, and model selection.

## Versions and dependencies

| Location | Role |
| --- | --- |
| `batches/batch_01/` through `batch_10/` | Original draft annotations, gold, checks, and review records |
| `revisions/batch01_05_v1/` | Revised Q001-Q150 paired samples and gold |
| `revisions/batch06_10_v1/` | Revised Q151-Q300 paired samples and gold |
| `traces/eval_revised_v1/` | Full-context traces built from the two paired revisions |
| `validation_report.json` | Checks for the original draft batches |

The main replay experiment freezes the revised inputs at B commit
`ea390574eadd301354d5de46f0d28d328cca5bad`: 300 questions, 817 gold units,
and 900 traces across three schedules. `immediate` exposes all evidence at
0 seconds; `short` uses 1 and 3 seconds; `long` uses 2 and 8 seconds. These are
simulated availability times, not measured retrieval or speech latencies.
The historical revision notes retain the status recorded when each was written.

Use each revision's samples and gold together. The original draft gold in
`batches/` must not replace revised gold for the revised traces. Keep original
annotation notes, review copies, checks, and source hashes unchanged.

## Builders and scoring

[Step 3](../step3/README.md) documents gold and trace construction. Evidence IDs
retain source document and sentence positions, such as `d1s0`. Public traces
exclude gold answers and support sets. The [reference evaluator](../eval/README.md)
uses gold separately, checks visibility, and distinguishes unknown unit mappings
from supported or unsupported claims.

The main runner in `a_work/main_experiments.py` exports fixed inputs from the
historical commit. The separate `eval gpt900/run.py` entry requires explicit
`--final-run` acknowledgment. Neither workflow should be invoked during ordinary
repository checks. Fictional unit tests are sufficient for maintenance validation.

See the [experiment specification](../../docs/experiment_spec.md) for policy
comparisons, scoring modes, effective denominators, and limitations. No data were
regenerated as part of repository organization.
