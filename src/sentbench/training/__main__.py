"""Prepare, check, run once, or replay the two Track B development pilots."""

import argparse
import json
import os
import platform
import subprocess
from importlib.metadata import version

from ..artifacts import digest, write_json
from ..datasets.stage4 import code_revision
from .pilots import CODES, ROOT, plan, replay, supervision


def runtime():
    revision = code_revision()
    if not revision or subprocess.check_output(
        [
            "git",
            "status",
            "--porcelain",
            "--",
            "src",
            "configs",
            "manifests/public",
            "uv.lock",
            "pyproject.toml",
        ]
    ):
        raise ValueError("Use a clean committed protocol")
    return {
        "revision": revision,
        "python": platform.python_version(),
        **{p: version(p) for p in ("torch", "transformers", "tokenizers", "safetensors")},
    }


def reserve(spec, gpu):
    smoke = json.loads((ROOT / "smoke.json").read_bytes())
    if smoke["spec"] != spec or smoke["gpu"] != gpu or set(smoke["passed"]) != set(CODES):
        raise ValueError("Both encoders must pass the synthetic checks on this GPU")
    for stats in smoke["passed"].values():
        if not (
            0 <= stats["max_reload_delta"] <= 1e-6 and stats["final_loss"] < stats["initial_loss"]
        ):
            raise ValueError("Invalid smoke results")
    execution = ROOT / "execution"
    if execution.exists() or any((ROOT / code).exists() for code in CODES):
        raise ValueError("Pilot already started; do not repeat a spent run")
    execution.mkdir(mode=0o700)
    write_json(execution / "reservation.json", smoke)


def run(action):
    cfg = plan()
    if any(p.is_symlink() for p in (ROOT.parent.parent, ROOT.parent, ROOT)):
        raise ValueError("Expected an isolated private output directory")
    train, dev = supervision(cfg["freeze"])
    if action == "replay":
        saved = json.loads((ROOT / "prepared.json").read_bytes())
        if cfg != saved["plan"]:
            raise ValueError("The pilot plan changed")
        spec = digest(saved)
        reports = {k: replay(ROOT / k, dev[1], spec) for k in CODES}
        if digest(reports) != json.loads((ROOT / "completed.json").read_bytes())["sha256"]:
            raise ValueError("Changed pilot results")
        return reports
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise ValueError("Use the offline pinned environment")
    import torch

    from .encoders import encode, load, pilot, smoke

    info = runtime()
    if action == "prepare":
        audits = {}
        for code in CODES:
            tokenizer, model = load(code, cfg)
            _, audits[code] = encode(tokenizer, train[0], cfg["length"])
            del model
        prepared = {"plan": cfg, "runtime": info, "training_audit": audits}
        ROOT.mkdir(parents=True, mode=0o700)
        write_json(ROOT / "prepared.json", prepared)
        return {"spec": digest(prepared), "training_audit": audits}

    prepared = json.loads((ROOT / "prepared.json").read_bytes())
    if cfg != prepared["plan"] or info != prepared["runtime"]:
        raise ValueError("Prepared environment or pilot settings changed")
    spec = digest(prepared)
    visible = os.environ.get("CUDA_VISIBLE_DEVICES")
    if (
        visible not in ("0", "1")
        or torch.cuda.device_count() != 1
        or not torch.cuda.is_bf16_supported(including_emulation=False)
    ):
        raise ValueError("Select one free BF16-capable GPU")
    gpu = {"index": visible, "device": torch.cuda.get_device_name(), "cuda": torch.version.cuda}
    device = torch.device("cuda")
    if action == "pilot":
        reserve(spec, gpu)
    elif action != "smoke" or (ROOT / "smoke.json").exists():
        raise ValueError("Unknown action or smoke checks already passed")
    reports = {}
    for code in CODES:
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        torch.manual_seed(cfg["seed"])
        tokenizer, model = load(code, cfg)
        model.to(device)
        if action == "smoke":
            reports[code] = smoke(code, tokenizer, model, cfg, device)
        else:
            folder = ROOT / code
            folder.mkdir(mode=0o700)
            pilot(
                folder,
                tokenizer,
                model,
                cfg,
                train,
                dev,
                prepared["training_audit"][code],
                spec,
                device,
            )
            reports[code] = replay(folder, dev[1], spec)
        del model
        print(code, action, "verified", flush=True)
    if action == "smoke":
        summary = {"spec": spec, "gpu": gpu, "passed": reports}
        write_json(ROOT / "smoke.json", summary)
    else:
        summary = {"spec": spec, "gpu": gpu, "sha256": digest(reports)}
        write_json(ROOT / "completed.json", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "smoke", "pilot", "replay"))
    print(json.dumps(run(parser.parse_args().action), indent=2))
