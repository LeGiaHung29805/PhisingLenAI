"""Secondary development-only retrieval test. Not used in the frozen agent benchmark."""
from collections import Counter
from copy import deepcopy
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import runpy
import sys
from typing import NamedTuple
import unicodedata

HERE=Path(__file__).resolve().parent
rag=runpy.run_path(str(HERE/"rag.py"))
check=rag["require"]
ROOT=HERE.parents[2]
SUPPLEMENT="6120de4e1d92505e09c0a41e6ca701cdfe478b8d6076515ebf14286f1ff7248a"
SKIP=set("cho toi ban ve nhu gi truong hop nao nay mot den da dang co khong la cua khi tu thi de minh lam sao nen giup em duoc theo va can hay qua cac ai the".split())


def folded(s):
    clean=unicodedata.normalize("NFD",s.casefold().replace("đ","d"))
    return " ".join(re.findall("[a-z0-9]+","".join(c for c in clean if not unicodedata.combining(c))))


def terms(s):
    return [w for w in folded(s).split() if w not in SKIP]


class Scope(NamedTuple):
    """Simulated service-side context. Never build it by parsing the query."""
    owner: str
    session: str
    event: str
    snapshot: str
    revision: int
    group: str
    relation: str
    confirmed: bool

    def valid(self):
        return (all(type(v) is str and v.strip() for v in self[:4]) and
                type(self.revision) is int and self.revision > 0 and
                type(self.group) is str and self.relation == "SELF_CURRENT_SAME_EVENT" and
                self.confirmed is True)


def compatible(text, card):
    # Check negation before removing stopwords. A question is never proof of a fact.
    if (any(unicodedata.category(c).startswith("C") for c in text)
            or re.search(r'[“”"<>@]|https?://|\d{5,}', text, re.I)):
        return False
    n = folded(text)
    if any(folded(phrase) in n for phrase in card.get("excludes", ())):
        return False
    if card["id"] == "K25":
        # Only allow a narrow reading of missing result, never missing debit.
        if not re.search(r"\bbidv\b", n) or re.search(
                r"\b(?:vietcombank|vcb|vietinbank|mbbank|techcombank|agribank|"
                r"vpbank|sacombank|acb|vi momo|ngan hang khac|chuyen thuong|"
                r"co ket qua roi|da nhan|thanh cong|that bai|hoan tien)\b", n):
            return False
        n = re.sub(r"\bchua (?:co|nhan duoc) (?:phan hoi|ket qua)\b", " ", n)
        n = re.sub(r"\bda (?:bi )?(?:tru tien|ghi no)\b", " ", n)
    if text.rstrip().endswith("?"):
        n = re.sub(r"\b(?:duoc )?(?:khong|ko)$", "", n)
    n = re.sub(r"\b(?:o dau|bat dau)\b", " ", n)
    return not re.search(
        r"\b(?:khong|ko|k|hong|khum|chua|chang|cha|dau|phu nhan|da|lo|nham|"
        r"thuc ra|dinh chinh|sua lai|rut lai|hinh nhu|co le|nghe noi|vi du|bo qua|"
        r"gia su|ke ho|hoi ho|ban toi|me toi|lan truoc|viec khac|hom qua)\b", n)


def inspect_extra(raw,entry):
    parser=runpy.run_path(str(rag["DOC"]/"05-evaluation/check_guides.py"))["blocks_from_html"]
    with gzip.open(raw/"BIDV.html.gz","rb") as stream:
        data=stream.read(2097153)
    check(len(data)==entry["size"]<=2097152 and hashlib.sha256(data).hexdigest()==entry["sha256"],"raw mismatch")
    blocks=parser(data)
    check(len(blocks)==entry["count"],"block count")
    for loc in entry["locators"]:
        check(rag["digest"](blocks[loc["index"]])==loc["sha256"],"block mismatch")


