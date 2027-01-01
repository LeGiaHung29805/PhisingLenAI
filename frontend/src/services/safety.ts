import type { components } from './api.generated'

export type Safety = components['schemas']['MiraSafety']

export const riskText = { LOW: 'thấp', MEDIUM: 'trung bình', HIGH: 'cao', CRITICAL: 'rất cao' }

// Never follow a link supplied by a message, a model or a page under review.
const ftc = 'https://consumer.ftc.gov/'
export const sources: Record<string, [string, string]> = {
  phishing: ['FTC · Nhận diện trang giả mạo', ftc + 'articles/how-recognize-avoid-phishing-scams'],
  pressure: ['FTC · Cách nhận ra sức ép từ kẻ lừa đảo', ftc + 'articles/how-avoid-scam'],
  otp: ['FTC · Bảo vệ mã xác thực', ftc + 'consumer-alerts/2024/03/whats-verification-code-why-would-someone-ask-me-it'],
  bank: ['FTC · Giả danh nhân viên ngân hàng', ftc + 'consumer-alerts/2024/06/got-call-about-fraud-activity-your-bank-account-it-could-be-scammer'],
  device: ['FTC · Giả danh hỗ trợ kỹ thuật', ftc + 'articles/how-spot-avoid-and-report-tech-support-scams'],
  gift: ['FTC · Cảnh giác khi được báo trúng thưởng', ftc + 'articles/fake-prize-sweepstakes-and-lottery-scams'],
  tasks: ['FTC · Lừa đảo làm nhiệm vụ', ftc + 'consumer-alerts/2025/08/how-spot-avoid-task-scams'],
  invest: ['Investor.gov · Đòi phí trước khi rút tiền', 'https://www.investor.gov/protect-your-investments/fraud/types-fraud/advance-fee-fraud'],
  recovery: ['FTC · Lừa đảo thu hồi tiền', ftc + 'articles/refund-and-recovery-scams'],
  qr: ['FTC · Liên kết giả trong mã QR', ftc + 'consumer-alerts/2023/12/scammers-hide-harmful-links-qr-codes-steal-your-information'],
  help: ['FTC · Xử lý khi đã lộ thông tin hoặc chuyển tiền', ftc + 'articles/what-do-if-you-were-scammed'],
  vn: ['Vietcombank · Cảnh báo giả mạo ngân hàng', 'https://www.vietcombank.com.vn/vi-VN/Trang-thong-tin-dien-tu/Articles/2026/03/31/20260330_CBRR-gia-mao-chuong-trinh-lai-suat-cua-VCB'],
}

export function validSafety(s: Safety | undefined) {
  return s === undefined || (!!s && Object.hasOwn(sources, s.source)
    && (s.possibility === undefined || (typeof s.possibility === 'string' && s.possibility.trim().length > 0 && s.possibility.length <= 500))
    && [s.title, s.now, s.verify, s.prevent, s.condition, s.recovery, s.source]
      .every(value => typeof value === 'string' && value.trim() && value.length <= 500))
}

export function followup(plan?: Safety) {
  switch (plan?.source) {
    case 'device': return 'Nếu họ điều khiển máy thì sao?'
    case 'tasks': return 'Tôi đã nộp tiền cọc, làm gì bây giờ?'
    case 'invest': return 'Họ thu phí để rút tiền, tôi nên làm gì?'
    case 'recovery': case 'pressure': case 'gift': case 'qr': case 'bank': return 'Tôi đã chuyển tiền, cần làm gì?'
    case 'otp': return 'Tôi đã gửi mã OTP, làm gì bây giờ?'
    default: return 'Tôi đã nhập mật khẩu, cần làm gì?'
  }
}
