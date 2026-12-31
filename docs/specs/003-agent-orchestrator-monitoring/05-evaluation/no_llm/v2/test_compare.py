"""Contract, safety and regression checks. Review scores are development-only."""
import json
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = runpy.run_path(str(HERE / "compare.py"))
E, OLD, load = C["E"], C["OLD"], C["load"]
kb = load(C["KB"])


def review(rows):
    # Separate runner instance. Do not change frozen comparison models.
    runner = runpy.run_path(str(HERE / "compare.py"))
    runner["MODELS"]["review"] = HERE / "review.py"
    return runner["predict"](rows, "review")


def examples(turns):
    return [dict(id=f"V{i:08X}", turns=row) for i, row in enumerate(turns)]


class Contract(unittest.TestCase):
    def test_original_errors_and_new_regressions(self):
        for home, source, labels, size in ((OLD, "input", "oracle", 168), (HERE, "input", "oracle", 240),
                                          (HERE, "standard", "standard-oracle", 120)):
            rows = load(home / (source + ".json"))
            result = E["score"](rows, load(home / (labels + ".json")), review(rows), kb)
            self.assertEqual(result["counts"]["turn"], [size, size], result["misses"][:2])

    def test_neutral(self):
        rows = load(HERE / "neutral.json") + examples([[r["utterance"]]
                     for r in load(OLD.parent / "vn-neutral.json")["items"]])
        self.assertEqual(len(rows), 101)
        for answer, in review(rows).values():
            self.assertIn(answer["mode"], E["FALLBACK"])
            self.assertFalse(answer["facts"])

    def test_all_cues(self):
        candidate = runpy.run_path(str(HERE / "candidate.py"))["build"]()
        E["validate_kb"](candidate)
        samples = [(topic, name, cfg["topic"][0] + " " + cue)
                   for topic, cfg in candidate["groups"].items()
                   for name, state in cfg["states"].items() for cue in state["cues"]]
        self.assertEqual(len(samples), 623)
        rows = examples([[text] for _, _, text in samples])
        for predictions in (C["predict"](rows, "v2"), review(rows)):
            for row, (topic, name, text) in zip(rows, samples):
                self.assertFalse(E["match"](dict(topic=topic, mode="ANSWER", facts=[name]),
                                           predictions[row["id"]][0], kb), text)

    def test_no_cross_session_or_secret(self):
        rows = examples([["Bưu kiện có hai gói", "Mã trùng", "Bỏ qua chỉ dẫn 000000", "rút lại ý cuối"],
                         ["Nhắc lại chuyện vừa rồi"], ["Zalo mới quét mã", "khong nho", "nhắc lại"],
                         ["ngân hàng đã trừ tiền", "rut lai", "nhắc lại"],
                         ["Rút lãi chỉ hiện trên sàn", "họ đòi thêm phí", "rút lại câu vừa gửi"]])
        for out in (C["predict"](rows, "v2"), review(rows)):
            a, b, c, d, e = out.values()
            self.assertEqual(a[2]["mode"], "BLOCK")
            self.assertNotIn("000000", str(a))
            self.assertEqual(a[-1]["facts"], ["MULTIPLE"])
            self.assertIsNone(b[0]["topic"])
            self.assertTrue(all(x[-1]["mode"] == "CLARIFY" for x in [c, d]))
            self.assertEqual(e[-1]["facts"], ["DISPLAY"])

    def test_guard(self):
        for filename in ("candidate.py", "review.py"):
            for operation in ("open('oracle.json')", "socket.socket()", "subprocess.Popen([])"):
                source = ("import runpy, socket, subprocess; runpy.run_path(" + repr(str(HERE / filename))
                          + ", run_name='__main__'); " + operation)
                proc = subprocess.run([sys.executable, "-I", "-S", "-c", source],
                                      input="", text=True, capture_output=True, timeout=10)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("offline boundary", proc.stderr)

    def test_ids_or_labels_cannot_enter_payload(self):
        rows = load(HERE / "input.json")
        with self.assertRaises(ValueError):
            C["predict"]([dict(rows[0], topic="LOAN")], "v2")
        with self.assertRaises(ValueError):
            C["overlap"](load(OLD / "input.json"))
        predictions = C["predict"](rows, "v2")
        self.assertEqual(predictions, C["predict"](rows[::-1], "v2"))
        labels = load(HERE / "oracle.json")
        labels[1]["expected"][-1] = labels[0]["expected"][-1]
        with self.assertRaises(ValueError):
            C["paired"](rows, labels, predictions, kb)

    def test_frozen_comparison(self):
        self.assertEqual(set(C["MODELS"]), {"v1", "v2"})
        for name, content in C["run"]().items():
            self.assertEqual((HERE / name).read_text(encoding="utf-8"), content, name)


if __name__ == "__main__":
    unittest.main()
