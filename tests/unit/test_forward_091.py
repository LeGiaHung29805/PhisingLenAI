import numpy as np

from phisingml.training.forward_091 import forward91
from phisingml.training.leakage_guard import ROLES, check_split


def test_future_group_contaminated_by_missing_markup_is_kept_out():
    # A late row without HTML still excludes its earlier neighbour from fitting.
    g = np.repeat(np.arange(40),2)
    full = np.ones(len(g),bool)
    late = np.zeros_like(full)
    late[-5:] = True
    full[-5] = False
    for seed in (47,147,247,347,447):
        blocks, used = forward91(g,full,late,seed)
        assert len(used)==len(g)-2 and not set([74,75]).intersection(used)
        assert np.array_equal(blocks[-1],np.arange(76,80))
        proof = check_split({role:[(str(i),str(g[i])) for i in ix] for role,ix in zip(ROLES,blocks,strict=True)},
                            revision="pilot",grouping="time",seed=seed,fold=1,expected_ids=list(map(str,used)))
        assert proof["roles"]["held"]["n"]==4
