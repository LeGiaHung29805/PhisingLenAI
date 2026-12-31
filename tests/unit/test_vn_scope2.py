from pathlib import Path
import csv
import json
import runpy
import subprocess
import sys

import pytest

HERE = Path(__file__).resolve().parents[2]/"eval/agents/vn_scope2"


def test_locked_and_reviewed_reports():
    m = runpy.run_path(str(HERE/"compare.py"))
    for key,value in m["run"]().items():
        assert m["read"](HERE/key)==value
    assert runpy.run_path(str(HERE/"review.py"))["run"]()==m["load"](HERE/"sensitivity.json")


def test_cues_and_separate_regressions():
    m = runpy.run_path(str(HERE/"agent.py"))
    for group in m["env"]["data"]["groups"].values():
        for code in group["states"]:
            for cue in m["policy"]["cues"][code]:
                assert code in m["Agent"]().step(group["topic"][0]+" "+cue)["facts"]
    patch = runpy.run_path(str(HERE/"next_candidate.py"))
    assert patch["replay"]()[0]["turn"]==[888,888]
    dev=runpy.run_path(str(HERE.parent/"vn_scope/development.py"))
    for candidate in [m["Agent"],patch["Candidate"]]:
        dev["predict"].__globals__["scope"]=candidate
        assert dev["rerun"]()["both_final"]==[72,72]
        assert dev["previous"]()["both_final"]==[239,240]


@pytest.mark.parametrize("entry", ["vn_scope/scope.py","vn_scope2/agent.py"])
@pytest.mark.parametrize("probe", ["open('oracle.json')","socket.socket()","subprocess.Popen([])"])
def test_offline(entry, probe):
    code = "import runpy,socket,subprocess;runpy.run_path("+repr(str(HERE.parent/entry))+",run_name='__main__');"+probe
    result = subprocess.run([sys.executable,"-I","-S","-c",code],input="null\n",text=True,
                            capture_output=True,timeout=15)
    assert result.returncode and "offline boundary" in result.stderr


def test_forms_exclude_answers_and_require_complete_review(tmp_path):
    mod = runpy.run_path(str(HERE/"annotations.py"))
    mod["export"](tmp_path/"forms")
    with (tmp_path/"forms/a.csv").open(encoding="utf-8-sig",newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows)==888 and all(not row["action"] and not row["required_codes"] for row in rows)
    with pytest.raises(ValueError):
        mod["read"](tmp_path/"forms/a.csv")
    binary = {"a":("ASK",),"b":("BLOCK",)}
    assert mod["agreement"](binary,binary)["action_kappa"]==1
    constant = {"a":("ASK",)}
    assert mod["agreement"](constant,constant)["action_kappa"] is None


def test_guard_diagnostics():
    result = runpy.run_path(str(HERE/"guard_probes.py"))["run"]()
    assert result==json.loads((HERE/"controls.json").read_text())
    assert result["clean_runs"]==180 and set(result["passed"].values())=={36}
