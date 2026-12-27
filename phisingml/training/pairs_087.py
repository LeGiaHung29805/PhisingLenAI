"""Compare measurements on identical snapshots. Presence means strictly positive."""
import ast
import inspect
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from . import links_062, stage_087, study_055
from .history_082 import read


def compare87(fields, ids, historical, names, groups):
    assert fields.shape == (len(groups), len(ids)) and historical.shape == (len(groups),len(names))
    assert np.isfinite(fields).all() and np.isfinite(historical).all()
    assert len(set(names)) == len(names)
    for j, fid in enumerate(ids):
        left = fields[:, j]
        for i, name in enumerate(names):
            right = historical[:, i]
            a, b = left > 0, right > 0
            row = dict(fid=fid, reference=name, n=len(a), equal=int((left == right).sum()),
                       both=int((a & b).sum()), neither=int((~a & ~b).sum()))
            for key, selected in (("only_f",a & ~b),("only_old",b & ~a)):
                _, counts = np.unique(groups[selected], return_counts=True)
                row[key] = int(selected.sum())
                row[key+"_groups"] = int(len(counts))
                row[key+"_max"] = int(counts.max(initial=0))
            yield row


def pairs87(data, base, full, groups):
    dom = np.load(checked87("dom059.npz", DOM["sha256"]), allow_pickle=False)["values"]
    brands = np.load(checked87("brands068.npy", BRANDS["sha256"]), allow_pickle=False)
    ctx = np.load(checked87("context073.npy", CTX["sha256"]), allow_pickle=False)
    assert dom.shape == ctx.shape == (10889,21) and brands.shape == (10889,2)
    assert np.isnan(dom[~full]).all() and np.isnan(ctx[~full]).all() and (brands[~full] == -1).all()
    assert brands[full].sum(0).tolist() == BRANDS["counts"] and np.isin(brands[full],[0,1]).all()
    assert (ctx[full] > 0).sum(0).tolist() == CTX["counts"]
    assert all(doc["signature"] == INFO["signature"] for doc in (DOM,BRANDS,CTX))
    extra = interactions(base[full])
    x = np.column_stack([base[full], *[extra[key] for key in ABC], encode(dom,full)[full],
                         brands[full], ctx[full]])
    names = [f"B{i}" for i in range(62)]
    for tag, variables in (("055",sum(ABC.values(),())),("059",DOM["names"]),("062",BINS_EXTRA),
                           ("068",BRANDS["names"]),("073",sum(CTX["blocks"].values(),[]))):
        names.extend(tag+"."+v for v in variables)
    assert x.shape == (10787,118)
    ids = INFO["ids"]
    v = data[full]
    g = groups[full]
    assert len(np.unique(g)) == 8232
    rows = list(compare87(v,ids,x,names,g))
    assert len(rows) == 7906
    # Extra diagnostics within the experimental block.
    rows.extend(compare87(v[:,[ids.index(69)]],[69],v[:,[ids.index(70)]],["F70"],g))
    pd.DataFrame(rows).to_csv("pairs.csv",index=False)
    print("PAIRS", len(rows), x.shape, "groups", len(np.unique(g)), "fit=0", flush=True)


def build(out, commit):
    stage_087.build(out, commit)
    script = out/"audit.py"
    metadata = out/"kernel-metadata.json"
    info = read(Path("reports/kaggle-087/fields087.json"))
    refs = dict(DOM=stage_087.pinned("059","dom059.json"), BRANDS=stage_087.pinned("068","brands068.json"),
                CTX=stage_087.pinned("073","context073.json"))
    for doc in refs.values():
        for key in ("revision","split","signature","shards"):
            assert doc[key] == info[key]
    refs.update(BINS=links_062.BINS, BINS_EXTRA=links_062.EXTRA, ABC=study_055.FEATURES)
    header = "\n".join(f"{k}={v!r}" for k,v in refs.items())
    funcs = (study_055.interactions, links_062.encode, compare87, pairs87)
    header += "\n"+"\n".join(inspect.getsource(f) for f in funcs)
    code = script.read_text(encoding="utf-8")
    assert code.count("def run87():") == code.count("    ids = INFO") == 1
    code = code.replace("def run87():", header+"\ndef run87():")
    code = code.replace("    masks = dict(all=", "    pairs87(data, base, full, g)\n    masks = dict(all=")
    compile(code,"audit.py","exec")
    assert not any(isinstance(n,ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(code)))
    meta = read(metadata)
    meta.update(id="thomastedison/phisinglenai-feature-pairs-087",title="PhisingLenAI Feature Pairs 087")
    meta["dataset_sources"].extend("thomastedison/phisinglenai-"+s for s in ("dom-059","brands-068","context-073"))
    script.write_bytes(code.encode("utf-8"))
    metadata.write_text(json.dumps(meta),encoding="utf-8")


if __name__ == "__main__":
    build(Path(sys.argv[1]),sys.argv[2])
