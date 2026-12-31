import type { Operation } from '../../services/assessment.ts'
import { validId } from '../../services/assessment.ts'

export type FormMode = 'single' | 'batch' | 'review' | 'support'
export type Source = 'url' | 'html' | 'snapshot'
export type Draft = { address: string; source: Source; extra: string }
export const emptyDraft: Draft = { address: '', source: 'url', extra: '' }
type Prepared = { operation: Operation } | { field: 'address' | 'extra'; message: string }

const encoder = new TextEncoder()
export const byteSize = (s: string) => encoder.encode(s).length

export function validAddress(text: string): boolean {
  if (text.length > 16384 || /[\s\x00-\x1f\x7f-\x9f\\]/.test(text) || /%(?![0-9a-f]{2})/i.test(text)) return false
  const authority = /^https?:\/\/([^/?#]+)/.exec(text)?.[1]
  if (!authority || /[@%]|:$/.test(authority)) return false
  try {
    // Check the host without ever fetching it or sending the browser's rewritten URL to the API.
    const url = new URL(text)
    const host = url.hostname.replace(/\.$/, '')
    if (!host || url.port === '0') return false
    if (host.startsWith('[')) return /^\[[\da-f:.]+\](?::\d+)?$/i.test(authority)
    if (/^[\d.]+$/.test(host) && authority.replace(/:\d+$/, '').replace(/\.$/, '') !== host) return false
    return host.length <= 253 && host.split('.').every(label =>
      /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(label))
  } catch {
    return false
  }
}

// Mask the entire query/fragment on blur. The original stays in the active draft only.
export function masked(text: string): string {
  return text.replace(/([?#])[^\r\n]*/g, '$1•••')
}

export function prepare(mode: FormMode, draft: Draft, previous?: Operation, explain = false): Prepared {
  const { address, source, extra } = draft
  if (mode === 'review' || mode === 'support') {
    const id = address.trim().toLowerCase()
    if (!validId(id)) return { field: 'address', message: 'Nhập đủ mã gồm 36 ký tự, kể cả dấu gạch ngang.' }
    return { operation: { kind: mode, id } }
  }
  const lines = mode === 'batch' ? address.split(/\r?\n/).filter(line => line.trim()) : [address]
  if (!lines.length || lines.length > 100) return { field: 'address', message: 'Nhập từ 1 đến 100 liên kết.' }
  const invalid = lines.findIndex(url => !validAddress(url))
  if (invalid !== -1) {
    const prefix = mode === 'batch' ? `Liên kết thứ ${invalid + 1} chưa hợp lệ. ` : ''
    return { field: 'address', message: prefix + 'Dùng http:// hoặc https:// và tên miền hợp lệ. Bỏ khoảng trắng và thông tin đăng nhập.' }
  }

  let operation: Operation
  if (mode === 'batch') {
    const last = previous?.kind === 'batch' ? previous.body.items : []
    const same = lines.length === last.length && lines.every((url, i) => url === last[i].url)
    operation = same && previous ? previous : {
      kind: 'batch', body: { items: lines.map(url => ({ url, idempotency_key: crypto.randomUUID() })) },
    }
  } else {
    if (extra.length > 4 * 1024 * 1024) {
      return { field: 'extra', message: 'Dữ liệu gửi vượt 4 MiB. Hãy rút gọn nội dung.' }
    }
    const ref = source === 'snapshot' ? extra.trim().toLowerCase() : ''
    if (source === 'snapshot' && !validId(ref)) {
      return { field: 'extra', message: 'Nhập mã bản chụp hợp lệ của bạn cho liên kết này.' }
    }
    if (source === 'html' && !extra.trim()) {
      return { field: 'extra', message: 'Dán mã HTML hoặc chọn chỉ kiểm tra liên kết.' }
    }
    const last = previous?.kind === 'single' ? previous.body : undefined
    const html = source === 'html' ? extra : undefined
    const snapshot_ref = source === 'snapshot' ? ref : undefined
    const same = last?.url === address && last.html === html && last.snapshot_ref === snapshot_ref
      && !!last.include_explanation === explain
    const input = { url: address, ...(explain ? { include_explanation: true } : {}), idempotency_key: same ? last.idempotency_key : crypto.randomUUID() }
    operation = { kind: 'single', body: html !== undefined ? { ...input, html }
      : snapshot_ref ? { ...input, snapshot_ref } : input }
  }
  if ('body' in operation && byteSize(JSON.stringify(operation.body)) > 4 * 1024 * 1024) {
    return { field: mode === 'single' ? 'extra' : 'address', message: 'Dữ liệu gửi vượt 4 MiB. Hãy rút gọn nội dung.' }
  }
  return { operation }
}
