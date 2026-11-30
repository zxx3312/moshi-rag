import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval_sft import target_diagnostics
from judge_lr_sweep import digest, train_command, validate_sft, verify
from train_lora_judge import evaluation_due, learning_rate_scale
from turntaking.schema import SUPPORTED, UNRESOLVED, UnitJudgment


class TrainingScheduleTest(unittest.TestCase):
    def test_epoch_end_and_interval_do_not_duplicate_evaluation(self):
        self.assertTrue(evaluation_due(50, 50, False, 0))
        self.assertFalse(evaluation_due(50, 50, True, 50))
        self.assertTrue(evaluation_due(248, 50, True, 200))
        self.assertFalse(evaluation_due(49, 50, False, 0))
        self.assertFalse(evaluation_due(50, 0, False, 0))
        self.assertTrue(evaluation_due(248, 0, True, 0))

    def test_original_learning_rate_schedule_is_preserved(self):
        for step in (0, 36, 50, 248, 496, 744):
            old = min(1.0, (step + 1) / 37) * max(0.0, 1 - step / 744)
            self.assertEqual(learning_rate_scale(step, 744), old)

    def test_cases_change_only_the_learning_rate(self):
        commands = [train_command(Path('/bundle'), Path('/out'), rate) for rate in (2e-4, 1e-4, 5e-5)]
        for command in commands:
            command[command.index('--lr') + 1] = 'RATE'
        self.assertEqual(commands[0], commands[1])
        self.assertEqual(commands[1], commands[2])
        smoke = train_command(Path('/bundle'), Path('/out'), 2e-4, smoke=True)
        self.assertEqual(smoke[smoke.index('--eval-every-steps') + 1], '3')
        self.assertIn('--max-train', smoke)


class IsolationTest(unittest.TestCase):
    def write(self, path, split, sid, question='Question', version='sft-v0'):
        path.write_text(json.dumps({'metadata': {'split': split, 'sample_id': sid, 'data_version': version},
                                   'messages': [{'role': 'user', 'content': 'Question: '+question},
                                                {'role': 'assistant', 'content': '{}'}]})+'\n')

    def test_train_dev_question_overlap_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            train, dev = Path(directory)/'train', Path(directory)/'dev'
            self.write(train, 'train', 'a')
            self.write(dev, 'dev', 'b')
            with self.assertRaisesRegex(ValueError, 'both'):
                validate_sft(train, dev)
            self.write(dev, 'dev', 'b', 'Different')
            self.assertEqual(validate_sft(train, dev)['dev']['questions'], 1)
            self.write(dev, 'dev', 'a', 'Different')
            with self.assertRaisesRegex(ValueError, 'both'):
                validate_sft(train, dev)

    def test_reserved_or_mislabelled_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            train, dev = Path(directory)/'train', Path(directory)/'dev'
            self.write(train, 'train', 'a')
            self.write(dev, 'dev', 'b', 'Different', 'eval-revised-v1')
            with self.assertRaisesRegex(ValueError, 'sft-v0'):
                validate_sft(train, dev)

    def test_frozen_file_changes_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            bundle = Path(directory)
            source = bundle/'source.py'
            source.write_text('original')
            (bundle/'manifest.json').write_text(json.dumps({'experiment':'judge_learning_rate_sft_dev',
                                                          'files': {'source.py': digest(source)}}))
            verify(bundle)
            source.write_text('edited while queued')
            with self.assertRaisesRegex(ValueError, 'changed'):
                verify(bundle)

    def test_gpu_work_is_refused_outside_slurm(self):
        from judge_lr_sweep import hardware
        with patch.dict('os.environ', {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, 'sbatch'):
                hardware()


class CitationDiagnosticsTest(unittest.TestCase):
    TARGET = {'u1': {'label': SUPPORTED, 'value': 'Alice', 'citations': ['e1']},
              'u2': {'label': UNRESOLVED, 'value': None, 'citations': []}}

    def test_correct_value_with_wrong_citation_does_not_get_joint_credit(self):
        predicted = {'u1': UnitJudgment(SUPPORTED, ('e2',), 'Alice'), 'u2': UnitJudgment(UNRESOLVED)}
        result = target_diagnostics(self.TARGET, predicted, ['e1', 'e2'])
        self.assertEqual(result['exact_value_when_both_supported'], 1)
        self.assertEqual(result['joint_label_value_citation_target_match'], 0)
        self.assertEqual(result['predicted_supported_with_invisible_citation'], 0)

    def test_wrong_value_and_invisible_citation_are_counted(self):
        predicted = {'u1': UnitJudgment(SUPPORTED, ('future',), 'Bob'), 'u2': UnitJudgment(UNRESOLVED)}
        result = target_diagnostics(self.TARGET, predicted, ['e1'])
        self.assertEqual(result['predicted_supported_with_invisible_citation'], 1)
        self.assertEqual(result['exact_value_when_both_supported'], 0)

    def test_abstention_cannot_earn_supported_target_credit(self):
        predicted = {'u1': UnitJudgment(UNRESOLVED), 'u2': UnitJudgment(UNRESOLVED)}
        result = target_diagnostics(self.TARGET, predicted, ['e1'])
        self.assertEqual(result['target_supported'], 1)
        self.assertEqual(result['joint_label_value_citation_target_match'], 0)


if __name__ == '__main__':
    unittest.main()
