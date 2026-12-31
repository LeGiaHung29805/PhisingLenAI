"""The VN6–7 replay moved one reducer. Preserve all pre-integration pins."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def test_only_reducer_location_changed():
    old = "src/phisinglenai/agents/context_revision.py"
    new = "src/phisinglenai/agents/revision_reducer.py"
    caller = "eval/agents/vn_scope6/agent.py"
    source = (ROOT / caller).read_text(encoding="utf-8")
    assert source.count(new) == 1
    pins = {}
    for scope in ("6", "6_1", "7", "7_1"):
        file = ROOT / f"eval/agents/vn_scope{scope}/freeze.json"
        original = file.with_name("freeze.original.json").read_text(encoding="utf-8")
        previous = json.loads(original)
        assert previous[old] == digest((ROOT / new).read_text(encoding="utf-8"))
        assert previous[caller] == digest(source.replace(new, old))
        expected = previous.copy()
        expected[new] = expected.pop(old)
        expected[caller] = digest(source)
        for path, (before, after) in pins.items():
            if path in expected:
                assert expected[path] == before
                expected[path] = after
        integrated = file.read_text(encoding="utf-8")
        assert json.loads(integrated) == expected
        pins[file.relative_to(ROOT).as_posix()] = digest(original), digest(integrated)
