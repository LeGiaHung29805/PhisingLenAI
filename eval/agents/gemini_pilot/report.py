"""Recompute summary without credentials, response bodies or vector data."""
from collections import Counter
import argparse
import json
import math
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
RUN = runpy.run_path(str(HERE / "run.py"))
RANKING = RUN["ranking"]
OUT = RUN["OUT"]


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def observed():
    smoke = read(OUT / "smoke.json")
    log = (OUT / "observations.jsonl").read_text(encoding="utf8").splitlines()
    batch, *rows = [json.loads(line) for line in log]
    ranking = batch["retrieval"]
    if not batch["embedding"]["valid"] or not ranking:
        raise ValueError("Embedding failed, cannot score retrieval")
    return dict(smoke_embedding=smoke["embedding"], embedding=batch["embedding"],
                plans=[smoke["plan"]] + [r["sample"] for r in rows], ranks=ranking["results"])


def latency(values):
    if not values:
        return None
    ts = sorted(values)
    return dict(n=len(ts), p50=ts[math.ceil(len(ts)*.5)-1], p95=ts[math.ceil(len(ts)*.95)-1])


def paid_estimate(plans):
    # Only price observed Standard Flash 3.6 text usage at the December 2026 rates.
    known = [x for x in plans if x.get("model_version") == "gemini-3.6-flash"
             and type(x.get("promptTokenCount")) is int and type(x.get("totalTokenCount")) is int
             and x["totalTokenCount"] >= x["promptTokenCount"]]
    if not known:
        return None
    tokens_in = sum(x["promptTokenCount"] for x in known)
    tokens_out = sum(x["totalTokenCount"] - x["promptTokenCount"] for x in known)
    return dict(known_calls=len(known), input_tokens=tokens_in, output_including_thinking=tokens_out,
                estimated_usd=round((tokens_in*.75 + tokens_out*3.75)/1e6, 9))


def analyze(evidence):
    RUN["check"]()
    cases, ranks = evidence["plans"], evidence["ranks"]
    if [x["case"] for x in cases] != list(range(1, len(RUN["brief"]["CASES"])+1)):
        raise ValueError("incomplete or duplicated diagnostic cases")
    if [r["index"] for r in ranks] != list(range(1, 37)) or not evidence["embedding"]["valid"]:
        raise ValueError("invalid ranking data")
    plans = [x["plan"] for x in cases if x["plan"]]
    completed = [p for p in plans if p["status"] == 200 and not p["error"]]
    summary = dict(
        model_requested=RUN["provider"]["CHAT"], attempts=len(plans),
        status=dict(Counter(str(x["status"] or x["error"]) for x in plans)),
        versions_returned=dict(Counter(x.get("model_version") or "unreported" for x in completed)),
        count_ms=latency([x["count"]["latency_ms"] for x in cases]),
        generation_attempt_ms=latency([x["latency_ms"] for x in plans]),
        generation_success_ms=latency([x["latency_ms"] for x in completed]),
        count_plus_attempt_ms=latency([round(x["count"]["latency_ms"] + x["plan"]["latency_ms"], 1)
                                       for x in cases if x["plan"]]),
        successful_preflights=sum(x["count"]["status"] == 200 for x in cases),
        preflight_tokens=sum(x["input_tokens_preflight"] or 0 for x in cases),
        validation=dict(Counter(x["validation"] for x in cases)),
        late_received=sum(bool(x.get("late")) for x in cases),
        simulated_route=dict(Counter(x["served"] for x in cases)),
        observed_cost=paid_estimate(completed), total_cost_usd=None)
    metrics = {method: RANKING["metrics"]([r[method] for r in ranks])
               for method in ("bm25", "cosine", "threshold")}
    truth = [r[0] for r in RUN["data"]["ROWS"] for _ in r[2:]]
    mistakes = [{"index": r["index"], "expected": gold, "predicted": r["cosine"][0]}
                for r, gold in zip(ranks[:len(truth)], truth, strict=True) if gold != r["cosine"][0]]
    # Only top-1 scores were retained. Never infer filtered Recall@5 from these.
    review = []
    for cutoff in (.70, .75, .78, .8, .85):
        top = [r["cosine"][:1] if r["max_cosine"] >= cutoff else [] for r in ranks]
        m = RANKING["metrics"](top)
        review.append(dict(cutoff=cutoff, top1=m["top1"], precision1=m["precision1"],
                           negative_hits=m["negative_hits"]))
    return dict(status="HOLD", experiment="SYNTHETIC_ONLY", chat=summary,
                embedding=dict(requested=RUN["provider"]["EMBED"], dimensions=RUN["data"]["DIM"],
                               batch=evidence["embedding"], smoke=evidence["smoke_embedding"],
                               threshold=RUN["data"]["THRESHOLD"], metrics=metrics, mistakes=mistakes,
                               exploratory_top1_only=review))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from-run", action="store_true", help="Read ignored observations on this machine")
    args = parser.parse_args()
    captured = read(HERE / "evidence.json")
    data = observed() if args.from_run else captured
    if data != captured or analyze(data) != read(HERE / "results.json"):
        raise SystemExit("Different observations or summary. Keep the reference unchanged.")
    print("PASS: six plan attempts and 36 retrieval rankings verified offline.")
