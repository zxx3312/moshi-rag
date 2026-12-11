# Experiment specification

This document records the implemented research contract and the versions used
in the report. It replaces overlapping schema and development notes. It does
not redefine frozen datasets, scoring decisions, or model outputs.

## Research question

When evidence arrives progressively, can an assistant deliver a supported
fact before retrieval completes without sacrificing supported completion?
First response, first grounded information, and answer completion are
separate events. Acknowledgments and progress messages do not count as facts.

The reported main study is single-turn text replay with controlled evidence
arrival, measured model-call costs, and estimated speech timing. Optional
ASR and waveform generation do not turn that study into an online full-duplex
or independently aligned audio evaluation.

## Answer units

An answer unit represents one fact or conclusion. Runtime decomposition sees
only the question and normally produces one to five units:

```json
{
  "unit_id": "u2",
  "description": "birthplace of {u1}",
  "necessary": true,
  "depends_on": ["u1"]
}
```

Dependencies must refer to units in the same question and form an acyclic
graph. A bridge question usually has an optional intermediate entity and a
necessary final relation. A comparison has optional entity facts and a
necessary conclusion depending on them. Explicitly requested parts are
necessary. Optional supported facts count toward first grounded information;
only necessary units determine complete coverage.

Gold annotations additionally contain `expected_answer`, aliases, and
`support_sets`; some versions also contain `presupposition_sets` and rule
flags. The outer support-set list is OR and each inner list is AND.
`[["e1", "e2"], ["e5"]]` requires either both e1/e2 or e5. A conclusion may
use `[[]]` with dependencies to indicate no additional direct evidence.
Runtime units and gold units are independent; matching IDs do not establish
that they describe the same relation.

## Evidence judgment and actions

The scheduler exposes only evidence with `visible_time_s <= t`. Future
passages remain outside ordinary model inputs. A judgment records a label,
value, citations, and relevant rule flags.

| Label | Meaning |
| --- | --- |
| `SUPPORTED` | The candidate is supported under the implemented evidence and dependency rules |
| `UNRESOLVED` | Evidence, a value, or a prerequisite is missing |
| `CONTRADICTED` | Visible evidence conflicts with the candidate; this is not the label for an ordinary negative answer |

Code validates citation IDs and resolves dependencies; semantic entailment
and extracted values still depend on the judge. Comparison labels can be
derived from supported prerequisites, but the model supplies the value.
Two explicit study rules relax ordinary prerequisite checking:

- `by_presupposition` uses a candidate or condition explicitly supplied by
  the question. It is not permission to infer arbitrary missing facts.
- `by_omission` treats an unlisted definitional attribute as negative in
  designated cases. This is a closed-world assumption, not a general
  entailment guarantee.

These assumptions are recorded separately. The later optional
`--strict-candidate-paths` implementation is available in the replay CLI;
its results must not be substituted into earlier frozen runs.

The deterministic controller applies this order:

1. If all necessary units are supported, finish with any necessary facts
   not already spoken.
2. If retrieval has ended, finish with newly supported facts and state any
   unresolved information; this final action may be incomplete.
3. If new supported units exist, give a facts-only partial answer.
4. After a partial answer with no new facts, allow one progress update.
5. Give an initial acknowledgment if none has been spoken.
6. After the progress threshold, allow an initial progress update if no
   fact or progress update has been spoken.
7. Otherwise wait.

The generator receives selected fact descriptions and values, whereas rule
baselines generate from visible passages. Heuristic guards detect missing
approved values, excessive length, and some added terms, with a direct-fact
fallback. They are not complete factuality verification. The asymmetric
inputs prevent attributing the entire quality difference to timing alone.

## Models and supervision

| Role | Configuration |
| --- | --- |
| Decomposer | Qwen3-14B; question only; no project fine-tuning |
| Prompt judge | Qwen3-14B; fictional few-shot examples |
| Adapted judge | Qwen3-4B with LoRA; no inference few-shot examples |
| Generator | Qwen3-14B; no project fine-tuning |
| Controller and Oracle | Deterministic rules; Oracle has a separate gold input |
| Optional speech components | Piper TTS and Whisper large-v3-turbo; no project training |

Reported Qwen inference uses temperature zero and non-thinking mode. Only
the judge adapter is trained: rank 16, alpha 32, dropout 0.05, q/k/v/o
projections, AdamW, learning rate 2e-4, weight decay 0, batch size 2,
accumulation 4, bf16, gradient clipping 1, seed 42, and three epochs.
Few-shot turns are removed and only the final response contributes to loss.
Examples longer than 4,096 tokens are dropped rather than truncated.

