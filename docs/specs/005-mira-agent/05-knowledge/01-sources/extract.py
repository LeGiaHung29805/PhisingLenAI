"""Reproduce a review digest from already authorized HTML bytes. Never fetch URLs."""
import hashlib
import unicodedata

from selectolax.lexbor import LexborHTMLParser


def hashes(raw: bytes, indexes: list[int]) -> tuple[str, str]:
    def txt(node):
        return unicodedata.normalize(
            "NFC", " ".join(node.text(separator=" ", strip=True).split())
        )

    tree = LexborHTMLParser(raw)
    for node in tree.css("script,style,svg,noscript,nav,footer,aside,form,iframe"):
        node.decompose()
    root = tree.css_first("article") or tree.css_first("main") or tree.body or tree.root
    if len(txt(root)) < 180:
        root = tree.body or tree.root
    blocks = [txt(n) for n in root.css("h1,h2,h3,h4,h5,p,li,blockquote,td,dt,dd,time")]
    blocks = list(dict.fromkeys(b for b in blocks if 2 < len(b) < 2400))
    if sum(map(len, blocks)) < 300:
        blocks = [txt(root)[:5000]]
    if not indexes or any(i < 0 or i >= len(blocks) for i in indexes):
        raise ValueError("Review locator no longer present")
    selected = "\n".join(blocks[i] for i in indexes).encode("utf-8")
    return hashlib.sha256(raw).hexdigest(), hashlib.sha256(selected).hexdigest()
