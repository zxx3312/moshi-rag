# A Group: Evidence-Aware Turn-Taking Controller

Trace replay for the evidence-aware policy and four rule baselines, with a real judge, real sentences and,
optionally, real speech timing. The core (`turntaking/`, `run_replay.py`) needs Python 3.9+ and the standard
library only; models are reached over an OpenAI-compatible endpoint (vLLM).

```bash
python3 -m unittest discover -s a_work/tests    # all tests run on fake models, no GPU
python3 a_work/run_demo.py                      # two hand-made traces with placeholder sentences
```

## Layout

| File | Role |
|---|---|
| `turntaking/schema.py` | Action and label names from B's interface v1; observation and decision types |
| `turntaking/decompose.py` | Splits a question into answer units (sees the question only) |
| `turntaking/judge.py` | `OracleJudge` (gold support sets), `PromptJudge` (few-shot LLM, or a LoRA adapter without examples), dependency resolution, sufficiency state |
| `turntaking/policies.py` | `EvidenceAware` (ours), `WaitAll`, `FixedProgress`, `TimeOnly`, `FirstEvidence` |
| `turntaking/generate.py` | Writes what the agent says; guards that replace a sentence that drops a value or adds facts |
| `turntaking/cascade.py` | Speech ends of the cascade: `Heard` (ASR result), `Speech`, `RateTTS`, `PiperTTS` |
| `turntaking/replay.py` | Simulated clock, evidence visibility, `policy_log` records |
| `turntaking/preview.py` | Self-check TTFR/TTFGI/TTCA, unsupported claims, asked answer correct; B's evaluator is authoritative |
| `turntaking/llm.py` | Chat client that times every call and keeps a tape of calls for offline replay |
| `run_replay.py` | All policies over a trace file; writes `summary.md`, `policy_log.jsonl`, `trace_metrics.jsonl`, `llm_calls.jsonl` |
| `eval_with_b.py` | Scores a run with B's evaluator (unpacked from B's branch) next to the self-check |
| `export_speech.py`, `slurm/export_speech.slurm` | Synthesize saved policy logs into ordered per-run and per-sentence WAVs using Piper |
| `replay_speech.py`, `export_timeline.py`, `slurm/speech_timeline.slurm` | Replay Wait-All and concurrent model-decomposed Evidence-Aware with measured Piper durations, then render initial/intermediate silence and the exact saved WAVs |
| `human_evaluation_questionnaire.md`, `human_evaluation_handoff.md` | Development listening questionnaire and organizer instructions for the anonymized 60-pair speech timeline packet |
| `compare_wait_all.py` | Compares concurrent Evidence-Aware with Wait-All on paired debug traces and replays the same factual utterances under two speech schedules |
| `make_question_audio.py`, `run_asr.py` | Speak the questions with Piper; transcribe them with Whisper |
| `eval_judge.py`, `eval_sft.py`, `train_lora_judge.py` | Judge evaluation on traces, on B's SFT dev set, and LoRA training |
| `slurm/` | `eval_judge.slurm` serves the models and runs a script; `train_lora.slurm` |
| `unit_schema.md`, `judge_notes.md`, `lora_judge.md`, `cascade.md`, `evaluation_notes.md` | Rules, speech setup, and development/evaluation notes (Chinese) |

## Speech with the retrieval waiting periods

`replay_speech.py` reruns the existing simulated controller with actual Piper durations and a strict
recording of model requests. It uses question-only decomposition and the LoRA judge; it has no gold input.
Both policies use the same voice, recorded model costs and existing scheduling rules. Concurrent
judgment/generation is preserved. A missing model request stops the run instead of inventing a reply.

```bash
/projects/illinois/eng/cs/dilek/xzhu81/envs/tts/bin/python a_work/replay_speech.py \
  --trace a_work/results/code_snapshots/dev_thresholds_20261120_v1/inputs/traces_debug.jsonl \
  --tape a_work/results/parameter_sweeps/dev_thresholds_20261120_v1/case_0/replay/llm_calls.jsonl \
  --voice /projects/illinois/eng/cs/dilek/xzhu81/piper_voices/en_US-lessac-medium.onnx \
  --out a_work/results/audio/my_speech_timeline
```

Use a new output directory. For a batch on a compute node, freeze these scripts, `run_replay.py`,
`export_speech.py`, `turntaking/`, the trace and the tape, then use `slurm/speech_timeline.slurm`.
`replay/` contains the new policy log, exact utterance audio and model provenance. `timeline/` contains
one `response.wav` per run, starting at **question end**, with actual silence before and between speech.
`segments.json` records preparation and playback times; `retrieval.json` records evidence arrival times.
The exporter rejects duration mismatches, overlapping speech and evidence not yet visible at decision time.
It copies audio without resynthesis, trimming or stretching. Existing `rate` logs cannot be used directly.

These are simulated timelines with measured audio lengths, recorded model costs and first-chunk TTS
latency. Fixed feedback is pre-synthesized. This is not a live ASR/retrieval/concurrent-playback benchmark;
claim positions remain estimates. Keep evaluation timing marked `estimated`, not `observed`.

## Export speech from saved answers

Use the Piper Python environment and a local ONNX voice. For example, from the repository root:

```bash
/projects/illinois/eng/cs/dilek/xzhu81/envs/tts/bin/python a_work/export_speech.py \
  --logs a_work/results/replay/b_q1_20_gen_v7_lora/policy_log.jsonl \
  --voice /projects/illinois/eng/cs/dilek/xzhu81/piper_voices/en_US-lessac-medium.onnx \
  --policy evidence_aware+lora_real+concurrent --max-runs 2 \
  --out a_work/results/audio/tts_example
```

