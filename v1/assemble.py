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
    # Limit the timing fix to a single pinned test. Clock quantization can
    # place a completed rejection exactly on the exclusive upper boundary.
    timing = "tests/integration/test_agentops.py"
    previous_clock = "    cutoff = datetime.now(UTC).isoformat()\n    confirm(api, path, current)"
    code = files[timing].decode().replace("\r\n", "\n")
    if code.count(previous_clock) != 1:
        raise ValueError("unexpected clock fixture")
    replacement = (ROOT / "v1/cutoff.txt").read_text(encoding="utf8").rstrip()
    files[timing] = code.replace(previous_clock, replacement).encode()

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

    page = "frontend/src/features/verification/VerificationPage.tsx"
    insert(page, "import { Feedback } from './Feedback'", "import { ContextPanel } from './ContextPanel'")
    insert(
        page,
        '      <div className="actions footer-actions">',
        """      {active && <ContextPanel key={session.session_id + '-' + session.session_version}
        account={account} assessment={item.assessment_id} session={session}
        locked={busy || !!error} refresh={reload}/>}""",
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
    from optimize import apply

    apply(files)
    review_page = "frontend/src/features/admin/KnowledgeReview.tsx"
    insert(
        review_page,
        "import { Schedule } from './Editorial'",
        "import { ReferenceCheck } from './ReferenceCheck'",
    )
    insert(
        review_page,
        "    {has('KB_EDITOR') && <SourceForm key={epoch}/>}",
        "    {import.meta.env.VITE_LOCAL_AGENT === '1' && <ReferenceCheck/>}",
    )
    overlay = ROOT / "v1/overlay"
    for name in (
        "frontend/src/features/admin/ReferenceCheck.tsx",
        "frontend/src/features/verification/ContextPanel.tsx",
        "src/phisinglenai/inference/replay_native.py",
        "tests/unit/test_v1_gemini.py",
        "tests/unit/test_v1_input.py",
        "src/phisinglenai/agents/v1_review.json",
        "src/phisinglenai/agents/reference_review.py",
        "src/phisinglenai/agents/gemini_explain.py",
        "src/phisinglenai/agents/context_bridge.py",
        "src/phisinglenai/agents/local_input.py",
        "tests/integration/test_v1_connected.py",
        "tests/integration/test_v1_model.py",
    ):
        if name in files:
            raise ValueError(name)
        files[name] = (overlay / name).read_bytes()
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
