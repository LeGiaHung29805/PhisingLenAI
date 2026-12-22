"""Package the frozen 041 inputs and base estimators with paired calibration."""
import json
from pathlib import Path
import sys

from phisingml.training import stage_041


def build(out):
    stage_041.build(out)
    path = out/"audit.py"
    base,old = path.read_text().split("    z = margins(cal)\n")
    main = "def main():" + old.split("def main():")[1]
    setup,loop = main.split("    for mode in")
    _,pooled = loop.split("        assert np.isfinite(scores).all()")
    setup = setup.replace('run="041",spec="b3e8279"', 'run="042",spec="cbd94d2"')
    setup = setup.replace("natural or N/(2*n_source) for SVM and ET only",
                          "balanced base, natural or balanced logistic calibration only")
    assert 'run="042"' in setup and "balanced base" in setup
    cal,body = Path("phisingml/training/calibration_042.py.inc").read_text().split("# FOLD LOOP")
    code = base + cal + setup + body + "        assert np.isfinite(scores).all()" + pooled
    compile(code,"audit.py","exec")
    path.write_text(code)
    path = out/"kernel-metadata.json"
    meta = json.loads(path.read_bytes())
    meta.update(id="thomastedison/phisinglenai-calibration-042",title="PhisingLenAI Calibration 042")
    path.write_text(json.dumps(meta))


if __name__=="__main__":
    build(Path(sys.argv[1]))
