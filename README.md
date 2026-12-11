# Evidence-Aware Turn-Taking

CS 546 Team 12 studies when a spoken assistant should wait, acknowledge a
request, report progress, share a supported partial answer, or finish its
answer while evidence is still arriving.

The research implementation decomposes a question into answer units, checks
visible evidence with a Qwen3 judge, and uses a deterministic controller to
select facts for speech. Only the small support judge is fine-tuned with LoRA.
The repository also contains the upstream Moshi/MoshiRAG speech runtime.

## Start here

```bash
python3 -m unittest discover -s a_work/tests
python3 a_work/moshirag_control/tests/test_control.py
python3 -m unittest discover -s a_work/scoring_review -p 'test_*.py'
```

These tests use fictional fixtures and do not require a GPU or model service.
The research controller and scoring tools use Python 3.9+ and the standard
library. Model inference and training have separate runtime dependencies.

| Component | Entry point |
| --- | --- |
| Research controller, replay, and LoRA training | [a_work/README.md](a_work/README.md) |
| Data contract, models, timing, metrics, and reproducibility | [Experiment specification](docs/experiment_spec.md) |
| Reference scoring and semantic review | [Scoring tools](a_work/scoring_review/README.md) |
| MoshiRAG control diagnostics | [Findings](a_work/moshirag_control/FINDINGS.md) |
| Upstream Python, Rust, and browser runtime | `moshi/`, `rust/`, `client/` |

## Components awaiting integration

The following implementations are currently preserved on remote branches.
They are separate components, not files already available on main.

| Component | Source |
| --- | --- |
| Main experiment runner | `a-main-experiments` at `7e85044` |
| Later evidence-path recovery | `a-eval-refinement` at `c47836a` |
| Speech export and timeline replay | `a-tts-synthesis` at `17e2065` |
| Dataset builders and reference evaluator | `b-data-eval` at `ea390574` |
| Reviewed SFT preparation | `b-trainset-a-tokenizer` at `56861db` |
| External MoshiRAG baselines | `c-external-baselines` at `0b8bb71` |
| Independent interactive cascade application | `a-cascade`, code commit `d337547` |

The independent cascade application uses a different model and live-retrieval
workflow. Its results must not be relabeled as the Qwen3 replay experiment.
The subsequent cascade artifact commit contains bulk run outputs rather than
additional application code.

## Data and results

Keep source code separate from datasets, recordings, model weights, and run
outputs. Local artifacts live under the ignored `a_work/results/` directory.
Published scoring-review exports have been moved to
`a_work/results/scoring_review_archive/`; their original versions remain in
Git history. The final report package is preserved in the existing backup
outside this repository, rather than as a second source tree inside it.

The experiment specification identifies the frozen evaluation version and
result directories. Development sets, reviewed training data, and held-out
results are different versions and must remain distinguishable.

## Upstream runtime

This project builds on [MoshiRAG](https://github.com/kyutai-labs/moshi-rag)
and [Moshi](https://github.com/kyutai-labs/moshi). Follow the upstream setup
instructions for the speech server and browser client. The original runtime,
deployment configuration, and MIT/Apache license files are retained here.
Project changes should not remove upstream attribution or alter its licenses.
