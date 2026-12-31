"""Closed vocabulary for public failures. Never reflect client input."""
from starlette.responses import JSONResponse


MESSAGES = {
    400: ("INVALID_REQUEST", "Yêu cầu không hợp lệ."),
    401: ("UNAUTHORIZED", "Cần xác thực để tiếp tục."),
    403: ("FORBIDDEN", "Không có quyền thực hiện thao tác."),
    404: ("NOT_FOUND", "Không tìm thấy tài nguyên."),
    405: ("METHOD_NOT_ALLOWED", "Phương thức không được hỗ trợ."),
    409: ("CONFLICT", "Dữ liệu đã thay đổi hoặc khóa đã được sử dụng."),
    410: ("DELETED", "Lượt này đã được xóa."),
    413: ("TOO_LARGE", "Yêu cầu vượt giới hạn dung lượng."),
    422: ("INVALID_REQUEST", "Dữ liệu đầu vào không hợp lệ."),
    429: ("RATE_LIMITED", "Đã đạt giới hạn yêu cầu."),
    500: ("INTERNAL_ERROR", "Không xử lý được yêu cầu."),
    503: ("UNAVAILABLE", "Dịch vụ tạm thời không khả dụng."),
}


class Failure(Exception):
    def __init__(self, status: int, *, retry_after: int | None = None, not_ready=False):
        self.status = status
        self.code, self.message = MESSAGES[status]
        self.retry_after = retry_after
        if status == 409 and retry_after:
            self.code, self.message = "REQUEST_IN_PROGRESS", "Yêu cầu đang được xử lý."
        if status == 503 and not_ready:
            self.code, self.message = "NOT_READY", "Chưa sẵn sàng phân tích."

    def payload(self, trace_id):
        return {
            "code": self.code,
            "message_vi": self.message,
            "trace_id": str(trace_id),
            "retryable": self.status in (429, 503) or self.code == "REQUEST_IN_PROGRESS",
        }

    def response(self, trace_id):
        headers = {"WWW-Authenticate": "Bearer"} if self.status == 401 else {}
        if self.retry_after:
            headers["Retry-After"] = str(self.retry_after)
        return JSONResponse(self.payload(trace_id), status_code=self.status, headers=headers)
