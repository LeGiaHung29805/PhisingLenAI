"""Build the handover snapshot, keeping executable files exact and links portable."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "docs" / "BAN_GIAO_PHISINGLENAI_2026-12-17"
FEATURE = Path("docs/specs/002-hax-postgresql-handover")
DOCS = Path("docs/specs/v4.1")
MANIFEST = "DANH_MUC_TEP.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def mapping() -> dict[Path, Path]:
    result: dict[Path, Path] = {}
    def reference_target(rel: Path) -> Path:
        if rel.is_relative_to(Path("docs/specs")):
            return Path("07_TAI_LIEU_THAM_CHIEU/THIET_KE_GOC") / rel.relative_to(Path("docs/specs"))
        return Path("07_TAI_LIEU_THAM_CHIEU") / rel
    for source in (ROOT / "docs").rglob("*"):
        if source.is_relative_to(DEST):
            continue
        if source.is_file():
            rel = source.relative_to(ROOT)
            result[rel] = reference_target(rel)
    for source in (ROOT / "docs/specs/001-phishing-assessment").rglob("*"):
        if source.is_file():
            rel = source.relative_to(ROOT)
            result[rel] = reference_target(rel)
    for rel in [Path("README.md"), Path("TREE.md"), Path("CONTRIBUTING.md"),
                Path(".specify/memory/constitution.md")]:
        result[rel] = Path("07_TAI_LIEU_THAM_CHIEU") / rel
    for source in (ROOT / "src").rglob("README.md"):
        rel = source.relative_to(ROOT)
        result[rel] = Path("07_TAI_LIEU_THAM_CHIEU") / rel
    for source in (ROOT / "frontend/src").rglob("README.md"):
        rel = source.relative_to(ROOT)
        result[rel] = Path("07_TAI_LIEU_THAM_CHIEU") / rel
    for name in ["ENG02_Workbench_v4.1.html", "ENG02_Workbench_Demo_2026-12-17.html",
                 "ENG02_Admin_Dashboard_2026-12-17.html", "phishlens-theme.css"]:
        result[DOCS / name] = Path("01_PROTOTYPE") / name
    for name in ["CHUC_NANG_NGUOI_DUNG.md", "CHUC_NANG_QUAN_TRI.md"]:
        result[DOCS / name] = Path("02_CHUC_NANG") / name
    result[DOCS / "KET_QUA_KIEM_TRA_BAN_MOI.md"] = Path("06_KIEM_TRA/KET_QUA_KIEM_TRA_BAN_MOI.md")
    for source in (ROOT / FEATURE).rglob("*"):
        if not source.is_file():
            continue
        rel = source.relative_to(ROOT / FEATURE)
        if rel.parts[0] == "database":
            target = Path("04_POSTGRESQL") / Path(*rel.parts[1:])
        elif rel.name == "data-model.md":
            target = Path("04_POSTGRESQL/data-model.md")
        elif rel.name == "quickstart.md":
            target = Path("05_CACH_CHAY/quickstart.md")
        elif rel.name in {"validation.md", "prototype-audit.md", "review-inventory.md"}:
            target = Path("06_KIEM_TRA") / rel.name
        else:
            target = Path("03_BACKEND") / rel
        result[FEATURE / rel] = target
    for name in ["check_workbench.cjs", "check_workbench_demo.cjs", "check_workbench_sync.cjs"]:
        result[Path("scripts") / name] = Path("06_KIEM_TRA/scripts") / name
    return result


def rewrite_links(text: str, source: Path, target: Path, files: dict[Path, Path]) -> str:
    def replace(match: re.Match[str]) -> str:
        link = match.group(1)
        if re.match(r"^(?:[a-z][a-z0-9+.-]*:|#)", link, re.I):
            return match.group(0)
        raw, sep, anchor = link.partition("#")
        resolved = (ROOT / source.parent / unquote(raw)).resolve()
        try:
            relative = resolved.relative_to(ROOT)
        except ValueError:
            raise RuntimeError(f"Out-of-project document link: {source}: {link}")
        if resolved.is_relative_to(DEST):
            destination = resolved.relative_to(DEST)
        elif relative not in files:
            if resolved.is_dir():
                # Folder links remain portable when all mapped descendants share a destination.
                descendants = [(s, t) for s, t in files.items() if relative in s.parents]
                if descendants:
                    s, t = descendants[0]
                    destination = t
                    for _ in s.relative_to(relative).parts:
                        destination = destination.parent
                else:
                    raise RuntimeError(f"Unmapped folder link: {source}: {link}")
            else:
                raise RuntimeError(f"Unmapped document link: {source}: {link}")
        else:
            destination = files[relative]
        new_link = Path(os.path.relpath(DEST / destination, (DEST / target).parent)).as_posix()
        return "](" + new_link + (sep + anchor if sep else "") + ")"
    # Leave fenced code byte-for-byte; the SQL mirrors/checksums must not change.
    pieces = re.split(r"(^```[^\n]*\n[\s\S]*?^```[^\n]*$)", text, flags=re.M)
    for index in range(0, len(pieces), 2):
        pieces[index] = re.sub(r"\]\(([^)]+)\)", replace, pieces[index])
        def replace_href(match: re.Match[str]) -> str:
            if re.match(r"^(?:[a-z][a-z0-9+.-]*:|#)", match.group(1), re.I):
                return match.group(0)
            rewritten = replace(match)
            return 'href="' + rewritten[2:-1] + '"'
        pieces[index] = re.sub(r'href="([^"]+)"', replace_href, pieces[index])
    return "".join(pieces)


def check_old_snapshot(refresh: bool) -> None:
    manifest = DEST / MANIFEST
    if not manifest.exists() or refresh:
        return
    data = json.loads(manifest.read_text(encoding="utf-8"))
    for entry in data["files"]:
        file = DEST / entry["path"]
        if not file.is_file() or digest(file.read_bytes()) != entry["sha256"]:
            raise RuntimeError(f"Package was edited: {entry['path']}. Preserve the changes first; "
                               "use --refresh only after reviewing what will be recopied.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Explicitly allow replacing copied files in an edited package")
    args = parser.parse_args()
    if DEST.resolve().parent != (ROOT / "docs").resolve():
        raise RuntimeError("Unexpected package location")
    check_old_snapshot(args.refresh)
    files = mapping()
    source_records: dict[str, dict] = {}
    for source, target in files.items():
        data = (ROOT / source).read_bytes()
        original_hash = digest(data)
        if source.suffix == ".md":
            text = rewrite_links(data.decode("utf-8"), source, target, files)
            if target.parts[0] == "02_CHUC_NANG":
                text = text.replace("**ENG02_Workbench_Demo_2026-12-17.html** trong cùng thư mục",
                                    "[bản thử mới](../01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html)")
                text = text.replace("**ENG02_Workbench_Demo_2026-12-17.html**",
                                    "[bản thử mới](../01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html)")
            text = ("> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung "
                    "tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.\n\n" + text)
            data = text.encode("utf-8")
        elif target.suffix == ".cjs":
            text = data.decode("utf-8")
            text = text.replace("../docs/specs/v4.1/ENG02_Workbench_v4.1.html",
                                "../../01_PROTOTYPE/ENG02_Workbench_v4.1.html")
            text = text.replace("../docs/specs/v4.1/ENG02_Workbench_Demo_2026-12-17.html",
                                "../../01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html")
            text = text.replace("../docs/specs/v4.1", "../../01_PROTOTYPE")
            data = text.encode("utf-8")
        output = DEST / target
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(data)
        source_records[target.as_posix()] = {"source": source.as_posix(), "source_sha256": original_hash}
    entries = []
    for file in sorted(DEST.rglob("*")):
        if not file.is_file() or file.name == MANIFEST or "__pycache__" in file.parts:
            continue
        if file.suffix in {".md", ".py", ".cjs", ".html", ".sql", ".json"}:
            content = file.read_bytes()
            normalized = content.replace(b"\r\n", b"\n")
            if normalized != content:
                file.write_bytes(normalized)
        rel = file.relative_to(DEST).as_posix()
        entries.append({"path": rel, "bytes": file.stat().st_size, "sha256": digest(file.read_bytes()),
                        **source_records.get(rel, {"source": None, "note": "Guide authored for this package"})})
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    manifest = {"package": DEST.name, "created_at_utc": datetime.now(timezone.utc).isoformat(),
                "source_commit": commit, "includes_uncommitted_work": True,
                "scope": "Documentation, runnable offline prototypes, SQL and synthetic fixtures; no secrets or full application checkout",
                "file_count": len(entries), "files": entries}
    (DEST / MANIFEST).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Built {DEST.name}: {len(entries)} files, {sum(x['bytes'] for x in entries):,} bytes")


if __name__ == "__main__":
    main()
