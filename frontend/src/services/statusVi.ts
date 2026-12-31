// Codes are kept intact for filters and API requests. Choose labels by context.
export const vi = {
  // Xử lý sự cố
  incident: {
    OPEN: 'Chờ tiếp nhận',
    ACKNOWLEDGED: 'Đã tiếp nhận, đang xử lý',
    MITIGATED: 'Đã giảm ảnh hưởng, chờ kiểm tra',
    RESOLVED: 'Đã xử lý và đóng',
  },
  // Mức ưu tiên của sự cố
  severity: {
    P0: 'P0 · Khẩn cấp',
    P1: 'P1 · Ưu tiên cao',
    P2: 'P2 · Cần theo dõi',
  },
  // Theo dõi ngưỡng cảnh báo
  signal: {
    NORMAL: 'Trong ngưỡng bình thường',
    FIRING: 'Đang cảnh báo',
    INSUFFICIENT: 'Chưa đủ mẫu để kết luận',
  },
  // Độ đầy đủ và cập nhật của dữ liệu
  freshness: {
    STALE: 'Dữ liệu chưa cập nhật',
    PARTIAL: 'Dữ liệu chưa đầy đủ',
    LOW_VOLUME: 'Số mẫu còn ít',
  },
  // Kết quả xử lý yêu cầu
  trace: {
    OK: 'Thành công',
    ERROR: 'Xử lý gặp lỗi',
    PARTIAL: 'Thiếu một phần dữ liệu',
    DEGRADED: 'Chỉ xử lý được một phần',
    DENIED: 'Bị từ chối',
  },
  // Diễn biến từng bước xử lý
  event: {
    STARTED: 'Đã bắt đầu',
    OK: 'Hoàn tất',
    DENIED: 'Bị từ chối',
    ERROR: 'Gặp lỗi',
  },
  // Kiểm tra yêu cầu trùng
  claim: {
    PENDING: 'Đang chờ xử lý',
    CLAIMED: 'Đã nhận xử lý',
    COMPLETE: 'Đã xử lý xong',
    CONFLICT: 'Yêu cầu khác nội dung nhưng trùng mã',
    REPLAY: 'Trả lại kết quả đã có',
    DELETED: 'Kết quả đã bị xóa',
    FAILED: 'Xử lý thất bại',
  },
  // Hướng xử lý sau đánh giá
  route: {
    SKIP: 'Bỏ qua bước xác minh',
    VERIFY: 'Mời người dùng xác minh',
    EXPLAIN_ONLY: 'Chỉ giải thích kết quả',
  },
  // Kiểu phân tích
  mode: {
    B1: 'B1 · Chỉ xét địa chỉ',
    B3: 'B3 · Xét địa chỉ và nội dung trang',
    B4: 'B4 · Chạy thử song song',
  },
  // Tra cứu kho tri thức
  lookup: {
    OFF: 'Không thực hiện tra cứu',
    MATCH: 'Tìm thấy nội dung phù hợp',
    MISS: 'Không tìm thấy nội dung phù hợp',
    HINT: 'Chỉ có gợi ý tham khảo',
    REVOKED: 'Nguồn đã bị thu hồi',
    ERROR: 'Không tra cứu được',
  },
  // Hình thức trả lời của trợ lý
  advice: {
    TEMPLATE: 'Dùng mẫu đã duyệt',
    GENERAL: 'Đưa ra hướng dẫn chung',
    EXPLAIN: 'Giải thích theo thông tin đã cung cấp',
  },
  // Kiểm tra trích dẫn
  citation: {
    OK: 'Trích dẫn còn hiệu lực',
    STALE: 'Trích dẫn không còn phù hợp',
  },
  // Lý do sử dụng hướng dẫn dự phòng
  fallback: {
    NO_PACKAGE: 'Chưa có bộ hướng dẫn phù hợp',
    INSUFFICIENT: 'Chưa đủ thông tin để tư vấn riêng',
    LOCAL_ONLY: 'Chỉ sử dụng hướng dẫn có sẵn',
    PENDING: 'Đang chờ kết quả',
    NO_TEMPLATE: 'Chưa có mẫu trả lời phù hợp',
    STOPPED: 'Đã dừng xác minh',
    STALE: 'Thông tin đã thay đổi, kết quả cũ không còn phù hợp',
    TIMEOUT: 'Đã hết thời gian chờ diễn giải',
    ERROR: 'Gặp lỗi khi tạo hướng dẫn',
    CANCELLED: 'Đã hủy yêu cầu diễn giải',
    LOOKUP_ERROR: 'Chưa thể tra cứu hướng dẫn',
    EXPIRED: 'Phiên đã hết hạn',
    SOURCE_UNAVAILABLE: 'Nguồn hướng dẫn hiện không khả dụng',
    UNAVAILABLE: 'Dịch vụ hướng dẫn tạm thời không khả dụng',
  },
  // Xác nhận từ nhà cung cấp mô hình
  delivery: {
    ACKNOWLEDGED: 'Đã nhận phản hồi hợp lệ',
    LATE_DISCARDED: 'Đã bỏ qua phản hồi đến muộn',
    NOT_COMMITTED: 'Chưa ghi nhận lệnh gửi',
    RESPONSE_REJECTED: 'Phản hồi không đạt yêu cầu',
    UNKNOWN: 'Chưa xác định được kết quả',
  },
  // Gọi mô hình diễn giải
  call: {
    RESERVED: 'Đã giữ lượt gọi',
    SENT: 'Đã ghi nhận lệnh gửi',
    SUCCESS: 'Đã nhận kết quả',
    TIMEOUT: 'Hết thời gian chờ',
    ERROR: 'Gọi mô hình gặp lỗi',
    CANCELLED: 'Đã hủy lượt gọi',
    STALE: 'Kết quả không còn phù hợp',
  },
  // Kết quả trong nhật ký truy cập
  audit: {
    ALLOW: 'Được phép truy cập',
    DENY: 'Từ chối truy cập',
    OK: 'Thành công',
    MISSING: 'Không tìm thấy dữ liệu',
    ERROR: 'Thao tác gặp lỗi',
    REPLAY: 'Trả lại kết quả đã có',
    COMMITTED: 'Đã lưu thay đổi',
  },
  // Tài khoản
  account: {
    ACTIVE: 'Đang hoạt động',
    DISABLED: 'Đã vô hiệu hóa',
  },
  // Vai trò và quyền hạn
  role: {
    USER: 'Người dùng',
    SUPPORT: 'Nhân viên hỗ trợ',
    KB_EDITOR: 'Biên tập viên kho tri thức',
    KB_REVIEWER: 'Người thẩm định kho tri thức',
    RELEASER: 'Người phát hành',
    ML_ENGINEER: 'Kỹ sư mô hình',
    AUDITOR: 'Kiểm toán viên',
  },
  // Môi trường vận hành
  environment: {
    test: 'Kiểm thử',
    demo: 'Trình diễn',
    replay: 'Chạy lại dữ liệu mẫu',
    staging: 'Thử nghiệm trước phát hành',
    production: 'Vận hành chính thức',
    local: 'Máy cục bộ',
  },
  // Nội dung góp ý
  target: {
    ASSESSMENT: 'Kết quả đánh giá',
    ADVICE: 'Lời tư vấn',
  },
  // Nguồn dữ liệu
  source: {
    PENDING: 'Chờ duyệt',
    APPROVED: 'Nguồn đã được duyệt',
    REJECTED: 'Nguồn bị từ chối',
    REVOKED: 'Nguồn đã bị thu hồi',
  },
  // Phiên bản kho tri thức
  release: {
    DRAFT: 'Bản nháp',
    APPROVED: 'Đã duyệt, chờ phát hành',
    REJECTED: 'Bản thảo bị từ chối',
    PUBLISHED: 'Đã phát hành',
    REVOKED: 'Đã thu hồi phiên bản',
  },
  // Mẫu ngữ cảnh
  card: {
    PENDING: 'Chờ thẩm định',
    APPROVED: 'Đã duyệt, chờ công bố',
    REJECTED: 'Mẫu bị từ chối',
    PUBLISHED: 'Đã công bố',
    REVOKED: 'Đã thu hồi mẫu',
  },
  // Lịch thu thập dữ liệu
  job: {
    QUEUED: 'Đang chờ đến lượt',
    RUNNING: 'Đang thu thập',
    COMPLETE: 'Đã hoàn tất',
    FAILED: 'Thu thập thất bại',
    STOPPED: 'Đã dừng lịch',
  },
  // Mức độ hỗ trợ của nguồn tham khảo
  level: {
    DIRECT_DRAFT: 'Có nguồn trực tiếp, chờ duyệt',
    SYNTHESIS: 'Tổng hợp từ nhiều thông tin',
    CONDITIONAL: 'Chỉ áp dụng khi đủ điều kiện',
    REVIEW_ONLY: 'Chỉ dùng để thẩm định, chưa áp dụng cho người dùng',
  },
  // Dữ kiện đối chiếu của người dùng
  context: {
    UNPAID: 'Chưa nộp tiền cọc',
    PART_PAID: 'Đã nộp một phần tiền cọc',
    SAME: 'Bên nhận cọc vẫn như cũ',
    CHANGED: 'Bên nhận cọc đã thay đổi',
    DISPLAY: 'Chỉ thấy tiền hiển thị trên sàn',
    CREDITED: 'Đã kiểm tra tiền về ngân hàng',
    FEE_EXTRA: 'Bị yêu cầu trả phí riêng',
    FEE_DEDUCT: 'Phí trừ vào khoản rút',
    FEE_UNPAID: 'Chưa trả phí dịch vụ',
    FEE_SENT: 'Đã trả phí dịch vụ',
    ACCESS_DENIED: 'Chưa cho phép điều khiển thiết bị',
    ACCESS_GIVEN: 'Đã cho phép điều khiển thiết bị',
  },
  // Gói mô hình
  model: {
    DRAFT: 'Bản nháp',
    APPROVED: 'Đã duyệt',
    REVOKED: 'Đã thu hồi mô hình',
  },
  // Kết quả kiểm tra nguồn định kỳ
  outcome: {
    RUNNING: 'Đang kiểm tra nguồn',
    STOPPED: 'Đã dừng kiểm tra',
    MATCH: 'Nội dung khớp với bản đã duyệt',
    CHANGED: 'Nội dung khác bản đã duyệt',
    DUPLICATE: 'Trùng với bản đã thu thập',
    TRANSIENT: 'Lỗi tạm thời',
    SOURCE_DISABLED: 'Nguồn không còn được phép sử dụng',
    POLICY: 'Không đáp ứng quy định thu thập',
    BAD_CONTENT: 'Nội dung không hợp lệ',
    LEASE_EXPIRED: 'Đã hết thời hạn xử lý',
    LEGACY: 'Lịch cũ đã ngừng hoạt động',
  },
  // Dấu hiệu rủi ro của từng nhãn
  prediction: {
    SUSPECTED: 'Có dấu hiệu đáng ngờ',
    BELOW_THRESHOLD: 'Chưa đến ngưỡng cảnh báo',
    ABSTAIN: 'Chưa đủ thông tin để đánh giá',
  },
  // Đối chiếu bằng chứng
  evidence: {
    OK: 'Đã kiểm tra bằng chứng',
    NO_VERIFIED_EVIDENCE: 'Chưa có bằng chứng được xác minh',
    ADDITIVITY_FAILED: 'Các phần đóng góp không khớp với tổng điểm',
    XAI_TIMEOUT: 'Hết thời gian chờ giải thích điểm',
    XAI_UNAVAILABLE: 'Chưa thể giải thích điểm đánh giá',
  },
  // Nguyên nhân và kết quả trong truy vết
  reason: {
    OK: 'Không ghi nhận lỗi',
    INVALID_REQUEST: 'Yêu cầu không hợp lệ',
    UNAUTHORIZED: 'Cần đăng nhập để tiếp tục',
    FORBIDDEN: 'Không đủ quyền thực hiện',
    ACCESS_DENIED: 'Không được phép truy cập',
    NOT_FOUND: 'Không tìm thấy dữ liệu',
    METHOD_NOT_ALLOWED: 'Cách gửi yêu cầu không được hỗ trợ',
    CONFLICT: 'Yêu cầu xung đột với dữ liệu hiện có',
    DELETED: 'Dữ liệu đã bị xóa',
    TOO_LARGE: 'Dữ liệu gửi lên quá lớn',
    RATE_LIMITED: 'Gửi quá nhiều yêu cầu',
    UNAVAILABLE: 'Dịch vụ tạm thời không khả dụng',
    REQUEST_IN_PROGRESS: 'Yêu cầu đang được xử lý',
    NOT_READY: 'Hệ thống chưa sẵn sàng',
    INTERNAL_ERROR: 'Lỗi bên trong hệ thống',
    REVISION_CONFLICT: 'Dữ liệu đã thay đổi từ lần xem trước',
    SESSION_CLOSED: 'Phiên xác minh đã kết thúc',
    UNTRACKED: 'Chưa ghi nhận thông tin này',
    STALE: 'Thông tin không còn phù hợp',
    V2: 'Bộ chọn câu hỏi phiên bản 2',
    V3: 'Bộ chọn câu hỏi phiên bản 3',
  },
  // Quy tắc kích hoạt cảnh báo
  rule: {
    HTTP_5XX: 'Tỉ lệ lỗi máy chủ vượt 1%',
    P95_B1: 'B1 vượt ngưỡng 150 ms ở p95',
    P95_B3: 'B3 vượt ngưỡng 500 ms ở p95',
    P95_B4: 'B4 vượt ngưỡng 800 ms ở p95',
    DEGRADED_INCREASE: 'Tỉ lệ xử lý không đầy đủ tăng so với tuần trước',
    LLM_TIMEOUT: 'Hơn 5% lượt diễn giải quá thời gian chờ',
    LOOKUP_ERROR: 'Tỉ lệ lỗi tra cứu vượt 2%',
    TRACE_GAPS: 'Thiếu bước trong nhật ký xử lý',
    COLLECTOR_STALE: 'Bộ thu thập dữ liệu chậm cập nhật',
    OUTBOX_AGE: 'Có mục chờ gửi quá 5 phút',
    PURGE_EXHAUSTED: 'Đã thử lại nhưng vẫn không xóa được dữ liệu',
    COST_UNKNOWN: 'Thiếu thông tin giá ở hơn 5% lượt gọi',
    DAILY_BUDGET: 'Đã dùng từ 80% ngân sách ngày',
    PRIVACY_BREACH: 'Phát hiện lộ dữ liệu',
    ACCESS_BREACH: 'Truy cập không đúng quyền',
    P1_CHANGED: 'Điểm đánh giá ban đầu bị thay đổi',
    DUPLICATE_DISPATCH: 'Gửi trùng yêu cầu diễn giải',
    EVIDENCE_MISMATCH: 'Bằng chứng không khớp',
    REVOKED_SOURCE_USED: 'Đã dùng nguồn bị thu hồi',
    MISSING_AUDIT: 'Thiếu bản ghi trong nhật ký quản trị',
    INVALID_TELEMETRY: 'Nhận dữ liệu giám sát không hợp lệ',
  },
  // Chức năng được quản lý
  component: {
    EXPLAIN: 'Diễn giải qua nhà cung cấp',
    RAG: 'Tra cứu tri thức',
    MODEL_B1: 'Mô hình chỉ xét địa chỉ (B1)',
    MODEL_B3: 'Mô hình xét địa chỉ và nội dung trang (B3)',
  },
  // Lý do ghi nhật ký quản trị
  auditReason: {
    OPERATIONS: 'Vận hành hệ thống',
    AGGREGATE: 'Tổng hợp dữ liệu',
    ACCESS: 'Kiểm tra quyền',
    IDENTITY_DESK: 'Quản lý danh tính',
    SUPPORT_DIAGNOSTIC: 'Kiểm tra để hỗ trợ',
    RESOLUTION_CHECK: 'Kiểm tra kết quả xử lý',
    SCHEDULED: 'Theo lịch đã đặt',
    THRESHOLD: 'Đạt ngưỡng',
    RECURRENCE: 'Sự cố xuất hiện lại',
  },
  // Thao tác trong nhật ký quản trị
  action: {
    ADMIN_ACCESS: 'Kiểm tra quyền quản trị',
    ADMIN_ROLES: 'Thay đổi quyền tài khoản',
    ADMIN_STATE: 'Thay đổi trạng thái tài khoản',
    USER_LIST: 'Xem danh sách tài khoản',
    ROLE_PROPOSAL: 'Đề xuất thay đổi quyền',
    FEEDBACK_LIST: 'Xem danh sách góp ý',
    FEEDBACK_REVIEW: 'Xét duyệt góp ý',
    TRACE_READ: 'Xem nhật ký xử lý',
    TRACE_SEARCH: 'Tìm nhật ký xử lý',
    TRACE_COMPARE: 'So sánh hai nhật ký xử lý',
    MONITORING_READ: 'Xem tổng quan vận hành',
    AGENTOPS_READ: 'Xem hoạt động của trợ lý',
    LLMOPS_READ: 'Xem hoạt động của mô hình ngôn ngữ',
    CONTROLS_READ: 'Xem các chức năng đang bật',
    INCIDENT_LIST: 'Xem danh sách sự cố',
    INCIDENT_TRANSITION: 'Cập nhật tình trạng sự cố',
    OPS_ISOLATE: 'Tạm ngừng một chức năng',
    OPS_RESTORE: 'Khôi phục chức năng',
    AUDIT_LIST: 'Xem nhật ký truy cập',
    EXPORT_PREPARE: 'Tạo báo cáo',
    EXPORT_STATUS: 'Kiểm tra tình trạng báo cáo',
    EXPORT_DOWNLOAD: 'Tải báo cáo',
    QUALITY_READ: 'Xem chất lượng mô hình',
    RUN_LIST: 'Xem các lần chạy mô hình',
    MODELS_READ: 'Xem danh sách mô hình',
    MODEL_PROMOTE: 'Đưa mô hình vào sử dụng',
    MODEL_ROLLBACK: 'Khôi phục mô hình trước',
    KB_DRAFT: 'Tạo bản thảo tri thức',
    KB_REVIEW: 'Thẩm định bản thảo',
    KB_PUBLISH: 'Phát hành tri thức',
    KB_REVOKE: 'Thu hồi tri thức',
    KB_ROLLBACK: 'Khôi phục phiên bản tri thức trước',
    KNOWLEDGE_GAPS: 'Xem nội dung còn thiếu',
    RELEASE_READ: 'Xem chi tiết phiên bản',
    RELEASE_LIST: 'Xem danh sách phiên bản',
    SOURCE_LIST: 'Xem danh sách nguồn',
    SOURCE_REGISTER: 'Đăng ký nguồn dữ liệu',
    SOURCE_CHANGE: 'Cập nhật trạng thái nguồn',
    CARD_LIST: 'Xem các mẫu ngữ cảnh',
    CARD_GENERATE: 'Tạo mẫu ngữ cảnh',
    CARD_APPROVE: 'Duyệt mẫu ngữ cảnh',
    CARD_REJECT: 'Từ chối mẫu ngữ cảnh',
    CARD_PUBLISH: 'Công bố mẫu ngữ cảnh',
    CARD_REVOKE: 'Thu hồi mẫu ngữ cảnh',
    JOB_CREATE: 'Lên lịch thu thập',
    JOB_LIST: 'Xem lịch thu thập',
    JOB_STOP: 'Dừng lịch thu thập',
    COLLECTION_CLAIM: 'Nhận việc thu thập dữ liệu',
    COLLECTION_RESULT: 'Ghi kết quả thu thập dữ liệu',
    TICKET_ISSUED: 'Cấp phiếu truy cập',
    SMOKE_RAG: 'Kiểm tra nhanh chức năng tra cứu',
    SMOKE_EXPLAIN: 'Kiểm tra nhanh chức năng diễn giải',
  },
  // Tác vụ được theo dõi
  operation: {
    health: 'Kiểm tra dịch vụ',
    ready: 'Kiểm tra khả năng nhận yêu cầu',
    analyze: 'Đánh giá một địa chỉ',

    analyze_batch: 'Đánh giá nhiều địa chỉ',
    analyze_item: 'Đánh giá từng mục trong lô',
    verify_start: 'Bắt đầu xác minh',
    verify_answer: 'Trả lời câu hỏi xác minh',
    verify_delete: 'Xóa phiên xác minh',
    read_assessment: 'Xem kết quả đánh giá',
    read_trace: 'Xem nhật ký xử lý',
    context_read: 'Xem ngữ cảnh',
    context_propose: 'Đề xuất thông tin bổ sung',
    context_confirm: 'Xác nhận thông tin bổ sung',
    context_delete: 'Xóa ngữ cảnh',
    history: 'Xem lịch sử',
    delete_assessment: 'Xóa một đánh giá',
    delete_history: 'Xóa lịch sử',
    deletion_progress: 'Xem tiến độ xóa',
    feedback: 'Gửi góp ý',
    read_preferences: 'Xem tùy chọn',
    patch_preferences: 'Cập nhật tùy chọn',
    current_knowledge: 'Xem phiên bản tri thức đang dùng',
    register_source: 'Đăng ký nguồn dữ liệu',
    read_sources: 'Xem danh sách nguồn',
    read_cards: 'Xem mẫu ngữ cảnh',
    decide_card: 'Xét duyệt mẫu ngữ cảnh',
    read_jobs: 'Xem lịch thu thập',
    queue_job: 'Lên lịch thu thập',
    stop_job: 'Dừng lịch thu thập',
    change_source: 'Thay đổi trạng thái nguồn',
    draft_knowledge: 'Tạo bản thảo tri thức',
    read_knowledge: 'Xem kho tri thức',
    review_knowledge: 'Thẩm định tri thức',
    publish_knowledge: 'Phát hành tri thức',
    revoke_knowledge: 'Thu hồi tri thức',
    read_models: 'Xem danh sách mô hình',
    promote_model: 'Đưa mô hình vào sử dụng',
    rollback_model: 'Khôi phục mô hình trước',
    rollback: 'Khôi phục phiên bản trước',
    unknown: 'Chưa rõ tác vụ',
    admin_gaps: 'Xem nội dung còn thiếu',
    admin_access: 'Kiểm tra quyền quản trị',
    admin_users: 'Tìm tài khoản',
    admin_state: 'Cập nhật trạng thái tài khoản',
    admin_roles: 'Thay đổi quyền tài khoản',
    admin_propose: 'Đề xuất thay đổi quyền',
    admin_feedback: 'Xem danh sách góp ý',
    admin_review: 'Xét duyệt góp ý',
    admin_summary: 'Xem tổng quan vận hành',
    admin_search: 'Tìm nhật ký xử lý',
    admin_compare: 'So sánh nhật ký xử lý',
    admin_agentops: 'Xem hoạt động của trợ lý',
    admin_llmops: 'Xem hoạt động của mô hình ngôn ngữ',
    admin_incidents: 'Xem danh sách sự cố',
    admin_transition: 'Cập nhật tình trạng sự cố',
    admin_controls: 'Xem các chức năng đang bật',
    admin_isolate: 'Thay đổi trạng thái chức năng',
    admin_audit: 'Xem nhật ký truy cập',
    admin_runs: 'Xem lịch sử chạy mô hình',
    admin_quality: 'Xem chất lượng mô hình',
    admin_export: 'Tạo báo cáo',
    admin_export_status: 'Kiểm tra tình trạng báo cáo',
    admin_download: 'Tải báo cáo',
  },
  // Bước xử lý trong biểu đồ giám sát
  stage: {
    request_received: 'Nhận yêu cầu',
    access_checked: 'Kiểm tra quyền',
    idempotency_checked: 'Kiểm tra yêu cầu trùng',
    snapshot_checked: 'Kiểm tra bản chụp',
    bundle_selected: 'Chọn mô hình',
    inference_finished: 'Hoàn tất dự đoán',
    evidence_checked: 'Đối chiếu bằng chứng',
    route_decided: 'Chọn hướng xử lý',
    assessment_committed: 'Lưu điểm đánh giá ban đầu',
    request_finished: 'Hoàn tất yêu cầu',
    session_opened: 'Mở phiên',
    session_closed: 'Đóng phiên',
    question_selected: 'Chọn câu hỏi',
    fact_confirmed: 'Xác nhận',
    fact_replaced: 'Sửa thông tin',
    revision_checked: 'Kiểm tra phiên bản dữ liệu',
    context_replaced: 'Thay ngữ cảnh',
    context_withdrawn: 'Rút dữ kiện',
    context_proposed: 'Đề xuất ngữ cảnh',
    context_saved: 'Lưu ngữ cảnh',
    context_resumed: 'Tiếp tục phiên',
    context_deleted: 'Xóa ngữ cảnh',
    citation_checked: 'Kiểm tra trích dẫn',
    advice_invalidated: 'Loại tư vấn cũ',
    kb_lookup: 'Tra cứu tri thức',
    llm_reserved: 'Giữ lượt gọi mô hình',
    dispatch_committed: 'Ghi nhận lệnh gửi',
    llm_sent: 'Nhận xác nhận từ nhà cung cấp',
    llm_finished: 'Kết thúc diễn giải',
    advice_emitted: 'Trả lời',
    fallback: 'Dùng hướng dẫn dự phòng',
  },
  // Lý do trong nhật ký thay đổi
  change: {
    TEAM_CHANGE: 'Thay đổi nhiệm vụ',
    REVIEWED: 'Đã kiểm tra',
    ACCESS_REVOKED: 'Thu hồi quyền',
    SECURITY_REVIEW: 'Rà soát bảo mật',
    ACCOUNT_RECOVERY: 'Khôi phục tài khoản',
    DUPLICATE: 'Trùng phản hồi',
    OUT_OF_SCOPE: 'Ngoài phạm vi',
    INSUFFICIENT_EVIDENCE: 'Thiếu bằng chứng',
    INVESTIGATING: 'Bắt đầu điều tra',
    ISOLATED: 'Đã cô lập',
    ROLLED_BACK: 'Đã khôi phục phiên bản trước',
    REPAIRED: 'Đã khắc phục',
    VERIFIED: 'Đã kiểm chứng',
    INCIDENT: 'Xử lý sự cố',
    BUDGET: 'Giới hạn ngân sách',
    SMOKE_VERIFIED: 'Đã kiểm tra sau khi tạm ngừng chức năng',
    QUALITY_AUDIT: 'Kiểm toán chất lượng',
    QUALITY: 'Kiểm soát chất lượng',
    RECOVERY: 'Phục hồi',
    LICENSE: 'Quyền sử dụng',
    OUTDATED: 'Đã lỗi thời',
    SOURCE_REVOKED: 'Nguồn bị thu hồi',
    CORRECTION: 'Đính chính',
    SUBMITTED: 'Gửi thẩm định',
    EXPIRED: 'Hết hạn',
  },
  // Mục đích truy cập trong nhật ký
  purpose: {
    INCIDENT: 'Điều tra sự cố',
    SUPPORT_CASE: 'Hỗ trợ theo phiếu',
    AUDIT: 'Kiểm toán',
    QUALITY_REVIEW: 'Rà soát chất lượng',
  },
  // Tình trạng đầu vào trong chi tiết đánh giá
  coverage: {
    URL_ONLY: 'Bạn chỉ gửi địa chỉ. Hệ thống chưa đọc nội dung trang.',
    HTML_OK: 'Mô hình sử dụng địa chỉ và bản chụp HTML.',
    HTML_INSUFFICIENT: 'Đoạn HTML chưa đủ cấu trúc để đánh giá cả trang. Hãy bổ sung bản chụp đầy đủ.',
    HTML_TOO_LARGE: 'Mã HTML vượt 2 MiB.',
    HTML_EMPTY: 'Mã HTML trống.',
    HTML_INVALID: 'Không thể đọc mã HTML.',
    B3_TIMEOUT: 'Phân tích HTML quá thời gian chờ.',
    B3_UNAVAILABLE: 'Chưa có mô hình phân tích HTML phù hợp.',
    B3_FAILED: 'Mô hình phân tích HTML chưa trả được kết quả.',
  },
  // Quyền sử dụng chức năng
  control: {
    enabled: 'Đang cho phép',
    disabled: 'Đã tạm ngừng',
  },
  // Menu vận hành và thẻ chức năng
  menu: {
    agent: 'Hoạt động trợ lý',
    rag: 'Trợ lý và kho tri thức',
    llm: 'Hoạt động của mô hình',
  },
  // Xét duyệt góp ý trong nhật ký
  feedback: {
    PENDING: 'Chờ thẩm định',
    REVIEWED: 'Đã xem xét',
    REJECTED: 'Đã từ chối',
  },
  // Dữ liệu nhật ký đã ẩn
  privacy: {
    REDACTED: 'Đã ẩn thông tin',
  },
  // Kết nối dịch vụ đánh giá
  availability: {
    checking: 'Đang kiểm tra kết nối',
    connected: 'Sẵn sàng phân tích',
    starting: 'Phân tích chưa sẵn sàng',
    offline: 'Chưa kết nối được với dịch vụ phân tích',
  },
} as const

