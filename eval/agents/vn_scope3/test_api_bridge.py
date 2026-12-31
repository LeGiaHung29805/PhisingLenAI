"""Opt-in integration. Use the backend worktree interpreter and a test database."""
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
bridge=runpy.run_path(str(HERE.parent/"vn_scope2/test_api_bridge.py"))
database=bridge["database"]
scenario=bridge["scenario"]


def test_vn3_http_db_context_bridge(database,scenario,monkeypatch):
    fixture=bridge["test_http_db_context_bridge"]
    engine=runpy.run_path(str(HERE/"agent.py"))
    monkeypatch.setitem(fixture.__globals__,"engine",engine)
    fixture(database,scenario)
