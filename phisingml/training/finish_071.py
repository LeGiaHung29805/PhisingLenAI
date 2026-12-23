"""Finish 071 after the collector has verified every train shard. Run from repo root."""
import json
import os
from pathlib import Path
import subprocess
import time

from .stage_071 import build
from phisingml.datasets.html_071 import package, digest
from phisingml.datasets.import_sources import PILOT
from phisingml.datasets.scale_extract import NEW


def kaggle(*args):
    result = subprocess.run(["uvx", "kaggle", *args], check=True, timeout=600,
                            stdout=subprocess.PIPE, text=True)
    print(result.stdout, flush=True)
    return result.stdout


def wait(args, goal, limit):
    for _ in range(limit):
        try:
            status = kaggle(*args).lower()
            if goal in status:
                return
            if "workerstatus.error" in status or "workerstatus.cancel" in status:
                raise RuntimeError(status)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            pass
        time.sleep(30)
    raise TimeoutError(args)


def main():
    root = Path(os.environ["TEMP"])
    cache, data, job = (root/n for n in ("ph071-keys","ph071-data","ph071"))
    names = [f"train-{i:03}.parquet" for i in PILOT]+list(NEW)
    assert len(set(names))==50
    pending = None
    while True:
        left = sum(not (cache/(n+".npz")).is_file() for n in names)
        if left!=pending:
            print(time.ctime(),"remaining",left,flush=True)
            pending = left
        if not left:
            break
        time.sleep(30)
    package(cache,data)
    manifest = data/"html071.json"
    info = json.loads(manifest.read_bytes())
    assert set(info["shards"])==set(NEW) and info["source"]==77243
    assert digest(data/"html071.npz")==info["sha256"]
    build(job,manifest)
    meta = json.loads((job/"kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"]
    assert {p.name for p in data.iterdir()}=={"html071.npz","html071.json","dataset-metadata.json"}
    kaggle("datasets","create","-p",str(data),"-q")
    wait(["datasets","status","thomastedison/phisinglenai-html-071"],"ready",40)
    kaggle("kernels","push","-p",str(job),"-t","1800")
    wait(["kernels","status",meta["id"]],"workerstatus.complete",90)
    out = root/"ph071-out"
    kaggle("kernels","output",meta["id"],"-p",str(out),"-q","--file-pattern",".*(csv|json|log)$")
    pulled = root/"ph071-pull"
    kaggle("kernels","pull",meta["id"],"-p",str(pulled),"-m")
    remote = json.loads((pulled/"kernel-metadata.json").read_bytes())
    assert remote["id"]==meta["id"]
    assert digest(pulled/remote["code_file"])==digest(job/meta["code_file"])
    assert digest(out/"splits.csv")==digest(Path("reports/kaggle-070/splits.csv"))
    import pandas as pd
    metrics = pd.read_csv(out/"metrics.csv").query("subset=='all'")
    print(metrics.groupby(["level","route"])[["recall","fpr"]].mean().to_string(),flush=True)
    (data/"html071.npz").unlink()


if __name__=="__main__":
    main()
