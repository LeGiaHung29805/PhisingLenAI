"""Package the existing international B1 and train-only 040 hostname protocol."""
import csv
import inspect
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .scale_011 import margins
from .stage_040 import build as previous
from .stage_060 import pinned


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        code = (base/"audit.py").read_text().split("def main():")[0]
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    code = code[:code.index("def threshold(")]+code[code.index("def metrics("):]
    code = code[:code.index("    limits = {s:threshold")]+'''    cut = CUTS[tag["mode"],tag["fold"]]
    limits = {tag["mode"]:cut}
'''+code[code.index("    p = model.predict_proba(margins(valid))"):]
    code = code.replace('pd.read_parquet(verified("vn005.parquet",PILOT["vn005.parquet"]))',
                        'pd.read_parquet(verified("vn005.parquet",PILOT["vn005.parquet"]),columns=["split"])')
    code = code.replace("    v = df.iloc[ix]",'''    v = pd.read_parquet(verified("vn005.parquet",PILOT["vn005.parquet"]),filters=[("split","=","train")])''')
    path = Path("reports/kaggle-040/splits.csv")
    cuts = {(r["mode"],int(r["fold"])):float(r["cut"]) for r in csv.DictReader(path.read_text().splitlines()) if r["mode"]!="both"}
    assert len(cuts)==10
    baseline = json.loads(Path("docs/specs/training/003-b1-b3-lock/baseline-b1.json").read_bytes())
    cfg = json.loads(Path("reports/kaggle-022/hyperparameters.json").read_bytes())
    assert cfg["bundle_sha256"]==baseline["sha256"] and baseline["policy_sha"]==cfg["normalization"]["policy_sha"]
    ext = json.loads(Path("reports/audit-017.json").read_bytes())
    contract = dict(CUTS=cuts,CUT_SHA=pinned(path),B1=baseline,EXT=ext["hashes"],PATCH=cfg["normalization"]["hashes"],
                    HOST_SPLIT=json.loads(Path("reports/kaggle-040/hyperparameters.json").read_bytes())["split_hash"])
    code += "\n"+"\n".join(f"{k} = {v!r}" for k,v in contract.items())+"\n"+inspect.getsource(margins)
    code += Path(__file__).with_name("transfer_066.py").read_text()
    compile(code,"transfer.py","exec")
    meta.update(id="thomastedison/phisinglenai-url-transfer-066",title="PhisingLenAI URL Transfer 066",
                code_file="transfer.py")
    meta["dataset_sources"].append("thomastedison/phisinglenai-external-017")
    meta["kernel_sources"].append(baseline["kernel"])
    out.mkdir(exist_ok=False)
    (out/"transfer.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
