from collections import Counter
import runpy
from pathlib import Path

import pytest


HERE=Path(__file__).resolve().parents[2]/"eval/agents/vn_scope4"
m=runpy.run_path(str(HERE/"compare.py"))
load=m["load"]


def test_reproducible_benchmark():
    for name,content in m["run"]().items():
        assert m["read"](HERE/name)==content
    r=load(HERE/"results.json")
    assert r["decision"]=="HOLD"
    assert r["overlap"]["exact_prior_overlap"]==0
    assert r["overlap"]["unique_openings"]==240
    assert r["overlap"]["authors_per_topic"]==3
    assert len(r["gains"])-len(r["losses"])==r["metrics"]["VN4"]["both_final"][0]-r["metrics"]["VN3"]["both_final"][0]
    for name in ("VN3","VN4"):
        assert r["metrics"][name+"_reset"]["both_final"]==[0,240]
        assert r["metrics"][name]["priority_pair"][1]==60


def test_unedited_sheets_and_totals():
    rows=load(HERE/"oracle.json")
    assert Counter(r["family"][0] for r in rows)=={"D":160,"E":160,"F":160}
    assert all(len(r["expected"]) in (3,4,5,6) for r in rows)
    wrong=rows[0]["expected"][-1].copy()
    wrong.update(mode="ANSWER",facts=["DUMMY"])
    with pytest.raises((ValueError,KeyError)):
        m["helpers"]()["E"]["match"](wrong,dict(**wrong,reply=""),load(m["KB"]/"dialogue-kb.json"))


def test_case_report_and_attribution():
    totals=load(HERE/"results.json")
    v=totals["metrics"]
    html=runpy.run_path(str(HERE/"inspect_cases.py"))["render"]()
    assert html.count("<tr><td>")==v["VN4"]["turn"][1] and html.count("<details ")==240
    assert 'href="http' not in html and 'src="http' not in html
    diag=runpy.run_path(str(HERE/"diagnose.py"))["audit"]()
    assert diag==load(HERE/"breakdown.json")
    for name,part in diag.items():
        assert len(part["wrong_attribution"])==v[name]["false_attribution"][0]
        success,denom=v[name]["joint_action"]
        assert sum(part["primary_action_failures"].values())==denom-success
        assert sum(part["metrics"]["priority_"+mode][0] for mode in ("ANSWER","RETRACT"))==success
        assert len(part["failed_priority_pairs"])==60-v[name]["priority_pair"][0]


def test_blind_forms_distinct_complete_and_no_overwrite(tmp_path):
    tools=runpy.run_path(str(HERE/"blind.py"))
    root=tmp_path/"blind"
    n=tools["export"](root)
    assert 480<=n<=960
    assert (root/"rater1.csv").read_bytes()!=(root/"rater2.csv").read_bytes()
    with pytest.raises(ValueError):
        tools["score"](root)
    with pytest.raises(FileExistsError):
        tools["export"](root)
