import { createApiClient } from './api.ts'
import { messageFor, validId, type Assessment } from './assessment.ts'
import type { components } from './api.generated'
import { validSession } from './verification.ts'

type Schema = components['schemas']
export type Preferences = Schema['Preferences']
export type Session = Schema['Session']
export type Answer = Schema['Answer']
export type Feedback = Schema['Feedback']
export type Entry = Schema['HistoryEntry']
export type Job = Schema['DeletionJob']
export type Account = { access: string; logout: (message: string) => void }

export class RequestError extends Error {
  status: number
  constructor(status: number, message?: string) {
    super(message ?? messageFor('', status))
    this.status = status
  }
}

const invalid = () => new RequestError(0, 'Chưa nhận được dữ liệu hợp lệ. Hãy kiểm tra lại kết nối.')
const revision = (n: number) => Number.isSafeInteger(n) && n >= 0
const date = (d: string) => typeof d === 'string' && Number.isFinite(Date.parse(d))

export function validPreferences(p: Preferences) {
  return p && revision(p.revision)
    && [p.invite_verify, p.allow_explain, p.remember_presentation, p.contribute_context, p.concise]
      .every(value => typeof value === 'boolean')
}

export function validPage(page: Schema['HistoryPage']) {
  return page && Array.isArray(page.items) && page.items.length <= 100
    && page.items.every(item => item && validId(item.assessment_id) && date(item.created_at)
      && ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'].includes(item.level) && ['B1', 'B3', 'B4'].includes(item.mode))
    && new Set(page.items.map(item => item.assessment_id)).size === page.items.length
    && (page.next_cursor === null || (typeof page.next_cursor === 'string' && /^[\w=-]{1,100}$/.test(page.next_cursor)))
}

export function checkedSession(data: unknown, item: Assessment, expected?: string) {
  const session = data as Session
  if (!validSession(session, validId) || (expected && expected !== session.session_id)
    || (session.state === 'ACTIVE' && session.remaining_turns >= item.max_turns) || (session.answers?.length ?? 0) > item.max_turns
    || session.citations?.some(id => /^E\d/.test(id) && !item.evidence.some(e => e.id === id))) throw invalid()
  return session
}

function receive<T>(reply: { response: Response; data?: T }, status: number, check: (value: T) => boolean): T {
  const r = reply.response
  if (!r.ok) throw new RequestError(r.status)
  if (r.status !== status || !validId(r.headers.get('X-Trace-Id')) || reply.data == null || !check(reply.data)) throw invalid()
  return reply.data
}

export function historyApi(token: string, cancel: AbortSignal) {
  const api = createApiClient(() => token)
  const signal = AbortSignal.any([cancel, AbortSignal.timeout(35000)])
  return {
    async preferences() {
      return receive(await api.GET('/api/v1/phishing/preferences', { signal }), 200, validPreferences)
    },
    async save(body: Schema['PreferencePatch']) {
      return receive(await api.PATCH('/api/v1/phishing/preferences', { signal, body }), 200, validPreferences)
    },
    async list(cursor?: string) {
      return receive(await api.GET('/api/v1/phishing/assessments', { signal,
        params: { query: { limit: 20, cursor } } }), 200, validPage)
    },
    async eraseContext(assessment: string, session: Session, key: string) {
      const body = { revision: session.session_version }
      const params = { path: { assessment, session: session.session_id }, header: { 'Idempotency-Key': key } }
      return receive(await api.DELETE('/api/v1/phishing/assessments/{assessment}/sessions/{session}/context',
        { signal, params, body }), 200,
        value => value.revision === body.revision + 1 && typeof value.replayed === 'boolean')
    },
    async remove(id: string, key: string, session = false) {
      const params = { path: { id }, header: { 'Idempotency-Key': key } }
      const { response } = session
        ? await api.DELETE('/api/v1/phishing/verify/sessions/{id}', { signal, params })
        : await api.DELETE('/api/v1/phishing/assessments/{id}', { signal, params })
      if (!response.ok) throw new RequestError(response.status)
      if (response.status !== 204 || !validId(response.headers.get('X-Trace-Id'))) throw invalid()
    },
    async clear(key: string) {
      return receive(await api.DELETE('/api/v1/phishing/assessments', { signal,
        params: { query: { confirm: 'all' }, header: { 'Idempotency-Key': key } } }), 202,
        item => validId(item.deletion_job_id)).deletion_job_id
    },
    async status(id: string) {
      return receive(await api.GET('/api/v1/phishing/deletions/{id}', { signal, params: { path: { id } } }),
        200, job => ['QUEUED', 'RUNNING', 'COMPLETE', 'FAILED'].includes(job.state)
          && revision(job.pending_count) && (job.finished_at === null || date(job.finished_at))
          && (job.state !== 'COMPLETE' || job.pending_count === 0))
    },
    async start(a: Assessment, key: string) {
      const body = { assessment_id: a.assessment_id, idempotency_key: key, deep_check: a.route === 'SKIP' }
      return checkedSession(receive(await api.POST('/api/v1/phishing/verify/start', { signal, body }),
        200, s => !!s), a)
    },
    async answer(a: Assessment, body: Answer) {
      const session = checkedSession(receive(await api.POST('/api/v1/phishing/verify/answer', { signal, body }),
        200, s => !!s), a, body.session_id)
      if (session.session_version <= body.session_version) throw invalid()
      return session
    },
    async feedback(body: Feedback) {
      return receive(await api.POST('/api/v1/phishing/feedback', { signal, body }),
        202, value => validId(value.feedback_id) && value.state === 'PENDING')
    },
  }
}
