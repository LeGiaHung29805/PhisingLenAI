"""Offline regression tests for release checks. Run with the assembled interpreter."""

import json
import sqlite3
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import stack
from job_proof import latency_gate, trace_evidence
from queue_proof import distinct_runs, drill, validate_shared


class LatencyGate(unittest.TestCase):
    def test_shared_requires_two_ordinary_bursts(self):
        load = {"fresh": {"n": 20}, "reused": {"n": 40}}
        run = {"accounts": ["member"], "warmSockets": False, "samples": [{}, {}, load]}
        validate_shared([run, deepcopy(run)])
        for invalid in (
            [run],
            [run, {**run, "warmSockets": True}],
            [run, {**run, "accounts": ["member", "other"]}],
        ):
            with self.assertRaises(ValueError):
                validate_shared(invalid)
        changed = deepcopy(run)
        changed["samples"][2]["fresh"]["n"] = 21
        with self.assertRaises(ValueError):
            validate_shared([run, changed])

    def setUp(self):
        self.burst = [
            {"mode": "B1", "concurrency": n, "p95_ms": 149.99} for n in (10, 30)
        ]
        self.http = [
            {
                "users": n,
                "workers": 6,
                "pool": 8,
                "client": {"p95_ms": 149.99},
                "n": n * 20,
                "paired_ingress": n * 20,
            }
            for n in (10, 20, 30)
        ]
        self.tls = [
            dict(r, transport="HTTPS edge", fsync="on", synchronous_commit="on")
            for r in deepcopy(self.http)
        ]
        self.same = [
            {"samples": [dict(r, parallel=r["concurrency"]) for r in self.burst]}
        ]

    def check(self, *groups):
        return latency_gate(self.burst, [self.burst], list(groups), self.same)

    def test_strict_less_than_including_twenty(self):
        self.assertTrue(self.check(self.http, self.tls)["passed"])
        self.tls[1]["client"]["p95_ms"] = 150.0
        result = self.check(self.http, self.tls)
        self.assertFalse(result["passed"])
        self.assertEqual(
            result["failed_levels"],
            [{"run": "pg18-steady-2", "parallel": 20, "p95_ms": 150.0}],
        )

    def test_requiring_separate_captures(self):
        with TemporaryDirectory() as folder:
            paths = [Path(folder) / key for key in ("first", "second")]
            for p in paths:
                p.mkdir()
                (p / "steady.json").write_text(p.name, encoding="ascii")
            copies = [p / "steady.json" for p in paths]
            distinct_runs(paths, copies)
            with self.assertRaises(ValueError):
                distinct_runs(paths, copies[:1])
            with self.assertRaises(ValueError):
                distinct_runs([paths[0], paths[0]], copies)
            copies[1].write_bytes(copies[0].read_bytes())
            with self.assertRaises(ValueError):
                distinct_runs(paths, copies)

    def test_mandatory_durable_tls_and_receipts(self):
        for key, bad in (
            ("fsync", "off"),
            ("synchronous_commit", "off"),
            ("paired_ingress", 599),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                data = deepcopy(self.tls)
                data[-1][key] = bad
                self.check(self.http, data)

    def test_cannot_substitute_diagnostic_or_omit_slow_level(self):
        for changes in (
            {"plan": "generic"},
            {"workers": 10, "pool": 4},
            {"admission_probe": 1},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.check(self.http, [dict(r, **changes) for r in self.tls])
        with self.assertRaises(ValueError):
            self.check(self.http, self.tls[:-1])
        self.http[-1]["client"]["p95_ms"] = float("nan")
        with self.assertRaises(ValueError):
            self.check(self.http, self.tls)


class DeliveryGate(unittest.TestCase):
    def test_durable_requires_empty_replay_and_delivery_once(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "test.log").write_text("3 passed", encoding="ascii")
            result = [["request_received", "access_checked", "request_finished"]]
            evidence = {
                "build": {"db": "pg18", "build": "checked"},
                "suite": {"stage": "restart", "passed": True},
                "crash": result,
                "outage": result,
                "crash-pending": [0, 0, 0],
                "outage-pending": [3, 0, 0],
                "lease": {"refused_overflow": True, "delivered": 1, "duplicates": 0},
            }
            for name, data in evidence.items():
                (folder / (name + ".json")).write_text(
                    json.dumps(data), encoding="ascii"
                )
            self.assertEqual(drill(folder, "pg18", "checked", True)["crash"], result)
            for key, bad in (
                ("crash", result * 2),
                ("outage", [["request_received"]]),
                ("outage-pending", [3, 0, 1]),
                ("lease", dict(evidence["lease"], duplicates=1)),
            ):
                file = folder / (key + ".json")
                file.write_text(json.dumps(bad), encoding="ascii")
                with self.subTest(field=key), self.assertRaises(ValueError):
                    drill(folder, "pg18", "checked", True)
                file.write_text(json.dumps(evidence[key]), encoding="ascii")

    def test_read_only_journal_health(self):
        with TemporaryDirectory() as tmp, patch.object(stack, "HOME", Path(tmp)):
            directory = Path(tmp) / "trace-journal"
            directory.mkdir()
            path = directory / "events.sqlite3"
            self.assertIsNone(stack.journal_counts())
            self.assertFalse(path.exists())
            db = sqlite3.connect(path)
            try:
                db.execute(
                    "CREATE TABLE pending(blocked INTEGER, tries INTEGER, created REAL)"
                )
                db.executemany(
                    "INSERT INTO pending VALUES (?,?,?)", [(0, 1, 30), (1, 3, 55)]
                )
                db.commit()
                with patch.object(stack.time, "time", return_value=120):
                    self.assertEqual(
                        stack.journal_counts(),
                        {
                            "pending": 1,
                            "blocked": 1,
                            "retries": 4,
                            "oldest_seconds": 90,
                        },
                    )
                self.assertEqual(
                    db.execute("SELECT count(*) FROM pending").fetchone(), (2,)
                )
            finally:
                db.close()

    def test_no_false_recovery_and_duplicate_commit(self):
        failed = {
            "states": ["23514"],
            "stages": ["request_received"],
            "ingress": 1,
            "losses": 1,
            "recovered": 0,
        }
        recovered = {
            "states": ["55P03"],
            "stages": ["request_received", "access_checked", "request_finished"],
            "ingress": 1,
            "losses": 0,
            "recovered": 1,
        }
        results = {
            "permanent": failed,
            "persistent_lock": {**failed, "states": ["55P03", "55P03"]},
            "lock": recovered,
            "slow": {**recovered, "states": ["57014"]},
            **{
                "ack-" + key: {"committed": 1, "count": 3, "ingress": 1, "losses": 0}
                for key in ("receipt", "ingress", "terminal")
            },
        }
        self.assertEqual(trace_evidence(results, True), results)
        for key, field, value in (
            ("lock", "recovered", 0),
            ("slow", "losses", 1),
            ("permanent", "states", ["23514", "23514"]),
            ("ack-terminal", "count", 4),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                trace_evidence({**results, key: {**results[key], field: value}}, True)


if __name__ == "__main__":
    unittest.main()
