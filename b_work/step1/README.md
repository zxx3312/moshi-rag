# Data and evaluation contracts

These documents define the shared interface used by the data builders,
research controller, and reference evaluator.

- [schema.md](schema.md): trace, gold, timing, evidence visibility, answer units,
  and output-log fields.
- [labeling_guide.md](labeling_guide.md): claim labels, actions, support rules,
  and annotation examples.
- `experiment_config.json`: the original interface configuration, including
  historical pending choices. Preserve its version when reproducing old data.

Ordinary model input contains the question and evidence visible at the current
time. Gold answers, support sets, and future evidence remain outside that input.
The Alpha examples are fictional interface examples, not experiment results.

The implemented workflow continues in [Step 2](../step2/README.md),
[Step 3](../step3/README.md), [SFT preparation](../step4/README.md), and the
[reference evaluator](../eval/README.md). Current experiment choices and their
limitations are recorded in the [experiment specification](../../docs/experiment_spec.md).
