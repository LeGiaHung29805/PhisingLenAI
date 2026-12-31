import type { components, paths } from './api.generated'

export type Reply = components['schemas']['MiraReply']
export type Query = paths['/api/v1/phishing/mira/chat']['get']['parameters']['query']
export type Intent = Query['intent']

// Only a closed set of topics leaves the browser. A question is never a confirmed fact.
export function classify(input: string, previous?: Intent, scoped = false): Omit<Query, 'assessment_id'> {
  const s = input.normalize('NFD').toLowerCase().replace(/\p{M}/gu, '').replace(/đ/g, 'd')
    .replace(/[^a-z0-9]+/g, ' ').trim()
  const id = s.match(/\be(\d{2,3})\b/)
  if (id) return { intent: 'EVIDENCE', ...(scoped && { evidence_id: 'E' + id[1] }) }
  const risk = /\b(otp|mat khau|ma xac thuc|ma bao mat|password|ma xac minh)\b/.test(s)
  const already = /\b(da|lo|trot|vua|roi|bi lo)\b/.test(s) && !/\b(chua|khong|neu)\b/.test(s)
  let intent: Intent
  if (risk) intent = already && /\b(nhap|gui|doc|de lo|lo|dua|cung cap|chia se)\b/.test(s) ? 'LEAK' : 'OTP'
  else if (/\b(dieu khien|truy cap tu xa|anydesk|teamviewer)\b/.test(s)) intent = 'DEVICE'
  else if (/\b(lay lai tien|thu hoi tien|hoan tien|go lua|lay lai von)\b/.test(s)) intent = 'RECOVERY'
  else if (/\b(tuyen dung|viec lam|cong tac vien|nhan viec|ung tuyen|coc|ctv)\b/.test(s))
    intent = already && /\b(nop|chuyen|tra|ung|dong|dat)\b/.test(s) ? 'PAID' : 'JOB'
  else if (/\b(chuyen|gui|nop|mat)\b.*\b(tien|phi)\b/.test(s) && already)
    intent = previous === 'JOB' ? 'PAID' : 'TRANSFER'
  else if (/\b(dau tu|rut tien|loi nhuan|san giao dich|chung khoan|mo khoa|nap them)\b/.test(s)) intent = 'INVEST'
  else if (/\b(html|b1|b3|bao phu|thieu du lieu|ban chup)\b/.test(s)) intent = 'COVERAGE'
  else if (/\b(bang chung|can cu|dau hieu nao|tin hieu|xai|vi tri)\b/.test(s)) intent = 'EVIDENCE'
  else if (/\b(diem|rui ro|nguy co|tai sao|vi sao|giai thich|ket qua|danh gia|phan tram)\b/.test(s)) intent = 'SCORE'
  else if (/\b(gemini|quyen rieng tu|luu gi|du lieu ca nhan|bao mat du lieu)\b/.test(s)) intent = 'PRIVACY'
  else if (/\b(phishing|lua dao|gia mao|gia danh)\b/.test(s) && /\b(la gi|nhan biet|nhan dien|the nao)\b/.test(s)) intent = 'PHISHING'
  else if (/\b(link|url|lien ket|ten mien|trang web|https|duong dan|dia chi|website)\b/.test(s))
    intent = scoped && /\b(an toan|dang tin|lua dao|gia mao)\b/.test(s) ? 'SCORE' : 'LINK'
  else if (/\b(lam gi|tiep theo|bay gio|tiep tuc|xu ly|xac minh|kiem tra them|loi khuyen)\b/.test(s)
    || previous && /\b(the nao|thi sao)\b/.test(s)) {
    if (already && previous === 'OTP') intent = 'LEAK'
    else if (already && previous === 'JOB') intent = 'PAID'
    else if (previous === 'PAID' || previous === 'TRANSFER') intent = 'TRANSFER'
    else intent = 'NEXT'
  } else if (/\b(chao|hello|hi|mira oi|ban la ai|ban lam duoc gi)\b/.test(s)) intent = 'HELLO'
  else intent = 'UNKNOWN'
  return { intent }
}

// Route statements to the local interpreter. It alone can propose codes for review.
export function factTopic(input: string, current?: string | null) {
  const text = input.normalize('NFD').toLowerCase().replace(/\p{M}/gu, '').replace(/đ/g, 'd')
  if (/[?]|\b(neu|hay khong|co nen|thi sao|lam gi|tai sao|vi sao|the nao|khong a)\b/.test(text)) return
  if (!/\b(toi|minh|em|da|chua|dinh chinh|xin xoa)\b/.test(text)) return
  switch (classify(input).intent) {
    case 'PAID':
    case 'JOB': return 'JOB'
    case 'DEVICE':
    case 'RECOVERY': return 'RECOVERY'
    case 'INVEST': return 'INVEST'
    case 'UNKNOWN':
      if (current && ['JOB','RECOVERY','INVEST'].includes(current)) return current
  }
}