export type ViGroup = keyof typeof vi
type Code = string | null | undefined

// Never substitute a different state or expose unexpected text in the UI.
function find(group: ViGroup, code: string): string | undefined {
  const labels: Readonly<Record<string, string>> = vi[group]
  return Object.hasOwn(labels, code) ? labels[code] : undefined
}
export function label(group: ViGroup, code: Code, missing = '—'): string {
  if (!code) return missing
  if (code === 'REDACTED') return vi.privacy.REDACTED
  if (group === 'reason') return traceReason(null, code)
  return find(group, code) ?? 'Chưa xác định'
}

export function releaseState(state: string, decision?: Code): string {
  // A past approval is not the current publication or revocation state.
  return label('release', state === 'DRAFT' && decision ? decision : state)
}

const reasonGroups: Readonly<Record<string, ViGroup>> = {
  idempotency_checked: 'claim', kb_lookup: 'lookup', fallback: 'fallback',
  citation_checked: 'citation', llm_finished: 'call', llm_reserved: 'call',
  dispatch_committed: 'call', llm_sent: 'delivery', advice_emitted: 'advice',
  evidence_checked: 'evidence',
}

export function traceReason(stage: Code, code: Code): string {
  if (!code) return '—'
  if (stage && Object.hasOwn(reasonGroups, stage)) {
    const specific = find(reasonGroups[stage], code)
    if (specific) return specific
  }
  return find('reason', code) ?? find('evidence', code) ?? find('claim', code) ?? 'Chưa xác định nguyên nhân'
}

