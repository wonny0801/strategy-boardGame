"""S20-UI-3 JSON persistence and HTTP public boundary tests.
Fixture-based writer verification is NOT a completed browser match.
"""
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from S20_PLAYTEST_RECORDS import Record, SCHEMA, ACTIVE_TRIAL_PROFILE
from S20_WEB_SERVER import Session, make_server, round_settlements, industry_previews, terminal_outcome

class FixtureGame:
    events = [{"step": 1, "round": 1, "action": "FIXTURE", "player": "N01"}]
    def snap(self):
        return {"players": {"N01": {"VP": 3}}, "fixture": True}

def verify_writer():
    with tempfile.TemporaryDirectory() as folder:
        game = FixtureGame()
        for outcome in ("NORMAL", "MILITARY", "ABORTED", "BLOCKED"):
            record = Record("fixture" + outcome, folder, 19351)
            record.set_alias("N01","tester_01")
            assert record.participants["N01"]["id"]=="tester_01"
            try:
                record.set_alias("N01","../secret")
                raise AssertionError("invalid alias should be refused")
            except ValueError:
                pass
            prompt = dict(id="fixture-prompt", caption="N01 test", options=["FOR", "AGAINST"],
                          actor="N01", round=1, phase="agenda")
            entry = record.input(prompt, 1, .25, True, 1)
            assert entry["option_index"] == 1 and entry["option"] == "AGAINST"
            record.resolve_pending("ENGINE_PROCESSED")
            record.error("TEST_FIXTURE", "synthetic verification", prompt["id"])
            saved = record.finalize(outcome, game, reason="test" if outcome in ("ABORTED","BLOCKED") else None)
            assert record.finalize(outcome, game) == saved
            data = json.loads(Path(saved).read_text(encoding="utf-8"))
            assert data["schema_version"] == SCHEMA
            assert data["profile"]["id"] == ACTIVE_TRIAL_PROFILE
            assert data["outcome"] == outcome and data["state_sha256"] and data["event_sha256"]
            assert data["inputs"][0]["engine_outcome"] == "ENGINE_PROCESSED"
            assert data["inputs"][0]["timing_source"] == "browser_unverified"
            assert data["actual_human_participants"] == "NOT VERIFIED"
            assert data["participants"]["N01"] == {"id":"tester_01","source":"operator_alias_unverified"}
            assert data["record_completeness"] == ("FULL_END" if outcome in ("NORMAL","MILITARY") else "PARTIAL_TERMINATION")
            assert len(list(Path(folder).glob("fixture" + outcome + "*.json"))) == 1
            if os.name=="posix":
                import stat
                assert stat.S_IMODE(Path(saved).stat().st_mode)==0o600
                assert stat.S_IMODE(Path(folder).stat().st_mode)==0o700
        fail = Record("failurecase", Path(folder)/"not-a-directory", 1)
        (Path(folder)/"not-a-directory").write_text("file", encoding="utf-8")
        try:
            fail.finalize("ABORTED",game)
            raise AssertionError("must fail if record directory is a file")
        except (OSError, ValueError):
            assert not fail.saved and fail.save_error is not None
        print("PASS operator JSON fixtures 4 outcomes + atomic write + readback + failure")


