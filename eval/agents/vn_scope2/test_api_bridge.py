"""Opt-in integration with feature/agent-context-p0. Run using that worktree's interpreter."""
from collections import Counter
from pathlib import Path
import runpy
import secrets
import socket
from threading import Thread
from time import monotonic, sleep
from uuid import uuid4

import httpx
import uvicorn

HERE = Path(__file__).resolve().parent
backend = Path.cwd()
fixtures = runpy.run_path(str(backend / "tests/api/test_context.py"))
database = fixtures["database"]
scenario = fixtures["scenario"]
create_app = fixtures["create_context_app"]
engine = runpy.run_path(str(HERE / "agent.py"))


def test_http_db_context_bridge(database, scenario):
    """Real local HTTP, no outbound model connector. Fixtures are not release approvals."""
    _, path, sid, assessment, owner, release = scenario
    env = engine["env"]
    with database() as db:
        db.execute("DELETE FROM app.context_code WHERE release_id=%s",(release,))
        for topic,group in env["data"]["groups"].items():
            for code, state in group["states"].items():
                slot = 2 if code=="BUY_MORE" else state["slot"]
                db.execute("INSERT INTO app.context_code VALUES (%s,%s,%s,%s,'sample')",
                           (release,topic,code,slot))
    key = secrets.token_urlsafe()
    app = create_app(database,lambda token: owner if secrets.compare_digest(token,key) else None)
    server = uvicorn.Server(uvicorn.Config(app, log_level="error",access_log=False,lifespan="off"))
    with socket.socket() as listener:
        listener.bind(("127.0.0.1",0))
        base = "http://127.0.0.1:"+str(listener.getsockname()[1])
        thread = Thread(target=server.run, kwargs={"sockets":[listener]}, daemon=True)
        thread.start()
        try:
            deadline = monotonic()+10
            while not server.started and thread.is_alive() and monotonic()<deadline:
                sleep(.025)
            assert server.started
            traces, topics = set(), Counter()
            revision = 0
            with httpx.Client(base_url=base,headers={"Authorization":"Bearer "+key},
                              trust_env=False,timeout=6) as client:
                def call(method, suffix="", body=None):
                    response = client.request(method,path+suffix,json=body)
                    response.raise_for_status()
                    assert response.headers["cache-control"]=="no-store"
                    trace = response.headers["x-trace-id"]
                    assert trace not in traces
                    traces.add(trace)
                    return response.json()

                def commit(topic, code, retract):
                    nonlocal revision
                    payload = dict(topic=topic,object_key="A",code=code,revision=revision,retract=retract)
                    proposal = call("POST","/proposals",payload)
                    assert call("GET")["revision"]==revision
                    confirm = dict(proposal_id=proposal["proposal_id"],request_id=str(uuid4()),revision=revision)
                    revision += 1
                    assert call("POST","/confirm",confirm)["revision"]==revision
                    assert call("POST","/confirm",confirm)==dict(replayed=True,revision=revision)

                for topic, card in engine["env"]["cards"].items():
                    # Re-use one session, verify every branch with a clean active head.
                    statement = card["anchor"]
                    suggestion = engine["Agent"]().step(statement)
                    assert suggestion["mode"]=="ANSWER" and suggestion["facts"]==[card["initial"]]
                    code = suggestion["facts"][0]
                    commit(topic, code, False)
                    assert call("GET")["facts"] == [dict(topic=topic, object_key="A", code=code)]
                    commit(topic, code, True)
                    assert call("GET")["facts"]==[]
                    topics[topic]+=1
                assert len(topics)==12 and revision==24
                assert call("DELETE",body={"revision":revision})["revision"]==25
                assert client.get(path).status_code==404
            with database() as db:
                assert db.execute("""SELECT count(*) FROM app.context_trace WHERE trace_id=ANY(%s::uuid[])
                                     AND reservations_before=0 AND reservations_after=0""",
                                  (list(traces),)).fetchone()==(len(traces),)
                assert len(traces)==121
                assert db.execute("SELECT count(*) FROM app.llm_reservation WHERE assessment_id=%s",
                                  (assessment,)).fetchone()==(0,)
            print("12 topics, 121 successful API traces, 24 confirmed changes, 1 deletion, zero reservations")
        finally:
            server.should_exit=True
            thread.join(10)
            assert not thread.is_alive()
