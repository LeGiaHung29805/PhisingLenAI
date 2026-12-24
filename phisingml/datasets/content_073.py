"""Static, language-limited pilot train indicators. Never execute page code."""
import re
import unicodedata

from . import dom_059 as dom

BLOCKS = {
    "text":["has_text","word_bin","urgent","verify","warning"],
    "purpose":["login","payment","recover","info","multi_purpose"],
    "context":["sensitive","local_label","local_verify","local_pressure","local_submit","local_login"],
    "navigation":["no_target","internal_share","support","request_no_target","request_no_support"],
}
NAMES = sum(BLOCKS.values(),[])


def pattern(terms):
    return re.compile(r"(?<!\w)(?:"+terms+r")(?!\w)")


URGENT = pattern("urgent|immediately|act now|expires soon|khẩn cấp|ngay lập tức|hết hạn")
VERIFY = pattern("verify|verification|confirm|validate|authenticate|xác minh|xác nhận|xác thực")
WARN = pattern("suspended|locked|unusual|unauthorized|restricted|bị khóa|bất thường|đình chỉ")
LOGIN = pattern("log ?in|sign ?in|log on|đăng nhập")
PAY = pattern("pay|payment|checkout|billing|transfer|thanh toán|chuyển tiền")
RECOVER = pattern("recover|recovery|reset|forgot|khôi phục|quên mật khẩu|đặt lại")
INFO = pattern("news|article|blog|about us|tin tức|bài viết|giới thiệu")
SEND = pattern("continue|submit|next|send|tiếp tục|gửi|tiếp theo")
HELP = pattern("contact|support|help|privacy|terms|liên hệ|hỗ trợ|trợ giúp|bảo mật|điều khoản")


def clean(text):
    return " ".join(unicodedata.normalize("NFKC",text).casefold().split())


def words(node):
    return clean(node.text(separator=" ",strip=True))


def attrs(node,keys):
    return " ".join(node.attributes.get(k) or "" for k in keys.split())


def buttons(node):
    return clean(" ".join(words(b)+" "+attrs(b,"aria-label value") for b in
                          node.css("button,input[type=submit],input[type=button]")))


def extract(url,html):
    tree = dom.LexborHTMLParser(html)
    tree.strip_tags(["script","style","template","noscript"])
    body = words(tree.body or tree.root)
    heading = clean(" ".join(words(n) for n in tree.css("title,h1"))+" "+buttons(tree))
    purposes = [bool(p.search(heading)) for p in (LOGIN,PAY,RECOVER,INFO)]
    forms = {f.mem_id:f for f in tree.css("form")}
    ids = {}
    for node in tree.css("[id]"):
        ids.setdefault(node.attributes.get("id"),forms.get(node.mem_id))
    labels = {n.attributes.get("for"):words(n) for n in tree.css("label[for]") if n.attributes.get("for")}
    sensitive = labelled = verify = pressure = submit = login = False
    regions = {}
    for node in tree.css("input"):
        kind = (node.attributes.get("type") or "text").lower()
        if "disabled" in node.attributes or kind in ("submit","hidden","reset","button","image"):
            continue
        desc = attrs(node,"name id autocomplete placeholder aria-label")
        if not (kind=="password" or dom.OTP.search(desc) or dom.CARD.search(desc)):
            continue
        sensitive = True
        label = clean(labels.get(node.attributes.get("id"),"")+" "+attrs(node,"placeholder aria-label"))
        labelled |= bool(label)
        region = dom.owner(node,ids,forms) or node.parent
        if region is None:
            continue
        if region.mem_id not in regions:
            regions[region.mem_id] = words(region),buttons(region)
        nearby,action = regions[region.mem_id]
        context = " ".join([label,nearby,action])
        verify |= bool(VERIFY.search(context))
        pressure |= bool(URGENT.search(context) or WARN.search(context))
        submit |= bool(SEND.search(action) or VERIFY.search(action))
        login |= bool(LOGIN.search(context))
    base,host = dom.normalize(url)
    own = dom.domain(host)[0]
    tag = tree.css_first("base[href]")
    if tag is not None:
        base = dom.resolve(base,tag.attributes.get("href") or "")[0] or base
    count = internal = 0
    support = False
    for link in tree.css("a[href]"):
        href = (link.attributes.get("href") or "").strip()
        if not href or href.startswith("#"):
            continue
        dest = dom.resolve(base,href)[1]
        if dest:
            count += 1
            internal += int(dest==own)
            support |= bool(HELP.search(words(link)))
    n = len(body.split())
    return [bool(n),sum(n>=v for v in (10,50,200,1000)),bool(URGENT.search(body)),
            bool(VERIFY.search(body)),bool(WARN.search(body)),*purposes,sum(purposes)>1,
            sensitive,labelled,verify,pressure,submit,login,count==0,internal/max(1,count),
            support,sensitive and not count,sensitive and not support]
