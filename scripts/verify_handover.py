"""Reject an incomplete M12 run, including missing positive API coverage."""

import json
import sys
from pathlib import Path

from tests.api.test_handover_contract import DECLARED, DEFERRED
from tests.integration.test_handover import CASES


def verify(directory):
    def read(name):
        return json.loads((directory / name).read_bytes())

    def operation(pair):
        method, path = pair
        return method.upper() + " " + path

    rows = read("http-matrix.json")
    positive = {
        k for k, v in rows.items() if any(200 <= int(code) < 300 and n > 0 for code, n in v.items())
    }
    required = {operation(pair) for pair in DECLARED - set(DEFERRED)}
    if set(rows) != {operation(pair) for pair in DECLARED} or positive != required:
        raise ValueError("M12 endpoint matrix incomplete or deferred scope changed")
    if {f.stem for f in (directory / "scenarios").glob("*.json")} != set(CASES):
        raise ValueError("M12 scenario set mismatch")
    for name in CASES:
        case = read(f"scenarios/{name}.json")
        if (
            case["case"] != name
            or case["http"] != (503 if name == "no-model" else 200)
            or case["sends"] != int(name in {"delete-budget", "timeout"})
        ):
            raise ValueError("M12 unexpected scenario receipt")
    triage = read("triage.json")
    if [triage[k] for k in ("correct", "rejected", "audited", "extra_sends")] != [20, 20, 40, 0]:
        raise ValueError("M12 scoped triage incomplete")
    trace = read("trace-window.json")
    if (
        trace["distinct"] != 2000
        or not trace["partial"]
        or trace["exact_outside_cap"] != 1
        or trace["refreshed"] != 2002
    ):
        raise ValueError("M12 trace window incomplete")
    return dict(
        positive=len(positive),
        declared=len(DECLARED),
        scenarios=len(CASES),
        deferred={operation(pair): task for pair, task in DEFERRED.items()},
    )


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1])), indent=2))
