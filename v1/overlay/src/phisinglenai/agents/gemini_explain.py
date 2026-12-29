"""Opt-in M9 presentation adapter. Never forward the application request or free text."""

import json
import os
import re
from http.client import HTTPSConnection

from phisinglenai.knowledge.contracts import unique_keys

from .advice import make_prompt
from .provider import Gateway

MODEL = "gemini-3.5-flash-lite"
HOST = "generativelanguage.googleapis.com"
STYLES = ["BRIEF", "STEPS"]
LIMIT = 16384


def _checked(data):
    if len(data) > 1024:
        raise ValueError("Input size")
    obj = json.loads(data, object_pairs_hook=unique_keys)
    facts, evidence = obj["facts"], obj["evidence"]
    for values, limit, pattern in [(facts, 7, r"CTX_R0[1-7]"), (evidence, 5, r"E[0-9]{2,3}")]:
        if (
            type(values) is not list
            or not 1 <= len(values) <= limit
            or any(type(v) is not str or not re.fullmatch(pattern, v) for v in values)
            or len(set(values)) != len(values)
        ):
            raise ValueError("Unexpected references")
    expected = make_prompt(facts, evidence)
    if not expected or json.loads(expected.encode(MODEL)) != obj:
        raise ValueError("Unexpected prompt")
    return expected


def _payload(prompt):
    # Even opaque evidence ids stay local. The model has no access to KB text,
    # the user, their URL, the assessment or any tools.
    decision = {"action": prompt.action, "flags": prompt.facts, "evidence_count": len(prompt.evidence)}
    config = {
        "temperature": 0,
        "maxOutputTokens": 64,
        "thinkingConfig": {"thinkingLevel": "minimal"},
        "responseMimeType": "application/json",
        "responseJsonSchema": {
            "type": "object",
            "properties": {"style": {"type": "string", "enum": STYLES}},
            "required": ["style"],
            "additionalProperties": False,
        },
    }
    return json.dumps(
        {
            "systemInstruction": {
                "parts": [
                    {
                        "text": "Select the presentation of a fixed Vietnamese safety notice. Use STEPS where "
                        "several checks help, BRIEF for a single urgent instruction. Return only the style."
                    }
                ]
            },
            "contents": [{"role": "user", "parts": [{"text": json.dumps(decision)}]}],
            "generationConfig": config,
        }
    ).encode()


def _reply(raw, prompt):
    if len(raw) > LIMIT:
        raise ValueError("Response too large")
    obj = json.loads(raw, object_pairs_hook=unique_keys)
    if obj.get("modelVersion") != MODEL or obj.get("promptFeedback", {}).get("blockReason"):
        raise ValueError("Unexpected provider result")
    (candidate,) = obj["candidates"]
    if candidate.get("finishReason") != "STOP" or candidate["content"].get("role") != "model":
        raise ValueError("Incomplete result")
    (part,) = candidate["content"]["parts"]
    if set(part) - {"text", "thoughtSignature"}:
        raise ValueError("Unexpected part")
    choice = json.loads(part["text"], object_pairs_hook=unique_keys)
    if not isinstance(choice, dict) or set(choice) != {"style"} or choice["style"] not in STYLES:
        raise ValueError("Unexpected style")
    tokens = obj.get("usageMetadata", {}).get("totalTokenCount")
    if tokens is not None and (type(tokens) is not int or not 0 < tokens <= 1000000):
        raise ValueError("Unexpected token count")
    return json.dumps(
        {
            "style": choice["style"],
            "facts": prompt.facts,
            "action": prompt.action,
            "evidence": prompt.evidence,
            "tokens": tokens,
        }
    ).encode()


def gateway():
    if os.environ.get("PLA_GEMINI_EXPLAIN") != "1":
        return None
    key = os.environ.get("GEMINI_API_KEY", "")
    if not re.fullmatch(r"[A-Za-z0-9._~-]{20,256}", key):
        return None

    def send(data, timeout):
        prompt = _checked(data)
        conn = HTTPSConnection(HOST, timeout=timeout)
        try:
            conn.request(
                "POST",
                f"/v1beta/models/{MODEL}:generateContent",
                _payload(prompt),
                headers={"Content-Type": "application/json", "x-goog-api-key": key},
            )
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError("Provider unavailable")
            return _reply(response.read(LIMIT + 1), prompt)
        finally:
            conn.close()

    return Gateway(MODEL, send, timeout_ms=4500, concurrency=2)
