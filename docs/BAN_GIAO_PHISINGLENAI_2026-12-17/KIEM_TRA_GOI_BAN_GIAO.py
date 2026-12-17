"""Read-only integrity and local-link checks; run from any working directory."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(__file__).resolve().parent
    manifest = json.loads((folder / "DANH_MUC_TEP.json").read_text(encoding="utf-8"))
    errors: list[str] = []
    for entry in manifest["files"]:
        path = (folder / entry["path"]).resolve()
        if not path.is_relative_to(folder):
            errors.append("Đường dẫn không hợp lệ: " + entry["path"])
            continue
        if not path.is_file():
            errors.append("Thiếu file: " + entry["path"])
            continue
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            errors.append("Nội dung đã đổi: " + entry["path"])
        if path.suffix != ".md":
            continue
        content = re.sub(r"^```[^\n]*\n[\s\S]*?^```[^\n]*$", "", path.read_text(encoding="utf-8"), flags=re.M)
        for matches in re.findall(r'\]\(([^)]+)\)|href="([^"]+)"', content):
            link = next(value for value in matches if value)
            if re.match(r"^(?:[a-z][a-z0-9+.-]*:|#)", link, re.I):
                continue
            target = (path.parent / unquote(link.split("#", 1)[0])).resolve()
            if not target.is_relative_to(folder) or not target.exists():
                errors.append(f"Link không mở được trong gói: {entry['path']} -> {link}")
    seed = folder / "04_POSTGRESQL/002_seed.sql"
    dataset_manifest = json.loads((folder / "04_POSTGRESQL/fixture-manifest.json").read_text(encoding="utf-8"))
    if hashlib.sha256(seed.read_bytes()).hexdigest() != dataset_manifest["seed_sql_sha256"]:
        errors.append("Mã kiểm tra dữ liệu mẫu SQL không khớp")
    handover = (folder / "03_BACKEND/HANDOVER.md").read_text(encoding="utf-8")
    for filename in ["001_schema.sql", "002_seed.sql"]:
        if (folder / "04_POSTGRESQL" / filename).read_text(encoding="utf-8").strip() not in handover:
            errors.append("SQL nhúng không khớp: " + filename)
    if errors:
        print("CHƯA ĐẠT:\n" + "\n".join(errors))
        sys.exit(1)
    print(f"ĐẠT: đủ {manifest['file_count']} file theo danh mục; nội dung, link tài liệu và SQL mẫu đều khớp.")
    print("Đây là kiểm tra bộ bàn giao, không phải kiểm tra sản phẩm thật.")


if __name__ == "__main__":
    main()
