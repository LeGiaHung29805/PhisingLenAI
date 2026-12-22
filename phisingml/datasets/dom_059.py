"""Research-only static DOM features. Never follow links or submit a form."""
from collections import defaultdict
import re
from urllib.parse import urljoin, urlsplit

from phisinglenai.features.web import LexborHTMLParser, domain, normalize

OTP = re.compile(r"(?<![a-z])(?:otp|one[-_ ]?time[-_ ]?(?:code|password)|mã xác thực)(?![a-z])",re.I)
CARD = re.compile(r"(?<![a-z])(?:cc[-_ ]?(?:number|csc)|card[-_ ]?(?:num(?:ber)?|no)|cvv2?|cvc)(?![a-z])",re.I)

NAMES = (
    "no_anchor","no_usable_target","internal_only","has_external",
    "usable_links","internal_ratio","password_form","otp_form","card_form",
    "password_otp_same_form","sensitive_orphan","sensitive_form",
    "sensitive_action_absent","sensitive_action_empty","sensitive_action_unknown",
    "sensitive_action_external","sensitive_action_downgrade",
    "sensitive_override","sensitive_override_external","sensitive_override_unknown",
    "sensitive_override_downgrade",
)


def resolve(base,value):
    try:
        u = urljoin(base,value.strip())
        normalized,host = normalize(u)
        return normalized,domain(host)[0]
    except (UnicodeError,ValueError):
        return None,None


def owner(node,ids,forms):
    if "form" in node.attributes:
        return ids.get(node.attributes.get("form") or "")
    parent = node.parent
    while parent is not None:
        if parent.tag=="form":
            return forms.get(parent.mem_id)
        parent = parent.parent
    return None


def extract(url,html):
    doc,host = normalize(url)
    own = domain(host)[0]
    if not html or not html.strip():
        raise ValueError("Missing HTML")
    tree = LexborHTMLParser(html)
    base_node = tree.css_first("base[href]")
    base = doc
    if base_node is not None:
        base = resolve(doc,base_node.attributes.get("href") or "")[0] or doc
    flags = dict.fromkeys(NAMES,0)
    internal = external = 0
    links = tree.css("a")
    for node in links:
        value = (node.attributes.get("href") or "").strip()
        if not value or value.startswith("#"):
            continue
        _,dest = resolve(base,value)
        if dest:
            if dest==own:
                internal += 1
            else:
                external += 1
    count = internal+external
    flags.update(no_anchor=int(not links),no_usable_target=int(bool(links) and not count),
                 internal_only=int(internal>0 and not external),has_external=int(external>0),
                 usable_links=count,internal_ratio=internal/count if count else 0.)
    forms = {f.mem_id:f for f in tree.css("form")}
    ids = {}
    for node in tree.css("[id]"):
        key = node.attributes.get("id")
        if key:
            ids.setdefault(key,forms.get(node.mem_id))
    fields = defaultdict(set)
    overrides = defaultdict(list)
    for node in tree.css("input,button"):
        attrs = node.attributes
        if "disabled" in attrs:
            continue
        kind = (attrs.get("type") or ("submit" if node.tag=="button" else "text")).lower()
        form = owner(node,ids,forms)
        if kind in ("submit","image") and form is not None and "formaction" in attrs:
            overrides[form.mem_id].append(attrs.get("formaction") or "")
        if node.tag!="input" or kind in ("submit","hidden","reset","button","image"):
            continue
        desc = " ".join(attrs.get(k) or "" for k in ("name","id","autocomplete","placeholder","aria-label"))
        tags = set()
        if kind=="password":
            tags.add("password")
        if OTP.search(desc):
            tags.add("otp")
        if CARD.search(desc):
            tags.add("card")
        if not tags:
            continue
        if form is None:
            flags["sensitive_orphan"] = 1
        else:
            fields[form.mem_id].update(tags)
            # Track distinct controls, including an OTP masked as a password.
            if kind=="password" and "otp" not in tags and "card" not in tags:
                fields[form.mem_id].add("plain_password")

    def destination(raw,prefix):
        target,dest = resolve(base,raw) if raw.strip() else (doc,own)
        if not dest:
            flags[prefix+"_unknown"] = 1
        else:
            if dest!=own:
                flags[prefix+"_external"] = 1
            if urlsplit(doc).scheme=="https" and urlsplit(target).scheme=="http":
                flags[prefix+"_downgrade"] = 1

    for key,tags in fields.items():
        flags["sensitive_form"] = 1
        for tag in tags & {"password","otp","card"}:
            flags[tag+"_form"] = 1
        if {"plain_password","otp"}<=tags:
            flags["password_otp_same_form"] = 1
        attrs = forms[key].attributes
        raw = attrs.get("action") or ""
        if "action" not in attrs:
            flags["sensitive_action_absent"] = 1
        elif not raw.strip():
            flags["sensitive_action_empty"] = 1
        destination(raw,"sensitive_action")
        for target in overrides[key]:
            flags["sensitive_override"] = 1
            destination(target,"sensitive_override")
    return [flags[n] for n in NAMES]
