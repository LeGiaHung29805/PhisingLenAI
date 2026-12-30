"""B1 numerical checks on synthetic inputs. No training or target data."""

from urllib.parse import urlsplit

import pytest


def test_lexical_and_sparse_transform_parity():
    np = pytest.importorskip("numpy")
    pytest.importorskip("sklearn")
    from scipy.sparse import csr_matrix
    from sklearn.preprocessing import normalize as normalized

    from phisinglenai.inference import b1

    for url in [
        "https://example.org/",
        "https://xn--bcher-kva.example/Tiếng-Việt/THỬ/123?skip=1",
        "https://www.example.org/" + "AB" * 200,
        "http://127.0.0.1:1234/path/login?account=ignored#path",
        "https://example.org/0/0/0/0/0/b/4/3",
    ]:
        canonical, host = b1.normalize(url)
        original = b1.LEXICAL.transform([host + " " + urlsplit(canonical).path])
        counts = b1.counts(url)
        assert counts is not b1.counts(url)
        assert counts.shape == original.shape and counts.dtype == original.dtype
        for name in ("data", "indices", "indptr"):
            np.testing.assert_array_equal(getattr(counts, name), getattr(original, name))
        for mask in (original.indices[::2], np.array([b1.HASH_SIZE - 1], dtype=np.int32)):
            width = len(mask)
            idf = np.linspace(1.0, 2.0, width, dtype=np.float32)
            model = b1.B1(mask, idf, np.zeros(28), np.ones(28), np.ones(width + 28), 0, None, None)
            row, _ = model.vector(counts, np.zeros(28, dtype=np.float32))
            selected = original.data[np.isin(original.indices, mask)].copy()
            values = (np.log(selected) + 1) * idf[: len(selected)]
            reference = normalized(
                csr_matrix((values, np.arange(len(values)), [0, len(values)]), shape=(1, width))
            )
            np.testing.assert_array_equal(row.toarray(), reference.toarray())
