"""Explicit read-only Chromium termination screen fixtures; NOT full browser games."""
import json
import struct
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from S20_WEB_SERVER import Session,make_server

def fixture(outcome):
    player=lambda n:dict(VP=12 if n=="N01" else 6,G=30,O=5,P=50,
                         workers=0,temp=0,M=25,R=14,initial_vp=3)
    s=dict(
        round=6,phase="between_rounds",turn=None,order=["N01","N02","N03","N04"],
        ended=outcome if outcome in ("NORMAL","MILITARY") else None,
        terminal_outcome={"type":"MILITARY","winner":"N03","source_event_step":125,
                          "round":4,"winner_authority":"engine MILITARY_AUTO_END event"} if outcome=="MILITARY" else None,
        players={n:player(n) for n in ("N01","N02","N03","N04")},
        industry_levels={n:1 for n in ("N01","N02","N03","N04")},
        round_settlements=[dict(round=1,step=40,nations={"N01":dict(gold_change=8,oil_change=-2,
            base_military_change=0,approval_change=-10,vp_change=-4,next_gold_rate=50)},
            atoms=[["N01","UPKEEP",25,25,2],["N01","CAUTION",-4]],
            industry=[],agenda_result="AGAINST",U_before=2,U_after=2)],
        public_catalog={"nations":{
            n:{"initial_vp":3,"vp_event_sum":9 if n=="N01" else 3,
               "vp_reconciled":True,"vp_breakdown":{"fixture":"not a real final result"}}
            for n in ("N01","N02","N03","N04")}},
        events=[])
    return dict(status="ended" if outcome in ("NORMAL","MILITARY") else "aborted" if outcome=="ABORTED" else "blocked",
                state=s,choice=None,feedback="",revision=100,
                record_status=dict(id="fixture-operator-record",saved=True,save_failed=False))

def main():
    path=Path("s20-evidence");path.mkdir(exist_ok=True)
    server=make_server(Session(),0)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":1920,"height":1080})
        try:
            page.goto("http://127.0.0.1:"+str(server.server_port))
            page.route("**/api/state",lambda route: route.abort())  # keep explicit render fixture stable
            for outcome,expected in [("NORMAL","정상 6라운드 경기 종료"),
                                     ("MILITARY","군사 즉시 종료"),
                                     ("ABORTED","운영자 중단"),
                                     ("BLOCKED","운영 장애")]:
                page.evaluate("""(data) => { view=data; last='fixture-'+data.status; render(); }""",fixture(outcome))
                expect(page.locator("#board")).to_contain_text(expected)
                expect(page.locator("#board")).to_contain_text("fixture-operator-record")
                expect(page.locator("#board")).to_contain_text("JSON 기록 저장")
                assert page.locator("#nations article").count()==4
                if outcome=="NORMAL":
                    expect(page.locator("#board")).to_contain_text("최종 VP")
                    expect(page.locator("#board")).to_contain_text("완료된 라운드 정산")
                if outcome=="MILITARY":
                    expect(page.locator("#board")).to_contain_text("정상 6라운드 최종 정산을 추가하지 않습니다")
                    expect(page.locator("#board")).to_contain_text("군사 즉시 승리 · N03")
                    expect(page.locator("#board")).to_contain_text("MILITARY_AUTO_END · step 125")
                filename=path/("ui3-fixture-"+outcome.lower()+".png")
                page.screenshot(path=str(filename))
                img=filename.read_bytes()
                assert img[:8]==b"\x89PNG\r\n\x1a\n"
                assert struct.unpack(">II",img[16:24])==(1920,1080)
                print("PASS fixture-only termination UI",outcome,"PNG",filename,flush=True)
            for result,shown in [("FOR","FOR 통과"),("AGAINST","AGAINST 부결"),("TIE_VOID","TIE_VOID 동률 무효")]:
                data=fixture("NORMAL")
                data["status"]="running"
                data["state"]["ended"]=None
                data["state"]["phase"]="industry"
                data["state"]["agenda_card"]="AG-04"
                data["state"]["agenda_result"]=result
                data["state"]["agenda_details"]={"id":"AG-04","effect":"R +2 · 실시간 기술 선택","trial_status":"E25A TRIAL ONLY"}
                page.evaluate("""(data) => { view=data; tab="정치"; last='fixture-vote-'+data.state.agenda_result; render(); }""",data)
                expect(page.locator("#board")).to_contain_text(shown)
                expect(page.locator("#board")).to_contain_text("R +2")
                image=path/("ui3-fixture-agenda-"+result.lower()+".png")
                page.screenshot(path=str(image))
                with image.open("rb") as handle:
                    assert handle.read(8)==b"\x89PNG\r\n\x1a\n"
                print("PASS fixture-only political outcome UI",result,flush=True)
        finally:
            page.close();browser.close()
            server.shutdown();server.server_close()
if __name__=="__main__":
    main()
