"""Single-process pilot checks. Measures only local preview + confirmation, no HTTP or DB."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import runpy
import time

HERE = Path(__file__).resolve().parent
agent = runpy.run_path(str(HERE / "scope.py"))
Session = runpy.run_path(str(HERE / "session.py"))["VerifiedSession"]


def run_case(number):
    card = list(agent["cards"].values())[number % 12]
    key = ("fixture", "assessment", str(number))
    s = Session(agent["Scope"](), *key, expires_at=time.monotonic()+60)
    durations = []
    trace_schema = {"route", "mode", "llm_calls", "duration_ms", "facts"}
    head = 0
    passed = True
    for text, mode in ((card["anchor"], "ANSWER"), (card["unrelated"], "OTHER"),
                       (card["personal"], "ANSWER"), ("Nhắc lại cho tôi", "ANSWER")):
        start = time.monotonic()
        timer = time.perf_counter()
        reply, token, trace = s.preview(key, head, text, start+5)
        if set(trace) != trace_schema or trace["llm_calls"] or trace["route"] != "LOCAL_ONLY":
            raise ValueError("trace contract")
        if token is not None:
            head, reply = s.confirm(key, head, token)
        passed &= reply["mode"] == mode
        durations.append(1000*(time.perf_counter()-timer))
    passed &= card["update"] in reply["facts"]
    s.delete(key, head)
    try:
        s.preview(key, head, "Nhắc lại", time.monotonic()+5)
    except PermissionError:
        return passed, durations
    raise ValueError("deleted session reused")


def race():
    key = ("fixture", "assessment", "race")
    s = Session(agent["Scope"](), *key, expires_at=time.monotonic()+20)
    _, token, _ = s.preview(key, 0, "Ngân hàng đang xử lý", time.monotonic()+10)
    def attempt(_):
        try:
            s.confirm(key, 0, token)
            return 1
        except ValueError:
            return 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        if sum(pool.map(attempt, range(16))) != 1:
            raise ValueError("confirmation replay")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--sessions", type=int, default=48)
    args = parser.parse_args()
    if not (1 <= args.workers <= 16 and 1 <= args.sessions <= 1000):
        parser.error("workers 1..16 and sessions 1..1000")
    race()
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        cases = list(pool.map(run_case, range(args.sessions)))
    times = sorted(t for _, ts in cases for t in ts)
    print(json.dumps(dict(sessions=len(cases), workers=args.workers, turns=len(times),
                          answered_as_expected=sum(ok for ok, _ in cases),
                          p50_ms=round(times[(len(times)-1)//2], 2),
                          p95_ms=round(times[(95*len(times)-1)//100], 2),
                          elapsed_s=round(time.monotonic()-start, 3), confirmation_race="1/16",
                          unexpected_trace_fields=0)))
    if not all(ok for ok, _ in cases):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
