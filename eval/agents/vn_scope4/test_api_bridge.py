"""Opt-in integration. Use the backend worktree interpreter and a test database."""
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
bridge=runpy.run_path(str(HERE.parent/"vn_scope2/test_api_bridge.py"))
database=bridge["database"]
scenario=bridge["scenario"]


def test_vn4_http_db_context_bridge(database,scenario,monkeypatch):
    fixture=bridge["test_http_db_context_bridge"]
    engine=runpy.run_path(str(HERE/"agent.py"))
    monkeypatch.setitem(fixture.__globals__,"engine",engine)
    fixture(database,scenario)


def test_priority_heads(database,scenario):
    """Confirm two codes, re-read, retract only the last one. No automatic writes."""
    from uuid import uuid4
    agent=runpy.run_path(str(HERE/"agent.py"))["Agent"]
    make_client,path,sid,assessment,owner,release=scenario
    cases=[
        ("INVEST","Tôi đầu tư vàng, tiền rút chỉ hiện trên sàn, còn chưa về ngân hàng.",
         "Họ bắt tôi chuyển phí riêng mới được rút.","DISPLAY","FEE_EXTRA"),
        ("JOB","Tôi nhận việc trực tin online, đã ứng một phần tiền giữ chỗ",
         "Bên tuyển đổi tài khoản nhận tiền ứng rồi","PART_PAID","CHANGED"),
        ("RECOVERY","Tôi chưa chuyển phí cho bên thu hồi tiền bị mất",
         "Tôi đã cho bên hỗ trợ điều khiển điện thoại","FEE_UNPAID","ACCESS_GIVEN")]
    with database() as db:
        for topic,_,_,left,right in cases:
            for slot,code in enumerate([left,right]):
                db.execute("INSERT INTO app.context_code VALUES (%s,%s,%s,%s,'sample')",
                           (release,topic,code,slot))
    rev=0
    def confirmed(topic):
        result=client.get(path)
        result.raise_for_status()
        body=result.json()
        assert body["revision"]==rev
        return {r["code"] for r in body["facts"] if r["topic"]==topic}
    def change(topic,code,retract=False):
        nonlocal rev
        old=confirmed(topic)
        proposal=client.post(path+"/proposals",json=dict(topic=topic,object_key="A",code=code,
                             revision=rev,retract=retract))
        proposal.raise_for_status()
        assert confirmed(topic)==old
        receipt=client.post(path+"/confirm",json=dict(proposal_id=proposal.json()["proposal_id"],
                                                       request_id=str(uuid4()),revision=rev))
        receipt.raise_for_status()
        rev+=1
        assert receipt.json()["revision"]==rev
    with make_client() as client:
        for topic,opening,update,first,second in cases:
            bot=agent()
            assert bot.step(opening)["facts"]==[first]
            change(topic,first)
            assert confirmed(topic)=={first}
            reply=bot.step(update)
            assert set(reply["facts"])=={first,second}
            change(topic,second)
            assert confirmed(topic)==set(reply["facts"])
            assert bot.step("Tôi rút ý vừa nói")["facts"]==[first]
            change(topic,second,True)
            assert confirmed(topic)=={first}
        with database() as db:
            assert db.execute("SELECT count(*) FROM app.llm_reservation WHERE assessment_id=%s",
                              (assessment,)).fetchone()==(0,)
