import { validSafety } from './safety.ts'
import { validSession } from './verification.ts'
import { validXai } from './xai.ts'
import { createApiClient } from './api.ts'
import type { components } from './api.generated'

type Schema = components['schemas']
export type Assessment = Schema['Assessment']
export type Trace = Schema['Trace']
export type Results = Schema['Results']['results']
export type Operation =
  | { kind: 'single'; body: Schema['Input'] }
  | { kind: 'batch'; body: Schema['Batch'] }
  | { kind: 'review' | 'support'; id: string; ticket?: string; purpose?: 'INCIDENT' | 'SUPPORT_CASE' | 'AUDIT' | 'QUALITY_REVIEW' }

export type Report =
  | { kind: 'result'; data: Assessment; trace: string }
  | { kind: 'results'; data: Results; trace: string }
  | { kind: 'trace'; data: Trace; trace: string; audit: 'OK' | 'MISSING' }

export type Problem = {
  kind: 'problem'; status: number; message: string; trace?: string; retry: boolean; waitUntil?: number
}

export function validId(s: unknown): s is string {
  return typeof s === 'string' && /^[a-f\d]{8}(?:-[a-f\d]{4}){3}-[a-f\d]{12}$/i.test(s)
    && !/^0{8}-0{4}-0{4}-0{4}-0{12}$/.test(s)
}

const probability = (n: unknown) => typeof n === 'number' && n >= 0 && n <= 1
const isText = (s: unknown) => typeof s === 'string' && s.trim() !== ''
const versionKeys = ['bundle', 'kb', 'questions', 'extractor', 'calibration', 'taxonomy', 'policy', 'schema'] as const

// OpenAPI types guard our code at compile time. Check the actual wire data before rendering a verdict.
export function validAssessment(value: unknown): value is Assessment {
  const a = value as Assessment
  if (!a || !validSafety(a.safety) || !validId(a.assessment_id) || !validId(a.trace_id) || a.p2_shadow !== null
    || (a.verification_closed !== undefined && typeof a.verification_closed !== 'boolean')
    || (a.verification_closed && a.session != null)
    || (a.invite_verify !== undefined && typeof a.invite_verify !== 'boolean')
    || (a.session != null && !validSession(a.session, validId))
    || !['OK', 'DEGRADED'].includes(a.status) || !['B1', 'B3', 'B4'].includes(a.mode)
    || !probability(a.p1?.score) || !['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'].includes(a.p1.level)
    || !['SKIP', 'EXPLAIN_ONLY', 'VERIFY'].includes(a.route)
    || !Number.isInteger(a.max_turns) || a.max_turns < 0 || a.max_turns > 3
    || a.coverage?.url !== true || typeof a.coverage.dom !== 'boolean' || typeof a.coverage.text !== 'boolean'
    || (a.coverage.reason !== undefined && !isText(a.coverage.reason))
    || (a.coverage.source !== undefined && !isText(a.coverage.source))
    || (a.rule_hits !== undefined && (!Array.isArray(a.rule_hits) || !a.rule_hits.every(isText)
      || new Set(a.rule_hits).size !== a.rule_hits.length))
    || !versionKeys.every(key => isText(a.versions?.[key]))
    || !Array.isArray(a.evidence) || !Array.isArray(a.labels)) return false

  const ids = new Set<string>()
  for (const e of a.evidence) {
    if (!e || !isText(e.id) || !/^E\d{2,}$/.test(e.id) || ids.has(e.id)
      || !validId(e.snapshot_id) || e.snapshot_id !== a.evidence[0].snapshot_id
      || !isText(e.source) || !isText(e.excerpt) || !isText(e.locator)) return false
    ids.add(e.id)
  }
  if (a.session?.citations?.some(id => /^E\d/.test(id) && !ids.has(id))) return false
  const labels = new Set<string>()
  for (const l of a.labels) {
    if (!l || !isText(l.id) || !/^T0[1-7]$/.test(l.id) || labels.has(l.id) || !isText(l.model)
      || !Array.isArray(l.evidence_ids) || !l.evidence_ids.every(id => ids.has(id))
      || new Set(l.evidence_ids).size !== l.evidence_ids.length) return false
    if (l.state === 'ABSTAIN') {
      if (l.score !== null || !(l.threshold === null || probability(l.threshold))) return false
    } else if (!['SUSPECTED', 'BELOW_THRESHOLD'].includes(l.state) || !probability(l.score)
      || !probability(l.threshold) || !l.evidence_ids.length) return false
    labels.add(l.id)
  }
  return validXai(a, validId)
}

function validItem(value: unknown, index: number): value is Results[number] {
  const item = value as Results[number]
  if (item?.index !== index) return false
  if (item.result) return !('error' in item) && validAssessment(item.result)
  return !('result' in item) && validId(item.error?.trace_id) && isText(item.error.code)
    && typeof item.error.retryable === 'boolean'
}

function validTrace(data: Trace, id: string) {
  return data?.trace_id === id && Array.isArray(data.stages) && data.stages.every(step =>
    step && isText(step.stage) && isText(step.status) && (step.reason === null || isText(step.reason))
    && Number.isSafeInteger(step.duration_ms) && step.duration_ms >= 0)
}

