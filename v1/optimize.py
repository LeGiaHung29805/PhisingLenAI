"""Checked edits to the pinned source. Do not rewrite files in the input trees."""

from pathlib import Path


def change(files, name, old, new):
    path = "src/phisinglenai/" + name
    source = files[path].decode().replace("\r\n", "\n")
    if source.count(old) != 1:
        raise ValueError("Unexpected integration anchor in " + name)
    files[path] = source.replace(old, new).encode()


def apply(files):
    # Reuse statement structure only. All values, identity checks and row locks
    # are executed on the current transaction for each request.
    change(
        files,
        "assessment/service.py",
        "from sqlalchemy import Connection, text",
        "from functools import lru_cache\nfrom sqlalchemy import Connection, text as sql_text\n\ntext = lru_cache(maxsize=32)(sql_text)",
    )
    change(
        files,
        "api/main.py",
        "app = create_app()",
        "from phisinglenai.agents.gemini_explain import gateway as gemini_gateway\n\nfrom phisinglenai.agents.reference_review import install as install_review\n\napp = create_app(explainer=gemini_gateway())\ninstall_review(app)",
    )

    # The two deployment names are constants. Query planning of live_knowledge
    # otherwise repeats on each custom plan. Parameterless prepared statements
    # reuse the plan, never the result, and still check epoch/expiry under locks.
    target = "assessment/service.py"
    change(
        files,
        target,
        '    guard = " FOR SHARE" if lock else ""',
        '    guard = " FOR SHARE" if lock else ""\n    pair = ("MODEL_B1", "B1") if mode == "B1" else ("MODEL_B3", "B3")',
    )
    change(
        files,
        target,
        "m.scope = :scope AND b.mode = :mode",
        "m.scope = '{pair[0]}' AND b.mode = '{pair[1]}'",
    )
    change(
        files,
        target,
        '"""), {"scope": "MODEL_" + mode, "mode": mode}).one_or_none()',
        '""")).one_or_none()',
    )

    source = files["src/phisinglenai/" + target].decode()
    i = source.index('    conn.execute(text("""\n        INSERT INTO app.snapshot')
    j = source.index("    # Pin both", i)
    if source[i:j].count("conn.execute") != 5:
        raise ValueError("Unexpected immutable write sequence")
    change(
        files,
        target,
        source[i:j],
        Path(__file__).with_name("assessment_write.txt").read_text(encoding="utf8"),
    )
    change(
        files,
        "persistence/session.py",
        "        pool_pre_ping=True,",
        "        pool_pre_ping=True,\n        pool_use_lifo=True,",
    )

    row = '    ("GET", "/api/v1/admin/sources"): "read_sources",'
    change(
        files,
        "api/middleware.py",
        row,
        row + '\n    ("GET", "/api/v1/admin/knowledge/reference-check"): "read_sources",',
    )
