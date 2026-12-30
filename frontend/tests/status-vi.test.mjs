import assert from 'node:assert/strict'
import { test } from 'node:test'
import { readFileSync } from 'node:fs'
import { vi, label, releaseState, traceReason, auditReason, auditAction, auditVersion, fallbackNotice } from '../src/services/statusVi.ts'

test('wire codes are distinct from their Vietnamese display labels', () => {
  assert.match(label('coverage', 'HTML_INSUFFICIENT'), /HTML chưa đủ cấu trúc/)
  for (const [group, items] of Object.entries(vi)) {
    for (const [code, text] of Object.entries(items)) {
      assert.equal(label(group, code), text)
      assert.equal(text, text.trim())
      assert.notEqual(text, code)
      assert.doesNotMatch(text, /[\uFFFD_]/)
      assert.match(text, /\p{Ll}/u)
    }
  }
})

test('every option of the V1 state, mode and route unions has a label', () => {
  const api = readFileSync(new URL('../src/services/api.generated.d.ts', import.meta.url), 'utf8')
  for (const [key, group] of [
    ['status', 'trace'], ['severity', 'severity'], ['mode', 'mode'], ['route', 'route'],
    ['state', 'incident'], ['state', 'account'], ['state', 'card'], ['state', 'source'],
    ['state', 'release'], ['state', 'job'], ['state', 'model'], ['state', 'prediction'],
    ['lookup', 'lookup'], ['fallback_reason', 'fallback'], ['result', 'audit'],
  ]) {
    const expected = Object.keys(vi[group]).filter(k => group !== 'release' || k !== 'REJECTED')
    const matches = api.split('\n').map(s => s.trim().replace('?:', ':'))
      .filter(s => s.startsWith(key + ': "') && s.endsWith('";'))
      .map(s => [...s.matchAll(/"([A-Z0-9_]+)"/g)].map(m => m[1]))
    assert(matches.some(values => values.length === expected.length && expected.every(k => values.includes(k))), group)
  }
})

test('same code can have different meanings across domains and steps', () => {
  assert.equal(label('incident','ACKNOWLEDGED'), 'Đã tiếp nhận, đang xử lý')
  assert.equal(traceReason('llm_sent','ACKNOWLEDGED'), 'Đã nhận phản hồi hợp lệ')
  assert.equal(traceReason('kb_lookup','MATCH'), 'Tìm thấy nội dung phù hợp')
  assert.equal(label('outcome','MATCH'), 'Nội dung khớp với bản đã duyệt')
  assert.equal(traceReason('idempotency_checked','PENDING'), 'Đang chờ xử lý')
  assert.equal(traceReason('fallback','PENDING'), 'Đang chờ kết quả')
  assert.equal(traceReason('citation_checked','STALE'), 'Trích dẫn không còn phù hợp')
  assert.equal(traceReason('request_finished','ACCESS_DENIED'), 'Không được phép truy cập')
  assert.equal(label('context','ACCESS_DENIED'), 'Chưa cho phép điều khiển thiết bị')
  assert.equal(label('signal','INSUFFICIENT'), 'Chưa đủ mẫu để kết luận')
  assert.equal(label('prediction','BELOW_THRESHOLD'), 'Chưa đến ngưỡng cảnh báo')
})

test('publication and revocation override past approval, even after changing the active release', () => {
  assert.equal(releaseState('DRAFT'), 'Bản nháp')
  assert.equal(releaseState('DRAFT','REJECTED'), 'Bản thảo bị từ chối')
  assert.equal(releaseState('APPROVED','APPROVED'), 'Đã duyệt, chờ phát hành')
  assert.equal(releaseState('PUBLISHED','APPROVED'), 'Đã phát hành')
  assert.equal(releaseState('REVOKED','APPROVED'), 'Đã thu hồi phiên bản')
  assert.equal(releaseState('FUTURE','APPROVED'), 'Chưa xác định')
})

test('unknown values, absent values and hostile identifiers never imply success or render input', () => {
  for (const value of ['FUTURE','constructor','toString','__proto__','<b>OK</b>']) {
    for (const group of Object.keys(vi)) assert.match(label(group, value), /^Chưa xác định( nguyên nhân)?$/)
    assert.equal(traceReason(value, value), 'Chưa xác định nguyên nhân')
    assert.equal(auditAction(value), 'Thao tác chưa xác định')
    assert.equal(auditReason(value), 'Chưa xác định lý do')
    assert.equal(fallbackNotice(value), 'Chưa có hướng dẫn riêng phù hợp.')
  }
  assert.equal(label('trace', null), '—')
  assert.equal(label('role', undefined, 'Hệ thống'), 'Hệ thống')
  assert.equal(fallbackNotice('TIMEOUT'), 'Đã hết thời gian chờ diễn giải.')
  assert.equal(auditAction('TRACE_READ'), 'Xem nhật ký xử lý')
  assert.equal(auditReason('HTTP_403'), 'Yêu cầu gặp lỗi HTTP 403')
  assert.equal(auditReason('HTTP_403XYZ'), 'Chưa xác định lý do')
})

test('audit versions distinguish states from release and model identifiers', () => {
  assert.equal(auditVersion('KB_REVIEW', 'DRAFT@a8'), 'Bản nháp · a8')
  assert.equal(auditVersion('KB_REVIEW', 'APPROVED@a8'), 'Đã duyệt, chờ phát hành · a8')
  assert.equal(auditVersion('KB_PUBLISH', 'APPROVED@a8'), 'APPROVED@a8')
  assert.equal(auditVersion('MODEL_PROMOTE', 'DRAFT@a8'), 'DRAFT@a8')
  assert.equal(auditVersion('KB_PUBLISH', 'NONE@0'), 'Chưa có phiên bản đang dùng')
  assert.equal(label('reason', 'XAI_TIMEOUT'), 'Hết thời gian chờ giải thích điểm')
})

test('review logs keep context when moving between states and redact protected fields', () => {
  assert.equal(auditVersion('FEEDBACK_REVIEW', 'REVIEWED'), 'Đã xem xét')
  assert.equal(auditVersion('INCIDENT_TRANSITION', 'MITIGATED'), 'Đã giảm ảnh hưởng, chờ kiểm tra')
  assert.equal(auditVersion('KB_DRAFT', 'DRAFT@abc'), 'Bản nháp · abc')
  assert.equal(auditVersion('SOURCE_REGISTER', 'PENDING@1'), 'Chờ duyệt · 1')
  assert.equal(auditVersion('SOURCE_CHANGE', 'APPROVED@2'), 'Nguồn đã được duyệt · 2')
  assert.equal(auditReason('REDACTED'), 'Đã ẩn thông tin')
  assert.equal(auditAction('REDACTED'), 'Đã ẩn thông tin')
  assert.equal(label('component', 'MODEL_B3'), 'Mô hình xét địa chỉ và nội dung trang (B3)')
  assert.equal(label('purpose', 'REDACTED'), 'Đã ẩn thông tin')
})
