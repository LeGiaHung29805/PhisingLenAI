"""Freeze the reviewed 094 code and add aggregate diagnostics after its guards."""

import ast
import csv
import json
import re
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from .history_082 import read
from .stage_087 import pinned
from .stage_094 import build as prior

SPEC95 = "f731dd44b1a4d2ff8096221c09f7fb1fbe449547"
ARMS95 = ("OOO", "FREE1", "FREE2", "FREE3")


def role_hashes():
    root = Path("reports/kaggle-094")
    raw = (root / "roles.csv").read_bytes()
    assert sha256(raw).hexdigest() == read(root / "sha256.json")["files"]["roles.csv"]
    return {
        (int(r["seed"]), int(r["fold"]), r["arm"], r["role"]): r["order_sha"]
        for r in csv.DictReader(raw.decode().splitlines())
        if r["arm"] in ARMS95
    }


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def build(out, commit):
    assert __debug__ and re.fullmatch("[a-f0-9]{40}", commit)
    ref = pinned("094", "config094.json")
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "source"
        prior(path, ref["commit"])
        raw = (path / "train.py").read_bytes()
        meta = read(path / "kernel-metadata.json")
    assert sha256(raw).hexdigest() == read(Path("reports/kaggle-094/sha256.json"))["script_lf"]
    src = raw.decode()
    orders = role_hashes()
    assert len(orders) == 400
    # The 094 sampler computes common slots using all eight label/URL counts
    # independently of MASKS94. Only execute its FREE donor assignment.
    start = src.index("MASKS94 =")
    end = src.index("CELLS94 =", start)
    additions = Path(__file__).with_name("recall_095.py").read_text(encoding="utf-8")
    src = (
        src[:start]
        + additions
        + "\n"
        + f"ORDERS95 = {orders!r}\n"
        + """
MASKS94 = {"FREE":0}
ARM94 = ["OOO","FREE1","FREE2","FREE3"]
PAIRS94 = [("FREE","OOO")]
MOMENTS95 = defaultdict(lambda:defaultdict(int))
"""
        + src[end:]
    )
    src = replace_once(src, ref["commit"], commit)
    src = replace_once(src, ref["spec"], SPEC95)
    src = replace_once(src, 'run="094"', 'run="095"')
    src = replace_once(src, 'Path("config094.json")', 'Path("config095.json")')
    src = replace_once(src, 'print("DONE 094"', 'print("DONE 095"')
    src = replace_once(
        src,
        '            out["roles"].append(',
        """            assert membership93(ix)==ORDERS95[seed,k,arm,role]
            out["roles"].append(""",
    )
    src = replace_once(
        src,
        "        tf.unlink()",
        """        if arm=="OOO":
            snapshot=(st,sh,cuts)
        else:
            largest_id=np.bincount(g[late & np.isfinite(x[:,0])]).argmax()
            for label,ix,base_scores,trial_scores in (
                ("held",held,snapshot[1],sh),("tune",tune,snapshot[0],st)):
                tally95(out["transitions"],MOMENTS95,seed,k,int(arm[-1]),label,y[ix],core[ix],
                        g[ix]==largest_id,base_scores,trial_scores,snapshot[2],cuts)
        tf.unlink()""",
    )
    src = replace_once(
        src,
        "    root_file.unlink()",
        """    root_file.unlink()
    out["moments"]=finish95(MOMENTS95)
    deltas["B3_minus_W50","FREE","OOO"]=[
        b-w for b,w in zip(deltas["B3","FREE","OOO"],deltas["W50","FREE","OOO"],strict=True)]""",
    )
    src = replace_once(
        src,
        'len(seals) == 975 and len(out["folds"]) == 1950 and len(out["history"]) == 325',
        'len(seals) == 300 and len(out["folds"]) == 600 and len(out["history"]) == 100',
    )
    compile(src, "train.py", "exec")
    assert not any(isinstance(n, ast.ImportFrom) and n.level for n in ast.walk(ast.parse(src)))
    meta.update(id="thomastedison/phisinglenai-w50-recall-095", title="PhisingLenAI W50 Recall 095")
    assert meta["is_private"] and not (
        meta["enable_internet"] or meta["enable_gpu"] or meta["kernel_sources"]
    )
    assert len(meta["dataset_sources"]) == 7
    out.mkdir()
    (out / "train.py").write_bytes(src.encode())
    (out / "kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2])
