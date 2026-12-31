"""Re-read the canonical URL and exact HTML, never a model-provided excerpt or selector."""
from collections import Counter
from dataclasses import dataclass
from functools import cached_property
from math import log2
import re
from urllib.parse import urlsplit

from rapidfuzz.distance.Levenshtein import distance
from selectolax.lexbor import LexborHTMLParser

from phisinglenai.features import web
from phisinglenai.features.schema import A, C

URL_FIELDS = frozenset(A) | {"brand_mentioned_in_subdomain_only"}


@dataclass(frozen=True)
class Reading:
    locator: str
    value: float
    ratio: tuple[int, int] | None = None

    def excerpt(self, feature):
        text = f"{feature} = {self.value:.12g}"
        if self.ratio:
            text += f" ({self.ratio[0]}/{self.ratio[1]})"
        return text


def ratio(location, total, count):
    if not count:
        return None
    return Reading(location, total / count, (total, count))


def entropy(text):
    return sum((n / len(text)) * log2(len(text) / n) for n in Counter(text).values())


class Snapshot:
    def __init__(self, url, html):
        self.url, self.host = web.normalize(url)
        self.own, self.subdomain, self.ip = web.domain(self.host)
        self.html = html

    @cached_property
    def url_readings(self):
        u, host, sub = self.url, self.host, self.subdomain
        parts = urlsplit(u)
        tail = parts.path + parts.query
        host_key = "url.hostname"
        return {
            "url_length": Reading("url", len(u)),
            "hostname_length": Reading(host_key, len(host)),
            "etld1_length": Reading(host_key, len(self.own)),
            "path_length": Reading("url.path", len(parts.path)),
            "query_length": Reading("url.query", len(parts.query)),
            "path_depth": Reading("url.path", parts.path.count("/")),
            "subdomain_count": Reading(host_key, len(sub.split(".")) if sub else 0),
            "query_param_count": Reading("url.query", sum("=" in p for p in parts.query.split("&"))),
            "dot_count": Reading("url", u.count(".")),
            "hyphen_count_domain": Reading(host_key, host.count("-")),
            "at_symbol_present": Reading("url", int("@" in u)),
            "double_slash_in_path": Reading("url.path", int("//" in parts.path)),
            "underscore_count": Reading("url.hostname+url.path", sub.count("_") + parts.path.count("_")),
            "percent_encoded_count": Reading("url", len(re.findall(r"%[a-fA-F0-9]{2}", u))),
            "digit_count_domain": Reading(host_key, sum(map(str.isdigit, host))),
            "digit_ratio_url": ratio("url", sum(map(str.isdigit, u)), len(u)),
            "uppercase_ratio_url": ratio("url.path+url.query", sum(map(str.isupper, tail)), len(tail)),
            "shannon_entropy_url": Reading("url", entropy(u)),
            "shannon_entropy_domain": Reading(host_key, entropy(host)),
            "has_raw_ip_host": Reading(host_key, int(self.ip)),
            "is_punycode_xn": Reading(host_key, int("xn--" in host)),
            "is_https": Reading("url.scheme", int(parts.scheme == "https")),
            "non_standard_port": Reading("url.port", int(parts.port not in (None, 80, 443))),
            "is_url_shortener": Reading(host_key, int(self.own in web.SHORT)),
            "is_free_hosting_platform": Reading(host_key, int(self.own in web.FREE)),
            "is_suspicious_tld": Reading(host_key, int(host.rsplit(".", 1)[-1] in web.RISK)),
            "sensitive_kw_count_url": Reading("url", len(web.SENSITIVE.findall(u))),
            "min_brand_levenshtein": Reading(host_key, min(distance(host, b) for b in web.BRANDS)),
        }

    @cached_property
    def tree(self):
        return LexborHTMLParser(self.html)

    @cached_property
    def visible(self):
        # Do not mutate the tree used for CSS locations.
        tree = LexborHTMLParser(self.html)
        for node in tree.css("script,style,noscript,template"):
            node.decompose()
        return web.SPACES.sub(" ", tree.text(separator=" ", strip=True)).strip().lower()

    @cached_property
    def claims(self):
        # Match the frozen extractor's four groups. Only the selector leaves the parser.
        groups = {"title": [], "h1": [], "img": [], "footer": []}
        for selector, entries in groups.items():
            for i, node in enumerate(self.tree.css(selector), 1):
                if selector == "img":
                    attrs = node.attributes
                    if "logo" not in str(attrs).lower():
                        continue
                    text = (attrs.get("alt") or "") + " " + (attrs.get("title") or "")
                    anchor = f"img[{i}].metadata"
                else:
                    text = node.text(separator=" ", strip=True)
                    anchor = f"{selector}[{i}]"
                entries.append((anchor, text.lower()))
        return groups

    def interaction(self, feature):
        if feature == "brand_mentioned_in_subdomain_only":
            return Reading("url.hostname", int(any(b in self.subdomain and b not in self.own
                                                   for b in web.BRANDS)))
        if feature == "favicon_domain_matches_etld1":
            for i, node in enumerate(self.tree.css("link[rel]"), 1):
                attrs = node.attributes
                if ("icon" in (attrs.get("rel") or "").lower()
                        and web.resource_domain(attrs.get("href") or "", self.own) == self.own):
                    return Reading(f"link[rel][{i}].href+url.hostname", 1)
            return Reading("link[rel]+url.hostname", 0)

        root = self.own.split(".")[0]
        group = dict(zip(C[:4], ("title", "h1", "img", "footer"), strict=True)).get(feature)
        if group:
            if root in web.BRANDS:
                for anchor, text in self.claims[group]:
                    if root in text:
                        return Reading(anchor + "+url.hostname", 1)
            return Reading(group + "+url.hostname", 0)
        # Grouped measurements use the same four fields. Never infer real-world identity.
        groups = [" ".join(text for _, text in entries) for entries in self.claims.values()]
        location = "snapshot.claims+url.hostname"
        if feature == "claimed_gov_not_gov_vn":
            found = re.search(r"chính phủ|ministry of|government", " ".join(groups))
            return Reading(location, int(bool(found) and not self.host.endswith(".gov.vn")))
        names = {b for b in web.BRANDS if any(b in text for text in groups)}
        if feature == "claimed_bank_on_suspicious_tld":
            return Reading(location, int(bool(names.intersection(web.BANKS))
                                         and self.own.split(".")[-1] in web.RISK))
        if feature == "brand_claim_conflict_score":
            return ratio(location, len(names - {root}), len(names))
        return None

    def locate(self, feature):
        if feature in A:
            return self.url_readings.get(feature)
        if not self.html:
            return None
        if feature == "html_byte_size":
            return Reading("snapshot.html", len(self.html.encode()))
        css = self.tree.css
        counts = {"dom_tag_total_count": "*", "form_count": "form", "iframe_count": "iframe"}
        if feature in counts:
            selector = counts[feature]
            return Reading(selector, len(css(selector)))
        filters = {
            "post_form_count": ("form", lambda f: (f.get("method") or "").lower() == "post"),
            "password_input_count": ("input", lambda f: (f.get("type") or "").lower() == "password"),
            "hidden_input_count": ("input", lambda f: (f.get("type") or "").lower() == "hidden"),
            "otp_pin_input_count": ("input", lambda f: web.INPUT.search(" ".join(
                f.get(k) or "" for k in ("id", "name", "autocomplete", "placeholder", "aria-label")))),
            "hidden_iframe_count": ("iframe", lambda f: any(
                f.get(key) in ("0", "0px") for key in ("width", "height"))
                or "display:none" in (f.get("style") or "").lower().replace(" ", "")),
            "has_meta_refresh": ("meta", lambda f: (f.get("http-equiv") or "").lower() == "refresh"),
        }
        if feature in filters:
            selector, matches = filters[feature]
            found = [i for i, node in enumerate(css(selector), 1) if matches(node.attributes)]
            # 1-based example in document order. Absence is a count across the whole selector.
            return Reading(f"{selector}[{found[0]}]" if found else selector,
                           int(bool(found)) if feature == "has_meta_refresh" else len(found))
        ratios = {"external_link_ratio": ("a[href]", "href"), "null_anchor_ratio": ("a[href]", "href"),
                  "external_script_ratio": ("script[src]", "src"), "external_img_ratio": ("img[src]", "src")}
        if feature in ratios:
            selector, attr = ratios[feature]
            values = [n.attributes.get(attr) or "" for n in css(selector)]
            if feature == "null_anchor_ratio":
                flags = [v.strip().lower() in ("", "#", "javascript:void(0)", "javascript:void(0);")
                         for v in values]
            else:
                flags = [web.resource_domain(v, self.own) not in ("", self.own) for v in values]
            example = flags.index(True) + 1 if any(flags) else 1
            return ratio(f"{selector}[{example}]", sum(flags), len(values))
        if feature in ("has_cross_domain_form_action", "form_action_matches_host_etld1"):
            for i, node in enumerate(css("form"), 1):
                dest = web.resource_domain(node.attributes.get("action") or "", self.own)
                matches = dest == self.own if feature == "form_action_matches_host_etld1" else (
                    dest and (dest != self.own or web.domain(dest)[2]))
                if matches:
                    return Reading(f"form[{i}].action", 1)
            return Reading("form", 0)
        if feature in ("dom_completeness_score", "missing_title_tag"):
            title = " ".join(n.text(separator=" ", strip=True) for n in css("title"))
            if feature == "missing_title_tag":
                return Reading("title", int(not title))
            tests = [bool(title), self.tree.body is not None,
                     self.tree.head is not None, "</html" in self.html.lower(), len(css("*")) >= 10]
            return ratio("snapshot.dom", sum(tests), 5)
        if feature == "missing_favicon_link":
            return Reading("link[rel]", int(not any("icon" in (n.attributes.get("rel") or "").lower()
                                                    for n in css("link[rel]"))))
        if feature == "missing_contact_policy_links":
            return Reading("a[href]", int(not any(web.POLICY.search(
                (n.attributes.get("href") or "") + " " + n.text(strip=True)) for n in css("a[href]"))))
        if feature == "urgency_kw_density_html":
            return ratio("snapshot.visible", len(web.URGENT.findall(self.visible)), len(self.visible.split()))
        if feature == "visible_text_to_html_ratio":
            return ratio("snapshot.visible", len(self.visible.encode()), len(self.html.encode()))
        if feature == "base64_embedded_asset_count":
            return Reading("snapshot.html", len(web.ASSETS.findall(self.html)))
        if feature in ("has_inline_js_redirect", "right_click_or_copy_disabled"):
            pattern = web.REDIRECT if feature == "has_inline_js_redirect" else web.DISABLE
            match = pattern.search(self.html)
            return Reading(f"snapshot.html[{match.start()}:{match.end()}]" if match else "snapshot.html",
                           int(bool(match)))
        return self.interaction(feature) if feature in C else None


RATIOS = {"uppercase_ratio_url", "external_link_ratio", "external_img_ratio",
          "external_script_ratio", "null_anchor_ratio", "urgency_kw_density_html",
          "brand_claim_conflict_score"}
