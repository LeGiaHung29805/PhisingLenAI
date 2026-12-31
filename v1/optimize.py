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

    change(
        files,
        "api/main.py",
        "                await run_in_threadpool(adapter.warm, database.engine)",
        """                await run_in_threadpool(adapter.warm, database.engine)
                from phisinglenai.persistence.replay_warm import prefill
                if settings.env == "replay":
                    await run_in_threadpool(prefill, database.engine)""",
    )

    # Offer a slot only for pinned independent context. The real M7 question
    # and its turn remain in the DB for a full fallback or an earlier edit.
    target = "verification/service.py"
    change(
        files,
        target,
        "from phisinglenai.agents import advice",
        "from phisinglenai.agents import advice, guided",
    )
    anchor = '                      remaining_turns=s["turn_limit"] - s["turn_count"])'
    change(files, target, anchor, anchor + "\n        guided.project(cur, s, facts, result)")
    change(
        files,
        target,
        "def _advance(cur, s, *, skip=False):",
        "def _advance(cur, s, *, skip=False, finish_context=False):",
    )
    change(
        files,
        target,
        '    if skip:\n        question, stop = None, "SKIPPED"',
        '''    if finish_context:
        question, stop = None, "ENOUGH_FACTS"
    elif skip:
        question, stop = None, "SKIPPED"''',
    )
    change(
        files,
        target,
        "_advance(cur, s, skip=body.skip)",
        "_advance(cur, s, skip=body.skip, finish_context=guided_finish)",
    )
    source = files["src/phisinglenai/" + target].decode()
    i = source.index(
        '        question = next((q for q in _questions(cur, s) if q["id"] == body.question_id), None)'
    )
    j = source.index("        if not body.skip:", i)
    if source[i:j].count("raise Failure(409)") != 3:
        raise ValueError("Unexpected M7 answer guards")
    change(
        files,
        target,
        source[i:j],
        """        guided_finish = False
        if s["release_id"] == guided.RELEASE and s["revision"] and not body.replaces_turn_id:
            choice = guided.plan(cur, s, _facts(cur, s, _answers(cur, s["id"])))
            if choice:
                if body.question_id != choice["question"] or not body.skip:
                    raise Failure(409)
                guided_finish = True
        if not guided_finish:
"""
        + "".join("    " + line for line in source[i:j].splitlines(keepends=True)),
    )

    target = "assessment/service.py"
    # Read all children in the same MVCC snapshot as the owned manifest. Preserve
    # evidence source hashes, stable label order and the post-commit DTO audit.
    source = files["src/phisinglenai/" + target].decode()
    i = source.index('    evidence = conn.execute(text("""', source.index("def read_assessment"))
    j = source.index("    for entry in evidence:", i)
    k = source.index('    labels = conn.execute(text("""', j)
    m = source.index('    if any(label["taxonomy"]', k)

    def nested(block, alias):
        stmt = block.split('"""')[1].strip().replace("= :aid", "= a.id")
        if stmt.count("= a.id") != 1 or "ORDER BY" not in stmt:
            raise ValueError("Unknown immutable children")
        return f"ARRAY(SELECT row_to_json(child) FROM ({stmt}) AS child) AS {alias}"

    anchor = " AS expired\n          FROM app.assessment a"
    change(
        files,
        target,
        anchor,
        " AS expired,\n               "
        + nested(source[i:j], "evidence")
        + ",\n               "
        + nested(source[k:m], "labels")
        + "\n          FROM app.assessment a",
    )
    change(files, target, source[i:j], "    evidence = row.evidence\n")
    change(files, target, source[k:m], "    labels = row.labels\n")

    # Each of these modules issues only static statements (no bind values in
    # the strings). Keep a local bounded cache of SQLAlchemy TextClause objects.
    for target in ("api/dependencies.py", "persistence/idempotency.py", "orchestrator/service.py"):
        source = files["src/phisinglenai/" + target].decode()
        (anchor,) = [
            line
            for line in source.splitlines()
            if line.startswith("from sqlalchemy import ") and line.endswith("text")
        ]
        change(
            files,
            target,
            anchor,
            anchor
            + " as sql_text\nfrom functools import lru_cache\ntext = lru_cache(maxsize=32)(sql_text)",
        )

    from hotpath import apply as optimize_transactions

    optimize_transactions(files)

    from trace_delivery import apply as enable_trace_delivery

    enable_trace_delivery(files)

    from replay_io import apply as optimize_wire

    optimize_wire(files)

    from replay_features import apply as optimize_features

    optimize_features(files)

    from burst_io import apply as optimize_burst

    optimize_burst(files)
