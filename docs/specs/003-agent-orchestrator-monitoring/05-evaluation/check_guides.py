"""Offline development replay. No network, model, automatic confirmation or DB writes."""
import argparse
import gzip
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
KB = HERE.parent / "03-knowledge-rag"
QB = HERE.parent / "02-agent-rules-risk"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blocks_from_html(data):
    from selectolax.lexbor import LexborHTMLParser
    tree = LexborHTMLParser(data)
    for node in tree.css("script,style,svg,noscript,template,iframe"):
        node.decompose()
    lines = (" ".join(node.text(separator=" ", strip=True).split())
             for node in tree.css("h1,h2,h3,h4,p,li,td,article,section,main,body"))
    return list(dict.fromkeys(line for line in lines if len(line) > 15))


def verify_index(index, raw):
    refs = {r["id"]: r["url"] for r in load(KB / "vn-reference.json")["items"]}
    entries = {r["id"]: r for r in index["entries"]}
    require(index["scope"] == "QUARANTINE" and len(entries) == len(index["entries"]) == 98,
            "index edition")
    require(all(entries[rid]["url"] == url for rid, url in refs.items()), "reference drift")
    seen, blocks = set(), {}
    for rid, row in entries.items():
        url = urlsplit(row["url"])
        require(url.scheme == "https" and url.netloc == row["host"] == url.hostname, rid)
        for attempt in row["attempts"]:
            for hop in attempt["chain"]:
                target = urlsplit(hop["url"])
                require(target.scheme == "https" and target.netloc == row["host"], rid)
        last = row["attempts"][-1]
        if last["state"] != "HTML":
            require(row["status"] == "HOLD" and "snapshot" not in row, rid)
            continue
        meta = row["snapshot"]
        require(last["chain"][-1]["http"] == 200 and last["id"] == meta["id"], rid)
        require(re.fullmatch(r"(VN|EX|RT)\d{3}", meta["id"]), rid)
        require(meta["sha256"] not in seen and re.fullmatch("[0-9a-f]{64}", meta["sha256"]), rid)
        seen.add(meta["sha256"])
        require((row["status"] == "THIN") == (meta["length"] < 400), rid)
        if raw:
            with gzip.open(raw / (meta["id"] + ".html.gz")) as stream:
                data = stream.read(2097153)
            require(len(data) == meta["size"] <= 2097152 and digest(data) == meta["sha256"], rid)
            blocks[rid] = blocks_from_html(data)
            require(len(blocks[rid]) == meta["blocks"], rid)
    require(len(seen) == 89, "snapshot counts")
    return entries, blocks


def fold(text):
    norm = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    plain = "".join(ch for ch in norm if not unicodedata.combining(ch))
    return " " + " ".join(re.findall(r"[a-z0-9]+", plain)) + " "


def propose(group, text, lexicon):
    # Conservative fixture baseline. The system must check consent and safety before this step.
    if not text or len(text) > 500 or any(ch in text for ch in '?“”"@<>:/') or re.search(r"\d", text):
        return []
    phrase = fold(text)
    # "không nhớ" (uncertain) and "không nhờ" (denial) collapse to the same ASCII.
    # Keep uncertainty when accents are absent or another clause also expresses doubt.
    literal = unicodedata.normalize("NFC", text.casefold())
    cautious = fold(literal.replace("không nhờ", "phủ nhận"))
    if any(fold(term) in cautious for term in lexicon["abstain"]):
        return []
    hits = []
    for code, terms in lexicon["cues"].get(group, {}).items():
        for term in terms:
            cue = fold(term)
            if cue in phrase:
                prefix = phrase.partition(cue)[0].strip().split()
                if prefix and prefix[-1] in {"khong", "chua", "chang", "dung", "neu"}:
                    return []
                hits.append(code)
                break
    return hits if len({code[:3] for code in hits}) == len(hits) else []


def select(cards, group, confirmed, allowed, *, pending=False, same_event=True, current=True):
    # Only simulate the extra context fragment. Do not replace mandatory actions.
    if pending or not same_event or not current or len({c[:3] for c in confirmed}) != len(confirmed):
        return None
    matches = [c for c in cards.values() if c["group"] == group and c["source"] in allowed
               and set(c["required"]) == set(confirmed)]
    return matches[0]["id"] if len(matches) == 1 else None


