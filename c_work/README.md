# External MoshiRAG baselines

These scripts run the original 20-question debug pilot with or without a
reference. They use the upstream Moshi/Mimi runtime and are separate from the
Qwen3 controller experiments. Baseline code is organized independently of its
historical delivery packages.

## Layout

| Location | Purpose |
| --- | --- |
| `scripts/c_smoke_load.py` | Load local Moshi and Mimi weights on a GPU |
| `scripts/c_first_no_rag.py`, `scripts/c_batch_no_rag.py` | Single-question and 20-question speech baselines |
| `tokenizer_fix/prepare_tokenizer.py`, `verify_tokenizer.py` | Prepare hash-verified public tokenizer assets and check round trips |
| `tokenizer_fix/check_reference_encoder.py` | Check local reference encoding |
| `tokenizer_fix/c_compare_reference.py`, `c_batch_reference.py` | Reference/no-reference comparison and reference batch |
| `debug-v0/questions_only.jsonl` | Original debug question list |
| `debug-v0/audio/` | Local question WAVs; ignored |
| `artifacts/` | Generated tokenizer assets, local config, and encoder tensors; ignored |
| `results/` | New outputs and unchanged historical delivery artifacts; ignored |

## Environment and execution

Run from the repository root in a GPU allocation with the Moshi dependencies
installed. The scripts locate this checkout from their own paths. They retain
the original model asset directory
`~/models/moshika-rag-pytorch-bf16/` and the original decoding parameters.
Supply the original question WAVs under `c_work/debug-v0/audio/`; each must
be mono 24 kHz PCM16 and named by sample ID.

```bash
python c_work/tokenizer_fix/prepare_tokenizer.py \
  --out c_work/artifacts/arc_tokenizer \
  --config-out c_work/artifacts/moshirag.local.json
python c_work/tokenizer_fix/verify_tokenizer.py \
  --repo . --assets c_work/artifacts/arc_tokenizer
python c_work/scripts/c_smoke_load.py
python c_work/scripts/c_batch_no_rag.py
python c_work/tokenizer_fix/check_reference_encoder.py
python c_work/tokenizer_fix/c_batch_reference.py
```

Tokenizer preparation accesses public model metadata and assets. The remaining
commands require local dependencies/assets; model runs require a GPU. Reference
runs read `b_work/step2/prepared/samples_debug.jsonl` from this checkout. They do
not use the reserved test set. New outputs go to `c_work/results/`.

## Historical results and limits

The original debug delivery is retained locally under `results/debug-v0/`.
Its `environment.json` and `file_checksums.json` describe the original packaged
paths, not the reorganized source paths. The original scripts and packaging
remain recoverable from commit `c19bc5a`.

The delivery records no-reference job 11675327, single-question comparison
11760936, and reference batch 11761507. Questions were synthesized speech;
reference batches received all context documents in source order, after the
question audio ended. Gold answers and supporting-fact mappings were not model
inputs. B's progressive evidence schedules were not used.

The no-reference batch allowed 15 seconds of trailing silence; the reference
batch allowed reference delivery plus 20 seconds. These are not matched timing
conditions. The saved text review reported four NASA date questions correct
with reference, while multi-hop responses remained unreliable. This debug
review does not establish final benchmark accuracy or independent audio review.

The [original audio archive](https://drive.google.com/file/d/1nepM0hwd74NF3n8FJSV9o7sez5z1tk5_/view?usp=sharing)
contains 42 response WAVs and an index. Later trace diagnostics, spreadsheets,
and the existing listening packet are under `results/trace-v1-debug-12189299/`,
`results/`, and `results/blind_test/`. Their original records are unchanged.
