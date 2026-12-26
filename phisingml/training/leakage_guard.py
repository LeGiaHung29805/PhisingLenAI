"""Fail closed on row/group overlap and foreign thresholds. No dataset reads."""
from hashlib import sha256
import json
import math
import re

ROLES = ("learn", "cal", "tune", "held")


class LeakageError(ValueError):
    pass


def _digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


def _require(condition, message):
    if not condition:
        raise LeakageError(message)


def _id(value):
    _require(isinstance(value, str) and value.strip() == value and
             value.lower() not in ("", "none", "nan", "null", "-1"), "missing identity")
    return value


def _sha(value):
    _require(isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value), "invalid SHA256")
    return value


def check_split(rows, *, revision, grouping, seed, fold, expected_ids):
    """rows maps each role to stable (sample ID, final component ID) pairs."""
    _require(set(rows) == set(ROLES), "expected learn/cal/tune/held only")
    _require(type(seed) is int and type(fold) is int and fold >= 1, "invalid seed/fold")
    expected = [_id(i) for i in expected_ids]
    _require(len(set(expected)) == len(expected), "duplicate population ID")
    ids, owners, roles = set(), {}, {}
    for role in ROLES:
        pairs = []
        for sample, group in rows[role]:
            sample, group = _id(sample), _id(group)
            _require(sample not in ids, "duplicate sample in split")
            _require(owners.setdefault(group, role) == role, "group crosses roles")
            ids.add(sample)
            pairs.append((sample, group))
        _require(pairs, "empty role: "+role)
        roles[role] = dict(n=len(pairs), members_sha256=_digest(sorted(pairs)),
                           groups_sha256=_digest(sorted({g for _,g in pairs})))
    _require(ids == set(expected), "population mismatch")
    return dict(revision=_id(revision), grouping=_id(grouping), seed=seed, fold=fold, roles=roles)


def bind_cut(split, *, route, model_sha, calibration_sha, threshold, budget_per_mille):
    """Seal immediately after choosing the cut on tune only, before held scoring."""
    _require(isinstance(split, dict) and set(split)=={"revision","grouping","seed","fold","roles"}
             and set(split["roles"])==set(ROLES), "missing split evidence")
    for role in ROLES:
        record = split["roles"][role]
        _require(record.get("n",0)>0, "empty role")
        _sha(record.get("members_sha256"))
        _sha(record.get("groups_sha256"))
    _require(type(threshold) in (int,float) and math.isfinite(threshold) and
             0 <= threshold <= math.nextafter(1.,math.inf), "invalid probability cut")
    _require(type(budget_per_mille) is int and 0 < budget_per_mille < 1000, "invalid budget")
    return dict(schema=1, source="tune", split_sha256=_digest(split), route=_id(route),
                model_sha=_sha(model_sha), calibration_sha=_sha(calibration_sha),
                threshold=float(threshold), budget_per_mille=budget_per_mille)


def verify_cut(saved, split, *, pinned_sha, **actual):
    """Use an independently pinned digest, never one computed from untrusted input."""
    _require(isinstance(saved,dict) and _digest(saved)==_sha(pinned_sha), "unverified cut evidence")
    _require(saved==bind_cut(split, **actual), "incompatible split, model, calibration or threshold")
    return saved["threshold"]


def pin_cut(saved):
    return _digest(saved)
