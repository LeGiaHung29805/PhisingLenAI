"""Read-only Mira turns. User text stays on the device, even with EXPLAIN enabled."""

from enum import StrEnum
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import text

from phisinglenai.api.dependencies import Principal, check_active, require_role
from phisinglenai.api.errors import Failure
from phisinglenai.api.middleware import BASE

router = APIRouter(prefix=BASE)


class Intent(StrEnum):
    HELLO = "HELLO"
    PHISHING = "PHISHING"
    LINK = "LINK"
    OTP = "OTP"
    LEAK = "LEAK"
    TRANSFER = "TRANSFER"
    JOB = "JOB"
    PAID = "PAID"
    INVEST = "INVEST"
    RECOVERY = "RECOVERY"
    DEVICE = "DEVICE"
    SCORE = "SCORE"
    EVIDENCE = "EVIDENCE"
    COVERAGE = "COVERAGE"
    NEXT = "NEXT"
    PRIVACY = "PRIVACY"
    UNKNOWN = "UNKNOWN"


# Public examples are conditional. Chat never asserts or persists a self-declared fact.
TOPICS = {
    Intent.JOB: ("JOB", "UNPAID"),
    Intent.PAID: ("JOB", "PART_PAID"),
    Intent.INVEST: ("INVEST", "FEE_EXTRA"),
    Intent.RECOVERY: ("RECOVERY", "FEE_UNPAID"),
    Intent.DEVICE: ("RECOVERY", "ACCESS_GIVEN"),
}
GUIDANCE = {
    Intent.HELLO: "Chào bạn! Mình là Mira. Bạn có thể hỏi cách nhận biết lừa đảo hoặc mở một kết quả để cùng mình xem từng dấu hiệu.",
    Intent.PHISHING: "Phishing là cách giả danh người hoặc tổ chức đáng tin để dụ bạn đưa thông tin hoặc chuyển tiền. Hãy để ý tên miền gần giống, lời thúc giục và yêu cầu đăng nhập bất ngờ.",
    Intent.LINK: "Đừng mở liên kết để thử. Dán địa chỉ vào ô Kiểm tra liên kết. Đối chiếu tên miền với kênh chính thức bạn tự tìm. Biểu tượng ổ khóa không chứng minh danh tính người gửi.",
    Intent.OTP: "Không đọc mã OTP cho người khác hoặc nhập mã vào trang được gửi qua tin nhắn. Hãy kiểm tra yêu cầu trong ứng dụng chính thức mà bạn tự mở.",
    Intent.LEAK: "Nếu đã lộ mật khẩu hay OTP, hãy dùng thiết bị tin cậy để liên hệ ngay đơn vị quản lý tài khoản. Đổi mật khẩu, đăng xuất các phiên lạ và kiểm tra giao dịch.",
    Intent.TRANSFER: "Nếu đã chuyển tiền, liên hệ ngay ngân hàng qua kênh chính thức để yêu cầu hỗ trợ. Lưu biên lai và tin nhắn. Đừng trả thêm phí cho người hứa lấy lại tiền.",
    Intent.JOB: "Đừng chuyển tiền để giữ chỗ làm. Hãy liên hệ bộ phận tuyển dụng qua địa chỉ bạn tự tìm.",
    Intent.PAID: "Dừng nộp thêm tiền cọc. Giữ lại trao đổi và liên hệ ngân hàng qua kênh chính thức nếu đã chuyển tiền.",
    Intent.INVEST: "Đừng nộp thêm tiền để mở khóa khoản rút. Kiểm tra số dư thực nhận trong ứng dụng ngân hàng.",
    Intent.RECOVERY: "Cảnh giác với người hứa thu hồi tiền nếu bạn trả phí trước. Không cấp quyền điều khiển máy.",
    Intent.DEVICE: "Nếu người lạ đang điều khiển máy, hãy ngắt kết nối mạng và dùng thiết bị khác để liên hệ ngân hàng nếu có nguy cơ mất tiền.",
    Intent.PRIVACY: "Câu chữ bạn nhập ở lại trong thẻ này. Máy chủ nhận mã chủ đề và mã lượt kiểm tra nếu có. Khi bạn đồng ý riêng, Gemini chỉ chọn cách trình bày lời khuyên sau xác minh.",
    Intent.UNKNOWN: "Mình chưa hiểu rõ câu này. Bạn có thể hỏi về một dấu hiệu, mã OTP, tiền cọc tuyển dụng hoặc cách xử lý sau khi bấm liên kết.",
}
LEVELS = {"LOW": "thấp", "MEDIUM": "trung bình", "HIGH": "cao", "CRITICAL": "rất cao"}