The original SFT pool has 300 official-training questions: HotpotQA 147 and
2WikiMultiHopQA 153. The question split is 243 train and 57 development.
The builder produces 1,991 training snapshots and 486 development snapshots;
10 training snapshots are dropped, leaving 1,981. Development loss selects
epoch 1 (0.013017, versus 0.014588 and 0.018709 for later epochs).
The verified adapter SHA-256 is
`eb19af3a446e85f1793bf6789bca709cdb0128a300f9dc018e56905dd4e550e9`.

SFT uses gold-described units and has no `CONTRADICTED` targets. Runtime units
are model-generated. Development agreement and checkpoint-selection results
are not held-out answer accuracy. The separately reviewed SFT workflow on
`b-trainset-a-tokenizer` is a new data version, not the reported adapter's
training set.

### Learning-rate development sweep

`a_work/judge_lr_sweep.py` compares learning rates 2e-4, 1e-4, and 5e-5
using the existing SFT train/dev split. The base model, LoRA configuration,
seed 42, and three-epoch training budget remain fixed.
Validation runs every 50 optimizer updates and at epoch ends.
All evaluated checkpoints are retained; minimum development loss selects
the trained checkpoint. Early stopping is disabled.

The runner freezes inputs, code, and the historical adapter. Full cases
require a successful GPU smoke check for the same frozen bundle.
Each selected adapter is evaluated on 486 development snapshots.
The 2e-4 case also evaluates its epoch-1 checkpoint and the historical adapter.
`slurm/judge_lr_sweep.slurm` launches the frozen runner.

These are development diagnostics. Target-citation agreement does not
establish semantic support against every valid evidence path.
The workflow does not use held-out evaluation data or automatically replace
the adapter used in the reported main experiments.

## Data and time

| Split | Role |
| --- | --- |
| `debug-v0` | 20 development questions; prompt and interface checks |
| `sft-v0` | 300 questions split into training and checkpoint-selection sets |
| `eval-revised-v1` | 300 held-out official-development questions: 150 from each dataset |

The held-out manifest contains 817 gold units and project unit types of
129 bridge, 116 comparison, 35 bridge-comparison, and 20 single questions.
These project categories differ from the datasets' original categories.
Question splits remain disjoint. Held-out samples and their derived gold,
trace, and review records are excluded from development and tuning.

Each evaluation question is replayed under three controlled schedules:

| Schedule | Evidence arrival after question end |
| --- | --- |
| Immediate | All documents at 0 seconds |
| Short | Batches at 1 and 3 seconds |
| Long | Batches at 2 and 8 seconds |

Sentences from one document arrive together. Supporting documents are split
between batches and distractors alternate between them. This supplies fixed
passages; it does not benchmark live search or random document order.
There are 900 replays per policy but only 300 independent questions.

The decision tick is 0.5 seconds and the observation window extends five
seconds beyond retrieval completion. Main policies are Wait-All,
Fixed-Progress (one update at 1 second, then Wait-All), Time-Only (answer at
3 seconds or earlier retrieval completion), First-Evidence, and
Evidence-Aware (progress threshold 3 seconds). Oracle is privileged diagnosis.
Threshold sweeps are development tooling, not additional reported baselines.

Measured decomposition, judgment, and generation calls advance the replay
clock. Reusing a cached response retains its original recorded cost.
Rate-based speech uses 2.5 words per second, minimum one second. Piper can
measure whole-utterance waveform duration, but claim positions remain
estimated. Concurrency overlaps tasks on a simulated clock without modeling
shared-GPU contention. ASR uses complete question recordings.

## Metrics

| Metric | Definition |
| --- | --- |
| TTFR | Start of the first non-Wait response, including acknowledgments |
| TTFGI | Start of the first correct supported recorded claim; optional bridge facts qualify |
| TTCA | Earliest end time by which all necessary units have been correctly and supportably expressed |
| Strict unit EM/F1 | Frozen reference evaluator's answer matching metrics |
| Semantic unit accuracy | Reviewed necessary-unit credit, averaged per scorable run and then across runs |
| Supported completion | Every necessary unit is correctly covered with valid support |
| Structured UCR | Unsupported retained structured claims/answer attempts divided by retained attempts |

