"""Reuse the signed 085 replay prefix and add only post-decision diagnostics."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from phisingml.datasets import prepare_086, snapshot_086
from .stage_085 import build as build85
from .history_082 import read


def pinned(folder, filename):
    path = Path("reports") / ("kaggle-"+folder)
    hashes = read(path / "sha256.json")
    assert sha256((path/filename).read_bytes()).hexdigest() == hashes["files"][filename]
    return read(path/filename)


def build(out, commit, manifest=Path("reports/kaggle-086/snapshot086.json")):
    assert __debug__ and re.fullmatch("[a-f0-9]{40}", commit)
    cfg = pinned("085", "config085.json")
    dom = pinned("059", "dom059.json")
    ctx = pinned("073", "context073.json")
    info = read(manifest)
    assert info["names"] == list(snapshot_086.NAMES)
    assert info["rows"] == 10889 and info["full"] == 10787
    assert info["source"] == "thomastedison/phisinglenai-snapshots-086"
    assert re.fullmatch("[a-f0-9]{64}", info["sha256"])
    for key, module in (("extractor", snapshot_086), ("packager", prepare_086)):
        assert sha256(Path(module.__file__).read_bytes()).hexdigest() == info[key]
    for key in ("revision", "signature", "split", "shards"):
        assert dom[key] == ctx[key] == info[key]
    assert dom["split"] == cfg["split_hash"] and dom["revision"] == cfg["revision"]
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/"replay"
        build85(folder, cfg["code"])
        src = (folder/"audit.py").read_bytes()
        meta = read(folder/"kernel-metadata.json")
    assert sha256(src).hexdigest() == read(Path("reports/kaggle-085/sha256.json"))["script_lf"]
    head, run = src.decode().split("def run85():")
    run = run.split("    profile85(out,")[0]
    assert run.count("stress85(") == 1 and "incomplete held roster" in run
    start = run.index("            for role, ix in zip(ROLES, blocks, strict=True):")
    stop = run.index('            print("CHECKED"', start)
    run = run[:start] + run[stop:]
    run = run.replace('spec="711a62e", code=COMMIT85', 'spec="44a02ad", code=COMMIT86, replay=COMMIT85')
    run = run.replace("donated_repeats=REPS85, shape_columns=SHAPE85, ci_reps=2000",
                      "snapshot=INFO86, dom=DOM86['sha256'], context=CTX86['sha256']")
    assert "44a02ad" in run and "snapshot=INFO86" in run
    run = run.replace("    keys = np.load", """    _require(INFO86["signature"] == PARTITIONS["signature"], "order mismatch")
    with np.load(verified("snapshot086.npz", INFO86["sha256"]), allow_pickle=False) as labels86:
        _require(np.array_equal(labels86["source"], y), "misaligned source labels")
    keys = np.load""")
    assert 'labels86["source"]' in run
    # No probe, donor, classifier training or threshold selection in the 086 job.
    nodes = [n for n in ast.parse(head).body if not (isinstance(n, ast.FunctionDef)
             and n.name in {"stress85", "donor85", "representations85", "collision85", "profile85",
                            "matched85", "boot85", "coverage85"})]
    code = "\n".join(ast.unparse(n) for n in nodes)
    code += f"\nINFO86={info!r}\nCOMMIT86={commit!r}\nDOM86={dom!r}\nCTX86={ctx!r}\n"
    code += Path(__file__).with_name("misses_086.py").read_text(encoding="utf-8")
    code += "\ndef run86():" + run + """
    extra = inspect86(y, full, x, groups, axes, cell, scores, votes, limits)
    errors85(y, groups, masks, votes, scores, limits, out)
    for tag in ("all", "html", "https_path", "cell_12", "cell_13"):
        use = masks[tag]
        for key in ROUTES83:
            if tag == "all" and key == "B3":
                continue
            for j, seed in enumerate(SEEDS[1:]):
                row = stats83(y[use], scores[key][j, use], votes[key][j, use])
                out["metrics"].append(dict(route=key, subset=tag, seed=seed, **row))
    for name in ("splits", "replay", "metrics", "persistent"):
        extra[name] = out[name]
    for name, rows in extra.items():
        pd.DataFrame(rows).to_csv(name+".csv", index=False)
    cfg.update(seconds=time.monotonic()-start, pins=len(out["replay"]), held_rows=5*len(y),
               source_checks=len(y), source_mismatches=0, selected=extra["flow"][3]["n"])
    Path("config086.json").write_text(json.dumps(cfg, indent=2))
    print("DONE", cfg["seconds"], "seconds", cfg["pins"], "pins", cfg["held_rows"],
          "held", cfg["selected"], "target rows", flush=True)


with threadpool_limits(limits=2):
    run86()
"""
    compile(code, "audit.py", "exec")
    assert not any(isinstance(n, ast.Attribute) and n.attr.startswith("fit") for n in ast.walk(ast.parse(code)))
    assert meta["kernel_sources"] == ["thomastedison/phisinglenai-root-nested-083"]
    meta["dataset_sources"].extend(["thomastedison/phisinglenai-dom-059",
                                    "thomastedison/phisinglenai-context-073", info["source"]])
    meta.update(id="thomastedison/phisinglenai-root-misses-086", title="PhisingLenAI ROOT Misses 086")
    assert meta["is_private"] and not meta["enable_gpu"] and not meta["enable_internet"]
    out.mkdir()
    (out / "audit.py").write_bytes(code.encode("utf-8"))
    (out / "kernel-metadata.json").write_text(json.dumps(meta), encoding="utf-8")


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2])
