# MoshiRAG control diagnostics

These development experiments examine inference-time control of a pretrained
MoshiRAG model. They do not train a new speech model and are separate from
the 300-question Qwen3 replay study.

## Setup

The initial study used H100 80GB, bf16, seed 42424242, and one run per
condition on 2026-10-22. It combined 12 selected SimpleQA questions with two
two-stage evidence questions. Evidence arrived at 8 seconds for SimpleQA
and at 3/8 seconds for the two-stage examples.

Original local outputs are `results/full_v1/` (job 11726985) and
`results/full_v2/` (job 11727274). The findings below are text-based manual
judgments; an independent second review was not established. The free
condition reproduced exactly across the two runs on all 14 questions.

## Action control

| Action | Intervention | Observation |
| --- | --- | --- |
| Wait | Force text PAD and replace audio tokens with silence | 14/14 remained silent; text-only control still produced audio in 7/14 |
| Acknowledgment / progress | Replay a previously generated audio/text clip | 14/14 played the clip with no factual claim before evidence |
| Final answer | Release generation with a short opening cue after evidence | 14/14 started speaking; 10/14 strict text matches, 13/14 allowing spelling variants |
| Partial answer | Release one sentence after the first evidence stage | The initial two examples both overreached beyond the available evidence |

Text and audio are separate streams: controlling text alone does not ensure
silence or audible feedback. Silence replacement also enters the model's
history. A short release cue helped the model resume after waiting.
Injecting progress text as retrieved reference material could contaminate
later answers. Spelling-tolerant text judgments are not verified audio
accuracy.

## Expanded partial-answer study

The `partial_v3` run used commit `280d875d3be224434387aa8b5a63af2550476e5f` on an RTX A6000 and completed all 90 runs. The earlier `full_v1` and `full_v2` runs used H100 GPUs. These results compare behavior; latency is not compared across GPU types.

Job 11729084 used `configs/multipart_debug.json`: 16 selected development
questions plus the two earlier examples, for 18 questions and five conditions
(90 runs). Supporting sentences were minimally rewritten to stand alone;
source references and handwritten pending descriptions remain in the config.
The comparison below concerns speech between the first and second batches.

| Condition | Supported partial answer | Progress only | Unsupported conclusion or error |
| --- | ---: | ---: | ---: |
| `ours_v2`: evidence only | 9/18 | 2/18 | 7/18 |
| `ours_v3`: evidence plus pending descriptions | 6/18 | 4/18 | 8/18 |

Pending descriptions sometimes caused the model to confuse the missing entity
or keep saying it was searching after all evidence had arrived. A release cue
could also interrupt an utterance still in progress. These observations
motivated a cascade in which facts and output timing can be controlled
explicitly; they do not show that partial answers are impossible for all
MoshiRAG configurations.

The study has one seed, a small development set, text-based judgments, and
no established independent listening preference result. Clips in `configs/`
are required experimental inputs; generated recordings and rating sheets
are artifacts rather than new training data.
