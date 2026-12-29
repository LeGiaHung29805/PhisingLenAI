"""Initialize a bounded replay pool before accepting requests. Never cache a decision."""

import os
from contextlib import ExitStack

from phisinglenai.assessment.service import select_deployment


def prefill(engine):
    if os.getenv("PLA_PREFILL") != "1":
        return
    with ExitStack() as stack:
        connections = [stack.enter_context(engine.connect()) for _ in range(engine.pool.size())]
        for connection in connections:
            with connection.begin():
                for _ in range(6):
                    select_deployment(connection, "B1")
                    select_deployment(connection, "B1", lock=True)
