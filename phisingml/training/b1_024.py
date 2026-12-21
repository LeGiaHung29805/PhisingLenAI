"""B1 024 research inputs. The locked 020 transform runs before these additions."""
from hashlib import sha256
from pathlib import Path

import numpy as np


def extend(x, a, trial):
    if trial not in ("S","L","SL") or a.shape != (x.shape[0],28) or not len(a):
        raise ValueError("Invalid 024 inputs")
    blocks = [a]
    if "S" in trial:
        length,host,domain,path,query,depth = a[:,:6].T
        blocks.append(np.column_stack((
            host/length, path/length, query/length, (host-domain)/host,
            path/np.maximum(depth,1), a[:,7]/np.maximum(query,1),
            a[:,17]-a[:,18], a[:,21]*((path==1)&(depth==1)))))
    if "L" in trial:
        if not x.has_canonical_format:
            x = x.copy()
            x.sum_duplicates()
        sizes = np.diff(x.indptr)
        if not x.has_canonical_format or np.any(sizes<1) or np.any(x.data<=0):
            raise ValueError("Expected canonical character counts")
        start = x.indptr[:-1]
        data = x.data.astype(np.float64)
        total = np.add.reduceat(data,start)
        log = np.log(data)
        mean = np.add.reduceat(log,start)/sizes
        std = np.sqrt(np.maximum(0,np.add.reduceat(log**2,start)/sizes-mean**2))
        blocks.append(np.column_stack((
            total,sizes,sizes/total,np.add.reduceat((data==1).astype(int),start)/sizes,
            np.maximum.reduceat(data,start)/total,np.add.reduceat(data**2,start)/total**2,
            mean,std)))
    result = np.hstack(blocks).astype(np.float32)
    if not np.isfinite(result).all():
        raise ValueError("Invalid B1 features")
    return result


def predict_b1(bundle, urls):
    from phisingml.training.b1_020 import encode, policy_sha, POLICY
    from phisingml.training.scale_011 import margins
    from phisinglenai.features import web
    def digest(path):
        return sha256(Path(path).read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    if (bundle.get("policy") != POLICY or bundle.get("policy_sha") != policy_sha()
            or bundle.get("extractor") != digest(web.__file__)
            or bundle.get("features_sha") != digest(__file__)):
        raise ValueError("B1 024 preprocessing mismatch")
    x,a = encode(urls)
    p = bundle["logistic"].predict_proba(margins(bundle["b1"],x,extend(x,a,bundle["trial"])))[:,1]
    return p,p>=bundle["thresholds"]["b1"]
