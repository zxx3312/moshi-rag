# SFT Questions with A's Decomposer

## Completed

- Runs A's original question decomposer on 300 SFT questions: 243 train and 57 dev.
  Question text and split membership match B's source files.
- Saves 300 vLLM outputs with no fallback. Uses Qwen/Qwen3-14B, temperature 0,
  thinking off, JSON-schema output, and a 1024-token output cap.
- Keeps A's original prompts, nine fictional examples, validator, and client rules.
- Saves model, package, GPU, job, code version, and source records.
- Saves ten [review batches](review_batches/README.md) with all source evidence.
- Batches 1–5 have 150 human-reviewed records and 412 units.
- All 150 accepted Note comments in Batches 1–5 are saved in the batch JSON.
- Batches 6–10 have 150 human-reviewed records and 372 units.

| File | Use |
|---|---|
| questions.json | Input questions, split, and old SFT snapshot counts. |
| decompositions.jsonl | Original model outputs and fallback records. |
| train.json, dev.json | Original generated units, not final judge training examples. |
| train.md, dev.md | Original units, old gold, source text, and earlier review notes. |
| manifest.json, environment.json | Raw model settings, counts, and source records. |
| comparison_transformers.json, comparison_transformers.md | Saved comparison with the earlier Transformers run. |
| comparison_human.md, human_comparison_review.json | Earlier comparison of generated and old units. |
| [review_batches/](review_batches/README.md) | Current annotated units and review state. |
| [Batch 1–5 report](review_batches/annotation_report_batch01_05.md) | Accepted Note decisions and support checks. |
| [Batch 6–10 report](review_batches/annotation_report_batch06_10.md) | Accepted Note decisions. |

## Rules

- The model sees only the question. Gold and evidence are added later for review.
  Reserved test questions are not used for this work.
- Keep generated structure when both old and new units are reasonable. Match
  supervision by meaning, not unit number. Recheck all support paths.
- Current batch JSON holds the reviewed annotations. Parent train.json and
  dev.json hold raw decompositions. Markdown tables keep the original units
  and old gold for reference. Do not replace reviewed JSON with raw files.
- Unknown answers can stay null. Do not create unsupported negative targets.
- Rebuild labels from the current units and visible evidence. Old snapshot counts
  are source records, not new export counts.
- review_batches/manifest.json records current annotation versions. The parent
  manifest describes the raw model run.
- The saved model snapshot is 40c069824f4251a91eefaf281ebe4c544efd3e18.
  Core versions are vLLM 0.32.0, PyTorch 2.13.0, and Transformers 5.19.0.
  Hardware details are in environment.json. These are not latency comparisons.
- Use a fresh output folder when model settings change. The raw export script
  does not update reviewed answers or per-evidence labels.

To run a separate raw decomposition job from the repository root:

```bash
mkdir -p a_work/slurm/logs
sbatch a_work/slurm/decompose_sft_vllm.slurm
```

Check the wrapper's export path before running it. It does not rebuild reviewed SFT.

## Next steps

- Use the reviewed batch JSON for new traces and judge examples.
- Keep the original 243 train / 57 dev split.
- Check those examples before training.

## Needs review

- Keep Batch 2 item 17 u1, Batch 3 item 6 u2, and Batch 6 item 15 u2 null
  and UNRESOLVED, as required by their accepted Notes.
- Check downstream dependencies when a required fact has no support.
- New per-evidence SFT and model training are not complete for these annotations.

## 审核后训练数据

[training_v1/README.md](training_v1/README.md)：300 题新版 gold、900 条模拟 trace、8979 个监督快照及 1938 train / 481 dev SFT 样本。原问题划分 243/57 不变，输入来自已审核 batch，原始模型导出不变。
