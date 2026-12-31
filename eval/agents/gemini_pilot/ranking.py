"""Comparative retrieval on only the new synthetic pilot corpus."""
from collections import Counter
import math
import re
import unicodedata
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
data=runpy.run_path(str(HERE/"synthetic.py"))
rows=data["ROWS"]


def words(text):
    stripped=unicodedata.normalize("NFD",text.lower().replace("đ","d"))
    return re.findall("[a-z0-9]+","".join(c for c in stripped if not unicodedata.combining(c)))


def lexical(query):
    docs={r[0]:Counter(words(r[1])) for r in rows}
    df=Counter(t for doc in docs.values() for t in doc)
    mean=sum(sum(doc.values()) for doc in docs.values())/len(docs)
    result={}
    terms=set(words(query))
    for code,doc in docs.items():
        length=sum(doc.values())/mean
        overlap=terms&doc.keys()
        if not overlap:
            continue
        result[code]=sum(math.log(1+(len(docs)-df[t]+.5)/(df[t]+.5))*2.2*doc[t]/
                         (doc[t]+1.2*(.25+.75*length)) for t in sorted(overlap))
    return result


def top(scores,cut=None):
    return [k for k in sorted(scores,key=lambda k:(-scores[k],k)) if cut is None or scores[k]>=cut][:5]


def metrics(predictions):
    truth=[r[0] for r in rows for _ in r[2:]]
    n=len(truth)
    if len(predictions)!=n+len(data["NEGATIVES"]):
        raise ValueError("partial retrieval")
    rr=[1/(ids.index(expected)+1) if expected in ids else 0
        for ids,expected in zip(predictions[:n],truth,strict=True)]
    ok=sum(x==1 for x in rr)
    return dict(hit5=[sum(x>0 for x in rr),n],recall5=round(sum(x>0 for x in rr)/n,4),
                top1=[ok,n],precision1=[ok,sum(bool(x) for x in predictions)],
                mrr5=round(sum(rr)/n,4),negative_hits=[sum(bool(x) for x in predictions[n:]),len(predictions)-n],
                by_topic={k:[sum(x==1 for x in rr[i:i+8]),8]
                          for k,i in (("INVEST",0),("JOB",8),("RECOVERY",16))},
                accents=[sum(x==1 for x in rr[::2]),n//2],
                chat=[sum(x==1 for x in rr[1::2]),n//2])


def unit(vector):
    if (not isinstance(vector,list) or len(vector)!=data["DIM"] or
            not all(type(x) in (float,int) and math.isfinite(x) for x in vector)):
        raise ValueError("invalid embedding")
    norm=math.hypot(*vector)
    if not 0<norm<math.inf:
        raise ValueError("invalid norm")
    return [x/norm for x in vector]


def evaluate(vectors):
    if len(vectors)!=len(data["texts"]()):
        raise ValueError("incomplete embedding batch")
    corpus=[unit(v) for v in vectors[:len(rows)]]
    questions=[q for r in rows for q in r[2:]]+list(data["NEGATIVES"])
    output=[]
    for i,(query,vec) in enumerate(zip(questions,vectors[len(rows):],strict=True)):
        q=unit(vec)
        scores={row[0]:math.fsum(x*y for x,y in zip(q,d,strict=True))
                for d,row in zip(corpus,rows,strict=True)}
        output.append(dict(index=i+1,bm25=top(lexical(query)),cosine=top(scores),
                           threshold=top(scores,data["THRESHOLD"]),
                           max_cosine=round(max(scores.values()),6)))
    return dict(threshold=data["THRESHOLD"],results=output,
                metrics={k:metrics([r[k] for r in output]) for k in ("bm25","cosine","threshold")})
