"""Rebuild 071 unchanged, then inspect held errors with audit-only sidecars."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_071 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        code = (base/"html_scale.py").read_text()
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    expected = json.loads(Path("reports/kaggle-071/sha256.json").read_bytes())["script"]
    assert hashlib.sha256(code.replace("\n","\r\n").encode()).hexdigest()==expected
    brand = json.loads(Path("reports/kaggle-068/brands068.json").read_bytes())
    audit = Path(__file__).with_name("audit_072.py").read_text()
    for old,new in [
        ("def run():",f"BRAND68 = {brand!r}\n"+audit+"\n\ndef run():"),
        ('spec="deefe02"','spec="ea56cc4",replay="071"'),
        ("    for seed in SEEDS[1:]:","    decisions,gaps = [],[]\n    for seed in SEEDS[1:]:"),
        ("        seen = np.zeros(len(y),int)","        gap = np.full(len(y),np.nan)\n        seen = np.zeros(len(y),int)"),
        ("                routes = list(fixed",'''                if level=="50000":
                    gap[held] = cuts["W50"]-.5*(p+q)
                routes = list(fixed'''),
        ("        assert (seen==1).all()",'''        assert (seen==1).all()
        decisions.append([predictions[key] for key in (("pilot","B1"),("50000","B3"),("50000","W50"),("full","W50"))])
        gaps.append(gap)'''),
        ("    cfg.update(seconds=",'''    audit72(y,merged,a,abc,full,decisions,gaps)
    cfg.update(seconds=''')]:
        head,body = code.split("def run():")
        if old=="def run():":
            code = head+new+body
        else:
            assert body.count(old)==1,old
            code = head+"def run():"+body.replace(old,new)
    compile(code,"audit.py","exec")
    meta.update(id="thomastedison/phisinglenai-https-misses-072",
                title="PhisingLenAI HTTPS Misses 072",code_file="audit.py")
    meta["dataset_sources"].extend(["thomastedison/phisinglenai-dom-059","thomastedison/phisinglenai-brands-068"])
    out.mkdir()
    (out/"audit.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
