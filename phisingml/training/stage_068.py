"""Stage the private 068 experiment from the checked 067 runtime."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_067 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"balance.py").read_text()
        expected = json.loads(Path("reports/kaggle-067/sha256.json").read_bytes())["script"]
        assert hashlib.sha256(source.replace("\n","\r\n").encode()).hexdigest()==expected
        prefix,rest = source.split("def run():")
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    data = json.loads(Path("reports/kaggle-068/brands068.json").read_bytes())
    reference = json.loads(Path("reports/kaggle-059/dom059.json").read_bytes())
    for key in ("revision","split","signature","shards"):
        assert data[key]==reference[key]
    extractor = Path("phisingml/datasets/prepare_068.py").read_text()
    assert data["extractor"] in {hashlib.sha256(s.encode()).hexdigest()
                                 for s in (extractor,extractor.replace("\n","\r\n"))}
    for old,new in (("def variant(x,y,train,cal,target,full,base):",
                     "def variant(x,y,train,cal,target,full,base,wh):"),
                    ("(**CB).fit(x[tr],y[tr])","(**CB).fit(x[tr],y[tr],sample_weight=wh)")):
        assert prefix.count(old)==1,old
        prefix = prefix.replace(old,new)
    code = prefix+f"BRAND68 = {data!r}\n"+Path(__file__).with_name("brand_068.py").read_text()
    compile(code,"brand.py","exec")
    meta.update(id="thomastedison/phisinglenai-brand-068",
                title="PhisingLenAI Brand 068",code_file="brand.py")
    meta["dataset_sources"].append("thomastedison/phisinglenai-brands-068")
    out.mkdir()
    (out/"brand.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
