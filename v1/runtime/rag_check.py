"""Exercise the real review archive, without modifying it or the live KB."""

import gzip
import shutil
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import stack
from phisinglenai.agents.reference_review import RELEASE, review
from psycopg.rows import dict_row

ARCHIVE = stack.ROOT / "data/raw/agent-vn/v1-sources"
EXPECTED = {
    "DISPLAY": {"compare": "VN81-D4"},
    "CREDITED": {"limit": "VN81-C0"},
    "FEE_EXTRA": {"stop": "A15", "notice": "A16"},
    "FEE_DEDUCT": {"terms": "secreview", "limit": "vcbf"},
    "UNPAID": {"verify": "A03", "before": "A07"},
    "PART_PAID": {"stop": "A05", "receipt": "A13", "provider": "A05"},
    "CHANGED": {"verify": "A04", "stop": "VN81-D0"},
    "SAME": {"limit": "vnaccount"},
    "FEE_UNPAID": {"separate": "vncase", "stop": "A06"},
    "FEE_SENT": {"stop": "A13", "records": "vndak", "bank": "A13", "report": "A06"},
    "ACCESS_DENIED": {"refuse": "A14"},
    "ACCESS_GIVEN": {"stop": "A13", "other_device": "A14", "channel": "A14"},
}


REVISED = {
    "FEE_DEDUCT.terms": "secreview",
    "FEE_DEDUCT.limit": "VN81-C0",
    "SAME.limit": "VN81-S2",
    "FEE_UNPAID.separate": "VN81-C0",
    "FEE_SENT.records": "VN81-C0",
}


SPANS = {
    "FEE_DEDUCT.terms": (81, 1, 3),
    "FEE_DEDUCT.limit": (0, 16, 17),
    "SAME.limit": (0, 18, 19),
    "FEE_UNPAID.separate": (0, 12, 15),
    "FEE_SENT.records": (0, 21, 22),
}


def bindings(db):
    with db.cursor(row_factory=dict_row) as cur:
        return cur.execute(
            """
            SELECT c.topic,c.code,c.slot,i.id,i.guide,i.source_hash
            FROM app.context_code c JOIN app.live_item i ON i.release_id=c.release_id AND i.id=c.item_id
            JOIN app.live_knowledge k ON k.id=c.release_id
            JOIN app.deployment d ON d.scope='KNOWLEDGE' AND d.release_id=k.id
            WHERE c.release_id=%s ORDER BY c.topic,c.slot,c.code
        """,
            (RELEASE,),
        ).fetchall()


def verify(db, path):
    result = review(path, bindings(db))
    found = Counter()
    current = {}
    prior = Counter()
    files = set()
    for item in result["items"]:
        code = item["code"]
        if {s["step"] for s in item["steps"]} != EXPECTED[code].keys():
            raise ValueError("Wrong action set")
        for step in item["steps"]:
            refs = [r["source"] for r in step["refs"]]
            files.update(refs)
            if EXPECTED[code][step["step"]] not in refs[:5]:
                raise ValueError("Wrong reference")
            prior[step.get("prior_level", step["level"])] += 1
            if "basis" in step:
                if step["action"] not in item["guide"] or step["sha256"] == step["prior_sha256"]:
                    raise ValueError("Action not revised")
                proof = step["basis"]
                files.add(proof["source"])
                if (proof["block"], proof["begin"], proof["end"]) != SPANS[code + "." + step["step"]]:
                    raise ValueError("Unexpected current passage")
                current[code + "." + step["step"]] = step["basis"]["source"]
            found[step["level"]] += 1
    if (
        current != REVISED
        or found != {"DIRECT_DRAFT": 24}
        or prior != {"DIRECT_DRAFT": 19, "SYNTHESIS": 4, "CONDITIONAL": 1}
    ):
        raise ValueError("Incorrect treatment of indirect support")
    return {
        "linked": len(files),
        "verified": result["verified_files"],
        "items": len(result["items"]),
        "steps": sum(found.values()),
        "levels": dict(found),
        "previous": dict(prior),
        "revised": current,
    }


def main():
    with stack.psycopg.connect(stack.dsn("postgres")) as db:
        result = verify(db, ARCHIVE)
        rows = bindings(db)
    blocked = []

    def reject(name, folder, items):
        try:
            review(folder, items)
        except (OSError, ValueError):
            blocked.append(name)
        else:
            raise ValueError("Unexpected match " + name)

    for field, replacement in [
        ("guide", "other"),
        ("id", "wrong"),
        ("topic", "wrong"),
        ("source_hash", "0" * 64),
        ("slot", 99),
    ]:
        reject(field, ARCHIVE, [rows[0] | {field: replacement}, *rows[1:]])
    reject("withdrawn", ARCHIVE, rows[1:])
    reject("duplicate", ARCHIVE, [*rows, rows[0]])
    with TemporaryDirectory(dir=stack.HOME, prefix="rag-test-") as tmp:
        path = Path(tmp)
        for file in ARCHIVE.glob("*.html.gz"):
            if file.name != "vcbf.html.gz":
                shutil.copyfile(file, path / file.name)
        reject("missing", path, rows)
        for sid in ("vcbf", "VN81-C0", "A01", "secreview", "VN81-S2"):
            target = path / (sid + ".html.gz")
            target.write_bytes(gzip.compress(b"modified"))
            reject("drift-" + sid, path, rows)
            shutil.copyfile(ARCHIVE / target.name, target)
    result["rejected"] = blocked
    stack.write("reference.json", result)
    print(result)


if __name__ == "__main__":
    main()
