"""Assignment quotas only. Never synthesize prompts or labels from these rows."""

import csv
import io
from itertools import product

from .contract import STYLE

STRATA = ("edit_drop", "speaker", "transaction", "uncertainty")
ENTRY = ("read", "confirmed")


def rows():
    for topic, voice, stratum, slot, entry in product(
        ("JOB", "INVEST", "RECOVERY"), STYLE, STRATA, (0, 1), ENTRY
    ):
        yield {
            "allocation": f"{topic}-{voice}-{STRATA.index(stratum) + 1}-{slot}-{entry[0]}",
            "topic": topic,
            "style": STYLE[voice],
            "contrast": stratum,
            "target_slot": slot,
            "entry": entry,
        }


def design():
    stream = io.StringIO(newline="")
    records = list(rows())
    writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return stream.getvalue()


if __name__ == "__main__":
    print(design(), end="")
