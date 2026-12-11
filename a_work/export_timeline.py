"""Render saved replay WAVs at their scheduled times, starting at question end."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import wave

from export_speech import digest, save_manifest, select_runs
from turntaking.replay import load_jsonl


def read_audio(path):
    with wave.open(str(path), "rb") as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getcomptype()) != (1, 2, "NONE"):
            raise ValueError(f"Expected mono 16-bit PCM: {path}")
        rate = wav.getframerate()
        frames = wav.getnframes()
        pcm = wav.readframes(frames)
    if not frames or len(pcm) != frames * 2:
        raise ValueError(f"Empty or truncated audio: {path}")
    return pcm, rate


def seconds(row, key):
    value = row.get(key)
    if not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"Invalid {key}: {value}")
    return value


def render_run(records, audio_index, audio_dir, trace, folder):
    """Copy the exact synthesized utterances; never stretch, trim or synthesize them again."""
    segments, pieces = [], []
    cursor, rate = 0, None
    visible = {e["evidence_id"]: float(e["visible_time_s"]) for e in trace["events"]}
    for row in records:
        if row.get("clock") != "simulated" or row.get("time_origin") != "question_end":
            raise ValueError("Expected a simulated replay starting at question_end")
        if row["trace_id"] != trace["trace_id"] or row["sample_id"] != trace["sample_id"]:
            raise ValueError("Trace identity mismatch")
        start, end = seconds(row, "output_start_time_s"), seconds(row, "output_end_time_s")
        decided = seconds(row, "decision_time_s")
        ready = decided + sum(seconds(row, k) for k in
                              ("decision_cost_s", "generation_cost_s", "tts_cost_s"))
        if start + 1e-7 < ready:
            raise ValueError("Speech starts before preparation has finished")
        if any(e not in visible or visible[e] > decided + 1e-7 for e in row["evidence_snapshot_ids"]):
            raise ValueError("Decision uses evidence that is not yet visible")
        item = audio_index[row["text"]]
        source = (audio_dir / item["file"]).resolve()
        if audio_dir.resolve() not in source.parents:
            raise ValueError("Audio path escapes its directory")
        pcm, current_rate = read_audio(source)
        if rate is not None and rate != current_rate:
            raise ValueError("Sample rate changes within a run")
        rate = current_rate
        if abs((end - start) - len(pcm) / 2 / rate) > 1 / rate:
            raise ValueError("Logged duration does not match saved WAV; rerun with actual TTS")
        frame = round(start * rate)
        if frame < cursor - 1:
            raise ValueError("Scheduled speech overlaps previous speech")
        frame = max(cursor, frame)  # at most one frame of floating-point rounding
        gap = frame - cursor
        pieces.extend([b"\x00\x00" * gap, pcm])
        cursor = frame + len(pcm) // 2
        segments.append(dict(source_record_index=row["source_record_index"], action=row["action"],
                             text=row["text"], source_wav=str(source), source_wav_sha256=digest(source),
                             decision_time_s=decided, ready_time_s=ready,
                             playback_wait_s=max(0.0, start - ready), silence_before_s=gap / rate,
                             scheduled_start_s=start, scheduled_end_s=end,
                             audio_start_s=frame / rate, audio_end_s=cursor / rate,
                             start_frame=frame, end_frame=cursor,
                             evidence_snapshot_ids=row["evidence_snapshot_ids"]))
    folder.mkdir(parents=True)
    with wave.open(str(folder / "response.wav"), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(b"".join(pieces))
    (folder / "segments.json").write_text(json.dumps(segments, ensure_ascii=False, indent=2) + "\n")
    (folder / "transcript.txt").write_text("\n".join(
        f"[{s['audio_start_s']:.3f}–{s['audio_end_s']:.3f}] {s['action']}: {s['text']}"
        for s in segments) + "\n", encoding="utf-8")
    (folder / "retrieval.json").write_text(json.dumps(dict(
        question=trace["question"], retrieval_complete_time_s=trace.get("retrieval_complete_time_s"),
        events=[dict(evidence_id=e, visible_time_s=t) for e, t in visible.items()]), indent=2) + "\n")
    return dict(response_wav="response.wav", segment_count=len(segments), sample_rate=rate,
                duration_s=cursor / rate, silence_s=sum(s["silence_before_s"] for s in segments))


def export_timeline(replay_dir, trace_path, output):
    config = json.loads((replay_dir / "run_config.json").read_text())
    if not str(config.get("tts", "")).startswith("piper:"):
        raise ValueError("Timeline export requires a replay timed with Piper, not rate TTS")
    logs = replay_dir / "policy_log.jsonl"
    index_path = replay_dir / "audio" / "index.jsonl"
    index_rows = load_jsonl(index_path)
    index = {r["text"]: r for r in index_rows}
    if len(index) != len(index_rows):
        raise ValueError("Duplicate text in audio index")
    traces = {r["trace_id"]: r for r in load_jsonl(trace_path)}
    groups = select_runs(load_jsonl(logs))
    output.mkdir(parents=True, exist_ok=False)
    manifest = dict(timing_kind="simulated_speech_timeline", time_origin="question_end",
                    speech_duration="measured_from_wav", claim_alignment="estimated_not_observed",
                    source_log=str(logs.resolve()), source_sha256=digest(logs),
                    trace_sha256=digest(trace_path), audio_index_sha256=digest(index_path),
                    replay_config=config, total_runs=len(groups), successful_runs=0, failed_runs=0, runs=[])
    save_manifest(output, manifest)
    for run_id, records in groups.items():
        first = records[0]
        name = "runs/" + hashlib.sha256(run_id.encode()).hexdigest()[:20]
        entry = dict(run_id=run_id, trace_id=first["trace_id"], sample_id=first["sample_id"],
                     policy=first["policy"], folder=name)
        try:
            entry.update(render_run(records, index, replay_dir / "audio", traces[first["trace_id"]], output / name))
            entry["status"] = "ok"
            manifest["successful_runs"] += 1
        except Exception as error:
            entry.update(status="error", error_type=type(error).__name__, error=str(error))
            manifest["failed_runs"] += 1
        manifest["runs"].append(entry)
        save_manifest(output, manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", required=True, type=Path)
    parser.add_argument("--trace", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    result = export_timeline(args.replay, args.trace, args.out)
    print(f"Timeline export: {result['successful_runs']}/{result['total_runs']} succeeded")
    return int(result["failed_runs"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