Omit `--max-runs` for every matching run. Repeat `--policy` for additional policies, or omit it
to include all policies. The output folder must be new. Its `manifest.json` maps each original run ID
to a folder with `response.wav`, `transcript.txt`, `segments.json`, and individual sentence WAVs.
The exporter synthesizes each logged spoken action in order, using a fixed 0.25-second gap by default.
The merged WAV is an offline listening preview. Its offsets are not online TTFR/TTFGI/TTCA timings.
Source output times, voice and input hashes, and failed runs are retained in the output index.

## Wait-All scheduling comparison

To reproduce the Wait-All scheduling comparison, run the following from the repository root.
Use a fresh output directory for each run. For the Prompt experiment use `b_q1_20_gen_v7` in place of the LoRA run.

```bash
python3 a_work/compare_wait_all.py \
    --run a_work/results/replay/b_q1_20_gen_v7_lora \
    --traces a_work/results/inputs/b_debug_q1_20_gold13/traces_debug.jsonl \
    --out a_work/results/analysis/wait_all_timing_v7_debug_20261118/lora
```

The system comparison uses B's existing TTFGI and TTCA. For the fixed-content comparison, each arm
plays the same intact utterances in recorded order. All registered claims in an eligible utterance
must have a B support label and a located spoken value. The analysis holds preparation times fixed.
One arm plays each prepared utterance as soon as the channel is available. The other also waits for
retrieval completion before playback. The first fact uses its recorded offset within the utterance.
The fixed-script finish measures the end of its last utterance. Each trace pair and the input hashes
are available in the output directory.

`actual_timing_breakdown` totals Partial playback before and after retrieval ends across all traces in
the group. For each pair with B's TTCA available on both sides, it locates the utterance containing
the last required fact and measures how long its prepared audio waited behind a playing Partial.
The signed component means add up to Evidence-Aware TTCA minus Wait-All TTCA. Positive values in
this breakdown denote extra time. The paired advance summaries use the opposite sign.

## Data flow

```
question audio ─► ASR ─► question text ─► decompose ─► units
trace.jsonl ─► replay (only evidence with visible_time_s <= t) ─► policy.decide(obs)
                                              EvidenceAware: judge → dependencies → sufficiency state → action
                                              action ─► generator (LLM) ─► TTS ─► policy_log.jsonl ─► B eval
gold.jsonl ─► OracleJudge and self-check metrics only
```

Without `--asr` the question text comes from the trace; without `--tts piper:...` speech is timed at a fixed
2.5 words per second.

## Running a replay

Submit from the repository root. `I` is the input folder, `A` the LoRA adapter, `S` a code snapshot (a queued
job reads the code when it starts, so copy `run_replay.py`, `run_asr.py` and `turntaking/` somewhere stable).

```bash
BASE="--trace $I/traces_debug.jsonl --gold $I/gold_debug.jsonl --generate --concurrent"
LORA="--judge-model judge --judge-name lora --no-examples"
export RESULT_GROUP=replay SCRIPT=$S/run_replay.py
# LoRA judge on a second server; decomposition and the baselines' answers stay on Qwen3-14B
RUN_NAME=my_run GPU_UTIL=0.55 JUDGE_GPU_UTIL=0.30 JUDGE_BASE=Qwen/Qwen3-4B \
  JUDGE_VLLM_ARGS="--enable-lora --lora-modules judge=$A" EVAL_ARGS="$BASE $LORA" \
  sbatch --constraint="AE7763_100g_512G_A100|A100" a_work/slurm/eval_judge.slurm
```

- `--concurrent` adds a `+concurrent` copy of each evidence-aware policy that judges and generates while
  the agent speaks.
- `--grounded-model Qwen/Qwen3-4B` lets the judge's base model phrase the evidence-aware sentences.
- The cascade: add `PYTHON=$TTS_ENV/bin/python` and `--tts piper:VOICE.onnx --save-audio`; for ASR also
  `PRE_CMD="$VLLM_ENV/bin/python $S/run_asr.py --audio $I/question_audio --out OUT/asr.jsonl"` and
  `--asr OUT/asr.jsonl`. See `cascade.md`.

The A100 command above is a development example. Formal results require H100 under
`docs/experiment_spec.md`. Latency is only comparable between runs on the same GPU type.

## Replaying a finished run without a GPU

Every run writes `llm_calls.jsonl`. Timing settings can then be changed and replayed anywhere:

```bash
python3 a_work/run_replay.py --trace ... --gold ... --generate --concurrent \
    --judge-model judge --judge-name lora --no-examples \
    --tape a_work/results/replay/my_run/llm_calls.jsonl --tts rate --out a_work/results/replay/my_run_again
```

The model names and prompts must match the recorded run. A request the tape lacks stops the replay;
`--allow-tape-misses` turns it into an unusable reply and reports the count.

## Scoring with B's evaluator

```bash
python3 a_work/eval_with_b.py a_work/results/replay/my_run     # writes my_run/b_eval/both.md
```

Pass `--reviews FILE --out OTHER_DIR` for a separate evaluation with reviewed mappings. The original
`b_eval/` is protected when reviews are supplied. See `evaluation_notes.md` for the v5 assisted review;
these mappings were reviewed by Codex and do not constitute independent human annotation.

## Not done yet

- The ASR/Piper smoke job is still pending as of 2026-11-11; the implementation is not yet GPU-validated.
- The two v7 text replay jobs completed on A100, but still need B evaluator scoring. See `lora_judge.md`.

- The formal three-judge comparison waits for B's judge validation set; the 300 reserved traces are run once at the end.
- The cascade uses synthetic question audio (Piper) until C's recordings are shared, and Whisper is not streaming.
- Models that share a GPU may slow each other when they run concurrently; the replay does not simulate that.
- Only non-Wait actions are logged.
