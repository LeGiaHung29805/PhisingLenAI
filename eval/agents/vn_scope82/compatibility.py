"""Re-run legacy test contracts against the new agent in disposable copies.

No network. Replace the two VN8 index stubs with a fake verified VN8.1
index only where the original test intentionally simulates provider replies.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def adapt(code, old, new):
    if code.count(old) != 1:
        raise RuntimeError("unexpected legacy fixture")
    return code.replace(old, new)


def main():
    prefix = "from phisinglenai.agents."
    candidate = prefix + "vn_scope82 import Agent"
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("revision_scope", "vn_scope8", "vn_scope81"):
            filename = f"test_{name}.py"
            code = (ROOT / "tests/unit" / filename).read_text(encoding="utf8")
            if name == "revision_scope":
                code = adapt(
                    code,
                    prefix + "revision_scope import ScopedProposal",
                    candidate + " as ScopedProposal",
                )
            elif name == "vn_scope81":
                code = adapt(code, prefix + "vn_scope81 import Agent", candidate)
            else:
                code = adapt(
                    code,
                    prefix + "vn_scope8 import Agent, Query, ReviewIndex, gemini",
                    prefix
                    + "vn_scope8 import Query, ReviewIndex, gemini\n"
                    + candidate
                    + "\n"
                    + prefix
                    + "vn_scope81.evidence import Index",
                )
                code = adapt(
                    code,
                    "return ReviewIndex()",
                    "idx=Index()\n    idx.verified.update(idx.sources)\n    return idx",
                )
                code = adapt(
                    code,
                    "    idx = ReviewIndex()\n    a = agent(idx, OPEN, JOB[1])",
                    "    idx = Index()\n    idx.verified.update(idx.sources)\n    a = agent(idx, OPEN, JOB[1])",
                )
            (Path(tmp) / filename).write_text(code, encoding="utf8")
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", tmp],
            cwd=ROOT,
            env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
            check=True,
        )


if __name__ == "__main__":
    main()
