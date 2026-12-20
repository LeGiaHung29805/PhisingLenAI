"""Research inference for B1 020. B3 continues to use web.extract unchanged."""
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer

from phisinglenai.features.web import normalize, url_features

POLICY = "b1-root-slash-020"


def canonical(url):
    u, _ = normalize(url)
    p = urlsplit(u)
    return u if p.path else urlunsplit(p._replace(path="/"))


def encode(urls, *, original=False):
    numbers, text = [], []
    for raw in urls:
        url = normalize(raw)[0] if original else canonical(raw)
        p = urlsplit(url)
        numbers.append(url_features(url))
        text.append(p.hostname+" "+p.path)
    vectorizer = HashingVectorizer(analyzer="char", ngram_range=(2,5), n_features=2**21,
                                  alternate_sign=False, norm=None, dtype=np.float32)
    return vectorizer.transform(text), np.asarray(numbers,dtype=np.float32)


def policy_sha():
    return sha256(Path(__file__).read_bytes().replace(b"\r\n",b"\n")).hexdigest()


def predict_b1(bundle, urls):
    from phisingml.training.scale_011 import margins
    from phisinglenai.features import web
    web_sha = sha256(Path(web.__file__).read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    if (bundle.get("policy") != POLICY or bundle.get("policy_sha") != policy_sha()
            or bundle.get("extractor") != web_sha):
        raise ValueError("B1 preprocessing mismatch")
    x, a = encode(urls)
    p = bundle["logistic"].predict_proba(margins(bundle["b1"], x, a))[:,1]
    return p, p >= bundle["thresholds"]["b1"]