TTCA is not necessarily the end of the entire last utterance. Support is
checked against the evidence visible at the original decision snapshot;
later evidence cannot justify an earlier claim. Missing timings remain
null. Paired latency differences include only questions for which both
policies have that endpoint, and must report the effective pair count.
The report uses evidence-aware minus Wait-All, so negative is earlier.

The frozen B evaluator checks structured values, citations, dependencies,
and visibility. A separate semantic-review layer resolves selected aliases,
relations, coverage, and approved alternative support without rewriting the
original strict fields. It does not use the online judge's own label as an
independent score. Review involved model assistance and owner confirmation;
six final decisions have a distinct delegated-adjudication origin. It was
not independent double-blind human annotation.

The retained-claim UCR view excludes previously specified groups
G008/G026/G060/G067: nine LoRA occurrences and two Prompt occurrences.
Full-claim records and unresolved run-level completion remain available.
Bounds obtained by treating unresolved cases as all passing or all failing
are sensitivity bounds, not confidence intervals. UCR does not enumerate
every incidental statement in an audio waveform.

## Development listening protocol

The prepared November 22 pilot uses 20 debug questions under three
retrieval schedules: 60 pairs and 120 audio files. It compares Wait-All
with concurrent Evidence-Aware using Piper speech and recorded model
costs. It is separate from the held-out evaluation and does not test
live ASR, retrieval, interruption handling, or MoshiRAG.

The original questionnaire and participant instructions remain in
`a_work/results/human_eval/tts_timeline_debug_20261122_v1/participants.zip`.
Organizer mappings remain separate from participant materials.

Each listener completes one of three 20-question lists without repeating
a question. Method labels and playback order are counterbalanced.
Playback uses normal speed and preserves all silence.
Listeners rate clarity, waiting acceptability, information timeliness,
coherence, conciseness, and perceived trust on 1-5 scales.
They also report overall preference, earlier useful information,
early partial information, replay counts, and technical problems.
Ties, inability to judge, and missing responses must be retained.
Perceived trust is not factual accuracy.

Report dimensions separately and account for repeated questions and
listeners in any statistical analysis. These materials document a
prepared pilot; they do not establish completed independent ratings
or a demonstrated preference result.

## Reproducibility and findings

| Artifact | Source |
| --- | --- |
| Reference evaluator | B commit `ea390574eadd301354d5de46f0d28d328cca5bad` |
| Main text runner snapshot | `a_work/results/code_snapshots/main_eval_revised_v1_20261116_v3/` |
| Text timing aggregates | `a_work/results/analysis/main_eval_revised_v1_20261118/` |
| Original LoRA training | `a_work/results/lora/qwen3_4b_v1/` |
| Reviewed quality aggregates | `a_work/results/analysis/scoring_after_prompt_final_adjudication_20261130_v1/` |
| Review inputs and display archives | `a_work/results/scoring_review_archive/` |

The timing study uses November 16-18 H100 80GB text replay and the archived
runner based on `bc412d59` plus its captured modifications. Quality results
use a separate Piper replay (parent `5a13686a`) and the November 30 semantic
supplement (parent `dbda1595` plus recorded modifications). Their different
endpoint/scoring versions must remain explicit.

On long schedules, LoRA's first supported fact is 3.64 seconds earlier in
112 measurable pairs, but supported completion is 0.90 seconds later in
108 pairs. The separate quality view records 631/900 supported completions
for LoRA and 566/900 for Wait-All. Full quality counts and denominators are
in the scoring README and source aggregates.

These findings support a conditional benefit for early grounded information,
not universally faster completion or an isolated causal effect of LoRA.
There is no verified matched held-out comparison against a published speech
system, no completed independent preference study, and no statistical
significance claim. The 12-question latency pilot and 18-question control
study are development diagnostics, not the main evaluation.

Relevant foundations: Moshi (Defossez et al., 2024), MoshiRAG (Chien et al.,
2026), Stream RAG (Arora et al., 2026), Sufficient Context (Joren et al., 2025),
AIS (Rashkin et al., 2023), ALCE (Gao et al., 2023), FActScore (Min et al.,
2023), Qwen3 (Yang et al., 2025), LoRA (Hu et al., 2022), HotpotQA (Yang et
al., 2018), and 2WikiMultiHopQA (Ho et al., 2020). The full referenced report
is retained in the external report backup.
