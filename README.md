# Evidence-Aware Turn-Taking

CS 546 Team 12 studies when a spoken assistant should wait, acknowledge a
request, report progress, share a supported partial answer, or finish while
evidence is still arriving.

The research system decomposes a question into answer units, checks visible
evidence with a Qwen3 judge, and uses a deterministic controller to select
facts for speech. Only the small support judge is fine-tuned with LoRA. An
independent GPT-OSS cascade provides an interactive application and separate
trace evaluation. The repository also includes the upstream MoshiRAG runtime.

## Repository map

| Location | Purpose |
| --- | --- |
| [a_work/](a_work/README.md) | Qwen3 controller, replay, experiment runner, judge training, and speech export |
| [b_work/step1/](b_work/step1/README.md) | Trace, gold, annotation, and timing contracts |
| [b_work/step2/](b_work/step2/README.md), [step3/](b_work/step3/README.md) | Debug/reserved split preparation, gold, and evidence traces |
| [b_work/step4/](b_work/step4/README.md) | Original judge SFT data and builders |
| [b_work/test_set/](b_work/test_set/README.md) | Versioned final evaluation inputs; excluded from development |
| [b_work/eval/](b_work/eval/README.md) | Reference evaluator and fictional tests |
| [c_work/](c_work/README.md) | External MoshiRAG baseline scripts and tokenizer preparation |
| [cascadesystem/](cascadesystem/README.md) | Interactive GPT-OSS cascade, speech, conversation, and judge training |
| [eval debug20/](eval%20debug20/README.md), [eval gpt900/](eval%20gpt900/README.md) | Cascade debug and explicit final-evaluation entry points |
| [experiments/async_retrieval_latency/](experiments/async_retrieval_latency/README.md) | MoshiRAG retrieval-delay pilot and T4 implementation |
| [docs/experiment_spec.md](docs/experiment_spec.md) | Models, data versions, metrics, results, and limitations |
| `moshi/`, `rust/`, `client/`, `scripts/`, `configs/` | Upstream runtime, browser client, and deployment tools |

Existing research package and dataset paths remain stable for imports, saved
configurations, and frozen experiment provenance. The GPT-OSS cascade and
MoshiRAG pilots are separate experiments from the Qwen3 policy comparison.
The optional reviewed-decomposer SFT workflow remains on
`b-trainset-a-tokenizer`; it is not the data used to train the reported adapter.

## Offline checks

Run from the repository root. These suites use fictional fixtures and require
no model service or GPU:

```bash
python3 -m unittest discover -s a_work/tests
python3 a_work/moshirag_control/tests/test_control.py
python3 -m unittest discover -s a_work/scoring_review -p 'test_*.py'
python3 -m unittest discover -s b_work/eval/tests
python3 -m unittest discover -s b_work/step3/tests
```

The research and data tools use Python 3.9+. Use Python 3.12 for the cascade
and its voice environment; native Windows is required for Windows speech
playback. Component READMEs list model dependencies and launch commands.

## Data and outputs

Versioned source datasets, annotations, split manifests, gold, and traces stay
under `b_work/`. Model prompts, multilingual input examples, and historical
annotations retain their original text. Maintenance documentation and operator
messages are in English.

Generated outputs are ignored and grouped by component:

- `a_work/results/`: replay, training, speech, scoring, and review archives.
- `a_work/moshirag_control/results/`: control diagnostics and listening packets.
- `c_work/results/`: baseline deliveries, provenance, recordings, and reviews.
- `experiments/async_retrieval_latency/results/`: latency runs and the original
  `colab_2026-10-06/` pilot, including its log analysis.
- `cascadesystem/artifacts/` and the evaluation directories' `artifacts/`:
  local run inputs, checkpoints, and outputs.

Historical output files were moved without changing their bytes. They are
local artifacts, not included in a fresh source checkout. Their previously
tracked versions remain in commit `c19bc5a`; bulk cascade outputs remain at
tag `archive/a-cascade-20261210`. The experiment specification records the
separate versions used for the reported quality and timing results.

Cascade resume checks include source-file hashes. Resume a historical frozen
run with its original source version; a reorganized or translated checkout
should use a new output directory. Existing results are not rewritten.

## Upstream runtime

This project builds on [MoshiRAG](https://github.com/kyutai-labs/moshi-rag)
and [Moshi](https://github.com/kyutai-labs/moshi). Follow the upstream setup
instructions for the speech server and browser client. The original runtime,
deployment configuration, attribution, and MIT/Apache licenses are retained.
