import { strict as assert } from 'node:assert'
import test from 'node:test'
import { knowledgeDiff } from '../src/features/admin/knowledgeDiff.ts'

const current = {
  id: 'kb1', question_version: 'v2',
  items: [
    { id: 'a', source_hash: 'a'.repeat(64), guide: 'Dừng giao dịch.' },
    { id: 'b', source_hash: 'b'.repeat(64), guide: 'Gọi ngân hàng.' },
  ],
  questions: [{ id: 'q1', prompt: 'Bạn đã chuyển tiền chưa?' }],
  codes: [{ topic: 'JOB', code: 'FEE', item_id: 'a', mappings: [
    { object_key: 'B', answer: 'NO' }, { object_key: 'A', answer: 'UNKNOWN' },
  ] }],
}
const diff = proposed => knowledgeDiff(JSON.stringify(current), JSON.stringify(proposed))

test('KB review ignores serialization, stable row order, mapping order and documented defaults', () => {
  const next = structuredClone(current)
  next.items.reverse()
  next.codes[0].mappings.reverse()
  next.codes[0].mappings[0].separate_event = false
  next.questions[0] = { separate_event: false, priority: 100, ...current.questions[0] }
  assert.deepEqual(diff(next), [])
})

test('KB review catches a changed source, question, mapping and version, including removals', () => {
  const next = structuredClone(current)
  next.items[0].source_hash = '0'.repeat(64)
  next.items.pop()
  next.questions.push({ id: 'q2', prompt: 'Người lạ yêu cầu bạn đóng phí?' })
  next.codes[0].mappings[0].answer = 'YES'
  next.question_version = 'v3'
  const changes = diff(next)
  assert.deepEqual(changes.map(r => [r.id, r.kind]), [
    ['a', 'Sửa'], ['b', 'Bỏ'], ['JOB/FEE', 'Sửa'], ['KB', 'Sửa'], ['q2', 'Thêm'],
  ])
  assert.deepEqual(changes[0].fields, [
    { label: 'SHA-256 của nguồn', before: 'a'.repeat(64), after: '0'.repeat(64) },
  ])
  assert.equal(changes[2].fields[0].label, 'Ánh xạ')
})

test('KB review shows first publication and refuses ambiguous duplicate keys', () => {
  const added = knowledgeDiff(null, JSON.stringify(current))
  assert.equal(added.length, 5)
  assert(added.every(change => change.kind === 'Thêm'))
  for (const section of ['items', 'questions', 'codes']) {
    assert.throws(() => diff({ ...current, [section]: [...current[section], current[section][0]] }))
  }
})
