"""Offline regression tests for release checks. Run with the assembled interpreter."""

import unittest
from copy import deepcopy

from job_proof import latency_gate


class LatencyGate(unittest.TestCase):
    def setUp(self):
        self.burst = [{"mode": "B1", "concurrency": n, "p95_ms": 149.99} for n in (10, 30)]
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
        self.same = [{"samples": [dict(r, parallel=r["concurrency"]) for r in self.burst]}]

    def check(self, *groups):
        return latency_gate(self.burst, [self.burst], list(groups), self.same)

    def test_strict_less_than_including_twenty(self):
        self.assertTrue(self.check(self.http, self.tls)["passed"])
        self.tls[1]["client"]["p95_ms"] = 150.0
        result = self.check(self.http, self.tls)
        self.assertFalse(result["passed"])
        self.assertEqual(
            result["failed_levels"], [{"run": "pg18-steady-2", "parallel": 20, "p95_ms": 150.0}]
        )

    def test_mandatory_durable_tls_and_receipts(self):
        for key, bad in (("fsync", "off"), ("synchronous_commit", "off"), ("paired_ingress", 599)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                data = deepcopy(self.tls)
                data[-1][key] = bad
                self.check(self.http, data)

    def test_cannot_substitute_diagnostic_or_omit_slow_level(self):
        for changes in ({"plan": "generic"}, {"workers": 10, "pool": 4}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.check(self.http, [dict(r, **changes) for r in self.tls])
        with self.assertRaises(ValueError):
            self.check(self.http, self.tls[:-1])
        self.http[-1]["client"]["p95_ms"] = float("nan")
        with self.assertRaises(ValueError):
            self.check(self.http, self.tls)


if __name__ == "__main__":
    unittest.main()
