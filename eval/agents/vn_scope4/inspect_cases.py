"""Build a self-contained review page with no outbound resources."""
import argparse
from collections import defaultdict
from html import escape
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def render():
    def read(name):
        return (HERE/name).read_text(encoding="utf8")
    result=json.loads(read("results.json"))
    meta={row["family"]:row for row in json.loads(read("oracle.json"))}
    cases=defaultdict(list)
    for s in read("replay.jsonl").splitlines():
        r=json.loads(s)
        cases[r["pair"]].append(r)
    if len(cases)!=240:
        raise ValueError("incomplete review")
    def fields(row):
        return escape(" · ".join([row["topic"] or "∅",row["mode"],*row["facts"]]))
    def cell(row):
        notes=[]
        for field,label in (("errors","Ngữ cảnh"),("advice_errors","Tư vấn"),("obligation_errors","Nghĩa vụ")):
            if row[field]:
                notes.append(f"<small>{label} · "+escape(", ".join(row[field]))+"</small>")
        status="bad" if notes else "good"
        return (f'<td class="{status}"><b>{fields(row)}</b><p>{escape(row["reply"])}</p>'
                +("".join(notes) or "<small>Đạt</small>")+"</td>")
    stats=[]
    for text,k in (("Đúng cả cặp","both_final"),("Ba nhóm ưu tiên","priority_pair"),
                   ("Đủ hành động ưu tiên","joint_action"),("Gán nhầm","false_attribution")):
        prev,now=[result["metrics"][v][k] for v in ("VN3","VN4")]
        stats.append(f'<section>{text}<strong>{prev[0]} → {now[0]} / {now[1]}</strong></section>')
    headings=dict(gains="Bản 4 cải thiện",losses="Bản 4 giảm",both_failed="Cùng trượt",ok="Cùng đạt")
    parts=[]
    for key,rows in sorted(cases.items(),key=lambda it:(meta[it[0]]["group"],it[0])):
        group=meta[key]["group"]
        kind=meta[key]["kind"]
        outcome=next((k for k in ("gains","losses","both_failed") if key in result[k]),"ok")
        extra=[]
        if any(r["VN4"]["obligation_errors"] for r in rows):
            extra.append("actions")
        if any(r["gold"]["mode"] in ("CLARIFY","OTHER") and r["VN4"]["facts"] for r in rows):
            extra.append("false")
        if rows[len(rows)//2-1]["VN4"]["reply"]==rows[-1]["VN4"]["reply"]:
            extra.append("same")
        tags=escape(" ".join([outcome,*extra]))
        parts.append(f'<details data-tags="{tags}" data-group="{escape(group)}"><summary><b>{escape(key)} · {escape(group)}</b>'
                     f' · {escape(kind)} · {headings[outcome]}<p>{escape(rows[0]["text"])}</p></summary>'
                     '<table><thead><tr><th>Lời bổ sung và nhãn</th><th>VN-SCOPE-3</th><th>VN-SCOPE-4</th></tr></thead><tbody>')
        for r in rows:
            rowlabel=escape(str(r["side"])+str(r["turn"]))
            parts.append(f'<tr><td><b>{rowlabel}</b> {escape(r["text"])}<p>{fields(r["gold"])}</p></td>'
                         +cell(r["VN3"])+cell(r["VN4"])+"</tr>")
        parts.append("</tbody></table></details>")
    groups="".join(f'<option>{escape(g)}</option>' for g in sorted({r["group"] for r in meta.values()}))
    return """<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>So sánh VN-SCOPE-3 và VN-SCOPE-4</title>
<style>body{background:#f5f7fa;font:16px/1.48 system-ui;color:#102936;max-width:1310px;margin:auto;padding:20px}
h1{font-size:1.65rem}article,header{display:flex;gap:.6rem;flex-wrap:wrap}section{flex:auto;background:#164354;color:#eafafa;padding:1rem;border-radius:8px}
strong{display:block;font-size:1.35rem}header{position:sticky;top:0;background:#f5f7fa;padding:.8rem 0;align-items:center}
input,select{padding:.55rem;font:inherit;max-width:100%}details{background:white;margin:.45rem 0;border-radius:5px}summary{padding:.7rem;cursor:pointer}
p{margin:.34rem 0}summary b{color:#146272}details[open] summary{background:#e1ebf6}
table{width:100%;table-layout:fixed;border-collapse:collapse}th,td{padding:.55rem;vertical-align:top;border:1px solid #dce4e9;overflow-wrap:anywhere}
small{display:block}.bad{background:#fff3e8}.bad small{color:#932d0e}.good{background:#e7f7f0}
@media(max-width:700px){body{font-size:14px;padding:6px}td{padding:4px}header{position:static}}</style>
<h1>240 cặp hội thoại · VN-SCOPE-3 → VN-SCOPE-4</h1>
<article>"""+''.join(stats)+"""</article>
<p>Dữ liệu mô phỏng, câu trả lời có thể sai. Mỗi cặp A và B dùng chung câu hỏi cuối. Đọc cả hai lượt ngay trước đó để so sánh.
Màu cam báo lỗi. Bộ chấm nghĩa vụ chỉ áp dụng cho các lượt tư vấn và rút ý ở ba nhóm ưu tiên.</p>
<header><input aria-label="Tìm" id="q" placeholder="Tìm câu, mã hoặc lỗi"><select aria-label="Nhóm" id="g">
<option value="">Tất cả chủ đề</option><option value="focus">INVEST · JOB · RECOVERY</option>"""+groups+"""</select>
<select aria-label="Kết quả" id="o"><option value="">Tất cả kết quả</option><option value="gains">Bản 4 cải thiện</option>
<option value="losses">Bản 4 giảm</option><option value="both_failed">Cùng trượt</option><option value="ok">Cùng đạt</option>
<option value="actions">Bản 4 sai nghĩa vụ</option><option value="false">Bản 4 gán nhầm</option>
<option value="same">Bản 4 trả lời y hệt</option></select><span id="count" aria-live="polite">240 cặp</span></header>
"""+''.join(parts)+"""<script>
const el=id=>document.getElementById(id),all=[...document.querySelectorAll("details")];
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").replace(/đ/g,"d");
const texts=all.map(x=>norm(x.textContent));
function filter(){
let n=0,q=norm(el('q').value.trim()),g=el('g').value,o=el('o').value;
all.forEach((d,i)=>{let keep=(!g||g===d.dataset.group||(g==='focus'&&['INVEST','JOB','RECOVERY'].includes(d.dataset.group)))
    &&(!o||d.dataset.tags.split(' ').includes(o))&&texts[i].includes(q);
d.hidden=!keep;if(keep)n++});el('count').textContent=n+' cặp'}
el('q').oninput=el('g').onchange=el('o').onchange=filter;
</script></html>"""


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("path",type=Path)
    target=parser.parse_args().path
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(render(),encoding="utf8")