def lookup(conn, env, intent, assessment):
    topic, code = TOPICS[intent]
    # Do not serve drafts, a newer release for an old case, or a revoked source.
    conn.execute(text("SELECT epoch FROM app.knowledge_control FOR SHARE"))
    return conn.execute(text("""
        SELECT k.id AS release, i.id AS item, i.guide
          FROM app.deployment d JOIN app.live_knowledge k ON k.id=d.release_id
          JOIN app.context_code c ON c.release_id=k.id
          JOIN app.live_item i ON (i.release_id,i.id)=(c.release_id,c.item_id)
         WHERE d.scope='KNOWLEDGE' AND k.published_at IS NOT NULL
           AND k.valid_until > clock_timestamp() AND i.valid_until > clock_timestamp()
           AND c.topic=:topic AND c.code=:code
           AND NOT EXISTS (SELECT 1 FROM app.ops_control WHERE env=:env AND NOT rag_enabled)
           AND (CAST(:aid AS uuid) IS NULL OR EXISTS (
               SELECT 1 FROM app.assessment_manifest m WHERE m.assessment_id=:aid
                AND m.versions->>'kb'=k.id AND m.kb_hash=k.content_hash))
    """), dict(env=env, topic=topic, code=code, aid=assessment)).mappings().one_or_none()


def explain(item, intent, evidence_id=None):
    if not item:
        return "Bạn hãy kiểm tra một liên kết hoặc mở một lượt trong Lịch sử. Mình cần kết quả đó để giải thích đúng trường hợp của bạn.", []
    point = item["p1"]
    risk = LEVELS[point["level"]]
    score = f'{point["score"] * 100:.2f}'.replace(".", ",")
    ids = [e["id"] for e in item["evidence"]]
    if evidence_id:
        if evidence_id not in ids:
            return "Mình không thấy mã này trong kết quả đang mở. Hãy chọn một căn cứ bên dưới.", ids[:3]
        ids = [evidence_id]
    scope = ("B1 chỉ xét địa chỉ URL." if item["mode"] == "B1" else "B3 xét địa chỉ URL cùng nội dung HTML.")
    if item["coverage"].get("reason") == "HTML_INSUFFICIENT":
        scope += " Đoạn HTML chưa đủ cấu trúc để đánh giá cả trang. Bạn có thể kiểm tra lại với bản chụp đầy đủ hơn."
    if intent == Intent.COVERAGE:
        return scope, []
    if intent == Intent.NEXT:
        caution = "Hãy dừng thao tác. " if risk in ("cao", "rất cao") else ""
        return caution + "Đối chiếu tên miền và liên hệ bên gửi qua kênh độc lập. Không chia sẻ mật khẩu hoặc OTP. Điểm thấp cũng không bảo đảm an toàn.", ids[:1]
    if intent == Intent.SCORE:
        message = f"Điểm mô hình là {score}% (mức {risk}). {scope} Điểm này không phải kết luận chắc chắn."
    else:
        message = "Chọn mã căn cứ để đối chiếu với dữ liệu đã kiểm tra."
    if ids and intent in (Intent.SCORE, Intent.EVIDENCE):
        signal = next((a for a in item.get("attribution") or [] if a["evidence_id"] == ids[0]), None)
        if signal and signal["contribution"]:
            direction = "tăng" if signal["contribution"] > 0 else "giảm"
            message += f" Dấu hiệu {ids[0]} góp phần làm {direction} điểm so với mốc tham chiếu. Một dấu hiệu riêng lẻ chưa đủ kết luận."
    if not ids:
        message += " Chưa có căn cứ đã kiểm chứng để chỉ ra dấu hiệu cụ thể."
    return message, ids[:3]


@router.get("/mira/chat")
def chat(request: Request, actor: Annotated[Principal, Depends(require_role("USER"))],
         intent: Intent, assessment_id: UUID | None = None,
         evidence_id: Annotated[str | None, Query(pattern=r"^E[0-9]{2,3}$")] = None):
    if len(request.query_params.multi_items()) != len(request.query_params) or (
        set(request.query_params) - {"intent", "assessment_id", "evidence_id"}
    ) or (evidence_id and (intent != Intent.EVIDENCE or assessment_id is None)):
        raise Failure(422)
    state = request.app.state
    item = state.assessments.get(actor, request.state.trace, assessment_id) if assessment_id else None
    message = GUIDANCE.get(intent)
    refs, ids = [], []
    source = "LOCAL"
    if intent in TOPICS:
        with state.database.engine.begin() as conn:
            check_active(conn, actor)
            row = lookup(conn, state.settings.env, intent, assessment_id)
            if row:
                message += "\n\nVí dụ từ kho tri thức (chỉ áp dụng nếu đúng tình huống)\n" + row["guide"]
                refs = [f'ITEM:{row["release"]}:{row["item"]}']
                source = "RAG"
            else:
                message += " Chưa tìm thấy nguồn còn hiệu lực cho tình huống này."
    elif message is None:
        message, ids = explain(item, intent, evidence_id)
        if item:
            source = "ASSESSMENT"
            session = item.get("session") or {}
            if intent == Intent.NEXT and session.get("advice_mode") in ("EXPLAIN", "TEMPLATE") and session.get("advice"):
                message = session["advice"]
                refs = [s for s in session.get("citations", []) if s.startswith(("ITEM:", "CARD:"))]
                ids = [s for s in session.get("citations", []) if s in {e["id"] for e in item["evidence"]}]
                source = "GEMINI" if session["advice_mode"] == "EXPLAIN" else "RAG" if refs else source
    return dict(message=message, source=source, references=refs, evidence=ids,
                gemini_available=state.explainer is not None)
