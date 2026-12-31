"""Package the verified development partitions only, for a private Kaggle dataset."""
import json
import sys
from pathlib import Path

from phisingml.training.train_baselines import load, digest


def package(out, owner):
    meta, dev, _ = load(Path("data/splits/434367634ddb/pilot"))
    if meta["checksums"]["splits.csv"] != "080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44":
        raise ValueError("Unexpected split")
    out.mkdir(exist_ok=False)
    data = out / "phresh005.parquet"
    dev[["group_id", "split", "features", "coverage", "label"]].to_parquet(data, index=False)
    info = dict(source=meta["uri"], revision=meta["revision"], license=meta["license"],
                split_hash=meta["checksums"]["splits.csv"], sha256=digest(data),
                attribution="PhreshPhish authors. Derived static features, grouped pilot development only.")
    (out / "source.json").write_text(json.dumps(info))
    (out / "dataset-metadata.json").write_text(json.dumps(dict(
        id=owner + "/phisinglenai-phresh-dev", title="PhisingLenAI Phresh Dev",
        licenses=[{"name": "CC-BY-4.0"}], description=info["attribution"]+" "+info["source"])))
    print(info, dev.split.value_counts())


if __name__ == "__main__":
    package(Path(sys.argv[1]), sys.argv[2])