const messages: Record<number, string> = {
  400: 'Yêu cầu chưa hợp lệ. Hãy kiểm tra dữ liệu đã nhập.',
  401: 'Phiên đã hết hạn hoặc không hợp lệ. Hãy đăng nhập lại.',
  403: 'Tài khoản này không có quyền thực hiện thao tác.',
  404: 'Không tìm thấy dữ liệu cho tài khoản này. Hãy kiểm tra lại mã.',
  409: 'Yêu cầu xung đột với lượt trước. Hãy bắt đầu lượt mới.',
  410: 'Lượt kiểm tra này đã bị xóa hoặc hết hạn.',
  413: 'Dữ liệu gửi quá lớn. Hãy rút gọn nội dung.',
  422: 'Dữ liệu chưa hợp lệ. Hãy kiểm tra liên kết hoặc mã đã nhập.',
  429: 'Đã đạt giới hạn yêu cầu. Vui lòng đợi trước khi thử lại.',
  500: 'Máy chủ gặp lỗi khi xử lý yêu cầu.',
  503: 'Dịch vụ tạm thời chưa sẵn sàng. Chưa thể hiển thị kết quả.',
}
const statuses: Record<string, number> = {
  INVALID_REQUEST: 422, UNAUTHORIZED: 401, FORBIDDEN: 403, NOT_FOUND: 404,
  CONFLICT: 409, DELETED: 410, TOO_LARGE: 413, RATE_LIMITED: 429,
  UNAVAILABLE: 503, NOT_READY: 503, INTERNAL_ERROR: 500,
}

export function messageFor(code: string, status = statuses[code]): string {
  if (code === 'REQUEST_IN_PROGRESS' && (status === 409 || status === undefined)) return 'Yêu cầu vẫn đang được xử lý.'
  return messages[status] ?? 'Không xử lý được yêu cầu.'
}

function problem(status: number, trace?: string, error?: Schema['Error'], retryAfter?: string | null): Problem {
  const code = error?.code
  const retry = [429, 503].includes(status) || (status === 409 && code === 'REQUEST_IN_PROGRESS')
  const seconds = retry && retryAfter && /^\d+$/.test(retryAfter) ? Number(retryAfter) : 0
  return {
    kind: 'problem', status, trace, message: messageFor(code ?? '', status),
    retry: retry && error?.retryable !== false,
    waitUntil: seconds ? Date.now() + seconds * 1000 : undefined,
  }
}

function invalid(trace?: string): Problem {
  return { kind: 'problem', status: 0, trace, retry: true, message: 'Phản hồi không hợp lệ. Chưa thể hiển thị kết quả.' }
}

export async function requestAssessment(token: string, op: Operation, cancel: AbortSignal): Promise<Report | Problem> {
  const client = createApiClient(() => token)
  const timeout = AbortSignal.timeout(op.kind === 'batch' ? 360_000 : 35_000)
  const signal = AbortSignal.any([cancel, timeout])
  let trace: string | undefined
  client.use({
    onResponse({ response }) {
      const id = response.headers.get('X-Trace-Id')
      if (validId(id)) trace = id
    },
  })
  const failure = ({ response, error }: { response: Response; error?: Schema['Error'] }) =>
    problem(response.status, trace ?? (validId(error?.trace_id) ? error.trace_id : undefined),
      error, response.headers.get('Retry-After'))
  try {
    if (op.kind === 'support') {
      const r = await client.GET('/api/v1/admin/monitoring/traces/{id}', {
        params: { path: { id: op.id }, header: {
          'X-Ticket-Ref': op.ticket ?? '', 'X-Access-Purpose': op.purpose ?? 'INCIDENT',
        } }, signal,
      })
      if (!r.response.ok) return failure(r)
      if (!trace || !r.data || !validTrace(r.data, op.id)) return invalid(trace)
      const audit = r.response.headers.get('X-Audit-Result')
      if (audit !== (r.data.stages.length ? 'OK' : 'MISSING')) return invalid(trace)
      return { kind: 'trace', data: r.data, trace, audit }
    }
    if (op.kind === 'batch') {
      const r = await client.POST('/api/v1/phishing/analyze/batch', { body: op.body, signal })
      if (!r.response.ok) return failure(r)
      const rows: unknown = r.data?.results
      if (!trace || !Array.isArray(rows) || rows.length !== op.body.items.length || !rows.every(validItem)) return invalid(trace)
      return { kind: 'results', data: rows, trace }
    }

    const r = op.kind === 'single'
      ? await client.POST('/api/v1/phishing/analyze', { body: op.body, signal })
      : await client.GET('/api/v1/phishing/assessments/{id}', { params: { path: { id: op.id } }, signal })
    if (!r.response.ok) return failure(r)
    if (!trace || !r.data || !validAssessment(r.data)
      || (op.kind === 'review' && op.id !== r.data.assessment_id)) return invalid(trace)
    return { kind: 'result', data: r.data, trace }
  } catch (error) {
    if (error instanceof SyntaxError) return invalid(trace)
    return { kind: 'problem', status: 0, retry: true, trace,
      message: (timeout.aborted ? 'Đã hết thời gian chờ.' : 'Không nhận được phản hồi.')
        + ' Hãy kiểm tra kết nối và thử lại cùng yêu cầu.' }
  }
}
