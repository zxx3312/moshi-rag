"""Freeze, run and collect a three-learning-rate SFT development experiment.

Only SFT train/dev are accepted. Each case starts a fresh adapter, keeps the same
three-epoch schedule, and selects by dev loss. No production adapter is replaced.
The GPU modes must run under Slurm; preparation and collection use the standard library.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
CASES = [{"index": 0, "learning_rate": 2e-4}, {"index": 1, "learning_rate": 1e-4},
         {"index": 2, "learning_rate": 5e-5}]
MODEL = "Qwen/Qwen3-4B"
SOURCE_REF = "a2808f17558076291ec439d2ced8a00be8c52281"


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_sft(train, dev):
    result, ids, questions = {}, {}, {}
    for split, path in (("train", train), ("dev", dev)):
        rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
        if not rows or any(r["metadata"]["data_version"] != "sft-v0" or r["metadata"]["split"] != split for r in rows):
            raise ValueError("Only correctly split sft-v0 training/development records are permitted")
        ids[split] = {r["metadata"]["sample_id"] for r in rows}
        questions[split] = {" ".join(r["messages"][-2]["content"].splitlines()[0].casefold().split()) for r in rows}
        result[split] = {"examples": len(rows), "questions": len(ids[split])}
    if ids["train"] & ids["dev"] or questions["train"] & questions["dev"]:
        raise ValueError("A question occurs in both training and development")
    return result


def verify(bundle):
    bundle = Path(bundle).resolve()
    manifest = json.loads((bundle / "manifest.json").read_text())
    if manifest["experiment"] != "judge_learning_rate_sft_dev":
        raise ValueError("Unexpected experiment bundle")
    for name, expected in manifest["files"].items():
        path = (bundle / name).resolve()
        if not path.is_relative_to(bundle) or digest(path) != expected:
            raise ValueError("Frozen input or code changed: " + name)
    return manifest


def prepare(args):
    inputs = args.sft.resolve()
    counts = validate_sft(inputs / "sft_train.jsonl", inputs / "sft_dev.jsonl")
    if counts != {"train": {"examples": 1991, "questions": 243}, "dev": {"examples": 486, "questions": 57}}:
        raise ValueError("The approved sft-v0 split has changed")
    for name in ("sft_train.jsonl", "sft_dev.jsonl", "sft_stats.json"):
        original = subprocess.check_output(["git", "show", SOURCE_REF + ":b_work/step4/sft/" + name], cwd=REPO)
        if hashlib.sha256(original).hexdigest() != digest(inputs / name):
            raise ValueError("SFT differs from its recorded B commit: " + name)
    if args.results.exists():
        raise ValueError("Use a new experiment result directory")
    bundle = args.bundle.resolve()
    bundle.mkdir(parents=True, exist_ok=False)
    files = {}

    def copy(source, relative):
        dest = bundle / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
        files[relative] = digest(dest)

    for name in ("train_lora_judge.py", "eval_sft.py", "judge_lr_sweep.py", "slurm/judge_lr_sweep.slurm"):
        copy(HERE / name, "runner/" + name)
    for source in sorted((HERE / "turntaking").glob("*.py")):
        copy(source, "runner/turntaking/" + source.name)
    for name in ("sft_train.jsonl", "sft_dev.jsonl", "sft_stats.json", "SOURCE.txt"):
        copy(inputs / name, "inputs/" + name)
    for name in ("adapter_config.json", "adapter_model.safetensors"):
        copy(args.legacy / name, "legacy_adapter/" + name)
    legacy = json.loads((bundle / "legacy_adapter/adapter_config.json").read_text())
    if legacy["base_model_name_or_path"] != MODEL or legacy["r"] != 16:
        raise ValueError("Unexpected legacy judge adapter")
    manifest = {"experiment": "judge_learning_rate_sft_dev", "cases": CASES, "model": MODEL,
                "code_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
                "code_branch": subprocess.check_output(["git", "branch", "--show-current"], cwd=REPO, text=True).strip(),
                "code_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO, text=True).strip()),
                "data_source_commit": SOURCE_REF, "data_counts": counts, "files": files,
                "legacy_adapter_source": str(args.legacy.resolve()), "results": str(args.results.resolve()),
                "training": {"epochs": 3, "batch_size": 2, "grad_accum": 4, "rank": 16, "seed": 42,
                             "max_len": 4096, "eval_every_steps": 50, "early_stopping": False},
                "selection": "minimum dev loss; report generated-label/value/citation diagnostics separately",
                "limits": ["SFT development experiment only; no reserved evaluation data",
                           "Same full training budget for all rates; no automatic early stop",
                           "Integration judge rules remain unchanged; no special-path rule migration",
                           "Single training seed; no claim that a selected rate is globally optimal"]}
    save(bundle / "manifest.json", manifest)
    verify(bundle)
    print(json.dumps({"bundle": str(bundle), "manifest_sha256": digest(bundle / "manifest.json"), "counts": counts}))


def hardware():
    if not os.environ.get("SLURM_JOB_ID"):
        raise RuntimeError("GPU work must be submitted with sbatch")
    command = ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"]
    if os.environ.get("CUDA_VISIBLE_DEVICES"):
        command += ["--id", os.environ["CUDA_VISIBLE_DEVICES"]]
    output = subprocess.check_output(command, text=True).strip()
    lines = output.splitlines()
    if len(lines) != 1 or "H100" not in lines[0] or not 75000 <= float(lines[0].rsplit(",", 1)[1]) <= 85000:
        raise RuntimeError("Expected one full H100 80GB; got " + output)
    return {"gpu": output, "job_id": os.environ["SLURM_JOB_ID"], "hostname": os.uname().nodename,
            "array_job_id": os.environ.get("SLURM_ARRAY_JOB_ID"),
            "array_task_id": os.environ.get("SLURM_ARRAY_TASK_ID"), "partition": os.environ.get("SLURM_JOB_PARTITION")}


def train_command(bundle, output, rate, smoke=False):
    command = [sys.executable, str(bundle / "runner/train_lora_judge.py"),
               "--train", str(bundle / "inputs/sft_train.jsonl"), "--dev", str(bundle / "inputs/sft_dev.jsonl"),
               "--out", str(output), "--lr", str(rate), "--epochs", "1" if smoke else "3",
               "--batch-size", "2", "--grad-accum", "4", "--rank", "16", "--seed", "42", "--max-len", "4096",
               "--eval-every-steps", "3" if smoke else "50", "--save-eval-checkpoints", "--eval-at-start"]
    if smoke:
        command += ["--max-train", "40", "--max-dev", "20"]
    return command


def evaluate_adapters(bundle, output, adapters, port, smoke):
    env = os.environ.copy()
    # PEFT's training-only packages must not shadow the deployed vLLM environment.
    env.pop("PYTHONPATH", None)
    vllm = Path(os.environ["VLLM_ENV"]) / "bin/vllm"
    command = [str(vllm), "serve", MODEL, "--host", "127.0.0.1", "--port", str(port),
               "--max-model-len", "16384", "--reasoning-parser", "qwen3", "--gpu-memory-utilization", "0.80",
               "--enable-lora", "--max-loras", str(len(adapters)), "--max-lora-rank", "16", "--lora-modules"]
    command += [name + "=" + str(path) for name, path in adapters.items()]
    save(output / "evaluation_manifest.json", {"adapters": {
        name: {"path": str(path), "sha256": digest(path / "adapter_model.safetensors")} for name, path in adapters.items()},
        "server_command": command, "dev_sha256": digest(bundle / "inputs/sft_dev.jsonl")})
    with (output / "vllm.log").open("w") as server_log:
        process = subprocess.Popen(command, env=env, stdout=server_log, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            deadline = time.monotonic() + 1200
            url = f"http://127.0.0.1:{port}/v1"
            while True:
                if process.poll() is not None:
                    raise RuntimeError("vLLM stopped before readiness; see vllm.log")
                try:
                    with urllib.request.urlopen(url + "/models", timeout=5) as response:
                        served = {item["id"] for item in json.load(response)["data"]}
                    if set(adapters) <= served:
                        break
                except (urllib.error.URLError, TimeoutError, ValueError):
                    pass
                if time.monotonic() >= deadline:
                    raise TimeoutError("vLLM adapter readiness timeout")
                time.sleep(5)
            for name in adapters:
                command = [sys.executable, str(bundle / "runner/eval_sft.py"), "--dev", str(bundle / "inputs/sft_dev.jsonl"),
                           "--model", MODEL, "--judge-model", name, "--base-url", url, "--no-examples",
                           "--out", str(output / ("dev_" + name))]
                if smoke:
                    command += ["--limit", "20"]
                subprocess.run(command, env=env, check=True)
        finally:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=10)


def run(args):
    bundle = args.bundle.resolve()
    manifest = verify(bundle)
    smoke = args.command == "smoke"
    if not smoke and not 0 <= args.case < len(CASES):
        raise ValueError("Case must be 0, 1 or 2")
    if not smoke:
        gate = json.loads((Path(manifest["results"]) / "smoke/status.json").read_text())
        if gate["state"] != "completed" or gate["manifest_sha256"] != digest(bundle / "manifest.json"):
            raise ValueError("This bundle has not passed its GPU smoke")
    output = Path(manifest["results"]) / ("smoke" if smoke else f"case_{args.case}")
    output.mkdir(parents=True, exist_ok=False)
    status = {"state": "running", "manifest_sha256": digest(bundle / "manifest.json"),
              "case": None if smoke else args.case, "code_branch": manifest["code_branch"],
              "code_commit": manifest["code_commit"], "code_dirty": manifest["code_dirty"]}
    save(output / "status.json", status)
    start = time.monotonic()
    try:
        status["hardware"] = hardware()
        save(output / "status.json", status)
        rate = CASES[0 if smoke else args.case]["learning_rate"]
        command = train_command(bundle, output / "training", rate, smoke)
        save(output / "training_command.json", command)
        subprocess.run(command, check=True)
        training = json.loads((output / "training/train_log.json").read_text())
        if training["state"] != "completed" or (not smoke and (training["train_examples"], training["dev_examples"]) != (1981, 486)):
            raise ValueError("Training did not finish with the expected example counts")
        if smoke and len(training["evaluations"]) < 2:
            raise ValueError("Smoke did not exercise interval and epoch-end validation")
        adapters = {"candidate": output / "training/best"}
        if not smoke and args.case == 0:
            adapters["epoch1"] = Path(training["epoch_checkpoints"]["1"])
            adapters["legacy"] = bundle / "legacy_adapter"
        port = 20000 + int(os.environ["SLURM_JOB_ID"]) % 20000
        evaluate_adapters(bundle, output, adapters, port, smoke)
        status.update(state="completed", best_step=training["best_step"], best_dev_loss=training["best_dev_loss"])
    except BaseException as error:
        status.update(state="failed", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        status["wall_s"] = round(time.monotonic() - start, 1)
        save(output / "status.json", status)


def collect(args):
    manifest = verify(args.bundle)
    root = Path(manifest["results"])
    cases, complete = [], True
    for case in CASES:
        path = root / f"case_{case['index']}"
        status = json.loads((path / "status.json").read_text()) if (path / "status.json").exists() else {"state": "missing"}
        row = {**case, "status": status, "evaluations": {}}
        complete = complete and status["state"] == "completed"
        if (path / "training/train_log.json").exists():
            training = json.loads((path / "training/train_log.json").read_text())
            row["training"] = training
        for name in ("candidate", "epoch1", "legacy"):
            summary = path / ("dev_" + name) / "summary.json"
            if summary.exists():
                row["evaluations"][name] = json.loads(summary.read_text())
        cases.append(row)
    save(root / "comparison.json", {"complete": complete, "cases": cases, "limits": manifest["limits"],
                                     "production_adapter_changed": False})
    lines = ["# Judge learning-rate development comparison", "", "No production adapter has been replaced.", "",
             "| LR | Adapter | State | Best step | Dev loss | Agreement | False supported | Missed supported |",
             "|---|---|---|---|---|---|---|---|"]
    for case in cases:
        training = case.get("training", {})
        for name, scores in (case["evaluations"] or {"candidate": {}}).items():
            def percent(key):
                value = scores.get(key)
                return "unknown" if value is None else f"{value:.2%}"
            selected = name == "candidate"
            lines.append(f"| {case['learning_rate']:g} | {name} | {case['status']['state']} | "
                         f"{training.get('best_step', 'unknown') if selected else 'reference'} | "
                         f"{training.get('best_dev_loss', 'unknown') if selected else 'see source log'} | "
                         f"{percent('label_agreement')} | {percent('false_supported_rate')} | {percent('missed_supported_rate')} |")
    lines += ["", "All numbers are SFT development diagnostics; citation agreement is not a full semantic audit.",
              "Use question-level analysis for uncertainty; snapshots of one question are not independent.",
              "Inspect both false and missed support before proposing a replacement. No automatic winner is promoted."]
    (root / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"complete": complete, "report": str(root / "comparison.md")}))
    return 0 if complete else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "verify", "smoke", "case", "collect"])
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--sft", type=Path, default=HERE / "results/inputs/sft_v0")
    parser.add_argument("--legacy", type=Path, default=HERE / "results/lora/qwen3_4b_v1/best")
    parser.add_argument("--results", type=Path)
    parser.add_argument("--case", type=int, default=0)
    args = parser.parse_args()
    if args.command == "prepare":
        if args.results is None:
            parser.error("prepare needs --results")
        prepare(args)
    elif args.command == "verify":
        manifest = verify(args.bundle)
        print(json.dumps({"verified_files": len(manifest["files"]), "branch": manifest["code_branch"]}))
    elif args.command in ("smoke", "case"):
        run(args)
    else:
        return collect(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
