"""Feature routing for the B1 component ablation."""
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.sparse import hstack


def widths(trial):
    return {"LS":(36,28),"LT":(28,36)}[trial]


def margins(bundle, counts, num):
    keep, tf, scaler, svm, trees = bundle
    s,t = scaler.n_features_in_,trees.n_features_in_
    if (s,t) not in ((28,28),(36,36),(36,28),(28,36)) or num.shape[1]!=max(s,t):
        raise ValueError("Unexpected feature dimensions")
    text = tf.transform(counts[:,keep])
    x = hstack([text,np.clip(scaler.transform(num[:,:s]),-5,5)*.12],format="csr")
    return np.column_stack([svm.decision_function(x),trees.predict_proba(num[:,:t])[:,1]])


def predict_b1(bundle, urls):
    from phisingml.training.b1_020 import encode, policy_sha, POLICY
    from phisingml.training.b1_024 import extend
    from phisinglenai.features import web
    def digest(path):
        return sha256(Path(path).read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    if (bundle.get("policy") != POLICY or bundle.get("policy_sha") != policy_sha()
            or bundle.get("extractor") != digest(web.__file__)
            or bundle.get("features_sha") != digest(__file__) or bundle.get("lexical_sha") != digest(Path(__file__).with_name("b1_024.py"))):
        raise ValueError("B1 025 preprocessing mismatch")
    b1 = bundle["b1"]
    if (b1[2].n_features_in_,b1[4].n_features_in_) != widths(bundle["trial"]):
        raise ValueError("Unexpected feature routing")
    x,a = encode(urls)
    p = bundle["logistic"].predict_proba(margins(bundle["b1"],x,extend(x,a,"L")))[:,1]
    return p,p>=bundle["thresholds"]["b1"]
