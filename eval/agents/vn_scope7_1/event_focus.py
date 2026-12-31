"""Development follow-up for explicit first-person switches, after the 48 examples."""

import json
import re
import runpy
import sys
from pathlib import Path

GUARD = runpy.run_path(str(Path(__file__).resolve().with_name("event_guard.py")))


def prepare():
    table, rules = GUARD["prepare"]()
    # The reported narrator can say "riêng tôi" too. Permit a speaker
    # switch only at a clause boundary, never inside a continuous quote.
    edge = r"(?:^|(?<=[,;.!])|(?<=\bnhưng)|(?<=\btuy nhiên))\s*"
    transition = r"(?:còn riêng|còn|riêng|về phần|phần) " + rules["speaker"]
    rules["reset_re"] = re.compile(
        edge + r"(?:" + transition + "|" + rules["reset"] + r")\b"
    )
    return table, rules


if __name__ == "__main__":
    registry = prepare()
    sys.addaudithook(GUARD["BASE"]["boundary"])
    for line in sys.stdin.buffer:
        print(json.dumps(GUARD["match"](json.loads(line), registry)), flush=True)
