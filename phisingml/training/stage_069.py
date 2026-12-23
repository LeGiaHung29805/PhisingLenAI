"""Build a private 069 job from the verified 068 split and evaluation code."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .stage_068 import build as previous


def build(out):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)/"base"
        previous(base)
        source = (base/"brand.py").read_text()
        expected = json.loads(Path("reports/kaggle-068/sha256.json").read_bytes())["script"]
        assert hashlib.sha256(source.replace("\n","\r\n").encode()).hexdigest()==expected
        meta = json.loads((base/"kernel-metadata.json").read_bytes())
    helpers = Path(__file__).with_name("mining_069.py").read_text()
    prefix,body = source.split("def run():")
    changes = {
        'spec="d59d99c"':'spec="c73d21d"',
        'blocks=BLOCKS68,balance="067 URL only for B3 in url arm"':
        'blocks=BLOCKS69,mining=dict(inner=3,cal_parts=5,lower=.05,upper=.5,bonus_per_group=1,route="W25")',
        "    history,metrics,detail,splits = ":"    inner,mining = [],[]\n    history,metrics,detail,splits = ",
        "            base,_,_,_ = fit_pair":"""            mined = mine69(tr,merged,seed,k,y,full,text,a,abc,language,cell,history,inner,mining)
            base,_,_,_ = fit_pair""",
        "BLOCKS68.items()":"BLOCKS69.items()",
        'if keep or mode=="url":':'if keep or mode in mined:',
        '''                        wh = None
                        if mode=="url":
                            ix = tr[full[tr]]
                            wh = balance67(y[ix],language[ix],cell[ix],mode,None)''':
        '                        wh = mined.get(mode)',
        'dict(history=history,metrics=metrics,folds=detail,splits=splits)':
        'dict(history=history,metrics=metrics,folds=detail,splits=splits,inner=inner,mining=mining)',
    }
    for old,new in changes.items():
        assert body.count(old)==1,old
        body = body.replace(old,new)
    code = prefix[:prefix.index("BLOCKS68 =")]+helpers+"\n\ndef run():"+body
    compile(code,"mining.py","exec")
    meta.update(id="thomastedison/phisinglenai-hard-mining-069",
                title="PhisingLenAI Hard Mining 069",code_file="mining.py")
    out.mkdir()
    (out/"mining.py").write_text(code)
    (out/"kernel-metadata.json").write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
