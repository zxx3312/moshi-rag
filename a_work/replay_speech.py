"""Replay Wait-All and the model-decomposed concurrent policy with Piper and strict model tapes.

No gold or live model endpoint is used. Missing requests stop the run; real speech lengths
may change later observations, decisions and requests compared with the original rate replay.
"""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from export_speech import digest
from export_timeline import export_timeline
from run_replay import save_audio
from turntaking.cascade import PiperTTS
from turntaking.decompose import decompose
from turntaking.generate import Generator
from turntaking.judge import PromptJudge
from turntaking.llm import ChatClient, load_tape
from turntaking.policies import EvidenceAware, WaitAll
from turntaking.replay import FIXED_TEXT, load_jsonl, replay, write_jsonl


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", required=True, type=Path)
    parser.add_argument("--tape", required=True, type=Path)
    parser.add_argument("--voice", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--model", default="Qwen/Qwen3-14B")
    parser.add_argument("--judge-model", default="judge")
    parser.add_argument("--max-traces", type=int)
    args = parser.parse_args()
    if args.max_traces is not None and args.max_traces < 1:
        parser.error("--max-traces must be positive")
    traces = load_jsonl(args.trace)
    if args.max_traces is not None:
        traces = traces[:args.max_traces]
    if not traces or len({r["trace_id"] for r in traces}) != len(traces):
        parser.error("Trace input must contain unique, nonempty traces")
    tape = load_tape([args.tape])
    args.out.mkdir(parents=True, exist_ok=False)
    replay_dir = args.out / "replay"
    replay_dir.mkdir()
    config = dict(timing_kind="simulated", tts="piper:" + str(args.voice.resolve()),
                  concurrent=True, asr=None, model=args.model, judge_model=args.judge_model,
                  judge_name="lora", no_examples=True, policies=["wait_all", "evidence_aware+lora_real+concurrent"],
                  trace=str(args.trace.resolve()), trace_sha256=digest(args.trace),
                  tape=str(args.tape.resolve()), tape_sha256=digest(args.tape),
                  voice_sha256=digest(args.voice),
                  voice_config_sha256=digest(Path(str(args.voice) + ".json")),
                  fixed_feedback="pre_synthesized", synthesis_latency="first_audio_chunk",
                  llm_latency="recorded_tape_latency", expected_runs=2 * len(traces), status="running")
    config_path = replay_dir / "run_config.json"
    config_path.write_text(json.dumps(config, indent=2) + "\n")
    shared = dict(replay=tape, extra_body={"chat_template_kwargs": {"enable_thinking": False}})
    client = ChatClient("tape-only", args.model, **shared)
    judge_client = ChatClient("tape-only", args.judge_model, **shared)
    judge = PromptJudge(judge_client, with_examples=False, name="lora")
    generator = Generator(client)
    tts = PiperTTS(args.voice)
    logs, decompositions, decomposed = [], [], {}
    try:
        for text in FIXED_TEXT.values():
            tts.synthesize(text)
        for trace in traces:
            sid = trace["sample_id"]
            if sid not in decomposed:
                before = len(client.calls)
                _, units, fallback = decompose(trace["question"], client)
                setup = sum(c.latency_s for c in client.calls[before:])
                decomposed[sid] = (units, setup)
                decompositions.append(dict(sample_id=sid, setup_cost_s=setup, fell_back=fallback,
                                           units=[asdict(u) for u in units]))
            units, setup = decomposed[sid]
            logs.extend(replay(trace, [], WaitAll(), generator=generator, tts=tts))
            policy = EvidenceAware(judge, name="evidence_aware+lora_real+concurrent")
            logs.extend(replay(trace, units, policy, generator=generator, tts=tts,
                               setup_cost_s=setup, concurrent=True))
            write_jsonl(replay_dir / "policy_log.jsonl", logs)
            print(f"Replayed {trace['trace_id']} ({len(decomposed)} questions)", flush=True)
        if (len({r["run_id"] for r in logs}) != config["expected_runs"]
                or sum(r["action"] == "Final Answer" for r in logs) != config["expected_runs"]):
            raise ValueError("Replay ended without every requested run reaching a final answer")
        if any(r.get("error") for r in judge.log):
            raise ValueError("Judge reported errors; inspect judge_calls.jsonl")
        config["status"] = "complete"
    except Exception as error:
        config.update(status="error", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        config.update(tape_misses=client.misses + judge_client.misses,
                      completed_runs=len({r["run_id"] for r in logs}),
                      judge_errors=sum(bool(r.get("error")) for r in judge.log))
        config_path.write_text(json.dumps(config, indent=2) + "\n")
        write_jsonl(replay_dir / "policy_log.jsonl", logs)
        write_jsonl(replay_dir / "decompositions.jsonl", decompositions)
        write_jsonl(replay_dir / "judge_calls.jsonl", judge.log)
        write_jsonl(replay_dir / "generate_calls.jsonl", generator.log)
        write_jsonl(replay_dir / "llm_calls.jsonl", {r["key"]: r for c in (client, judge_client) for r in c.tape}.values())
        save_audio(replay_dir / "audio", tts)
    result = export_timeline(replay_dir, args.trace, args.out / "timeline")
    print(f"Timeline: {result['successful_runs']}/{result['total_runs']}, tape misses: {config['tape_misses']}")
    return int(result["failed_runs"] > 0 or config["judge_errors"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
