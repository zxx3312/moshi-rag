# Research implementation

The controller asks which answer units are supported by the evidence visible
at the current time. A rule-based policy chooses an action; a language model
phrases only the selected facts. Ordinary inference receives no reference
answers. Oracle runs use a separate gold input.

## Layout

| Location | Purpose |
| --- | --- |
| `turntaking/` | Schemas, decomposition, judges, policies, generation, and replay |
| `run_replay.py`, `run_demo.py` | Trace replay and a fictional offline example |
| `main_experiments.py`, `run_main_experiments.py` | Frozen input preparation, policy runs, and result collection |
| `eval_main_smoke.py` | Main-experiment smoke gate |
| `run_parameter_case.py`, `judge_lr_sweep.py` | Development threshold and learning-rate sweeps |
| `export_speech.py`, `replay_speech.py`, `export_timeline.py` | Offline speech export and measured-duration timeline replay |
| `eval_judge.py`, `eval_sft.py`, `train_lora_judge.py` | Support-judge evaluation and training |
| `eval_with_b.py`, `compare_wait_all.py` | Reference scoring and timing comparisons |
| `make_question_audio.py`, `run_asr.py` | Optional Piper question audio and Whisper transcription |
| `moshirag_control/` | Inference-time control experiments on MoshiRAG |
| `scoring_review/` | Frozen scoring and semantic-review tools |
| `tests/`, `mock/` | Offline tests and fictional fixtures |
| `slurm/` | Model-serving, training, and replay launchers |
| `results/` | Ignored inputs, model checkpoints, run outputs, and archives |

The [experiment specification](../docs/experiment_spec.md) contains the
answer-unit contract, model configuration, data versions, and metric definitions.
Development diaries have been consolidated into that document.

## Offline checks

```bash
python3 -m unittest discover -s a_work/tests
python3 a_work/moshirag_control/tests/test_control.py
python3 -m unittest discover -s a_work/scoring_review -p 'test_*.py'
python3 a_work/run_replay.py --help
```

## Replay with served models

Use an OpenAI-compatible local vLLM endpoint. The API protocol does not imply
use of a hosted model service. Decomposition and generation use Qwen3-14B;
the judge can use that model or a separately served Qwen3-4B LoRA adapter.

```bash
python3 a_work/run_replay.py \
  --trace /path/to/traces.jsonl --gold /path/to/gold.jsonl \
  --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-14B \
  --judge-base-url http://127.0.0.1:8001/v1 \
  --judge-model judge --judge-name lora --no-examples \
  --generate --concurrent --out a_work/results/replay/new_run
```

The general development runner also exposes gold-described diagnostics.
The main-experiment runner isolates ordinary policies and Oracle workers.
Use model-generated `_real` units for claims about the deployable method.

`--concurrent` overlaps work on a simulated clock; it does not measure
hardware contention. `--tts rate` estimates speech duration at 2.5 words per
second. `--tts piper:/path/to/voice.onnx --save-audio` enables waveform output.
`--asr /path/to/asr.jsonl` uses previously transcribed question audio.
Whisper operates on complete recordings, not streaming partial recognition.

Policy thresholds are configurable with `--time-only-at-s`, `--fixed-progress-at-s`, and `--evidence-progress-after-s`; defaults are 3, 1, and 3 seconds. Values are saved in `run_config.json`.

`run_parameter_case.py` defines seven development configurations. `slurm/parameter_sweep.slurm` runs them from a frozen snapshot. `--strict-candidate-paths` remains available in the replay CLI.

## Replay a recorded run

```bash
python3 a_work/run_replay.py \
  --trace /path/to/traces.jsonl --gold /path/to/gold.jsonl \
  --generate --concurrent --judge-model judge --judge-name lora --no-examples \
  --tape /path/to/llm_calls.jsonl --tts rate \
  --out a_work/results/replay/offline_run
```

Model names and prompts must match the recorded calls. Missing calls should
fail a reported replay; allowing tape misses is only a debugging facility.

## Speech export

Use a Python environment with Piper and a local ONNX voice.

- `export_speech.py --logs LOG --voice VOICE --out NEW_DIR` synthesizes
  saved policy output into sentence WAVs, transcripts, metadata, and
  a combined response WAV. Its default 0.25-second gaps are listening
  previews, not online latency measurements.
- `replay_speech.py --trace TRACE --tape TAPE --voice VOICE --out NEW_DIR`
  replays Wait-All and concurrent Evidence-Aware using recorded model
  calls and measured speech durations. Missing recorded requests fail.
  It uses no gold input or live model endpoint.
- `export_timeline.py --replay REPLAY_DIR --trace TRACE --out NEW_DIR`
  places saved utterances at their scheduled times, preserving silence
  from question end. It rejects duration mismatches, overlapping speech,
  and evidence used before arrival.

Run these scripts from `a_work/`. Output directories must be new.
The corresponding batch launchers are `slurm/export_speech.slurm` and
`slurm/speech_timeline.slurm`. Timelines remain simulated, and claim
positions remain estimated.

## Training and cluster execution

```bash
RUN_NAME=qwen3_4b_v1 sbatch a_work/slurm/train_lora.slurm
RUN_NAME=judge_dev SCRIPT=a_work/eval_sft.py \
  EVAL_ARGS="--dev /path/to/sft_dev.jsonl" \
  sbatch a_work/slurm/eval_judge.slurm
```

Check the launcher environment paths before submission. Use a new output
directory and preserve the actual code/model/data versions for every run.
Formal latency results use H100; development timings from A100 or T4 are not
interchangeable. Repository cleanup does not require launching these jobs.
