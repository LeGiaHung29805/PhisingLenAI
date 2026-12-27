"""Read-only phase gate over verified development outputs. No prediction code."""
from pathlib import Path
import csv
import argparse
from hashlib import sha256

from .history_082 import read, validate_files, require
from .report_088 import check, readcsv, csv_bytes

OUT = Path("reports/kaggle-092")


def forest(rows):
    from html import escape
    import math
    control = next(x for x in rows if x["arm"]=="base")
    points = [x for x in rows if x["arm"]!="base"]
    h = 208+len(points)*38
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="{h}" viewBox="0 0 1180 {h}">',
             '<title>Thay đổi Recall và FPR W50 trên pilot</title>',
             '<style>text{font-family:Arial,sans-serif;fill:#172941;font-size:15px}</style>',
             '<rect width="100%" height="100%" fill="#ffffff"/>']

    def text(x,y,s,size=15,bold=False,anchor="start",color="#172941"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" style="font-size:{size}px;font-weight:{700 if bold else 400};fill:{color}">{escape(s)}</text>')

    def line(x,y,u,v,c,width=1):
        parts.append(f'<line x1="{x:.2f}" y1="{y}" x2="{u:.2f}" y2="{v}" stroke="{c}" stroke-width="{width}"/>')

    def delta(row,key):
        return 100*(float(row[key])-float(control[key]))

    def fmt(v):
        return f"{v:+.3f}".replace(".",",")
    text(30,42,"W50   /   Mức thay đổi so với ROOT 083",26,True)
    text(30,71,"Đơn vị điểm phần trăm. Chấm là trung bình 5 seed. Đoạn ngang là khoảng bootstrap 95% theo nhóm.",16)
    text(30,118,"Lượt",15,True)
    text(108,118,"Cấu hình",15,True)
    for i,row in enumerate(points):
        y=157+i*38
        if i%2==0:
            parts.append(f'<rect x="20" y="{y-23}" width="1140" height="37" fill="#f4f7fa"/>')
        if i and row["run"]!=points[i-1]["run"]:
            line(20,y-24,1160,y-24,"#8fa8be",1.5)
        text(30,y,row["run"],14)
        text(108,y,row["arm"].replace("_"," "),15,True)
    for key,mid,sign,title in [("recall",451,1,"Recall  ·  tăng là tốt"),("fpr",883,-1,"FPR  ·  giảm là tốt")]:
        lim = math.ceil(10*max(abs(100*float(p[key+q])) for p in points for q in ("_low","_high")))/10
        scale = 146/lim
        text(mid,100,title,16,True,"middle")
        for x in (-lim,0,lim):
            cx=mid+x*scale
            text(cx,123,fmt(x) if x else "0",13,False,"middle")
            line(cx,132,cx,h-61,"#8396a9" if not x else "#e0e6ed")
        for i,row in enumerate(points):
            y=152+i*38
            d=delta(row,key)
            lo,hi=[100*float(row[key+q]) for q in ("_low","_high")]
            color = "#087761" if d*sign>0 else "#ae4622" if d else "#435873"
            line(mid+lo*scale,y,mid+hi*scale,y,color,2)
            parts.append(f'<circle cx="{mid+d*scale:.2f}" cy="{y}" r="5.4" fill="{color}" stroke="white"/>')
            text(mid+231,y+5,fmt(d),14,True,"end",color)
    text(30,h-22,"Đo ngoài fold trên tập train PhreshPhish. Hai trục có thang đo riêng. Chưa xác nhận độc lập.",14)
    return ("\n".join(parts)+"\n</svg>\n").encode("utf-8")


def verify_lineage(folder):
    history = read(folder/"manifest.json")
    require(not history["fits"] and not history["test"] and not history["confirmation"],"gate scope")
    for n in range(82,92):
        source = Path(f"reports/kaggle-{n:03}/sha256.json")
        require(history["audits"][str(n)] == sha256(source.read_bytes()).hexdigest(),"evidence changed")
    require(history["previous"] == sha256(Path("reports/sources-075.csv").read_bytes()).hexdigest(),"075 inventory")
    # Check every held confusion count for all prespecified single-feature replications.
    for arm,first in [("hostname","088"),("social","089"),("download","090")]:
        old = Path("reports/kaggle-"+first)/arm
        replay = Path("reports/kaggle-091")/arm
        for name in ("metrics","folds"):
            def counts(path):
                result = {}
                for row in readcsv(path,name):
                    key = tuple(row.get(k) for k in ("seed","route","fold","part","subset"))
                    require(key not in result,"duplicate count row")
                    result[key] = tuple(row[k] for k in ("tp","fp","tn","fn"))
                return result
            original = counts(old)
            new = counts(replay)
            require(all(new.get(k)==v for k,v in original.items()),"inconsistent repeat "+arm)


def ledger():
    verify_lineage(OUT)
    table = []
    for run in ("088","089","090","091"):
        check(run)
        p = Path("reports/kaggle-"+run)
        proof = read(p/"sha256.json")
        for row in readcsv(p,"summary"):
            if row["route"] != "W50":
                continue
            table.append(dict(run=run,job=proof["kernel"],version=proof["version"],
                              report_sha=proof["files"]["summary.csv"],**row))
    old = read(Path("reports/kaggle-087/sha256.json"))
    require(validate_files(Path("reports/kaggle-087"))==len(old["files"]), "feature inventory")
    require(len(readcsv(Path("reports"),"sources-075"))==14,"prior inventory")
    candidates = readcsv(OUT,"sources")
    require(all(row["eligible"]=="0" and row["disjoint"]!="verified" and row["reason"]
                for row in candidates), "re-review eligibility manually if new evidence arrives")
    require(len(candidates)>=7,"source review")
    baseline = [r for r in table if r["arm"]=="base"]
    require(len(baseline)==4 and len({(r["tp"],r["fp"],r["violations"]) for r in baseline})==1,"drift")
    routes=[]
    for name in ("B1","B1-VN","B3","W50"):
        rec = dict(route=name,role="pilot_oof" if name!="B1-VN" else "not_rerun",eligible_sources=0,
                   independent_recall="",independent_fpr="",g2="open",promote="no",test_open="no")
        if name!="B1-VN":
            row, = [r for r in readcsv(Path("reports/kaggle-088"),"summary")
                    if r["arm"]=="base" and r["route"]==name]
            rec.update({f"pilot_{k}":row[k] for k in ("recall","fpr","violations","pass90")})
        routes.append(rec)
    return {"contrasts.svg":forest(table),"arms.csv":csv_bytes(table),"routes.csv":csv_bytes(routes)}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    verify=parser.parse_args().check
    for name,data in ledger().items():
        if verify:
            require((OUT/name).read_bytes()==data,name)
        else:
            (OUT/name).write_bytes(data)
    if verify:
        proof=read(OUT/"sha256.json")
        require(validate_files(OUT)==len(proof["files"]) and
                set(proof["files"])=={"arms.csv","routes.csv","sources.csv","manifest.json","contrasts.svg"}, "gate proof")
    print("092 | 4 routes | no approved independent source | G2 open | no fits or test")


if __name__=="__main__":
    main()
