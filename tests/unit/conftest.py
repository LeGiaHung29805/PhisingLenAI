"""Portable subprocess probes for the checksum-locked VN-SCOPE tests."""

import subprocess
import sys

import pytest


@pytest.fixture(autouse=True)
def portable_offline_probe(request, monkeypatch):
    # The archived tests use Popen([]). POSIX rejects empty argv before
    # emitting the audit event. Keep the frozen files and their hashes intact.
    if not request.node.path.name.startswith("test_vn") or request.node.originalname not in {
        "test_boundary", "test_offline", "test_sandbox", "test_sandbox_injection_and_pilot"
    }:
        return

    run = subprocess.run
    empty = "subprocess.Popen([])"

    def run_probe(args, **kwargs):
        if (
            len(args) == 5
            and args[:4] == [sys.executable, "-I", "-S", "-c"]
            and args[4].endswith(";" + empty)
        ):
            # Exercise a real, harmless command on both platforms. Require the
            # specific rejection, not an unrelated import or argument error.
            code = args[4].removesuffix(empty) + "import sys;subprocess.Popen([sys.executable,'-I','-S','-c','pass'])"
            result = run([*args[:4], code], **kwargs)
            assert "offline boundary: subprocess.Popen" in result.stderr, result.stderr
            return result
        return run(args, **kwargs)

    monkeypatch.setattr(subprocess, "run", run_probe)
