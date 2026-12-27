from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree

from phisingml.training.gate_092 import OUT, read, readcsv, forest, validate_files


def test_development_only_gate():
    assert validate_files(OUT) == 5
    manifest = read(OUT/"manifest.json")
    assert not any(manifest[k] for k in ("test","confirmation","fits"))
    for n in range(82,92):
        pin = Path(f"reports/kaggle-{n:03}/sha256.json")
        assert sha256(pin.read_bytes()).hexdigest() == manifest["audits"][str(n)]
    rows = readcsv(OUT,"routes")
    assert {r["route"] for r in rows} == {"B1","B1-VN","B3","W50"}
    assert all(r["g2"]=="open" and r["promote"]==r["test_open"]=="no" and
               not r["independent_recall"] and not r["independent_fpr"] for r in rows)
    chart = forest(readcsv(OUT,"arms"))
    assert chart == (OUT/"contrasts.svg").read_bytes()
    assert ElementTree.fromstring(chart).tag.endswith("svg")
