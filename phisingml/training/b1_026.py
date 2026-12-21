"""Position-specific lexical inputs, keeping the 022 feature budget."""
from urllib.parse import urlsplit
from sklearn.feature_extraction.text import HashingVectorizer
from scipy.sparse import hstack
import numpy as np
from phisingml.training.b1_020 import canonical


def channels(urls):
    parts = [urlsplit(canonical(u)) for u in urls]
    vec = HashingVectorizer(analyzer="char",ngram_range=(2,5),n_features=2**20,
                            alternate_sign=False,norm=None,dtype=np.float32)
    return hstack([vec.transform([p.hostname for p in parts]),
                   vec.transform([p.path for p in parts])],format="csr")


def weighted(text,keep,trial):
    from sklearn.preprocessing import normalize
    if trial=="HP":
        return text
    host,path = {"H":(2.,1.),"P":(1.,2.)}[trial]
    mult = np.where(np.flatnonzero(keep)<2**20,host,path).astype(np.float32)
    return normalize(text.multiply(mult).tocsr())


def margins(bundle,counts,num):
    keep,tf,scaler,svm,trees = bundle[:5]
    text = tf.transform(counts[:,keep])
    if len(bundle)==6:
        text = weighted(text,keep,bundle[5])
    x = hstack([text,np.clip(scaler.transform(num),-5,5)*.12],format="csr")
    return np.column_stack([svm.decision_function(x),trees.predict_proba(num)[:,1]])


def predict_b1(bundle,urls):
    from hashlib import sha256
    from pathlib import Path
    from phisingml.training.b1_020 import encode, policy_sha, POLICY
    from phisinglenai.features import web
    def digest(path):
        return sha256(Path(path).read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    if (bundle.get("policy")!=POLICY or bundle.get("policy_sha")!=policy_sha()
            or bundle.get("extractor")!=digest(web.__file__)
            or bundle.get("features_sha")!=digest(__file__)
            or len(bundle["b1"])!=6 or bundle["trial"]!=bundle["b1"][5]):
        raise ValueError("B1 026 preprocessing mismatch")
    urls = list(urls)
    _,a = encode(urls)
    z = margins(bundle["b1"],channels(urls),a)
    p = bundle["logistic"].predict_proba(z)[:,1]
    return p,p>=bundle["thresholds"]["b1"]
