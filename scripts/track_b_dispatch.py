"""Dispatch the approved development search on two dedicated GPUs."""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic

from sentbench.artifacts import digest, write_json
from sentbench.training import pilots
from sentbench.training.search import ROOT, matrix, plan, readiness

APPROVAL = "ea0130bef78c4377226d241cbac161781006acc686e79318d407cfdd8d453ee6"
HOURS = 3.8
DISPATCH = ROOT / "dispatch"


def worker(index, queue, deadline, stop):
    env = dict(
        os.environ,
        CUDA_VISIBLE_DEVICES=str(index),
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        OMP_NUM_THREADS="2",
    )
    for name in queue:
        if stop.is_set():
            return
        start = monotonic()
        remaining = deadline - start
        if remaining <= 0:
            stop.set()
            raise TimeoutError("GPU allowance exhausted")
        print(index, name, "started", flush=True)
        try:
            with (DISPATCH / f"{name}.log").open("x") as log:
                subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "sentbench.training.search",
                        "trial",
                        name,
                        "--approved-budget",
                        APPROVAL,
                        "--hours",
                        str(HOURS),
                    ],
                    env=env,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=remaining,
                    check=True,
                )
            folder = ROOT / "trials" / name
            report = json.loads((folder / "report.json").read_bytes())
            if (
                digest(report) != json.loads((folder / "completed.json").read_bytes())
                or report["identity"] != {"trial": name, "budget": APPROVAL}
                or report["gpu"]["index"] != str(index)
                or len(report["history"]) != 5
            ):
                raise ValueError(f"{name}: failed completion check")
        except BaseException:
            stop.set()
            raise
        finally:
            elapsed = monotonic() - start
            write_json(DISPATCH / f"{name}.json", {"gpu": index, "seconds": elapsed})
        print(index, name, "verified", round(elapsed, 2), flush=True)


def main():
    os.umask(0o077)
    cfg = plan()
    checks, budget = readiness(cfg)
    runtime = pilots.runtime()
    queues = budget["queues"]
    if (
        digest(budget) != APPROVAL
        or budget["recommended_hours"] != HOURS
        or len(queues) != 2
        or sorted(n for q in queues for n in q) != sorted(matrix(cfg))
        or any(r["runtime"] != runtime for r in checks.values())
        or (ROOT / "trials").exists()
        or (ROOT / "selection.json").exists()
    ):
        raise ValueError("Require the verified, unspent 21-trial search")
    pilots.supervision(cfg["freeze"])
    DISPATCH.mkdir(mode=0o700)
    write_json(DISPATCH / "approval.json", {"budget": APPROVAL, "hours": HOURS, "runtime": runtime})
    stop = Event()
    start = monotonic()
    deadline = start + HOURS * 3600 / len(queues) - 10
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(worker, i, q, deadline, stop) for i, q in enumerate(queues)]
        for job in jobs:
            job.result()
    records = [json.loads((DISPATCH / f"{n}.json").read_bytes()) for n in matrix(cfg)]
    write_json(
        DISPATCH / "summary.json",
        {
            "trials": len(records),
            "elapsed_seconds": monotonic() - start,
            "gpu_seconds": sum(r["seconds"] for r in records),
        },
    )


if __name__ == "__main__":
    main()
