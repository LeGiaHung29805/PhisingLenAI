"""Stage an offline ablation from the exact reviewed 083 implementation."""
import ast
import csv
from hashlib import sha256
import inspect
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from phisingml.datasets.prepare_059 import signature
from phisingml.datasets.prepare_087 import bind87
from . import stage_083
from .history_082 import read
from .stage_087 import pinned


def build(out, commit, run="088"):
    assert __debug__ and re.fullmatch("[a-f0-9]{40}",commit)
    recipe = read(Path(__file__).with_name(f"arms_{run}.json"))
    assert recipe["run"] == run and list(recipe["arms"])[0] == "base" and recipe["arms"]["base"] == []
    assert all(re.fullmatch("[a-z][a-z0-9_]+",key) for key in recipe["arms"])
    previous = pinned("083","config083.json")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)/"job"
        stage_083.build(root, previous["commit"])
        src = (root/"train.py").read_bytes()
        meta = read(root/"kernel-metadata.json")
    proof = read(Path("reports/kaggle-083/sha256.json"))
    assert sha256(src).hexdigest() == proof["script_lf"]
    counts = {}
    prior = Path("reports/kaggle-083/metrics.csv").read_bytes()
    assert sha256(prior).hexdigest() == proof["files"]["metrics.csv"]
    for row in csv.DictReader(prior.decode().splitlines()):
        route = row["route"]
        if row["subset"] == ("html" if route=="B3" else "all"):
            counts[int(row["seed"]),route] = [int(row[k]) for k in ("tp","fp","tn","fn")]
    assert len(counts) == 15
    docs = dict(DOM=pinned("059","dom059.json"),BRANDS=pinned("068","brands068.json"),
                CTX=pinned("073","context073.json"),AXES=pinned("077","config077.json")["axes"],
                FIELDS=pinned("087","fields087.json"))
    for doc in docs.values():
        for key in ("revision","signature","split"):
            assert doc[key] == docs["FIELDS"][key]
    scope = dict(**docs, RUN=run, SPEC=recipe["spec"], ARMS=recipe["arms"], PRIOR_COUNTS=counts)
    code = src.decode().split("    core = cells(a)[0]")[0]
    assert code.endswith("    root = joblib.load(root_path)\n")
    code = code.replace(previous["commit"],commit).replace('spec="d97da99"','spec=SPEC')
    code = code.replace("    tr, num, labels, cfg[", "    prepared = measures88(full,x,orig)\n    tr, num, labels, cfg[")
    code += "    run_arms88(cfg,start,y,orig,full,text,a,x,ids,g,splits,root,root_path,out,prepared)\n"
    code += "\n".join(f"{k}={v!r}" for k,v in scope.items())+"\n"
    code += inspect.getsource(signature)+"\n"+inspect.getsource(bind87)+"\n"
    code += Path(__file__).with_name("matrix_088.py").read_text(encoding="utf-8")
    if run in {"089","090","091"}:
        extra = """
    brand_hits = (base[:,52:56]>0).any(axis=1) | (base[:,61]>0)
    masks["no_dictionary_hit"] = full & ~brand_hits
    masks["dictionary_hit"] = full & brand_hits
"""
        code = code.replace("    return features, masks", extra+"    return features, masks")
        # The URL model and rows are invariant across arms. Cache only uncalibrated
        # margins, after the first authorized access to the role, within this process.
        original = "        return margins(root, text[ix], a[ix])"
        assert code.count(original) == 1
        code = code.replace(original, """        memo_key = (seed, k, hash70(ix))
        if memo_key not in RAW_CACHE:
            RAW_CACHE[memo_key] = margins(root, text[ix], a[ix])
        return RAW_CACHE[memo_key].copy()""")
        code += "\nRAW_CACHE = {}\n"
    if run=="091":
        chronological = recipe["forward_extra"]
        assert not set(chronological).intersection(recipe["arms"])
        code += "\nFORWARD_ONLY = "+repr(chronological)+"\n"
        temporal = Path(__file__).with_name("forward_091.py").read_text(encoding="utf-8")
        code += "\n"+temporal+"\n"
        code = code.replace("    root_path.unlink()", "    timeline91(y,g,full,ids,x,features)\n    root_path.unlink()")
        code = code.replace("cfg.update(seconds=time.monotonic()-start, pins=",
                            "cfg.update(forward_fits=5*(len(ARMS)+len(FORWARD_ONLY)), seconds=time.monotonic()-start, pins=")
    code += "\nwith threadpool_limits(limits=2):\n    run83()\n"
    compile(code,"train.py","exec")
    assert all(n.name != "run_arms88" or len(n.args.args)==15 for n in ast.parse(code).body if isinstance(n,ast.FunctionDef))
    meta.update(id="thomastedison/phisinglenai-"+recipe["slug"]+"-"+run,
                title="PhisingLenAI "+recipe["slug"].replace("-"," ").title()+" "+run)
    meta["dataset_sources"].extend("thomastedison/phisinglenai-"+s for s in
            ("fields-087","dom-059","brands-068","context-073","axes-066"))
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    out.mkdir()
    (out/"train.py").write_bytes(code.encode("utf-8"))
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
