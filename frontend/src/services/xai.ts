import type { Assessment } from './assessment'

// Same order as features/schema.json, followed by the opaque lexical block used only by B1.
export const signals: Record<string, string> = {
  url_length: 'Độ dài địa chỉ',
  hostname_length: 'Độ dài tên máy chủ',
  etld1_length: 'Độ dài tên miền đăng ký',
  path_length: 'Độ dài đường dẫn',
  query_length: 'Độ dài chuỗi truy vấn',
  path_depth: 'Số dấu gạch chéo trong đường dẫn',
  subdomain_count: 'Số cấp tên miền phụ',
  query_param_count: 'Số tham số truy vấn',
  dot_count: 'Số dấu chấm trong địa chỉ',
  hyphen_count_domain: 'Số dấu gạch nối trong tên miền',
  at_symbol_present: 'Địa chỉ chứa ký tự @',
  double_slash_in_path: 'Đường dẫn có hai dấu gạch chéo liền nhau',
  underscore_count: 'Số dấu gạch dưới',
  percent_encoded_count: 'Số ký tự mã hóa bằng dấu %',
  digit_count_domain: 'Số chữ số trong tên miền',
  digit_ratio_url: 'Tỷ lệ chữ số trong địa chỉ',
  uppercase_ratio_url: 'Tỷ lệ chữ hoa trong đường dẫn và truy vấn',
  shannon_entropy_url: 'Độ đa dạng ký tự của địa chỉ',
  shannon_entropy_domain: 'Độ đa dạng ký tự của tên miền',
  has_raw_ip_host: 'Địa chỉ dùng IP trực tiếp',
  is_punycode_xn: 'Tên miền dùng mã Punycode',
  is_https: 'Địa chỉ dùng HTTPS',
  non_standard_port: 'Địa chỉ dùng cổng khác mặc định',
  is_url_shortener: 'Dịch vụ rút gọn liên kết',
  is_free_hosting_platform: 'Nền tảng lưu trữ miễn phí',
  is_suspicious_tld: 'Đuôi tên miền trong danh sách cần lưu ý',
  sensitive_kw_count_url: 'Số từ khóa nhạy cảm trong địa chỉ',
  min_brand_levenshtein: 'Khoảng cách ký tự với tên thương hiệu gần nhất',
  html_byte_size: 'Dung lượng HTML',
  dom_tag_total_count: 'Số phần tử trên trang',
  form_count: 'Số biểu mẫu',
  post_form_count: 'Số biểu mẫu gửi bằng POST',
  password_input_count: 'Số ô nhập mật khẩu',
  otp_pin_input_count: 'Số ô nhập OTP hoặc PIN',
  hidden_input_count: 'Số ô nhập ẩn',
  has_cross_domain_form_action: 'Biểu mẫu gửi sang tên miền khác hoặc IP',
  external_link_ratio: 'Tỷ lệ liên kết ra ngoài tên miền',
  external_script_ratio: 'Tỷ lệ tập lệnh từ tên miền khác',
  external_img_ratio: 'Tỷ lệ ảnh từ tên miền khác',
  null_anchor_ratio: 'Tỷ lệ liên kết không có đích',
  iframe_count: 'Số khung nhúng',
  hidden_iframe_count: 'Số khung nhúng bị ẩn',
  has_meta_refresh: 'Thẻ tự tải lại trang',
  has_inline_js_redirect: 'Mã chuyển hướng trong trang',
  missing_title_tag: 'Trang thiếu tiêu đề',
  missing_favicon_link: 'Trang thiếu biểu tượng',
  missing_contact_policy_links: 'Thiếu liên kết liên hệ hoặc chính sách',
  right_click_or_copy_disabled: 'Mã chặn sao chép hoặc nhấp chuột phải',
  urgency_kw_density_html: 'Mật độ từ ngữ thúc giục',
  visible_text_to_html_ratio: 'Tỷ lệ văn bản hiển thị so với HTML',
  base64_embedded_asset_count: 'Số tài nguyên nhúng dạng Base64',
  dom_completeness_score: 'Độ đầy đủ của cấu trúc trang',
  title_brand_matches_etld1: 'Thương hiệu ở tiêu đề khớp tên miền',
  h1_brand_matches_etld1: 'Thương hiệu ở đề mục khớp tên miền',
  logo_alt_matches_etld1: 'Mô tả logo khớp tên miền',
  copyright_brand_matches_etld1: 'Thương hiệu ở chân trang khớp tên miền',
  form_action_matches_host_etld1: 'Biểu mẫu gửi về cùng tên miền',
  favicon_domain_matches_etld1: 'Biểu tượng thuộc cùng tên miền',
  claimed_bank_on_suspicious_tld: 'Tên ngân hàng đi cùng đuôi miền cần lưu ý',
  claimed_gov_not_gov_vn: 'Nhắc đến cơ quan nhà nước ngoài miền gov.vn',
  brand_mentioned_in_subdomain_only: 'Thương hiệu chỉ ở tên miền phụ',
  brand_claim_conflict_score: 'Mức độ khác biệt giữa thương hiệu và tên miền',
  host_path_ngrams: 'Các cụm ký tự trong tên máy chủ và đường dẫn',
}

