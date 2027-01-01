"""Reproducible local composition of reviewed trees. No checkout, merge or fetch."""

import hashlib
import io
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "artifacts/runs/app"
BASE = "3427da227d8758164d32cf80715b2c0d6643c543"
ACCEPTANCE = "797630a4b0965fd0ed53d274eb626bab3f250c8b"
CARDS = "11f7ecc7f17ec81b4b2242b8e233343c4f8a4522"
LATENCY = "28f5741d9663e7f6c10048e48162d6b86d9b6ba1"
AGENT = "1e0294e52b668229bf5eebefb581cce3c30f4f0d"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def changes(parent, child):
    git("merge-base", "--is-ancestor", parent, child)
    diff = git("diff", "--no-renames", "--name-status", parent, child, "--", "src", "tests")
    result = set()
    for entry in diff.decode().splitlines():
        kind, name = entry.split("\t")
        if kind not in ("M", "A"):
            raise ValueError(entry)
        result.add(name)
    return result


def assemble():
    covered = changes(ACCEPTANCE, CARDS)
    changes(BASE, ACCEPTANCE)
    selected = {}
    for parent, rev in ((ACCEPTANCE, LATENCY), (BASE, AGENT)):
        names = changes(parent, rev)
        other = changes(parent, CARDS) | covered
        if other & names:
            raise ValueError(sorted(other & names))
        selected[rev] = names
        covered.update(names)
    files = {}
    for rev, names in [(CARDS, set()), *selected.items()]:
        with zipfile.ZipFile(
            io.BytesIO(git("archive", "--format=zip", rev, "--", *sorted(names)))
        ) as archive:
            for entry in archive.namelist():
                if not entry.endswith("/"):
                    files[entry] = archive.read(entry)
    # Overlay the Mira endpoint, API contract and integrated client from this
    # checkout including context and review controls before adding browser scenarios.
    # Keep the demo assets out of the runtime except for the shared CSS and image.
    for name in (
        "migrations/versions/0013_mira_choice.py",
        "src/phisinglenai/api/routes/verification.py",
        "src/phisinglenai/verification/guidance.py",
        "src/phisinglenai/verification/safety.py",
        "src/phisinglenai/api/routes/assessments.py",
        "src/phisinglenai/agents/advice.py",
        "frontend/src/services/safety.ts",
        "frontend/src/services/assessment.ts",
        "src/phisinglenai/verification/choices.py",
        "src/phisinglenai/verification/service.py",
        "tests/integration/test_assessment_persistence.py",
        "scripts/verify_restore.py",
        "frontend/src/services/verification.ts",
        "src/phisinglenai/agents/mira.py",
        "src/phisinglenai/api/main.py",
        "src/phisinglenai/api/middleware.py",
        "src/phisinglenai/observability/metrics.py",
        "tests/api/test_handover_contract.py",
        "tests/api/test_integration_contract.py",
        "tests/api/test_assessment_routes.py",
        "tests/integration/test_mira_chat.py",
        "tests/integration/test_advice.py",
        "tests/integration/test_verification.py",
        "tests/integration/test_access.py",
        "docs/specs/v4.1/ENG02_OpenAPI_v4.1.json",
        "frontend/src/services/api.generated.d.ts",
        "frontend/src/features/verification/MiraChat.tsx",
        "frontend/src/services/mira.ts",
        "frontend/src/styles/mira-chat.css",
        "frontend/src/app/App.tsx",
        "frontend/src/app/Mira.tsx",
        "frontend/src/app/miraMotion.ts",
        "frontend/src/features/admin/ReferenceCheck.tsx",
        "frontend/src/features/admin/KnowledgeReview.tsx",
        "frontend/src/features/admin/Reports.tsx",
        "frontend/src/features/verification/ContextPanel.tsx",
        "frontend/src/services/history.ts",
        "frontend/src/services/statusVi.ts",
        "frontend/tests/status-vi.test.mjs",
        "frontend/tests/assessment.test.mjs",
        "frontend/tests/admin.browser.mjs",
        "frontend/tests/test_admin_browser.py",
        "frontend/src/features/assessment/AssessmentPage.tsx",
        "frontend/src/features/assessment/HistoryPage.tsx",
        "frontend/src/features/verification/VerificationPage.tsx",
        "frontend/src/features/verification/MiraGuide.tsx",
        "frontend/tests/test_assessment_browser.py",
        "frontend/src/features/verification/Feedback.tsx",
        "frontend/src/features/assessment/Preferences.tsx",
        "frontend/src/main.tsx",
        "frontend/src/styles/mira.css",
        "frontend/vite.config.ts",
        "frontend/tests/browser.mjs",
        "frontend/tests/check-build.mjs",
        "frontend/tests/mira-workbench.mjs",
        "docs/specs/v4.1/mira.css",
        "docs/specs/v4.1/mira.webp",
        "docs/specs/v4.1/phishlens-theme.css",
        "docs/specs/v4.1/ENG02_Workbench_Demo_2026-12-17.html",
        "docs/specs/v4.1/ENG02_Admin_Dashboard_2026-12-17.html",
    ):
        files[name] = (ROOT / name).read_bytes()

    # Limit the timing fix to a single pinned test. Clock quantization can
    # place a completed rejection exactly on the exclusive upper boundary.
    timing = "tests/integration/test_agentops.py"
    previous_clock = "    cutoff = datetime.now(UTC).isoformat()\n    confirm(api, path, current)"
    code = files[timing].decode().replace("\r\n", "\n")
    if code.count(previous_clock) != 1:
        raise ValueError("unexpected clock fixture")
    replacement = (ROOT / "v1/cutoff.txt").read_text(encoding="utf8").rstrip()
    files[timing] = code.replace(previous_clock, replacement).encode()

    # Match the serving coverage policy, UI reason and routed replay assertions
    # before applying the V1-specific optimizations to the pinned service.
    for name in (
        "src/phisinglenai/snapshots/parser.py",
        "src/phisinglenai/orchestrator/service.py",
        "frontend/src/features/assessment/AssessmentReport.tsx",
        "tests/integration/test_handover.py",
        "tests/integration/test_model_replay.py",
        "tests/integration/test_orchestrator.py",
        "tests/integration/test_replay_burst.py",
        "tests/unit/test_snapshots.py",
    ):
        files[name] = (ROOT / name).read_bytes()

    def edit(source, old, new):
        if source.count(old) != 1:
            raise ValueError("unexpected assembly anchor")
        return source.replace(old, new)

    def insert(name, anchor, value):
        source = files[name].decode().replace("\r\n", "\n")
        if source.count(anchor) != 1:
            raise ValueError(f"Unknown anchor in {name}")
        files[name] = source.replace(anchor, value + "\n" + anchor).encode()

    insert(
        "src/phisinglenai/agents/advice.py",
        '    if not known or any(f.answer == "UNKNOWN" for f in facts.values()):',
        (ROOT / "v1/context_advice.txt").read_text(encoding="utf8").rstrip(),
    )

    insert(
        "src/phisinglenai/inference/b1.py",
        "        # Index just the required fields.",
        "        from .replay_native import forest\n        value = forest(self, numeric)\n        if value is not None:\n            return value",
    )
    insert(
        "src/phisinglenai/evidence/explain.py",
        "    at = model.roots",
        "    from phisinglenai.inference.replay_native import contributions as accelerated\n    value = accelerated(model, x, reference, _WEIGHTS, deadline)\n    if value is not None:\n        return value",
    )

    insert(
        "frontend/tests/test_assessment_browser.py",
        "                for num, prompt, why in (",
        """                from phisinglenai.agents.vn_scope8.evidence import SLOTS
                for topic, slots in SLOTS.items():
                    for number, codes in enumerate(slots):
                        for code in codes:
                            db.execute("INSERT INTO app.context_code VALUES (%s,%s,%s,%s,'guide')",
                                       (release,topic,code,number))""",
    )
    insert(
        "frontend/tests/browser.mjs",
        "  await page.getByText('Nhập câu trả lời ngắn').click()",
        (ROOT / "v1/browser-flow.mjs").read_text(encoding="utf8").rstrip(),
    )
    insert(
        "frontend/tests/test_assessment_browser.py",
        "        save = app.state.telemetry._save",
        """        import os
        if os.getenv("PLA_PROFILE_B1")=="1" and settings.model_root:
            from tests.latency_probe import install
            install(app,pool)""",
    )
    load_test = "tests/integration/test_replay_burst.py"
    insert(
        load_test,
        "        report = []",
        """        total_users = 30 if os.getenv("PLA_DISTINCT_USERS") == "1" else 1
        users = [case.auth] + [grant(case, identity, "USER")[1] for _ in range(total_users-1)]""",
    )
    original = files[load_test].decode().replace("\r\n", "\n")
    binding = "json=body, headers=case.auth"
    if original.count(binding) != 1:
        raise ValueError("Unknown load test")
    original = original.replace(binding, "json=body, headers=users[i % total_users]")

    original = edit(
        original,
        "with socket() as left, socket() as right:",
        """from contextlib import ExitStack
        count = int(os.getenv("PLA_TEST_WORKERS","2"))
        assert count in {2,4,6}
        with ExitStack() as stack:
            endpoints = [stack.enter_context(socket()) for _ in range(count)]""",
    )
    original = edit(original, "for sock in (left, right):", "for sock in endpoints:")
    original = edit(original, "for sock in (left, right)]", "for sock in endpoints]")
    original = edit(
        original, "case.settings, [left, right], tmp_path", "case.settings, endpoints, tmp_path"
    )
    original = edit(original, "(i + i // 12) % 2", "(i + i // 12) % count")
    original = edit(original, "mode=mode,", "mode=mode, users=total_users, workers=count,")
    # The test server closes idle sockets after one second. Retire them earlier
    # on the client. A failed POST is never replayed by the harness.
    original = edit(
        original,
        "httpx.Client(trust_env=False, timeout=20)",
        "httpx.Client(trust_env=False, timeout=20, limits=httpx.Limits(max_keepalive_connections=40,keepalive_expiry=0.45))",
    )
    original = edit(
        original,
        "row, results = measure(analyze, concurrency, 60)",
        "from tests.latency_probe import sample_database\n                        row, results = sample_database(case.db.owner, analyze, concurrency, 60, mode)",
    )
    files[load_test] = original.encode()
    browser = "frontend/tests/test_assessment_browser.py"
    source = files[browser].decode()
    source = edit(
        source,
        "    pool = Database(dsn)",
        """    import os
    width=int(os.getenv("PLA_TEST_POOL","5"))
    assert width in (4,5,8,10,16)
    pool = Database(dsn,pool_size=width)""",
    )
    source = edit(
        source,
        "    pool = Database(dsn,pool_size=width)",
        """    if settings.env == 'replay':
        os.environ["PLA_TRACE_SPOOL"] = str(log_path.with_suffix(".sqlite3").resolve())
    pool = Database(dsn,pool_size=width)""",
    )
    files[browser] = source.encode()

    from optimize import apply

    apply(files)
    overlay = ROOT / "v1/overlay"
    for name in (
        "src/phisinglenai/inference/replay_native.py",
        "src/phisinglenai/persistence/replay_warm.py",
        "src/phisinglenai/observability/durable.py",
        "src/phisinglenai/persistence/wire.py",
        "src/phisinglenai/agents/guided.py",
        "src/phisinglenai/agents/v1_decisions.json",
        "tests/latency_probe.py",
        "tests/unit/test_v1_gemini.py",
        "tests/unit/test_v1_guided.py",
        "tests/unit/test_v1_input.py",
        "tests/unit/test_v1_admission.py",
        "tests/unit/test_v1_features.py",
        "src/phisinglenai/agents/v1_review.json",
        "src/phisinglenai/agents/reference_review.py",
        "src/phisinglenai/agents/gemini_explain.py",
        "src/phisinglenai/agents/context_bridge.py",
        "src/phisinglenai/agents/local_input.py",
        "tests/integration/test_v1_journal.py",
        "tests/integration/test_v1_trace.py",
        "tests/integration/test_v1_connected.py",
        "tests/integration/test_v1_model.py",
    ):
        if name in files:
            raise ValueError(name)
        files[name] = (overlay / name).read_bytes()
    from status_vi import apply as vietnamese_status

    vietnamese_status(files)
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}
    if not DEST.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError("Destination must be inside the integration worktree")
    lock = DEST / ".v1-files.json"
    if lock.is_symlink():
        raise ValueError("Unexpected manifest link")
    previous = json.loads(lock.read_bytes()) if lock.exists() else {}
    if previous.keys() - files.keys():
        raise ValueError("Stale build. Use a clean dedicated worktree.")
    for name in files:
        path = DEST / name
        if not path.resolve().is_relative_to(DEST.resolve()) or (
            path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() != previous.get(name)
        ):
            raise ValueError(f"Unmanaged or modified file: {path}")
    for name, data in files.items():
        path = DEST / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or hashes[name] != previous.get(name):
            path.write_bytes(data)
    lock.write_text(json.dumps(hashes, sort_keys=True), encoding="utf8")
    print(len(files), hashlib.sha256(lock.read_bytes()).hexdigest(), DEST)


if __name__ == "__main__":
    assemble()
