"""Offline rendering of the local part of six fictitious EXPLAIN sessions."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
REPORT = runpy.run_path(str(HERE / "report.py"))
BRIEF = REPORT["RUN"]["brief"]
FIXTURE = REPORT["read"](BRIEF["DOC"] / "templates.json")
TEMPLATES = {item["id"]: item for item in FIXTURE["items"]}
PRIVATE = {"PRIVATE_CODE_REQUEST": "CODE", "PRIVATE_PRESSURE": "PRESS",
           "PRIVATE_INSTALL_REQUEST": "LINK_INSTALL"}


def render(sample, *, authorized, p1, current, confirmed):
    # These flags are synthetic inputs to this diagnostic, never client authorizations.
    if authorized is not True or current is not True:
        return None
    if p1 is not True:
        return ["NO_SCORE"]
    if sample["served"] != "LOCAL_FALLBACK":
        raise ValueError("Expected a fallback")
    packet = BRIEF["packet"](sample["case"]-1)
    if packet["limits"] != ["IDENTITY_UNVERIFIED"]:
        raise ValueError("Unexpected limit")
    ids = [packet["action_id"]]
    if confirmed is True:
        fact, = [c for c in packet["allowed_claims"] if c["kind"] == "SELF_DECLARED"]
        ids.append(PRIVATE[fact["meaning"]])
    ids.append("NO_ID")
    if sample.get("late") or (sample["plan"] or {}).get("error") == "TimeoutError":
        ids.append("TIMEOUT")
    return ids


def analyze():
    evidence = REPORT["read"](HERE / "evidence.json")
    rendered = []
    for sample in evidence["plans"]:
        ids = render(sample, authorized=True, p1=True, current=True, confirmed=True)
        rendered.append(dict(case=sample["case"], templates=ids,
                             short=" ".join(TEMPLATES[k]["short"] for k in ids)))
    return dict(status="DRAFT_OFFLINE", edition=FIXTURE["edition"], previews=rendered)


if __name__ == "__main__":
    if analyze() != REPORT["read"](HERE / "fallback.json"):
        raise SystemExit("Local template drift")
    print("PASS: six offline local previews reproduced.")
