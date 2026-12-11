import json
from pathlib import Path
import sys
import tempfile
import unittest
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from export_speech import select_runs, write_wave
from export_timeline import export_timeline, render_run
from run_replay import save_audio
from turntaking.cascade import Speech
from turntaking.judge import OracleJudge
from turntaking.policies import EvidenceAware, WaitAll
from turntaking.replay import replay, units_without_gold, write_jsonl


TRACE = dict(sample_id="s", trace_id="s_long", question="Who and when?", data_version="fixture",
             clock="simulated", time_origin="question_end", retrieval_complete_time_s=8.0,
             events=[dict(evidence_id="a", visible_time_s=2.0, text="Leader: Ada", source={}),
                     dict(evidence_id="b", visible_time_s=8.0, text="Year: 2020", source={})])
GOLD = dict(sample_id="s", units=[
    dict(unit_id="a", description="leader", necessary=True, depends_on=[], expected_answer="Ada", support_sets=[["a"]]),
    dict(unit_id="b", description="year", necessary=True, depends_on=[], expected_answer="2020", support_sets=[["b"]])])


class Voice:
    def __init__(self, partial_duration):
        self.spoken = {}
        self.partial_duration = partial_duration

    def synthesize(self, text):
        duration = self.partial_duration if text == "Ada." else 1
        result = Speech(duration, 0.2, lambda i: duration * i / max(1, len(text)),
                        b"\x01\x00" * round(duration * 1000), 1000)
        self.spoken[text] = result
        return result


class Generator:
    def free(self, question, evidence):
        return "Ada, 2020.", ["Ada", "2020"], 0.5

    def grounded(self, question, say, missing, done):
        return ", ".join(v for _, v in say) + ".", 0.5


class TimelineTest(unittest.TestCase):
    def row(self, text="One.", start=2.0, end=3.0):
        return dict(run_id="r", trace_id="s_long", sample_id="s", policy="test", action="Final Answer",
                    text=text, clock="simulated", time_origin="question_end", source_record_index=0,
                    decision_time_s=2.0, decision_cost_s=0.0, generation_cost_s=0.0, tts_cost_s=0.0,
                    output_start_time_s=start, output_end_time_s=end, evidence_snapshot_ids=["a"])

    def test_initial_and_between_speech_silence_preserves_exact_pcm(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            pcm = b"\x01\x00" * 1000
            write_wave(root / "one.wav", pcm, 1000)
            rows = [self.row(), dict(self.row(start=8, end=9), decision_time_s=8)]
            out = root / "out"
            result = render_run(rows, {"One.": {"file": "one.wav"}}, root, TRACE, out)
            with wave.open(str(out / "response.wav")) as w:
                self.assertEqual(w.readframes(w.getnframes()), b"\x00\x00" * 2000 + pcm + b"\x00\x00" * 5000 + pcm)
            self.assertEqual(result["duration_s"], 9)
            self.assertEqual(result["silence_s"], 7)

    def test_rejects_mismatched_duration_overlap_future_evidence_and_premature_speech(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            write_wave(root / "one.wav", b"\x01\x00" * 1000, 1000)
            cases = [[self.row(end=4)], [self.row(), self.row(start=2.5, end=3.5)],
                     [dict(self.row(), evidence_snapshot_ids=["b"])],
                     [dict(self.row(), generation_cost_s=1)],
                     [self.row(start=float("nan"))]]
            for i, rows in enumerate(cases):
                with self.subTest(case=i), self.assertRaises(ValueError):
                    render_run(rows, {"One.": {"file": "one.wav"}}, root, TRACE, root / str(i))

    def test_rejects_rate_replay_and_keeps_failed_runs(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            replay_dir = root / "replay"
            replay_dir.mkdir()
            config = replay_dir / "run_config.json"
            config.write_text(json.dumps({"tts": "rate"}))
            with self.assertRaises(ValueError):
                export_timeline(replay_dir, root / "traces", root / "out")
            config.write_text(json.dumps({"tts": "piper:fixture"}))
            rows = [self.row(), dict(self.row(text="Missing."), run_id="missing")]
            write_jsonl(replay_dir / "policy_log.jsonl", rows)
            write_jsonl(root / "traces", [TRACE])
            write_jsonl(replay_dir / "audio/index.jsonl", [dict(text="One.", file="one.wav")])
            write_wave(replay_dir / "audio/one.wav", b"\x01\x00" * 1000, 1000)
            result = export_timeline(replay_dir, root / "traces", root / "out")
            self.assertEqual((result["successful_runs"], result["failed_runs"]), (1, 1))
            self.assertEqual(result["runs"][1]["status"], "error")
            with self.assertRaises(FileExistsError):
                export_timeline(replay_dir, root / "traces", root / "out")

    def test_real_duration_changes_schedule_without_stopping_concurrent_work(self):
        outcomes = []
        for duration in (3, 10):
            tts = Voice(duration)
            records = replay(TRACE, units_without_gold(GOLD), EvidenceAware(OracleJudge([GOLD])),
                             generator=Generator(), tts=tts, concurrent=True)
            partial = next(r for r in records if r["action"] == "Partial Answer")
            final = records[-1]
            self.assertAlmostEqual(partial["output_end_time_s"] - partial["output_start_time_s"], duration)
            self.assertGreaterEqual(final["output_start_time_s"], partial["output_end_time_s"])
            if duration == 10:
                self.assertLess(final["decision_time_s"], partial["output_end_time_s"])
                self.assertEqual(final["decision_time_s"], 8)
            outcomes.append(final["output_start_time_s"])
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                save_audio(root / "audio", tts)
                index = {r["text"]: r for r in map(json.loads, (root / "audio/index.jsonl").read_text().splitlines())}
                grouped = select_runs(records)
                render_run(next(iter(grouped.values())), index, root / "audio", TRACE, root / "timeline")
        self.assertGreater(outcomes[1], outcomes[0])
        wait = replay(TRACE, [], WaitAll(), generator=Generator(), tts=Voice(3))[0]
        self.assertAlmostEqual(wait["output_start_time_s"], 8.7)


if __name__ == "__main__":
    unittest.main()