def verify_settlement_projection():
    class SettlementFixture:
        events = [{
            "action":"ROUND_END","round":1,"step":12,"legality":True,
            "pre_state":{"players":{"N01":{"G":90,"O":4,"B":60,"P":40,"VP":11,"rate":100}},
                         "U":12,"rng":"hidden seed"},
            "post_state":{"players":{"N01":{"G":102,"O":2,"B":60,"P":30,"VP":7,"rate":50}},
                          "U":0,"rng":"hidden future"},
            "atoms":[["N01","UPKEEP",60,60,2],["U_PAID","N01",12],
                     ["N01","CAUTION",-4],["PRIVATE_TOKEN","not for browser"]],
        },{
            "action":"PURCHASE_OIL","round":1,"step":2,"legality":True,
            "player":"N01","atoms":[["G",-20],["O",1],["U",3],["PRIVATE_KEY","not public"]],
        }]
    before=json.dumps(SettlementFixture.events,sort_keys=True)
    result=round_settlements(SettlementFixture())
    assert len(result)==1
    assert result[0]["nations"]["N01"]["gold_change"]==12
    assert result[0]["nations"]["N01"]["approval_change"]==-10
    assert result[0]["nations"]["N01"]["vp_change"]==-4
    assert result[0]["nations"]["N01"]["next_gold_rate"]==50
    assert len(result[0]["atoms"])==3
    assert result[0]["U_created_events"]==[{"step":2,"nation":"N01","amount":3}]
    assert "PRIVATE_TOKEN" not in json.dumps(result)
    assert "rng" not in json.dumps(result)
    assert "pre_state" not in json.dumps(result)
    assert before==json.dumps(SettlementFixture.events,sort_keys=True)
    print("PASS read-only ROUND_END public settlement projection fixture")


