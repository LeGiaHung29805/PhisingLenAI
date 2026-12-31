"""Check the pinned composition without touching the active build."""

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import assemble


class Composition(unittest.TestCase):
    def test_rebuild_and_preserve_local_edits(self):
        with (
            tempfile.TemporaryDirectory(dir=assemble.ROOT / "artifacts") as folder,
            patch.object(assemble, "DEST", Path(folder)),
        ):
            assemble.assemble()
            lock = Path(folder) / ".v1-files.json"
            before = hashlib.sha256(lock.read_bytes()).digest()
            page = Path(folder) / "frontend/src/features/verification/VerificationPage.tsx"
            source = page.read_bytes()
            self.assertEqual(source.count(b"<ContextPanel "), 1)
            self.assertIn(b"<MiraGuide ", source)
            self.assertTrue((Path(folder) / "docs/specs/v4.1/mira.webp").is_file())
            for module in (
                "features/verification/ContextPanel.tsx",
                "features/admin/ReferenceCheck.tsx",
                "services/statusVi.ts",
                "services/history.ts",
            ):
                relative = Path("frontend/src") / module
                self.assertEqual((Path(folder) / relative).read_bytes(), (assemble.ROOT / relative).read_bytes())
            reports = (Path(folder) / "frontend/src/features/admin/Reports.tsx").read_bytes()
            self.assertIn(b"current.sha256 !== receipt.sha256", reports)
            self.assertIn(b"services/statusVi", reports)
            self.assertIn(b"pauseQuestion={pauseQuestion}", source)
            page.unlink()
            assemble.assemble()
            self.assertEqual(page.read_bytes(), source)
            self.assertEqual(hashlib.sha256(lock.read_bytes()).digest(), before)
            page.write_bytes(b"local change")
            with self.assertRaisesRegex(ValueError, "Unmanaged or modified"):
                assemble.assemble()
            self.assertEqual(page.read_bytes(), b"local change")
            self.assertEqual(hashlib.sha256(lock.read_bytes()).digest(), before)

    def test_overlapping_input_is_rejected(self):
        with patch.object(assemble, "LATENCY", assemble.CARDS), self.assertRaises(ValueError):
            assemble.assemble()


if __name__ == "__main__":
    unittest.main()
