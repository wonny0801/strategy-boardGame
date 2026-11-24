"""Stdlib-only transport checks, no browser dependency."""
import json, threading, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from S20_WEB_SERVER import Session,make_server
from S19_HUMAN_CLI import digest

def main():
    s=Session();server=make_server(s,0)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url="http://127.0.0.1:"+str(server.server_port)
    def state():return json.load(urllib.request.urlopen(url+"/api/state",timeout=5))
    def post(path,data,token=None,headers=None):
        h={"X-Session-Token":token or s.token,"Content-Type":"application/json"}
        h.update(headers or {})
        try:return urllib.request.urlopen(urllib.request.Request(url+path,json.dumps(data).encode(),h),timeout=5).status
        except urllib.error.HTTPError as e:return e.code
    def wait(old=None):
        for _ in range(500):
            v=state()
            assert v["status"]!="blocked"
            if v["choice"] and v["choice"]["id"]!=old:return v
            time.sleep(.02)
        raise AssertionError("no next prompt")
    assert post("/api/start",{})==200
    v=wait()
    while not any(str(o).startswith("place ") for o in v["choice"]["options"]):
        c=v["choice"];assert post("/api/choice",{"id":c["id"],"index":0})==200
        v=wait(c["id"])
    c=v["choice"];before=(digest(s.game.snap()),digest(s.game.events))
    public=v["state"]["public_catalog"]
    assert set(public["nations"])=={"N01","N02","N03","N04"}
    assert len(public["technology_tiers"])==4 and len(public["industry_costs"])==5
    assert len(public["military_rank"])==4
    for n in public["nations"]:
        m=public["nations"][n]
        assert m["ability"] and m["fixed_goal"]["description"]
        assert m["optional_goal"]["id"]==v["state"]["players"][n]["objective"]
        assert len(m["ultimates"])==2
        assert m["military_modifiers"][0]["value"]==v["state"]["players"][n]["S"]
        assert m["military_modifiers"][1]["value"]==v["state"]["players"][n]["C"]
        assert isinstance(m["technology"],list)
    assert public["market_acquisition"]["owner"]==v["state"]["market_owner"]
    assert before==(digest(s.game.snap()),digest(s.game.events))
    print("PASS read-only structured public details and no engine mutations",flush=True)
    detached=s.snapshot(); actor=v["state"]["turn"]
    detached["state"]["players"][actor]["G"]=-999
    detached["choice"]["options"].clear()
    assert s.snapshot()==v and before==(digest(s.game.snap()),digest(s.game.events))
    print("PASS detached public snapshot cannot mutate engine or pending menu",flush=True)
    for index in (-1,True,len(c["options"]),1.5,"0",None):
        assert post("/api/choice",{"id":c["id"],"index":index})==400
    assert post("/api/choice",{"id":"stale","index":0})==409
    assert post("/api/choice",{"id":c["id"],"index":0},"bad")==403
    assert post("/api/choice",{"id":c["id"],"index":0},headers={"Origin":"https://example.com"})==403
    assert state()==v and before==(digest(s.game.snap()),digest(s.game.events))
    i=next(i for i,o in enumerate(c["options"]) if o.startswith("place ECON-F :"))
    with ThreadPoolExecutor(2) as pool:
        results=list(pool.map(lambda _:post("/api/choice",{"id":c["id"],"index":i}),range(2)))
    assert sorted(results)==[200,409]
    after=wait(c["id"]);assert after["revision"]>v["revision"]
    assert s.game.events[-1]["action"]=="ECON-F"
    assert sum(e["action"]=="ECON-F" for e in s.game.events)==1
    assert post("/api/choice",{"id":c["id"],"index":i})==409
    assert state()==after
    server.shutdown();server.server_close()
    # Synthetic programming failure only, not a legal match fixture.
    class FaultSession(Session):
        def wait_choice(self,*args,**kwargs):
            raise RuntimeError("PRIVATE_TEST_MARKER")
    bad=FaultSession();srv=make_server(bad,0)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    base="http://127.0.0.1:"+str(srv.server_port)
    req=urllib.request.Request(base+"/api/start",b"{}",{"X-Session-Token":bad.token})
    assert urllib.request.urlopen(req,timeout=5).status==200
    for _ in range(100):
        raw=urllib.request.urlopen(base+"/api/state",timeout=5).read()
        blocked=json.loads(raw)
        if blocked["status"]=="blocked":break
        time.sleep(.02)
    assert blocked["status"]=="blocked" and blocked["choice"] is None
    assert b"PRIVATE_TEST_MARKER" not in raw and b"Traceback" not in raw
    assert not bad.start()
    srv.shutdown();srv.server_close()
    print("PASS synthetic fail-closed and no raw exception exposure")
    print("PASS stdlib HTTP invalid/stale/token/origin/race and legal ECON-F")
if __name__=="__main__":main()
