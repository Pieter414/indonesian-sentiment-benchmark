"""Estimate first-pass effort from the P05a form timer without reporting any votes."""

import hashlib
import json

from sentbench.trial import ROOT, SIZE, read_private
from sentbench.trial_provisional import FOLDER


def workload() -> dict:
    if any(p.is_symlink() for p in (ROOT.parent, ROOT, FOLDER)):
        raise ValueError("Expected private trial directories without symlinks")
    freeze = json.loads(read_private(FOLDER / "freeze.json"))
    raw = read_private(ROOT / "jawaban-P05a-B.json")
    if (
        freeze["trial"] != "P05a"
        or freeze["rule"] != "D18-v1"
        or freeze["items"] != SIZE
        or freeze["reviewer_B_sha256"] != hashlib.sha256(raw).hexdigest()
    ):
        raise ValueError("B's export does not match the D18 trial freeze")
    active_ms = json.loads(raw)["active_ms"]
    if type(active_ms) is not int or active_ms <= 0:
        raise ValueError("No usable P05a active time")
    seconds = active_ms / (1000 * SIZE)
    return {
        "trial_items": SIZE,
        "active_minutes": round(active_ms / 60000, 2),
        "seconds_per_judgment": round(seconds, 2),
        "first_pass_person_hours_per_100_texts": [
            {
                "second_reviewer_time_ratio": ratio,
                "person_hours": round(100 * seconds * (1 + ratio) / 3600, 2),
            }
            for ratio in (0.75, 1.0, 1.5)
        ],
    }


if __name__ == "__main__":
    print(json.dumps(workload(), indent=2))
