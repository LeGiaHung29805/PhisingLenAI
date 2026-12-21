"""Research-only frozen 022 and 026 P score fusion."""
import numpy as np
from phisingml.training.b1_026 import margins


def triple(models,inputs,a):
    old,new = models
    x,hp = inputs
    left = margins(old,x,a)
    right = margins(new,hp,a)
    np.testing.assert_allclose(left[:,1],right[:,1],rtol=0,atol=1e-10)
    return np.column_stack([left[:,0],right[:,0],left[:,1]])


def combine(trial,z):
    if z.ndim!=2 or z.shape[1]!=3 or not np.isfinite(z).all():
        raise ValueError("Invalid B1 scores")
    a,b,t = z.T
    if trial=="TRI":
        return z
    if trial=="GAP":
        return np.column_stack([z,abs(a-b)])
    w = {"AVG":.5,"MIX":.75}[trial]
    return np.column_stack([w*a+(1-w)*b,t])


def fusion_parts(saved,inputs,a):
    z = triple(saved["b1"],inputs,a)
    p = saved["logistic"].predict_proba(combine(saved["trial"],z))[:,1]
    return dict(svm=z[:,0],svm026=z[:,1],trees=z[:,2],combined=p)


def predict_b1(bundle,urls):
    from hashlib import sha256
    from pathlib import Path
    from phisingml.training.b1_020 import encode,policy_sha,POLICY
    from phisingml.training import b1_026
    from phisinglenai.features import web
    def digest(path):
        return sha256(Path(path).read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    if (bundle.get("policy")!=POLICY or bundle.get("policy_sha")!=policy_sha()
            or bundle.get("extractor")!=digest(web.__file__)
            or bundle.get("features_sha")!=digest(__file__)
            or bundle.get("channel_sha")!=digest(b1_026.__file__)
            or bundle["b1"][1][5]!="P"):
        raise ValueError("B1 027 preprocessing mismatch")
    urls = list(urls)
    x,a = encode(urls)
    p = fusion_parts(bundle,(x,b1_026.channels(urls)),a)["combined"]
    return p,p>=bundle["thresholds"]["b1"]
