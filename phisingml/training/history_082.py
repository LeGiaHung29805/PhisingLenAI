"""Run from the repo root. Inspect development evidence, never load datasets."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re

from .leakage_guard import LeakageError, verify_cut, bind_cut, ROLES

OUT = Path("reports/kaggle-082")
RESTORED = {
    "003": "57ba0045914284ec20e982d643f51a0ee53d1985",
    "012": "ff96161baabfe0675cc9a9fc482501db40005e54",
    "013": "f38d851576539b6d63cd4f0c35ab2b07f107820a",
    "014": "cfadf49ed29695345553fde3a5fa8f9b6e9dd5af",
    "015": "c4012fc136cff43d5164f76ed411b6f43ff1d5f8",
}
SEEDS = (47, 147, 247, 347, 447)


def require(condition, message):
    if not condition:
        raise LeakageError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(raw):
    return sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def validate_files(folder):
    manifest = folder / "sha256.json"
    if not manifest.exists():
        return 0
    files = read(manifest)["files"]
    for name, expected in files.items():
        require(Path(name).name == name, "invalid artifact path")
        data = (folder / name).read_bytes()
        require(expected in (sha256(data).hexdigest(), digest(data)), str(folder / name))
    return len(files)


def history():
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["run", "next_turn", "lessons", "next_sha256", "lessons_sha256",
                     "topic", "manifest_files", "restored_from"])
    total = 0
    for run in sorted([f"{i:03}" for i in range(1, 82)] + ["075b"]):
        paths = []
        for folder in ("next_turn", "rut_kinh_nghiem"):
            matches = list(Path("docs", folder).glob(f"20??-??-??-{run}-*.md"))
            require(len(matches) == 1, f"{folder} missing or duplicate {run}")
            paths.append(matches[0])
        topic = paths[1].read_text(encoding="utf-8-sig").splitlines()[0].strip("# ")
        count = sum(validate_files(m.parent) for m in Path("reports/kaggle-" + run).rglob("sha256.json"))
        total += count
        writer.writerow([run, *(p.as_posix() for p in paths), *(digest(p.read_bytes()) for p in paths),
                         topic, count, RESTORED.get(run, "")])
    require(total == 554, f"unexpected manifest coverage {total}")
    return buf.getvalue().encode()


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def replay():
    require(validate_files(OUT) >= 4, "missing replay")
    cfg = read(OUT / "config082.json")
    require(cfg["fits"] == 0 and cfg["role_hashes"] == 300, "wrong replay")
    expected = {(s, k) for s in SEEDS for k in range(1, 6)}
    previous = {(int(r["seed"]), int(r["fold"])): r
                for r in records(Path("reports/kaggle-081/splits.csv"))}
    require(set(previous) == expected, "081 coverage")
    keys = {(g, s, k) for g in ("original", "dom", "bridge") for s, k in expected}
    proofs = read(OUT / "proofs.json")
    rows = records(OUT / "overlap.csv")
    for items in (proofs, rows):
        require(len(items) == 75 and {(r["grouping"], int(r["seed"]), int(r["fold"]))
                                      for r in items} == keys, "incomplete split history")
    for p in proofs:
        require(p["revision"] == cfg["revision"] and sum(p["roles"][r]["n"] for r in ROLES)
                == 10889, "wrong population")
        bind_cut(p, route="schema-check", model_sha="a"*64, calibration_sha="b"*64,
                 threshold=0.5, budget_per_mille=15)
    for r in rows:
        ref = previous[int(r["seed"]), int(r["fold"])]
        if r["grouping"] == "bridge":
            require((r["n"], r["full"], r["direct"], r["linked"]) ==
                    (ref["n"], ref["full"], ref["old_tune"], ref["linked_tune"]), "081 mismatch")
        original = r["grouping"] == "original"
        require((r["same_roles"] == "True") == original and
                (int(r["direct"]) == 0) == original and
                0 <= int(r["direct"]) <= int(r["linked"]) <= int(r["n"]), "unexpected overlap")


def check_folds(folder):
    """Scored folds must reference the cut sealed before held scoring."""
    path = folder / "folds.csv"
    if not path.exists():
        return
    seals = None
    for row in records(path):
        keys = [k for k in ("threshold", "cut") if k in row]
        if not keys:
            continue
        require(len(keys) == 1 and row.get("cut_sha256"), f"missing cut pin in {path}")
        if seals is None:
            require((folder / "cuts.json").is_file(), f"missing cuts in {folder}")
            seals = read(folder / "cuts.json")
        pin = row["cut_sha256"]
        require(pin in seals, "unknown cut")
        entry = seals[pin]
        split = entry["split"]
        require((split["seed"], split["fold"]) == (int(row["seed"]), int(row["fold"])),
                "foreign fold")
        require(row.get("split_sha256") == entry["cut"]["split_sha256"], "scored split mismatch")
        verify_cut(entry["cut"], split, pinned_sha=pin, route=row["route"],
                   threshold=float(row[keys[0]]), model_sha=row["model_sha"],
                   calibration_sha=row["calibration_sha"], budget_per_mille=int(row["budget_per_mille"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = history()
    replay()
    target = OUT / "history.csv"
    if args.check:
        require(target.read_bytes() == data, "changed 001–081 history")
    else:
        target.write_bytes(data)
    for folder in Path("reports").glob("kaggle-*"):
        match = re.fullmatch(r"kaggle-(\d{3})[a-z]?", folder.name)
        if match and int(match[1]) > 82 and folder.is_dir():
            for path in folder.rglob("folds.csv"):
                check_folds(path.parent)
    print("082 OK | 82 pairs | 554 historical files | 75 splits | 300 roles")


if __name__ == "__main__":
    main()
