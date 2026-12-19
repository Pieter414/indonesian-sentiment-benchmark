import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "remote.sh"


@pytest.fixture
def remote(tmp_path):
    # Execute the SSH payload in a disposable checkout without contacting a server.
    checkout = tmp_path / "nlp"
    checkout.mkdir()
    (checkout / "pyproject.toml").touch()
    ssh = tmp_path / "ssh"
    ssh.write_text('#!/bin/bash\n[[ ${@: -2:1} == test-host ]] || exit 99\nexec bash -c "${!#}"\n')
    ssh.chmod(0o700)
    env = {
        **os.environ,
        "HOME": str(tmp_path),
        "TMUX_TMPDIR": str(tmp_path),
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
    }
    subprocess.run(["git", "init", "-q", checkout], env=env, check=True)
    subprocess.run(
        ["git", "config", "--local", "sentbench.sshHost", "test-host"],
        env=env,
        cwd=checkout,
        check=True,
    )

    def invoke(*args):
        return subprocess.run(
            ["bash", SCRIPT, *args],
            check=False,
            cwd=checkout,
            env=env,
            capture_output=True,
            text=True,
        )

    return invoke


def test_remote_command_preserves_arguments_and_status(remote):
    args = ["two words", "$(exit 7)", "'", "", "a\nb", "*"]
    result = remote("run", "printf", "<%s>", *args)
    assert result.returncode == 0
    assert result.stdout == "".join(f"<{arg}>" for arg in args)
    assert remote("run", "bash", "-c", "exit 17").returncode == 17


def test_remote_stops_outside_checkout(remote, tmp_path):
    (tmp_path / "nlp" / "pyproject.toml").unlink()
    assert remote("run", "true").returncode != 0


def test_remote_job_preserves_previous_run(remote, tmp_path):
    assert remote("start", "../outside", "true").returncode == 2
    job = tmp_path / "nlp" / "private" / "remote" / "prior"
    job.mkdir(parents=True)
    (job / "exit").write_text("17\n")
    (job / "output.log").write_text("private output")
    assert remote("start", "prior", "true").returncode != 0
    result = remote("job", "prior")
    assert result.returncode == 17
    assert result.stdout == "prior exited 17\n"
    assert not result.stderr
