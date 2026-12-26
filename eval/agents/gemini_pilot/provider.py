"""Transport for a small opt-in, synthetic Gemini evaluation. No shared app settings."""
import getpass
import http.client
import json
import os
import re
import ssl
import sys
import time
from datetime import datetime, timezone

HOST="generativelanguage.googleapis.com"
CHAT="gemini-3.5-flash"
EMBED="gemini-embedding-2"
PATHS={"catalog":"/v1beta/models?pageSize=1000",
       "count":f"/v1beta/models/{CHAT}:countTokens",
       "plan":f"/v1beta/models/{CHAT}:generateContent",
       "embed":f"/v1beta/models/{EMBED}:batchEmbedContents",
       "single":f"/v1beta/models/{EMBED}:embedContent"}


def secret():
    value=os.environ.get("GEMINI_API_KEY")
    if not value:
        if not sys.stdin.isatty():
            raise SystemExit("Set GEMINI_API_KEY for this process or provide an interactive terminal.")
        value=getpass.getpass("Gemini key (hidden)> ")
    if not re.fullmatch(r"[-._A-Za-z0-9]{20,256}",value):
        raise SystemExit("Invalid key format")
    return value


def call(key,kind,body=None,timeout=20):
    """One attempt with system trust roots, no redirects, no HTTP debug or raw errors."""
    path=PATHS[kind]
    info={"kind":kind,"time":datetime.now(timezone.utc).isoformat(timespec="seconds"),
          "status":None,"error":None,"latency_ms":None}
    con=http.client.HTTPSConnection(HOST,timeout=timeout,context=ssl.create_default_context())
    t=time.perf_counter()
    try:
        payload=json.dumps(body,ensure_ascii=False,separators=(",",":")).encode() if body is not None else None
        con.request("GET" if body is None else "POST",path,body=payload,
                    headers={"Content-Type":"application/json","x-goog-api-key":key})
        response=con.getresponse()
        info["status"]=response.status
        raw=response.read(4_194_305)
        if len(raw)>4_194_304:
            raise ValueError("oversize")
        doc=json.loads(raw)
        if not isinstance(doc,dict):
            raise ValueError()
        if response.status!=200:
            err=doc.get("error",{})
            reason=err.get("status","HTTP_ERROR")
            info["error"]=reason if isinstance(reason,str) and re.fullmatch(r"[A-Z_]{2,48}",reason) else "HTTP_ERROR"
            for item in err.get("details",[]):
                val=item.get("reason","")
                if isinstance(val,str) and re.fullmatch(r"[A-Z_]{2,60}",val):
                    info["reason"]=val
                if re.fullmatch(r"[0-9.]{1,8}s",str(item.get("retryDelay",""))):
                    info["retry_after"]=item["retryDelay"]
            return info,None
        return info,doc
    except (TimeoutError,ssl.SSLError,OSError,http.client.HTTPException,ValueError,TypeError,AttributeError) as exc:
        info["error"]=type(exc).__name__
        return info,None
    finally:
        info["latency_ms"]=round(1000*(time.perf_counter()-t),1)
        con.close()


def catalog():
    info,data=call(secret(),"catalog")
    if data:
        info["models"]=[(x["name"],x.get("supportedGenerationMethods",[])[:4]) for x in data.get("models",[])
                        if re.fullmatch(r"models/gemini-(?:3\.[56]-flash(?:-lite)?|embedding-[a-z0-9.-]+)",x.get("name",""))]
    print(json.dumps(info))


if __name__=="__main__":
    catalog()
