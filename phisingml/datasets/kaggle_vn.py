"""Prepare the public PhishVN v4 development features, without retaining the archive."""
import json
import sys
import tempfile
import subprocess
from pathlib import Path

import numpy as np
from phisingml.training.b1_vietnam_comparison import development, group_folds, vector, digest

URL = "https://data.mendeley.com/public-files/datasets/b97hxbxtpd/files/d5724d4d-9c2b-46b7-810e-cf290c3bfd87/file_downloaded"


def package(out, owner):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "source.zip"
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(path), URL], check=True)
        frame, excluded, _ = development(path, Path("artifacts/runs/baseline-20261220T104943Z"))
        sha = digest(path)
    pool = np.flatnonzero(frame.part.eq("train"))
    parts = group_folds(frame.iloc[pool])
    frame["split"] = frame.part.replace({"val": "challenge"})
    for name, ix in zip(("calibration", "operating"), parts[:2]):
        frame.loc[pool[ix], "split"] = name
    frame["group_id"] = frame.groupby("group").ngroup()
    assert frame.groupby("group_id").split.nunique().max() == 1
    frame["features"] = frame.url.map(vector)
    out.mkdir(exist_ok=False)
    path = out / "vn005.parquet"
    frame[["group_id", "split", "features", "label"]].to_parquet(path, index=False)
    info = dict(source="https://doi.org/10.17632/b97hxbxtpd.4", revision=sha, license="CC-BY-4.0",
                split_hash=digest(path), sha256=digest(path), excluded=excluded,
                attribution="Thai Nguyen Vu, PhishVN v4. Protocol-neutral features, filtered train and val.")
    (out / "vn-source.json").write_text(json.dumps(info))
    (out / "dataset-metadata.json").write_text(json.dumps(dict(
        id=owner + "/phisinglenai-vn-dev", title="PhisingLenAI VN Dev",
        licenses=[{"name": "CC-BY-4.0"}], description=info["attribution"]+" "+info["source"])))
    print(info, frame.groupby(["split", "label"]).size())


if __name__ == "__main__":
    package(Path(sys.argv[1]), sys.argv[2])