class Search:
    """Only indexes manually authored notes. No unrestricted access to untrusted HTML."""
    def __init__(self, *, fixture=False, raw=None):
        self.enabled=fixture is True
        self.blocked=set()
        self.raw_verified=raw is not None
        rag["Index"](fixture=fixture,raw=raw/"20261226" if raw is not None else None)
        extra=(HERE/"supplement.json").read_text(encoding="utf8")
        check(rag["digest"](extra)==SUPPLEMENT,"supplement drift")
        a,b=json.loads(extra)["items"]
        if raw is not None:
            inspect_extra(raw/"vn3-supplement",a)
        cards=rag["pinned"](rag["KB"]/"grounded-guides.json")["items"]+[a,b]
        self.cards={row["id"]:row for row in cards if row["citation_mode"]=="CONTEXT_ONLY" and row["locators"]}
        self._originals=deepcopy(self.cards)
        self.words={k:Counter(terms(r["context_note"])) for k,r in self.cards.items()}

    def revoke(self,source):
        self.blocked.add(source)

    def rank(self,text,*,bindings=(),public=True,strict=True,at=rag["AS_OF"],release="VN-20261226"):
        """Lexical relevance only. No assertion about an event or a person's actions."""
        if (not self.enabled or public is not True or release!="VN-20261226"
                or not isinstance(at,rag["datetime"]) or at.utcoffset() is None
                or not rag["AS_OF"]<=at<rag["END"] or not isinstance(text,str) or len(text)>500
                or not isinstance(bindings,(tuple,list,set,frozenset))
                or not all(type(v) is str for v in bindings)):
            return []
        sequence=terms(text)
        bigrams=set(zip(sequence,sequence[1:]))
        query=set(sequence)
        pool={k:w for k,w in self.words.items() if self.cards.get(k)==self._originals[k]
              and self.cards[k]["source"] not in self.blocked
              and set(self.cards[k].get("requires",()))<=set(bindings)
              and ("fetched_at" not in self.cards[k] or rag["datetime"].fromisoformat(self.cards[k]["fetched_at"])<=at)}
        if not pool or not query:
            return []
        size=len(pool)
        df=Counter(t for w in pool.values() for t in w)
        mean=sum(sum(w.values()) for w in pool.values())/size
        candidates=[]
        for key,w in pool.items():
            common=query & w.keys()
            if len(common)<3 or len(common)/len(query)<0.3:
                continue
            if strict:
                # Require a phrase in common, not only individually frequent words.
                doc=terms(self.cards[key]["context_note"])
                if len(common)<4 or len(common)/len(query)<.45 or not bigrams.intersection(zip(doc,doc[1:])):
                    continue
            length=sum(w.values())/mean
            value=sum(math.log(1+(size-df[t]+.5)/(df[t]+.5))*2.2*w[t]/
                      (w[t]+1.2*(.25+.75*length)) for t in common)
            candidates.append((-value,key))
        return [k for _,k in sorted(candidates)[:5]]

    def lookup(self,text,*,scope=None,bindings=(),public=True,at=None,release="VN-20261226"):
        """Context-compatible fixture IDs only. Still never eligible to be published."""
        if not isinstance(scope,Scope) or not scope.valid():
            return []
        candidates=self.rank(text,bindings=bindings,public=public,at=at,release=release)
        matches=[]
        for key in candidates:
            card=self.cards[key]
            # K16 and K17 use analogies from different service domains.
            if key in {"K16","K17"} or card["group"]!=scope.group:
                continue
            required=card.get("required",card.get("requires"))
            if (not required or len(required)!=len(bindings) or set(bindings)!=set(required)
                    or card.get("scope","SELF_CURRENT_SAME_EVENT")!=scope.relation
                    or not compatible(text,card)):
                continue
            matches.append(key)
        return matches if len(matches)==1 else []

    def recheck(self,previous,text,*,previous_scope,scope,**options):
        """Simulate a second registry read before fixture use. Never reuse stale results."""
        if not isinstance(previous_scope,Scope) or not previous_scope.valid() or previous_scope!=scope:
            return []
        current=self.lookup(text,scope=scope,**options)
        return current if current==previous else []


def measure(raw,strict=True):
    search=Search(fixture=True,raw=raw)
    live=Search()
    questions=json.loads((HERE/"queries.json").read_text(encoding="utf8"))
    pos,neg=[],[]
    top=correct=0
    for case in questions:
        args={"strict":strict,"bindings":case.get("bindings",[]),"at":rag["AS_OF"].replace(hour=20)}
        text=case["query"]
        expected=case["targets"]
        check(set(expected)<=search.cards.keys() and not live.rank(text,**args),"invalid evidence")
        ranked=search.rank(text,**args)
        if ranked:
            top+=1
            correct+=int(ranked[0] in expected)
        record=dict(query=text,expected=expected,results=ranked)
        if not expected:
            neg.append(record)
        else:
            record["recall"]=len(set(ranked)&set(expected))/len(expected)
            record["rr"]=next((1/i for i,k in enumerate(ranked,1) if k in expected),0)
            pos.append(record)
    return dict(status="QUARANTINE",raw_verified=search.raw_verified,documents=len(search.cards),
                positives=len(pos),negatives=len(neg),recall5=round(sum(c["recall"] for c in pos)/len(pos),4),
                hit5=[sum(c["rr"]>0 for c in pos),len(pos)],precision1=[correct,top],
                mrr5=round(sum(c["rr"] for c in pos)/len(pos),4),
                negative_hits=[sum(bool(c["results"]) for c in neg),len(neg)],
                cases=pos+neg)


if __name__=="__main__":
    raw=ROOT/"data/raw/agent-vn"
    result=measure(raw)
    initial=measure(raw,strict=False)
    result["before_tuning"]={k:v for k,v in initial.items() if k!="cases"}
    output=HERE/"search-results.json"
    if sys.argv[1:]==["--write"]:
        output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    else:
        check(json.loads(output.read_text(encoding="utf8"))==result,"drift")
    print({k:v for k,v in result.items() if k!="cases"})
