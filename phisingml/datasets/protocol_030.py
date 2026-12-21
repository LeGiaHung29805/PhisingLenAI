"""Static feature pairs on the pinned train groups only."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
from phisingml.datasets.labels_024 import selection
from phisingml.datasets.roots_020 import column
from phisingml.datasets.patch_020 import fingerprints
from phisingml.training.b1_020 import canonical, encode, normalize, url_features


def pairs(urls):
    x,a = encode(urls)
    other = [("http" if u.startswith("https:") else "https")+u[u.index(":"):] for u in map(canonical,urls)]
    b = np.asarray(list(map(url_features,other)),dtype=np.float32)
    cols = [0,15,17,21]
    assert np.array_equal(np.delete(a,cols,1),np.delete(b,cols,1))
    assert np.all(a[:,21]+b[:,21]==1)
    return np.array(list(fingerprints(x,a)),dtype="S64"),b[:,cols]


def package(root):
    def process(item):
        name,frame = item
        dest = root/(name+".npz")
        if not dest.exists():
            col = column(name)
            urls = []
            for i,h in zip(frame.row_num,frame.url_hash):
                if h:
                    u = normalize(col[int(i)].as_py())[0]
                    assert sha256(u.encode()).hexdigest()==h
                    urls.append(u)
            keys,alt = pairs(urls)
            np.savez_compressed(dest,keys=keys,alt=alt)
        with np.load(dest) as data:
            return data["keys"],data["alt"]
    with ThreadPoolExecutor(5) as pool:
        files = list(pool.map(process,selection(root).groupby("shard")))
    assert len(files)==50
    keys,alt = map(np.concatenate,zip(*files))
    unique,ix,inv = np.unique(keys,return_index=True,return_inverse=True)
    assert np.array_equal(alt,alt[ix][inv.ravel()])
    out = root/"data"
    out.mkdir(exist_ok=True)
    file = out/"protocol030.npz"
    np.savez_compressed(file,keys=unique,alt=alt[ix])
    info = dict(rows=len(keys),unique=len(ix),sha256=sha256(file.read_bytes()).hexdigest())
    print(info)
    Path("reports/protocol-030.json").write_text(json.dumps(info,indent=2)+"\n")
    (out/"dataset-metadata.json").write_text(json.dumps(dict(
        id="thomastedison/phisinglenai-protocol-030",title="PhisingLenAI Protocol 030",
        licenses=[{"name":"CC-BY-4.0"}],description="Derived training features only. PhreshPhish authors, HF phreshphish/phreshphish.")))


if __name__=="__main__":
    package(Path(sys.argv[1]))
