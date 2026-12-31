"""Run only the 33 historical abstentions on the isolated local stack."""

import json
import subprocess

import job_replay
import stack


def run():
    if not stack.ISOLATED or stack.gemini_active() or not stack.status():
        raise SystemExit("Expected a ready, isolated offline stack")
    if stack.read("api-profile.json").get("build") != stack.build_id():
        raise SystemExit("Restart the isolated workers with the current build")
    missed = []
    result = job_replay.evaluate(missed)
    if len(missed) != 33 or result["scores"]["previous"]["total"]["no_proposal"] != 33:
        raise ValueError("Unexpected baseline")
    ledger = stack.ledger()
    subprocess.run(
        ["node", stack.HERE / "probe.mjs"],
        cwd=stack.HERE,
        env=stack.env(PLA_FINANCIAL_CASES="1"),
        check=True,
        input=json.dumps(missed, ensure_ascii=False).encode("utf8"),
    )
    data = stack.read("financial-cases.json")
    if ledger != stack.ledger() or data["networkLeaks"] or data["financialRegression"]["matched"] != 33:
        raise ValueError("Unexpected dispatch or incomplete replay")
    stack.write("financial-cases.json", {**data, "extra_sends": 0, "build": stack.build_id()})


if __name__ == "__main__":
    run()