export function auditAction(code: string): string {
  if (code === 'REDACTED') return vi.privacy.REDACTED
  return find('action', code) ?? find('operation', code.toLowerCase()) ?? 'Thao tác chưa xác định'
}

export function auditReason(code: Code): string {
  if (!code) return '—'
  if (code === 'REDACTED') return vi.privacy.REDACTED
  if (/^HTTP_[45][0-9]{2}$/.test(code)) return 'Yêu cầu gặp lỗi HTTP ' + code.slice(5)
  return find('change', code) ?? find('auditReason', code) ?? find('purpose', code)
    ?? find('outcome', code) ?? find('reason', code) ?? 'Chưa xác định lý do'
}

export function fallbackNotice(code: Code): string {
  const message = code && find('fallback', code)
  return message ? message + '.' : 'Chưa có hướng dẫn riêng phù hợp.'
}

const versionGroups: Readonly<Record<string, ViGroup>> = {
  KB_DRAFT: 'release', KB_REVIEW: 'release', SOURCE_REGISTER: 'source', SOURCE_CHANGE: 'source',
  INCIDENT_TRANSITION: 'incident', FEEDBACK_REVIEW: 'feedback',
}

export function auditVersion(action: string, version: Code): string {
  if (!version) return '—'
  if (version === 'NONE@0' && ['KB_PUBLISH', 'KB_ROLLBACK', 'KB_REVOKE'].includes(action)) return 'Chưa có phiên bản đang dùng'
  // Only interpret state prefixes for actions whose versions encode that state.
  // Arbitrary model names and release IDs can look like a state.
  if (Object.hasOwn(versionGroups, action)) {
    const group = versionGroups[action]
    const [state] = version.split('@', 1)
    const name = find(group, state)
    if (name) return name + (version.length > state.length ? ' · ' + version.slice(state.length + 1) : '')
  }
  return version
}
