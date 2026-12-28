/** Values are reviewed package fields only. Use text nodes, never interpret pasted markup. */
type Row = Record<string, unknown>
type Group = 'Hướng dẫn' | 'Câu hỏi' | 'Mã ngữ cảnh' | 'Thông tin gói'
type RecordEntry = { group: Group; id: string; value: Row }
export type Change = {
  group: Group
  id: string
  kind: 'Thêm' | 'Bỏ' | 'Sửa'
  fields: { label: string; before: string; after: string }[]
}

const labels: Record<string, string> = {
  id: 'Mã', source_id: 'Nguồn', source_hash: 'SHA-256 của nguồn', guide: 'Hướng dẫn',
  expires_at: 'Hạn mục', valid_until: 'Hạn gói', question_version: 'Phiên bản câu hỏi',
  context_code: 'Mã ngữ cảnh', prompt: 'Câu hỏi', priority: 'Độ ưu tiên', why: 'Lý do hỏi',
  separate_event: 'Tách sự kiện', slot: 'Vị trí', mappings: 'Ánh xạ', item_id: 'Mục liên kết',
  topic: 'Chủ đề', code: 'Mã',
}

function show(value: unknown): string {
  if (value === undefined) return 'Không có'
  if (typeof value === 'string') return value
  if (typeof value === 'boolean') return value ? 'Có' : 'Không'
  return JSON.stringify(value, (_, v) => {
    if (!v || typeof v !== 'object' || Array.isArray(v)) return v
    return Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]]))
  })
}

function index(raw: string | null): Map<string, RecordEntry> {
  const result = new Map<string, RecordEntry>()
  if (!raw) return result
  const { items, questions, codes = [], ...meta } = JSON.parse(raw)
  function add(group: Group, id: string, value: Row) {
    const key = group + '/' + id
    if (!id || typeof id !== 'string' || result.has(key)) throw Error('Invalid package item')
    result.set(key, { group, id, value })
  }
  for (const item of items) add('Hướng dẫn', item.id, item)
  for (const q of questions) add('Câu hỏi', q.id, { priority: 100, separate_event: false, ...q })
  for (const c of codes) add('Mã ngữ cảnh', c.topic + '/' + c.code, { ...c,
    mappings: (c.mappings ?? []).map((m: Row) => ({ separate_event: false, ...m }))
      .sort((a: Row, b: Row) => String(a.object_key).localeCompare(String(b.object_key))) })
  add('Thông tin gói', 'KB', meta)
  return result
}

/** Pair by stable domain identifier, independent of serialization and row order. */
export function knowledgeDiff(previous: string | null, proposed: string): Change[] {
  const before = index(previous)
  const after = index(proposed)
  const changes: Change[] = []
  for (const key of new Set([...before.keys(), ...after.keys()])) {
    const old = before.get(key)
    const next = after.get(key)
    const { id, group } = (old ?? next)!
    const keys = new Set([...Object.keys(old?.value ?? {}), ...Object.keys(next?.value ?? {})])
    const fields = [...keys].map(k => ({
      label: labels[k] ?? k, before: show(old?.value[k]), after: show(next?.value[k]),
    })).filter(field => field.before !== field.after)
    if (fields.length) changes.push({ group, id, kind: !old ? 'Thêm' : !next ? 'Bỏ' : 'Sửa', fields })
  }
  return changes
}
