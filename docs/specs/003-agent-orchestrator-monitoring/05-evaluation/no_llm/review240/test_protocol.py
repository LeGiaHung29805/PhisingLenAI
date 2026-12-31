"""Offline data contract checks. Nothing here enters the two frozen predictors."""
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
E = runpy.run_path(str(ROOT / "evaluate.py"))
load = E["load"]
inputs = load(ROOT / "input.json")
gold = load(ROOT / "oracle.json")
kb = load(E["ARTIFACTS"][0])


class Measurement(unittest.TestCase):
    def test_lock_and_pair_contract(self):
        E["locked"]("corpus.lock.json", [ROOT / "input.json", ROOT / "oracle.json"])
        E["validate"](inputs, gold, kb)
        self.assertEqual(sum(len(x["turns"]) for x in inputs), 1680)
        self.assertEqual(E["audit"](inputs), load(ROOT / "results.json")["audit"])

    def test_leaks(self):
        with self.assertRaises(ValueError):
            E["predict"]([dict(inputs[0], register="north")], "REVIEW")
        with self.assertRaises(ValueError):
            E["audit"](load(E["V2"] / "standard.json"))
        with self.assertRaises(ValueError):
            E["locked"]("freeze.json", E["ARTIFACTS"][:-1])
        with self.assertRaises(ValueError):
            E["validate"](inputs, gold[:-2], kb)
        with self.assertRaises(ValueError):
            E["score"](inputs, gold, {}, kb)

    def test_no_history_can_pass_both(self):
        result = load(ROOT / "results.json")
        for model in E["MODELS"]:
            self.assertEqual(result["metrics"][model + "_reset"]["both_final"], [0, 240])

    def test_constant_abstain_is_not_understanding(self):
        fallback = {"topic": None, "mode": "CLARIFY", "facts": [], "reply": E["E"]["FALLBACK"]["CLARIFY"]}
        abstain = {x["id"]: [fallback] * len(x["turns"]) for x in inputs}
        counts, _, _ = E["score"](inputs, gold, abstain, kb)
        self.assertEqual(counts["false_attribution"][0], 0)
        self.assertEqual(counts["both_final"], [0, 240])
        self.assertEqual(counts["missed_update"], [320, 320])

    def test_guard_and_order(self):
        for model, path in E["MODELS"].items():
            sample = inputs[:12]
            self.assertEqual(E["predict"](sample, model), E["predict"](sample[::-1], model))
            for op in ("open('oracle.json')", "socket.socket()", "subprocess.Popen([])"):
                code = ("import runpy, socket, subprocess; runpy.run_path(" + repr(str(path)) +
                        ",run_name='__main__'); " + op)
                result = subprocess.run([sys.executable, "-I", "-S", "-c", code],
                                        capture_output=True, input="", text=True, timeout=10)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("offline boundary", result.stderr)

    def test_post_eval_cards(self):
        cards = load(E["KB"] / "dialogue-scope.json")["cards"]
        seen = {E["E"]["fold"](t) for x in inputs for t in x["turns"]}
        self.assertEqual(len(cards), 12)
        self.assertEqual({x["group"] for x in cards}, set(kb["groups"]))
        for card in cards:
            states = kb["groups"][card["group"]]["states"]
            self.assertTrue(card["initial"] in states and card["update"] in states)
            self.assertTrue(card["question"].endswith("?") and card["template"])
            self.assertGreaterEqual(len(card["entities"]), 5)
            for k in ["anchor", "personal", "unrelated"]:
                self.assertNotIn(E["E"]["fold"](card[k]), seen)
        self.assertNotIn("dialogue-scope.json", [p.name for p in E["ARTIFACTS"]])


if __name__ == "__main__":
    unittest.main()
