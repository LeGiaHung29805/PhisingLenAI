"""Export one static offline report. No user-controlled HTML or web requests."""
import argparse
from collections import defaultdict
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render():
    results=json.loads((HERE/"results.json").read_text(encoding="utf8"))
    cases=defaultdict(list)
    for line in (HERE/"replay.jsonl").read_text(encoding="utf8").splitlines():
        row=json.loads(line)
        cases[row["pair"]].append(row)
    if len(cases)!=240:
        raise ValueError("case count")
    def state(row):
        return escape(" · ".join([row["topic"] or "∅",row["mode"],*row["facts"]]))
    def cell(row):
        err=", ".join([*row["errors"],*row["advice_errors"]])
        status="bad" if err else "ok"
        return (f'<td class="{status}"><b>{state(row)}</b><p>{escape(row["reply"])}</p>'
                f'<small>{escape(err or "Đạt")}</small></td>')
    out=[]
    for key,rows in cases.items():
        outcome=next((k for k in ("gains","losses","both_failed") if key in results[k]),"ok")
        label=dict(gains="Bản 3 cải thiện",losses="Bản 3 giảm",both_failed="Cùng trượt",ok="Cùng đạt")[outcome]
        topic=rows[0]["gold"]["topic"]
        out.append(f'<details data-outcome="{outcome}"><summary>{escape(key)} · {escape(topic)} · {label} · '
                   f'{escape(rows[0]["text"])}</summary><table><thead><tr><th>Lượt và nhãn</th><th>VN-SCOPE-2</th>'
                   '<th>VN-SCOPE-3</th></tr></thead><tbody>')
        for r in rows:
            out.append(f'<tr><td>{escape(str(r["side"]))}{escape(str(r["turn"]))} · {escape(r["text"])}<p>{state(r["gold"])}</p></td>'
                       f'{cell(r["VN2"])}{cell(r["VN3"])}</tr>')
        out.append("</tbody></table></details>")
    return """<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>240 cặp hội thoại · VN-SCOPE-3</title>
<style>body{font:16px/1.5 system-ui;margin:0 auto;padding:24px;max-width:1300px;color:#1d3040}header{position:sticky;top:0;background:white;padding:10px 0}
h1{font-size:1.5rem}input,select{font:inherit;padding:.4rem;max-width:95%}summary{cursor:pointer;padding:.6rem}details{border-top:1px solid #cdd8dc}
details[open] summary{font-weight:600;color:#114e63}table{width:100%;table-layout:fixed;border-collapse:collapse}td,th{vertical-align:top;padding:.65rem;border:1px solid #d3dedf;overflow-wrap:anywhere;text-align:left}
.ok{background:#edf8f4}.bad{background:#fff1e7}p{margin:.4em 0}small{font-weight:bold} @media(max-width:680px){body{padding:8px;font-size:14px}td{padding:.25rem}}</style>
<h1>240 cặp hội thoại · Kiểm tra ngữ cảnh và hành động</h1>
<p>Dữ liệu mô phỏng. Các câu trả lời có thể sai. VN-SCOPE-2 đạt 9/240 cặp, VN-SCOPE-3 đạt 14/240 cặp. Nhãn phân nhóm dựa trên cả hai lượt cuối.
Mở từng cặp để xem câu trả lời thật và lỗi theo lượt. Màu cam đánh dấu lỗi ngữ cảnh hoặc hành động.</p>
<header><input id="query" placeholder="Tìm mã, nhóm hoặc từ khóa" aria-label="Tìm trong hội thoại">
<select id="filter" aria-label="Kết quả"><option value="">Tất cả</option><option value="gains">Bản 3 cải thiện</option>
<option value="losses">Bản 3 giảm</option><option value="both_failed">Cùng trượt</option><option value="ok">Cùng đạt</option></select>
<span id="count">240 cặp</span></header>"""+''.join(out)+"""
<script>
const all=Array.from(document.querySelectorAll('details')), query=document.querySelector('#query'), filter=document.querySelector('#filter');
const texts=all.map(d=>d.textContent.toLocaleLowerCase('vi'));
function update(){let n=0;const q=query.value.toLocaleLowerCase('vi').trim();
all.forEach((d,i)=>{d.hidden=!!((filter.value && filter.value!==d.dataset.outcome)||!texts[i].includes(q));if(!d.hidden)n++});
document.querySelector('#count').textContent=n+' cặp'}
query.oninput=filter.onchange=update;
</script></html>"""


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("output",type=Path)
    target=parser.parse_args().output
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(render(),encoding="utf8")
