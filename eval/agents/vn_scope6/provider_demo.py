"""Reproducible, local character-vector control. No user text or provider SDK."""

import argparse
import hashlib
import math
import re
import runpy
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
agent = runpy.run_path(str(HERE / "agent.py"))
P = agent["P"]
LOCAL = P["Space"]("local", "char-ngram", "1", "nfkc-casefold-3-5", 2048)


def vector(text):
    """Hashed counts, L2 normalized in compile_snapshot. Lexical control only."""
    value = (
        " "
        + re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text).casefold()).strip()
        + " "
    )
    counts = [0] * LOCAL.dimensions
    for size in (3, 4, 5):
        for offset in range(len(value) - size + 1):
            bitstring = hashlib.blake2s(
                value[offset : offset + size].encode(), digest_size=4
            ).digest()
            counts[int.from_bytes(bitstring, "big") % len(counts)] += 1
    return list(map(math.sqrt, counts))


def encode(role, items):
    return (
        LOCAL,
        P["digest"]([role, items]),
        {key: vector(value) for key, value in items.items()},
    )


def compile_local():
    return P["compile_snapshot"](LOCAL, agent["catalog"], encode)


def select(name):
    if name == "google":
        return agent["INDEX"]
    if name != "local":
        raise ValueError("unconfigured provider")
    if P["asdict"](LOCAL) != agent["meta"]["local_control_space"]:
        raise ValueError("wrong control space")
    return agent["make_index"](
        LOCAL, compile_local(), agent["meta"]["local_control_pin"]
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("provider", choices=["google", "local"])
    args = parser.parse_args()
    index = select(args.provider)
    first = "vừa chuyển một nửa tiền cọc"
    print(
        args.provider,
        "offline",
        len(index.matrix),
        "profiles",
        len(index.topic),
        "documents",
    )
    print("Dense top", index.rank(first, strategy="dense").codes)
    print("Hybrid top", index.rank(first, strategy="hybrid").codes)
    print("For local verification only.")
