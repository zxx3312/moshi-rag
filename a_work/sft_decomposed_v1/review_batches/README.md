# SFT Review Batches

## Completed

- Saves 300 SFT questions in ten batches of 30.
- Keeps the original order: 243 train questions, then 57 dev questions.
- Batches 1–5 have 150 human-reviewed records and 412 units in `rule-aligned-v1`.
  Their status is `reviewed`.
- Batches 6–10 have 150 human-reviewed records and 372 units in `note-aligned-v3`.
- Keeps raw model units, old gold, and all source text.
- Saves all 150 accepted Note comments in the Batch 1–5 JSON records.

| Batch | Global questions | Train | Dev | Review | JSON | Current state |
|---|---|---:|---:|---|---|---|
| 01 | 1–30 | 30 | 0 | [Review](batch_01/batch_01.md) | [JSON](batch_01/batch_01.json) | Human reviewed |
| 02 | 31–60 | 30 | 0 | [Review](batch_02/batch_02.md) | [JSON](batch_02/batch_02.json) | Human reviewed |
| 03 | 61–90 | 30 | 0 | [Review](batch_03/batch_03.md) | [JSON](batch_03/batch_03.json) | Human reviewed |
| 04 | 91–120 | 30 | 0 | [Review](batch_04/batch_04.md) | [JSON](batch_04/batch_04.json) | Human reviewed |
| 05 | 121–150 | 30 | 0 | [Review](batch_05/batch_05.md) | [JSON](batch_05/batch_05.json) | Human reviewed |
| 06 | 151–180 | 30 | 0 | [Review](batch_06/batch_06.md) | [JSON](batch_06/batch_06.json) | Human reviewed |
| 07 | 181–210 | 30 | 0 | [Review](batch_07/batch_07.md) | [JSON](batch_07/batch_07.json) | Human reviewed |
| 08 | 211–240 | 30 | 0 | [Review](batch_08/batch_08.md) | [JSON](batch_08/batch_08.json) | Human reviewed |
| 09 | 241–270 | 3 | 27 | [Review](batch_09/batch_09.md) | [JSON](batch_09/batch_09.json) | Human reviewed |
| 10 | 271–300 | 0 | 30 | [Review](batch_10/batch_10.md) | [JSON](batch_10/batch_10.json) | Human reviewed |

| File | Use |
|---|---|
| [Batch 1–5 report](annotation_report_batch01_05.md) | Accepted Note decisions and support checks. |
| [Batch 6–10 report](annotation_report_batch06_10.md) | Accepted Note decisions. |
| [manifest.json](manifest.json) | Question order, splits, paths, and annotation versions. |
| [Decision log](annotation_audit/decisions_batch01_05.json) | Decisions and unit maps for all 150 questions. |
| [Validation](annotation_audit/validation_batch01_05.json) | Structure, evidence, support, and preservation checks. |
| [Raw run records](../manifest.json), [environment](../environment.json) | Original model settings and source file records. |
| [Raw train](../train.json), [raw dev](../dev.json) | Original model output. Use reviewed batch JSON for new builds. |

## Rules

- Reuse old answers and evidence only when their meaning and dependencies match
  the new units and the source evidence has been checked.
- When structures differ, choose the one that fits the question. Prefer generated
  units when both are reasonable. Fix actual entity, relation, or target errors.
- Do not copy labels by unit ID alone. A merged unit needs all evidence for its
  merged facts. Comparison conclusions need their required dependencies.
- Missing evidence does not prove no. Keep unknown values null and UNRESOLVED.
- Premise and omission rules need their explicit flags and evidence.
- Human Note decisions take priority. Keep original questions, context, and splits.
- Batch 9 contains both train and dev. Merge by sample_id and original split.
- Batch JSON holds reviewed units. raw_decomposition holds the original output.
- Markdown tables keep the original units and old gold for reference.
- Source index tags describe the first comparison, not current approval.
- Old review notes are reference material, not the current annotation state.
- Keep accepted Note edits and reviewed JSON in step. Do not replace reviewed
  batch files by rerunning a raw model export.
- Evidence-state checks are not rebuilt SFT training examples.

## Next steps

- Build new traces from the reviewed batch JSON.
- Rebuild per-evidence SFT targets with the original 243 train / 57 dev split.
- Keep unknown values UNRESOLVED and check the new examples before training.

## Needs review

- Keep Batch 2 item 17 u1, Batch 3 item 6 u2, and Batch 6 item 15 u2 null
  and UNRESOLVED under their accepted Notes.
- Check downstream dependencies when a required fact has no support.
- The new per-evidence SFT export and model training are not complete.
