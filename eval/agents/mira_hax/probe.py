"""Use the checked-out components, read-only Python explainer and V1 context picker."""

import json
import re
import subprocess
from pathlib import Path

from selectolax.lexbor import LexborHTMLParser

from .state import require

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OVERLAY = ROOT / "v1/overlay/src/phisinglenai/agents"

# Internal labels in visible text, separately from identifiers even in expanded text.
JARGON = re.compile(
    r"\b(?:P[12]|B[13]|SHAP|HTML|E\d{2,3}|CTX_R\d+|EXPLAIN_ONLY|VERIFY|URL_ONLY)\b|(?:ITEM|CARD):|mã truy vết|mã căn cứ|mốc tham chiếu",
    re.IGNORECASE,
)
PRIVATE = re.compile(
    r"[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}|test-build-id|synthetic-01|bank-01|(?:ITEM|CARD):|mã truy vết",
    re.IGNORECASE,
)


def render(text):
    doc = LexborHTMLParser(text)
    require(doc.body is not None and doc.body.text(strip=True), "Empty component")
    for node in doc.css("script,style,svg"):
        node.decompose()
    expanded = (
        doc.body.text(separator=" ", strip=True)
        + " "
        + " ".join(n.attributes["aria-label"] for n in doc.css("[aria-label]"))
    )
    for node in reversed(doc.css("details:not([open])")):
        summary = node.css_first("summary")
        if summary:
            node.replace_with(summary.text(separator=" ", strip=True))
        else:
            node.decompose()
    for node in reversed(doc.css("[hidden]")):
        node.decompose()
    return doc.body.text(separator=" ", strip=True), expanded


def browser(cases):
    groups = {k: v for k, v in cases.items() if v["lane"] == "route"}
    views = [r["view"] for r in cases.values() if r["lane"] == "view"]
    packet = {
        "routes": [
            {k: r[k] for k in ("message", "previous", "current")}
            for r in groups.values()
        ],
        "views": views,
    }
    child = subprocess.run(
        ["node", str(HERE / "ui.mjs")],
        input=json.dumps(packet).encode(),
        cwd=ROOT,
        check=True,
        timeout=60,
        capture_output=True,
    )
    result = json.loads(child.stdout)
    require(set(result["views"]) == set(views), "View missing")
    return dict(zip(groups, result["routes"], strict=True)), {
        k: render(s) for k, s in result["views"].items()
    }


def explain(intent):
    from phisinglenai.agents.mira import Intent
    from phisinglenai.agents.mira import explain as real_explain

    item = {
        "p1": {"level": "HIGH", "score": 0.76},
        "mode": "B1",
        "coverage": {"reason": "URL_ONLY"},
        "evidence": [{"id": "E01", "source": "URL", "excerpt": "hostname_length = 44"}],
        "attribution": [
            {"evidence_id": "E01", "feature": "hostname_length", "contribution": 0.25}
        ],
    }
    return real_explain(item, Intent(intent))[0]


def legacy():
    from phisinglenai import agents

    require(
        Path(agents.__file__).resolve().parent == ROOT / "src/phisinglenai/agents",
        "Wrong Python installation",
    )
    if str(OVERLAY) not in agents.__path__:
        agents.__path__.append(str(OVERLAY))
    from phisinglenai.agents import guided

    require(Path(guided.__file__).resolve().parent == OVERLAY, "Wrong V1 overlay")
    results = []
    for topic, slots in sorted(guided.SLOTS.items()):
        for i, codes in enumerate(slots):
            for code in codes:
                row = {
                    "topic": topic,
                    "code": code,
                    "slot": i,
                    "object_key": "A",
                    "id": f"context-{topic}-{code}",
                    "source_hash": guided.SOURCE,
                    "independent": True,
                    "guide": guided.guide(topic, code),
                }
                plan = guided.select([row])
                results.append(
                    {
                        "topic": topic,
                        "confirmed": code,
                        "question": plan["question"] if plan else None,
                        "options": plan["options"] if plan else [],
                    }
                )
    return results
