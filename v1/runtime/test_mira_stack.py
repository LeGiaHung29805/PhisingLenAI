"""Local safeguards for Mira. Run with the assembled app's Python on Windows."""

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import stack


class MiraStack(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.home = Path(root.name)
        self.enterContext(patch.object(stack, "HOME", self.home))
        stack.write("public.json", {})
        self.source = self.home / "input"
        self.source.mkdir()

    def test_incomplete_or_invalid_archive_does_not_go_live(self):
        with self.assertRaises(ValueError):
            stack.install_review(self.source)
        for number in range(29):
            (self.source / f"{number}.html.gz").write_bytes(b"bad archive")
        with patch.object(stack, "verify_archive", side_effect=ValueError("wrong digest")):
            with self.assertRaisesRegex(ValueError, "wrong digest"):
                stack.install_review(self.source)
        self.assertFalse((self.home / "review-sources").exists())
        self.assertEqual(len(list(self.home.iterdir())), 2)

    def test_existing_archive_is_verified_in_place(self):
        target = self.home / "review-sources"
        target.mkdir()
        original = target / "sample.html.gz"
        original.write_bytes(b"previous")
        with patch.object(stack, "verify_archive") as verify:
            stack.install_review(self.source)
            verify.assert_called_once_with(target)
        self.assertEqual(original.read_bytes(), b"previous")
        self.assertEqual(stack.review_archive(), target)

    def test_readiness_rejects_stale_manifest_and_changed_entry(self):
        entry = self.home / "ui/index.html"
        entry.parent.mkdir()
        entry.write_bytes(b"Mira")
        with patch.object(stack, "build_id", return_value="new"):
            self.assertFalse(stack.ui_matches())
            digest = hashlib.sha256(entry.read_bytes()).hexdigest()
            stack.write("built.json", {"manifest": "old", "entry": digest})
            self.assertFalse(stack.ui_matches())
            stack.write("built.json", {"manifest": "new", "entry": digest})
            self.assertTrue(stack.ui_matches())
            entry.write_bytes(b"unrelated")
            self.assertFalse(stack.ui_matches())


if __name__ == "__main__":
    unittest.main()