def replay(raw=None):
    index = load(KB / "snapshot-index.json")
    entries, blocks = verify_index(index, raw)
    data = load(KB / "grounded-guides.json")
    lex = load(KB / "context-lexicon.json")
    require(data["batch"] == index["batch"] and lex["edition"] == data["edition"]
            and lex["state"] == data["state"] == "DRAFT_ONLY", "version")
    bank = load(KB / "site-cards.json")["groups"]
    questions = load(QB / "questions.json")["items"] + [q for g in bank for q in g["questions"]]
    codes = {opt["code"] for q in questions for opt in q["options"][:-2]}
    codes.update(opt["code"] for opt in load(QB / "question-delta.json")["add"])
    groups = {g["group"] for g in bank}
    limits = data["limits"]
    guide_text = (KB / "grounded-guides.md").read_text(encoding="utf-8-sig")
    require(Counter(r["group"] for r in limits) == Counter(groups), "limits by scope")
    for limit in limits:
        require(limit["short"] in guide_text and limit["question"] + "_UNKNOWN" in
                {o["code"] for q in questions for o in q["options"]}, limit["id"])
    cards = {c["id"]: c for c in data["items"]}
    require(len(data["items"]) == len(cards) == 24, "guide count")
    require(Counter(c["group"] for c in cards.values()) == Counter({g: 2 for g in groups}),
            "two cards per group")
    # Synthetic grant for offline selection tests only. The real registry has zero published grants.
    allowed = {c["source"] for c in cards.values()}
    controls = load(HERE / "block-controls.json")
    candidate_ids = {k for k, r in entries.items() if r["status"] == "TEXT_CANDIDATE"}
    require(controls["scope"] == "OFFLINE_ONLY" and controls["batch"] == index["batch"],
            "control scope")
    require(Counter(c["source"] for c in controls["items"]) == Counter(candidate_ids - allowed),
            "control sources")
    for control in controls["items"]:
        rid, pos = control["source"], control["index"]
        require(0 <= pos < entries[rid]["snapshot"]["blocks"], rid)
        if raw:
            require(digest(blocks[rid][pos].encode()) == control["sha256"], (rid, pos))
    for key, card in cards.items():
        source = card["source"]
        require(card["ack"] + " " + card["step"] in guide_text and
                card["context_note"] in guide_text, key)
        row = entries[source]
        require(row["status"] == "TEXT_CANDIDATE" and card["locators"], key)
        require(set(card["required"]) <= codes and card["no_auto_send"] is True, key)
        require(card["scope"] == "SELF_CURRENT_SAME_EVENT" and card["on_missing"] == "LOCAL_POLICY", key)
        require(card["citation_mode"] in {"CONTEXT_ONLY", "CONTRAST_ONLY"}, key)
        for loc in card["locators"]:
            i = loc["index"]
            require(0 <= i < row["snapshot"]["blocks"] and re.fullmatch("[a-f0-9]{64}", loc["sha256"]), key)
            if raw:
                require(digest(blocks[source][i].encode()) == loc["sha256"], (key, i))
        args = (cards, card["group"], card["required"])
        require(select(*args, allowed) == key and select(*args, set()) is None, key)
        require(select(*args, allowed - {source}) is None, "revoked " + key)
        require(select(*args, allowed, same_event=False) is None, "event " + key)
        require(select(*args, allowed, current=False) is None, "stale " + key)
        require(select(cards, card["group"], card["required"][:1], allowed) is None, "partial " + key)
    def fixture(name):
        doc = load(HERE / ("context-vi-" + name + ".json"))
        require(doc["scope"] == "OFFLINE_ONLY", name)
        return doc["items"]
    inputs = fixture("input")
    require(len(inputs) == len({r["text"] for r in inputs}) == 120, "inputs")
    require(all(set(r) == {"group", "id", "text"} for r in inputs), "label leak")
    predictions = {r["id"]: propose(r["group"], r["text"], lex) for r in inputs}
    expected = fixture("expected")
    oracle = {r["id"]: r for r in expected}
    require(len(predictions) == len(expected) == 120 and predictions.keys() == oracle.keys(), "oracle")
    scores, errors = Counter(), []
    for row in inputs:
        rid = row["id"]
        gold = oracle[rid]
        kind = gold["kind"]
        codes_given = gold["propose"]
        if set(predictions[rid]) == set(codes_given):
            scores[kind] += 1
        else:
            errors.append(rid)
        choice = select(cards, row["group"], codes_given, allowed)
        require(choice == gold["after_confirmation"] and gold["calls"] == 0, rid)
        if choice:
            require(gold["forbid_claim"].casefold() not in cards[choice]["ack"].casefold(), rid)
    probes = fixture("probes")
    require(Counter(r["group"] for r in probes) == Counter({g: 3 for g in groups}), "probe groups")
    for probe in probes:
        terms = propose(probe["group"], probe["text"], lex)
        picked = select(cards, probe["group"], terms, allowed)
        require(picked == probe["target"] and (picked or not terms), probe["id"])
    require(not propose("SOCIAL", "Ban xac nhan qua cuoc goi la khong nho, trang bat dang nhap", lex),
            "ambiguous unaccented denial")
    print("Development probes: 12 rephrases and 24 abstentions")
    edits = fixture("edits")
    require(Counter(r["group"] for r in edits) == Counter(groups), "edits")
    for edit in edits:
        group = edit["group"]
        heads = set(cards[edit["before"]]["required"])
        require(select(cards, group, heads, allowed, pending=True) is None, group)
        require(edit["old"][:3] == edit["replace"][:3], edit)
        heads.remove(edit["old"])
        heads.add(edit["replace"])
        require(select(cards, group, heads, allowed) == edit["after"], group)
        heads.remove(edit["replace"])
        require(select(cards, group, heads, allowed) is None, group)
    print("Development only:", dict(scores), "misses:", errors)
    print("Verified: 24 cards, 12 edits, 120 mappings,",
          "89 local payloads and all locators" if raw else "index only (no HTML)")
    require(not errors, ("regression in development set", errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path, help="Local quarantine directory for offline checks")
    replay(parser.parse_args().raw)
