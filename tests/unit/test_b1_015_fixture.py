from sklearn.feature_extraction.text import HashingVectorizer
from phisinglenai.features.web import url_features, normalize
from phisingml.training.b1_candidates import url_text
from phisingml.datasets.kaggle_lexical import export
from pathlib import Path
import numpy as np
from scipy.sparse import load_npz
import tempfile

def test_locked_url_inference():
    urls = ["https://fixture.example/pay?x=1", "https://fixture.example/pay?x=2",
            "http://fixture.example/home"]
    texts = [url_text(u) for u in urls]
    assert texts[:2] == ["fixture.example /pay"]*2
    vec = HashingVectorizer(analyzer="char", ngram_range=(2,5), n_features=2**21,
                            norm=None, alternate_sign=False, dtype=np.float32)
    with tempfile.TemporaryDirectory() as temp:
        export(Path(temp), "fixture", urls, [1]*3, ["train"]*3, [0,1,0])
        assert (load_npz(Path(temp)/"fixture.npz") != vec.transform(texts)).nnz == 0
    numeric = np.array([url_features(normalize(u)[0]) for u in urls])
    assert numeric.shape == (3,28) and numeric[:,21].tolist() == [1,1,0]
    assert np.isfinite(numeric).all()
