"""Ephemeral object references, scoped to one conversation, with at most three keys per topic."""

import itertools
import re

# Purpose phrases ("ca xếp hàng", "việc ...", "lô ...") are used for
# in-session comparisons only. Never emit free text or handles in a trace.
PREFIX = re.compile(
    r"\b(?:gop von|khoan dau tu|viec|ca|cho|chuyen|nhom|lo|dot|don|phong|vu|khoan|lan|suat|tien|goi|hoc|san|"
    r"von|rut von|gop von|khoan dau tu|ben|khoan rut|mua|hoc bong|hop dong|lam|dat|dang ky|du an|du thi|ung dung|app|dich vu)"
    r" (\w+) (\w+)\b"
)
GENERIC = frozenset(
    [
        "toi",
        "tui",
        "em",
        "minh",
        "chau",
        "con",
        "cua",
        "voi",
        "nay",
        "do",
        "nhung",
        "nay",
        "kia",
        "nay",
        "giup",
        "nhe",
        "dung",
        "xong",
        "chua",
        "roi",
        "cu",
        "da",
        "van",
        "moi",
        "duoc",
        "thi",
        "mot",
        "hai",
        "ba",
        "co",
        "nhan",
        "cho",
        "la",
        "lai",
        "o",
        "nho",
        "ve",
        "tu",
        "cung",
        "khong",
        "vua",
        "truoc",
        "sau",
        "vao",
        "tren",
        "tien",
        "nop",
        "gui",
        "giu",
        "du",
        "phi",
        "nhom",
        "ung",
        "dau",
        "thu",
        "chuyen",
        "qua",
        "loi",
        "dang",
        "kien",
        "lan",
        "tk",
        "tai",
        "khoan",
        "cong",
        "tra",
        "so",
        "nay",
        "ngan",
        "tru",
        "giao",
        "dich",
        "ben",
        "moi",
        "gioi",
        "tuy",
        "tuyen",
        "may",
        "quyen",
    ]
)
SPLIT = re.compile(
    r"^(?:con |rieng |voi |sang |qua |doi |den |chuyen qua |chuyen sang |bay gio |gio )?"
    r"(?:viec|ca|nhom|lo|dot|don|phong|vu|khoan|lan|suat|ho so|goi|ben|du an|dich vu|ung dung|app) "
)
EXPLICIT = re.compile(
    r"\b(?:quay lai|tro lai|dang noi|dang hoi|y toi la|nhac lai|rieng|hoi ve|noi vu|ben thu|"
    r"ve viec|de cap|noi tiep|noi den|hoi lai|voi viec|doi voi|con cho|con nhom|la nhom|con ben)\b"
)
CHANNELS = (
    r"\b(?:van phong|tren mang|tai quay|truc tiep|truc tuyen|dau thang|cuoi thang|"
    r"dau tuan|cuoi tuan|dau nam|cuoi nam|do an|truc dem|ca sang|ca chieu|ca toi)\b"
)


def labels(n):
    values = {hash(m.groups()) for m in PREFIX.finditer(n) if not set(m.groups()) & GENERIC}
    values.update(hash(m[0]) for m in re.finditer(CHANNELS, n))
    return frozenset(values)


class Objects:
    def __init__(self):
        self.known = {}

    def resolve(self, topic, n, default, explicit):
        if explicit:
            return next(iter(explicit))
        previous = [(key, refs) for (group, key), refs in self.known.items() if group == topic]
        if not previous:
            return default
        tokens = n.split()
        refs = labels(n)
        possible = refs | {hash(t) for t in itertools.pairwise(tokens)}
        matches = [key for key, old in previous if old & possible]
        if len(matches) > 1:
            return None
        if matches and (EXPLICIT.search(n) or SPLIT.search(n)):
            return matches[0]
        if (
            not matches
            and topic in {"JOB", "INVEST", "RECOVERY"}
            and (SPLIT.match(n) or re.search(r"^(?:tien |khoan )(?:\\w+ ){0,6}(?:dau tu|gop von) ", n))
            and (
                (refs and any(old for _, old in previous))
                or re.search(r"^dot rut moi|^(?:nhom|ben|viec|don) (?:thu hai|khac)\b", n)
            )
        ) and re.search(
            r"^(?:con |voi |qua |sang |chuyen |gio |dot rut moi|viec |tien (?:toi |minh |tui )?rut tu khoan dau tu)",
            n,
        ):
            return next((k for k in ("A", "B", "C") if (topic, k) not in self.known), None)
        return default

    def remember(self, topic, key, n):
        self.known.setdefault((topic, key), labels(n))
