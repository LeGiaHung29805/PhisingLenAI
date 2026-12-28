"""Optional M12 coverage counts from the actual in-process FastAPI requests."""

import json
import os
from collections import Counter
from pathlib import Path
from threading import Lock

import pytest


@pytest.fixture(scope="session", autouse=True)
def record_http_matrix():
    folder = os.getenv("M12_EVIDENCE_DIR")
    if not folder:
        yield
        return
    from fastapi import FastAPI

    from tests.api.test_integration_contract import API

    counts = Counter()
    lock = Lock()
    original = FastAPI.__call__

    async def measure(app, scope, receive, send):
        if scope["type"] != "http":
            return await original(app, scope, receive, send)

        async def intercept(message):
            if message["type"] == "http.response.start":
                # No raw path parameters, token, body, timing, owner or query string.
                template = getattr(scope.get("route"), "path", None)
                method = scope["method"]
                if method.lower() in API["paths"].get(template, {}):
                    with lock:
                        counts[method + " " + template, message["status"]] += 1
            await send(message)

        return await original(app, scope, receive, intercept)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(FastAPI, "__call__", measure)
        yield
    matrix = {}
    for path, methods in API["paths"].items():
        for method in methods:
            key = method.upper() + " " + path
            matrix[key] = {str(status): n for (name, status), n in sorted(counts.items()) if name == key}
    output = Path(folder)
    output.mkdir(exist_ok=True, parents=True)
    (output / "http-matrix.json").write_text(json.dumps(matrix, indent=2) + "\n", encoding="utf8")
