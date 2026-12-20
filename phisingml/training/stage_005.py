"""Build a private Kaggle notebook in a new directory. Does not submit it."""
import json
from pathlib import Path
import sys


def build(folder, owner, device):
    if device not in ("cuda", "cpu"):
        raise ValueError(device)
    folder.mkdir(exist_ok=False)
    slug = "phisinglenai-005-" + device
    code = Path("phisingml/training/kaggle_005.py").read_text()
    code = code.replace("from eval.ml.evaluate import metrics", Path("eval/ml/evaluate.py").read_text())
    code = code.replace('DEVICE = "cuda"', f'DEVICE = "{device}"')
    compile(code, "train.py", "exec")
    spec = dict(name="python3", language="python", display_name="Python 3")
    notebook = dict(nbformat=4, nbformat_minor=4, metadata=dict(kernelspec=spec),
                    cells=[dict(cell_type="code", metadata={}, execution_count=None,
                                outputs=[], source=code.splitlines(True))])
    meta = dict(id=f"{owner}/{slug}", title="PhisingLenAI 005 "+device.upper(),
                kernel_type="notebook", code_file="train.ipynb", language="python",
                is_private=True, enable_gpu=device=="cuda", enable_internet=False,
                dataset_sources=[f"{owner}/phisinglenai-{s}-dev" for s in ("phresh", "vn")])
    (folder/"train.ipynb").write_text(json.dumps(notebook))
    (folder/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    build(Path(sys.argv[1]), *sys.argv[2:])
