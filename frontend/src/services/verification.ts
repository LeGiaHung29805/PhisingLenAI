import { validSafety } from './safety.ts'
import type { components } from './api.generated'

type Session = components['schemas']['Session']
type Choice = NonNullable<Session['fact']>['answer']

// This is a local preview, never an API command. Unrecognized text requires a manual selection.
export function previewChoice(text: string): { candidate: Choice; confirmed: false } | null {
  if (text.length > 64) return null
  const normalized = text.normalize('NFC').trim().toLocaleLowerCase('vi').replace(/\s+/g, ' ').replace(/[.!]$/, '')
  const choices = new Map<string, Choice>([
    ['có', 'YES'], ['đúng', 'YES'], ['vâng', 'YES'], ['có ạ', 'YES'],
    ['không', 'NO'], ['không ạ', 'NO'], ['không có', 'NO'],
    ['không rõ', 'UNKNOWN'], ['không chắc', 'UNKNOWN'], ['tôi không biết', 'UNKNOWN'],
  ])
  const candidate = choices.get(normalized)
  return candidate ? { candidate, confirmed: false } : null
}

const text = (v: unknown) => typeof v === 'string' && v.trim().length > 0
const fact = (f: Session['fact']) => f?.origin === 'SELF_DECLARED' && ['YES', 'NO', 'UNKNOWN'].includes(f.answer)

function validOptions(options: Session['options']) {
  if (options === undefined) return true // Prior API versions have only the projection.
  return Array.isArray(options) && options.length === 5
    && options.every(o => o && typeof o.code === 'string' && /^CTX_R0[1-7]_[A-Z_]+$/.test(o.code)
      && (o.example === undefined || (text(o.example) && o.example.length <= 120))
      && text(o.label) && o.label.length <= 120 && ['YES', 'NO', 'UNKNOWN'].includes(o.answer))
    && new Set(options.map(o => o.code)).size === 5
    && new Set(options.map(o => o.label)).size === 5
}

export function validSession(s: Session, validId: (v: unknown) => boolean) {
  if (!s || !validSafety(s.safety) || (s.safety && (s.state === 'EXPIRED' || s.stop_reason === 'SOURCE_UNAVAILABLE'))
    || !validOptions(s.options) || !validId(s.session_id) || !Number.isSafeInteger(s.session_version) || s.session_version < 0
    || s.p2_shadow !== null || !Number.isInteger(s.remaining_turns) || s.remaining_turns < 0 || s.remaining_turns > 3
    || (s.why !== undefined && !text(s.why)) || (s.fact !== undefined && !fact(s.fact))
    || (s.expires_at != null && (!text(s.expires_at) || !Number.isFinite(Date.parse(s.expires_at))))) return false
  const g = s.guidance
  if (g !== undefined && (!g || !['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'].includes(g.level)
    || typeof g.raised !== 'boolean' || s.state === 'EXPIRED' || s.stop_reason === 'SOURCE_UNAVAILABLE'
    || ![g.reasons, g.actions].every(v => Array.isArray(v) && v.length > 0 && v.every(text)))) return false
  if ((s.advice !== undefined && (!text(s.advice) || s.state === 'ACTIVE'
    || !['GENERAL', 'TEMPLATE', 'EXPLAIN'].includes(s.advice_mode ?? '')))
    || (s.citations !== undefined && (!Array.isArray(s.citations)
      || !s.citations.every(id => typeof id === 'string' && /^(E\d{2,6}|(ITEM|CARD):[^\s:]+:[^\s:]+)$/.test(id))
      || new Set(s.citations).size !== s.citations.length))
    || (s.advice_mode === 'GENERAL' && s.citations?.length)
    || (s.advice_mode && s.advice_mode !== 'GENERAL' && (!s.advice || !s.citations?.length))) return false
  if (s.answers !== undefined && (!Array.isArray(s.answers) || s.answers.length > 3
    || !s.answers.every(a => fact(a) && validOptions(a.options)
      && (a.option_code === undefined || a.options?.some(o => o.code === a.option_code && o.answer === a.answer))
      && validId(a.turn_id) && text(a.question_id) && (a.prompt === undefined || text(a.prompt)))
    || new Set(s.answers.map(a => a.question_id)).size !== s.answers.length
    || new Set(s.answers.map(a => a.turn_id)).size !== s.answers.length)) return false
  if (s.state === 'ACTIVE') return text(s.next_question) && text(s.turn_id) && text(s.pending_question_id)
    && !s.answers?.some(a => a.turn_id === s.turn_id || a.question_id === s.pending_question_id)
  return ['COMPLETED', 'EARLY_STOPPED', 'EXPIRED'].includes(s.state)
    && s.next_question === null && s.turn_id === null && s.pending_question_id === null && s.remaining_turns === 0
}
