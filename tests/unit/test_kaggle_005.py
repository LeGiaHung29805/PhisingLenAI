import json
import pytest
from phisingml.training.stage_005 import build


@pytest.mark.parametrize("device", ["cpu", "cuda"])
def test_private_kaggle_notebook(tmp_path, device):
    folder = tmp_path / device
    build(folder, "owner", device)
    meta = json.loads((folder / "kernel-metadata.json").read_text())
    assert meta["is_private"] and not meta["enable_internet"]
    assert meta["enable_gpu"] == (device == "cuda")
    assert len(meta["dataset_sources"]) == 2
    notebook = json.loads((folder / "train.ipynb").read_text())
    assert notebook["metadata"]["kernelspec"]["name"] == "python3"
    code = "".join(notebook["cells"][0]["source"])
    assert f'DEVICE = "{device}"' in code
    assert "from eval.ml" not in code and "KGAT_" not in code


def test_strict_budget():
    np = pytest.importorskip("numpy")
    pytest.importorskip("xgboost")
    from phisingml.training.kaggle_005 import choose
    y = np.array([1, 0, 1] + [0]*49)
    p = np.array([.9, .8, .7] + [.1]*49)
    assert choose(y, p, (50-1)//50) == .9
