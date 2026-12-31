"""M12 opt-in probe. Fixed synthetic inputs only. Never imported by the serving app."""

import json
import math
import re
from http.client import HTTPSConnection
from time import perf_counter

from phisinglenai.knowledge.contracts import unique_keys

CHAT = "gemini-3.5-flash-lite"
EMBED = "gemini-embedding-2"
DIM = 768
DOCS = (
    "Sàn đầu tư yêu cầu nộp thêm thuế mới rút được tiền lãi.",
    "Tuyển cộng tác viên làm việc trực tuyến, nạp tiền để nhận nhiệm vụ.",
    "Mạo danh người hỗ trợ thu hồi khoản tiền đã mất, thu phí ứng trước.",
)
QUERIES = (
    "Lãi trên sàn hiện rồi, sao bắt đóng thuế mới cho rút?",
    "Xin việc online mà họ kêu chuyển khoản để mở đơn làm nhiệm vụ.",
    "Mất tiền rồi, bên tự nhận lấy lại tiền hộ đòi phí trước.",
)


def post(secret, operation, body, timeout, stats):
    path = {"style": CHAT + ":generateContent", "vectors": EMBED + ":batchEmbedContents"}[operation]
    start = perf_counter()
    connection = HTTPSConnection("generativelanguage.googleapis.com", timeout=timeout)
    try:
        stats["calls"] = stats.get("calls", 0) + 1
        connection.request(
            "POST",
            "/v1beta/models/" + path,
            json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "x-goog-api-key": secret},
        )
        response = connection.getresponse()
        stats["http"] = response.status
        raw = response.read(512001)
        if len(raw) > 512000:
            raise ValueError("response limit")
        data = json.loads(raw, object_pairs_hook=unique_keys)
        if response.status != 200:
            status = data.get("error", {}).get("status")
            if isinstance(status, str) and re.fullmatch("[A-Z_]{2,40}", status):
                stats["error"] = status
            raise ValueError("provider unavailable")
        return data
    finally:
        connection.close()
        stats["ms"] = round((perf_counter() - start) * 1000, 1)


def transport(secret, stats):
    def send(data, timeout):
        pin = json.loads(data)
        # Reject any change to this single synthetic example before opening a connection.
        if (
            stats.get("calls")
            or pin.get("facts") != ["CTX_R01"]
            or pin.get("action") != "PAUSE"
            or pin.get("model") != CHAT
            or pin.get("evidence") not in (["E01"], ["E01", "E02"], ["E01", "E02", "E03"])
        ):
            raise ValueError("unexpected fixture")
        safe = {k: pin[k] for k in ("facts", "action", "evidence")}
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": "This synthetic request is urgent. Choose BRIEF or STEPS. Return the supplied JSON with "
                            "one additional string field style. Preserve all codes and their order. No other fields. "
                            + json.dumps(safe)
                        }
                    ],
                }
            ],
            "generationConfig": {
                "responseMimeType": "application/json",
                "maxOutputTokens": 192,
                "thinkingConfig": {"thinkingLevel": "minimal"},
            },
        }
        result = post(secret, "style", payload, timeout, stats)
        model = result.get("modelVersion")
        stats["exact_model"] = model == CHAT
        if isinstance(model, str) and re.fullmatch(
            r"gemini-3\.[0-9]-flash(?:-lite)?(?:-[0-9]{3})?", model
        ):
            stats["reported_model"] = model
        elif model:
            stats["reported_model"] = "UNRECOGNIZED"
        if not stats["exact_model"]:
            raise ValueError("model mismatch")
        candidates = result["candidates"]
        if len(candidates) != 1 or candidates[0].get("finishReason") != "STOP":
            raise ValueError("not a completed response")
        parts = candidates[0]["content"]["parts"]
        if len(parts) != 1 or "text" not in parts[0] or len(parts[0]["text"]) > 2048:
            raise ValueError("unexpected content")
        obj = json.loads(parts[0]["text"], object_pairs_hook=unique_keys)
        if set(obj) != set(safe) | {"style"}:
            raise ValueError("unexpected fields")
        obj["tokens"] = result.get("usageMetadata", {}).get("totalTokenCount")
        # The normal Gateway verifies the original action, facts, references and format.
        return json.dumps(obj).encode()

    return send


def embedding_smoke(secret, stats):
    texts = ["title: none | text: " + x for x in DOCS] + [
        "task: search result | query: " + x for x in QUERIES
    ]
    body = {
        "requests": [
            {
                "model": "models/" + EMBED,
                "content": {"parts": [{"text": x}]},
                "outputDimensionality": DIM,
            }
            for x in texts
        ]
    }
    vectors = post(secret, "vectors", body, 20, stats)["embeddings"]
    if len(vectors) != len(texts):
        raise ValueError("missing vector")
    unit = []
    for row in vectors:
        v = row["values"]
        if len(v) != DIM or not all(type(x) in (float, int) and math.isfinite(x) for x in v):
            raise ValueError("invalid vector")
        length = math.hypot(*v)
        if not 0 < length < math.inf:
            raise ValueError("empty vector")
        unit.append([x / length for x in v])
    scores = [[sum(x * y for x, y in zip(d, q, strict=True)) for d in unit[:3]] for q in unit[3:]]
    stats.update(
        vectors=len(unit),
        dimension=DIM,
        order=["INVEST", "JOB", "RECOVERY"],
        cosine=[[round(s, 5) for s in row] for row in scores],
        top1=sum(row[i] > max(v for j, v in enumerate(row) if i != j) for i, row in enumerate(scores)),
    )
