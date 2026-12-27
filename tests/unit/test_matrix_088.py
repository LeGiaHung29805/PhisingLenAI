from pathlib import Path
import builtins
import json
import symtable

import numpy as np
import pytest

from phisingml.training.matrix_088 import boot88, changes88
from phisingml.training.stage_088 import build


def test_paired_cluster_contrasts():
    y = np.tile([0,1],5)
    g = np.repeat(np.arange(5),2)
    old = np.zeros(10,bool)
    new = y.astype(bool)
    keep = np.ones(10,bool)
    row = changes88(y,g,old,new,keep)
    assert row["rescued"] == row["rescued_groups"] == 5 and not row["added_fp"]
    z = boot88(y,g,[y,y],keep,repeats=45)
    assert z["recall_low"] == z["recall_high"] == 1 and not z["fpr_high"]


@pytest.mark.parametrize("recipe", sorted(Path("phisingml/training").glob("arms_0[89][0-9].json")))
def test_offline_ablation(tmp_path, recipe):
    code = json.loads(recipe.read_bytes())
    out = tmp_path/"job"
    build(out,"a"*40,code["run"])
    meta = json.loads((out/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    assert not meta["kernel_sources"] and len(meta["dataset_sources"]) == 11
    assert all(not any(k in s for k in ("comp","test","confirm","086")) for s in meta["dataset_sources"])
    raw = (out/"train.py").read_text(encoding="utf-8")
    assert raw.index("seal83(proof, hashes83") < raw.index("verified = verify83") < raw.index("sh = scores83(held")
    assert raw.index("prepared = measures88(full,x,orig)") < raw.index("joblib.dump(fit_root83(")
    table = symtable.symtable(raw,"train.py","exec")

    def refs(scope):
        used = {s.get_name() for s in scope.get_symbols() if s.is_referenced() and s.is_global()}
        return used.union(*(refs(c) for c in scope.get_children()))

    defined = {s.get_name() for s in table.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    assert not refs(table) - defined - set(dir(builtins))


def test_check_packed_ablation_outputs():
    from phisingml.training.report_088 import check
    for path in sorted(Path("reports").glob("kaggle-0[89][0-9]/config.json")):
        if not path.parent.joinpath("sha256.json").exists():
            continue
        if path.parent.name in {"kaggle-088","kaggle-089","kaggle-090","kaggle-091"}:
            check(path.parent.name[-3:])