def verify_process_shutdown():
    if os.name != "posix":
        print("SKIP SIGTERM process test outside POSIX")
        return
    with tempfile.TemporaryDirectory() as folder:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        process=subprocess.Popen([sys.executable,"03_ENGINE/S20_WEB_SERVER.py",
                                  "--port",str(port),"--record-dir",folder],
                                 stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        base="http://127.0.0.1:"+str(port)
        def state():
            with urllib.request.urlopen(base+"/api/state",timeout=1) as response:
                return json.load(response)
        try:
            for _ in range(500):
                if process.poll() is not None:
                    raise AssertionError("server exited unexpectedly")
                try:
                    first=state()
                    break
                except (OSError,urllib.error.URLError):
                    time.sleep(.01)
            else:
                raise AssertionError("process server not ready")
            request=urllib.request.Request(base+"/api/start",data=b"{}",
                  headers={"X-Session-Token":first["token"],"Content-Type":"application/json"},
                  method="POST")
            with urllib.request.urlopen(request,timeout=5) as response:
                assert response.status==200
            for _ in range(500):
                current=state()
                if current["choice"] is not None:
                    break
                time.sleep(.01)
            else:
                raise AssertionError("no live prompt before SIGTERM")
            process.send_signal(signal.SIGTERM)
            assert process.wait(timeout=10)==0
            saved=list(Path(folder).glob("*.json"))
            assert len(saved)==1,saved
            payload=json.loads(saved[0].read_text(encoding="utf-8"))
            assert payload["outcome"]=="ABORTED" and payload["reason"]=="local server shutdown"
            assert payload["inputs"]==[]
            print("PASS actual SIGTERM server shutdown wrote private ABORTED JSON",flush=True)
        finally:
            if process.poll() is None:
                process.kill();process.wait(timeout=5)

def verify_terminal_event_authority():
    class EngineFixture:
        ended="MILITARY"
        r=4
        events=[{"action":"MILITARY_AUTO_END","player":"N03",
                 "step":17,"legality":True,"private_rng":"never public"}]
    result=terminal_outcome(EngineFixture())
    assert result["type"]=="MILITARY" and result["winner"]=="N03"
    assert result["source_event_step"]==17
    assert "private_rng" not in json.dumps(result)
    EngineFixture.ended="NORMAL"
    EngineFixture.events=[{"action":"FINAL_6R","player":None,"step":122,
                           "legality":True,"private_rng":"never public"}]
    EngineFixture.r=6
    normal=terminal_outcome(EngineFixture())
    assert normal["winner"] is None and normal["source_event_step"]==122
    print("PASS terminal result event authority without invented rank/hidden event fields")

def verify_industry_projection():
    from S20_WEB_SERVER import INDUSTRY
    class TrialFixture:
        industry_levels = {n:0 for n in ("N01","N02","N03","N04")}
        influence = {"N01":0,"N02":1,"N03":2,"N04":0}
        agenda_01 = True
    game=TrialFixture()
    snapshot={"players":{n:{"G":150,"O":6} for n in game.industry_levels}}
    source=json.dumps(snapshot,sort_keys=True)
    preview=industry_previews(game,snapshot)
    assert len(preview)==4
    for n in preview:
        assert preview[n]["base_gold"]==INDUSTRY[0][0]
        assert preview[n]["agenda_discount"]==20
        assert preview[n]["oil_cost"]==INDUSTRY[0][1]
        assert preview[n]["reward_vp"]==INDUSTRY[0][3]
    assert preview["N01"]["influence_gold_replacement"]==50
    assert preview["N02"]["influence_gold_replacement"]==0
    assert preview["N01"]["total_gold_cost"]==INDUSTRY[0][0]-20+50
    assert json.dumps(snapshot,sort_keys=True)==source
    assert "pre_state" not in json.dumps(preview)
    print("PASS public industry trial preview without state mutation")

def verify_http():
    with tempfile.TemporaryDirectory() as folder:
        session=Session(19001,record_dir=folder)
        server=make_server(session,0)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        base="http://127.0.0.1:"+str(server.server_port)
        def get(path):
            try:
                with urllib.request.urlopen(base+path,timeout=5) as res:
                    return res.status,res.read()
            except urllib.error.HTTPError as exc:
                return exc.code,exc.read()
        try:
            assert get("/api/state")[0]==200
            assert get("/../s20-private-records/anything.json")[0]==404
            assert get("/s20-private-records/anything.json")[0]==404
            assert get("/api/record")[0]==404
            bad=urllib.request.Request(base+"/api/start",data=b"{}",
               headers={"Content-Type":"application/json","X-Session-Token":"invalid"},method="POST")
            try:
                urllib.request.urlopen(bad,timeout=5)
                raise AssertionError("invalid token must reject")
            except urllib.error.HTTPError as err:
                assert err.code==403
            assert session.record.errors[-1]["kind"]=="HTTP_TOKEN_REJECT"
            malformed=urllib.request.Request(base+"/api/start",data=b"not-json",
               headers={"Content-Type":"application/json","X-Session-Token":session.token},method="POST")
            try:
                urllib.request.urlopen(malformed,timeout=5)
                raise AssertionError("malformed body must reject")
            except urllib.error.HTTPError as err:
                assert err.code==400
            assert session.record.errors[-1]["kind"]=="HTTP_BODY_REJECT"
            response=get("/api/state")[1].decode()
            for forbidden in ("operator_only_seed", "pre_state", "post_state", "rng", "events_raw", "state_sha256"):
                assert forbidden not in response,forbidden
            req=urllib.request.Request(base+"/api/start",data=b"{}",headers={
                "Content-Type":"application/json","X-Session-Token":session.token},method="POST")
            with urllib.request.urlopen(req,timeout=5) as r:
                assert r.status==200
            for i in range(500):
                state=json.loads(get("/api/state")[1])
                if state["choice"] is not None:break
                time.sleep(.01)
            assert state["choice"] is not None
            assert session.abort("fixture operator abort") is True
            assert session.abort("duplicate abort") is False
            saved=list(Path(folder).glob("*.json"))
            assert len(saved)==1,saved
            payload=json.loads(saved[0].read_text(encoding="utf-8"))
            assert payload["outcome"]=="ABORTED" and payload["reason"]=="fixture operator abort"
            public=json.loads(get("/api/state")[1])
            assert public["status"]=="aborted" and public["record_status"]["saved"]
            assert str(saved[0]) not in json.dumps(public)
            assert get("/"+saved[0].name)[0]==404
        finally:
            server.shutdown();server.server_close()
        print("PASS actual loopback HTTP private record paths and operator abort JSON")

if __name__=="__main__":
    verify_writer()
    verify_settlement_projection()
    verify_terminal_event_authority()
    verify_industry_projection()
    verify_http()
    verify_process_shutdown()
