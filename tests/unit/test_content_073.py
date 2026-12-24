from pathlib import Path
import json

import numpy as np
import pandas as pd

from phisingml.datasets.content_073 import BLOCKS,NAMES,extract
from phisingml.training.content_073 import blocks73,rates73
from phisingml.training.stage_073 import build


def flags(html):
    return dict(zip(NAMES,extract("https://example.org/test",html),strict=True))


def test_form_and_content_scope():
    doc = """<title>Đăng nhập</title><script>urgent</script>
    <form><label for="pw">Mật khẩu</label><input type=password id=pw>
    <button>Xác nhận</button></form><footer>locked</footer>"""
    f = flags(doc)
    assert f["login"] and f["local_label"] and f["sensitive"] and f["local_verify"]
    assert f["warning"] and not f["local_pressure"] and not f["urgent"]
    assert f["request_no_target"] and f["request_no_support"] and f["local_submit"]
    assert f==flags(doc.replace("id=pw","id=pw value=urgent"))


def test_navigation_and_external_form_owner():
    f = flags("""<form id=one><button>Verify</button></form><input form=one name=otp>
    <a href="#top">Help</a><a href="/help">Hỗ trợ</a><a href="https://example.net">Home</a>""")
    assert f["support"] and f["internal_share"]==.5 and f["local_verify"]
    assert not f["request_no_target"] and not f["request_no_support"]
    f = flags("<input disabled type=password><input type=hidden name=otp>")
    assert not f["sensitive"] and f["no_target"]


def test_equal_groups():
    r = rates73(np.ones(3),np.array([1,1,2]),np.ones(3,bool),np.array([1,1,0]))
    assert r==dict(group_recall=.5,group_fpr=None)
    assert blocks73(BLOCKS)["combined"]==list(range(len(NAMES)))


def test_private_stage(tmp_path):
    ref = json.loads(Path("reports/kaggle-059/dom059.json").read_bytes())
    fixture = tmp_path/"test.json"
    fixture.write_text(json.dumps(dict(ref,blocks=BLOCKS)))
    build(tmp_path/"job",fixture)
    meta = json.loads((tmp_path/"job/kernel-metadata.json").read_bytes())
    assert meta["is_private"] and not meta["enable_internet"] and not meta["enable_gpu"]
    code = (tmp_path/"job/content.py").read_text()
    assert code.index("outputs.append(pred)")<code.index("misses = (y==1)&path")
    assert "variant(matrix,y,learn,cal,held,full,base,None)" in code


def test_empty_batch_keeps_train_offset(tmp_path):
    import hashlib
    import pyarrow as pa
    import pyarrow.parquet as pq
    from phisingml.datasets.prepare_073 import process,web
    url,html = "https://example.org/test","<h1>News</h1>"
    path = tmp_path/"train.parquet"
    pq.write_table(pa.table({"url":[url]*33,"html":[html]*33}),path)
    sha = lambda data: hashlib.sha256(data).hexdigest()
    df = pd.DataFrame([dict(row_num=32,coverage=62,url_hash=sha(web.normalize(url)[0].encode()),
                            content_hash=sha(html.encode()))],index=[123])
    ix,x = process(path,df,sha(path.read_bytes()))
    assert ix.tolist()==[123] and x[0,NAMES.index("info")]==1


def test_073_job_evidence(tmp_path):
    import hashlib
    root = Path("reports/kaggle-073")
    info = json.loads((root/"sha256.json").read_bytes())
    build(tmp_path/"job")
    source = (tmp_path/"job/content.py").read_text().replace("\n","\r\n")
    assert hashlib.sha256(source.encode()).hexdigest()==info["script"]
    for name,sha in info["files"].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha
    for name in ("splits.csv","folds.csv","frequency.csv"):
        assert (root/name).read_bytes()==(root.parent/"kaggle-072"/name).read_bytes()
    fits = pd.read_csv(root/"content_fits.csv")
    assert len(fits)==150 and fits.cb_iter.eq(180).all()
    assert fits.groupby(["seed","fold"]).arm.nunique().eq(6).all()
    assert fits.groupby("arm").features.first().to_dict()=={k:62+len(v) for k,v in blocks73(BLOCKS).items()}


def test_073_paired():
    root = Path("reports/kaggle-073")
    folds = pd.read_csv(root/"content_folds.csv")
    anchor = pd.read_csv(root/"folds.csv").query("level=='pilot' and route!='B1'")
    columns = "seed fold route threshold n tp fp tn fn".split()
    def ordered(df):
        return df[columns].sort_values(columns[:3]).reset_index(drop=True)
    pd.testing.assert_frame_equal(ordered(anchor),ordered(folds.query("arm=='pilot'")),check_exact=True)
    assert len(folds)==450 and folds.groupby(["route","seed","fold"]).threshold.nunique().eq(1).all()
    m = pd.read_csv(root/"content_metrics.csv")
    for _,rows in m.groupby(["seed","route","subset"]):
        assert len(rows)==6
        base = rows.query("arm=='pilot'").iloc[0]
        assert (rows.tp==base.tp+rows.rescued-rows.lost).all()
        assert (rows.fp==base.fp+rows.added-rows.fixed).all()
    coverage = pd.read_csv(root/"coverage.csv")
    assert coverage.groupby("subset").n.sum()[["all","persistent","joint","unflagged","missing"]].tolist()==[10889,343,209,99,102]
    assert coverage.query("subset=='all'")[NAMES].sum().tolist()==json.loads((root/"context073.json").read_bytes())["counts"]