const rules: Record<string, string> = {
  IP_HOST: 'has_raw_ip_host', NON_STANDARD_PORT: 'non_standard_port', SHORT_URL: 'is_url_shortener',
  CROSS_DOMAIN_FORM: 'has_cross_domain_form_action', PASSWORD_FIELD: 'password_input_count',
  OTP_FIELD: 'otp_pin_input_count',
}
const features = Object.keys(signals)
const ratios = new Set([
  'uppercase_ratio_url', 'external_link_ratio', 'external_img_ratio', 'external_script_ratio',
  'null_anchor_ratio', 'urgency_kw_density_html', 'brand_claim_conflict_score',
])
const numeric = /^([a-z0-9_]+) = (\d+(?:\.\d+)?(?:e[+-]?\d+)?)(?: \((\d+)\/([1-9]\d*)\))?$/
const selector = /^(?:[a-z*]+|h1)(?:\.[a-z]+|\+url\.[a-z]+|\[(?:href|src|rel|\d+(?::\d+)?)\])*$/

export function validXai(a: Assessment, validSnapshot: (id: unknown) => boolean) {
  const { xai: x, attribution: top, xai_unavailable: reason } = a
  if (x === undefined && top === undefined && reason === undefined) {
    return a.rule_evidence === undefined && a.snapshot_expired === undefined // Legacy history
  }
  if (a.snapshot_expired !== undefined && typeof a.snapshot_expired !== 'boolean') return false
  if (a.mode !== 'B1' && a.mode !== 'B3') return false
  const full = a.mode === 'B3'
  for (const [i, e] of a.evidence.entries()) {
    const match = numeric.exec(e.excerpt)
    if (!match || !selector.test(e.locator)) return false
    const [, name, value, num, den] = match
    const index = features.indexOf(name)
    const url = index < 28 || name === 'brand_mentioned_in_subdomain_only'
    if (e.id !== 'E' + String(i + 1).padStart(2, '0') || i >= 11 || index < 0 || index >= (full ? 62 : 28)
      || e.source !== (url ? 'URL' : 'HTML') || url !== e.locator.startsWith('url')
      || !Number.isFinite(Number(value)) || (ratios.has(name) && !den)) return false
    if (den) {
      const fraction = Number(num) / Number(den)
      if (!Number.isFinite(fraction) || Math.abs(Number(value) - fraction) > 1e-10 * fraction) return false
    }
  }
  const refs = a.rule_evidence
  if (!refs || typeof refs !== 'object' || Array.isArray(refs) || !a.rule_hits) return false
  const used = new Set<string>()
  if (new Set(a.evidence.map(e => e.excerpt.split(' = ')[0])).size !== a.evidence.length) return false
  for (const [code, id] of Object.entries(refs)) {
    const e = a.evidence.find(row => row.id === id)
    if (!Object.hasOwn(rules, code) || !a.rule_hits.includes(code) || !e
      || !e.excerpt.startsWith(rules[code] + ' = ') || !(Number.parseFloat(e.excerpt.split(' = ')[1]) > 0)) return false
    used.add(id)
  }
  if (reason !== undefined) {
    return !('xai' in a) && !('attribution' in a) && a.status === 'DEGRADED'
      && ['XAI_TIMEOUT', 'XAI_UNAVAILABLE', 'ADDITIVITY_FAILED'].includes(reason)
      && (reason === 'ADDITIVITY_FAILED' || !a.evidence.length)
  }
  if (a.rule_hits.some(code => !Object.hasOwn(refs, code))) return false
  if (!x || !Array.isArray(top) || top.length > 5 || x.version !== 'snapshot-xai-v1' || x.class_index !== 1
    || !validSnapshot(x.snapshot_id) || x.method !== (full ? 'B3_TREE_SHAP' : 'B1_REFERENCE')
    || x.output_space !== (full ? 'CATBOOST_RAW' : 'LOGISTIC_MARGIN')
    || ![x.base_value, x.raw_output, x.remainder].every(Number.isFinite)
    || (!a.evidence.length && a.status !== 'DEGRADED')) return false
  const seen = new Set<string>()
  let total = x.base_value + x.remainder
  let linked = 0
  let last = Infinity
  let previous = -1
  for (const t of top) {
    if (!t || typeof t.feature !== 'string' || !Number.isFinite(t.contribution) || !t.contribution) return false
    const magnitude = Math.abs(t.contribution)
    const index = features.indexOf(t.feature)
    const hashed = t.feature === 'host_path_ngrams'
    if (index < 0 || seen.has(t.feature) || (full ? hashed : index >= 28 && !hashed)
      || magnitude > last || (magnitude === last && index < previous)) return false
    if (t.evidence_id === null) {
      if (t.reason === 'NO_DENOMINATOR' && !ratios.has(t.feature)) return false
      if (hashed ? t.reason !== 'HASHED_GROUP'
        : t.reason !== 'NO_DENOMINATOR' && t.reason !== 'LOCATOR_UNAVAILABLE') return false
    } else {
      const e = a.evidence[linked++]
      used.add(t.evidence_id)
      if (!e || t.reason !== null || e.id !== t.evidence_id || e.snapshot_id !== x.snapshot_id
        || !e.excerpt.startsWith(t.feature + ' = ')) return false
    }
    total += t.contribution
    seen.add(t.feature)
    last = magnitude
    previous = index
  }
  return used.size === a.evidence.length && a.evidence.every(e => e.snapshot_id === x.snapshot_id)
    && Math.abs(total - x.raw_output) < .001
    && (full || Math.abs(1 / (1 + Math.exp(-x.raw_output)) - a.p1.score) <= 1e-8)
}
