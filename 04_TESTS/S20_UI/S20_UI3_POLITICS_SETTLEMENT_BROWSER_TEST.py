"""Real, legal, first-round Chromium FOR/AGAINST/TIE_VOID and ROUND_END.
No engine state injection, no fixture vote results, no full six-round games.
"""
import json, tempfile, threading, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from S20_WEB_SERVER import Session,make_server
from S19_HUMAN_CLI import NAMES,digest

def scenario(browser,outcome,seed=19001):
    with tempfile.TemporaryDirectory(prefix="ui3-politics-private-") as private:
        session=Session(seed,record_dir=private)
        server=make_server(session,0)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        base=f"http://127.0.0.1:{server.server_port}"
        page=browser.new_page(viewport={"width":1920,"height":1080})
        out=Path("s20-evidence");out.mkdir(exist_ok=True)
        def state():
            with urllib.request.urlopen(base+"/api/state",timeout=5) as response:return json.load(response)
        def wait(old=None):
            for _ in range(700):
                v=state()
                assert v["status"]!="blocked",v["feedback"]
                if v["choice"] and v["choice"]["id"]!=old:return v
                time.sleep(.01)
            raise AssertionError("next legal prompt never appeared")
        voter=None;seen_votes=0
        try:
            page.goto(base);page.get_by_role("button",name="새 게임 시작").click()
            v=wait()
            for step in range(700):
                c=v["choice"];cap=c["caption"];opts=c["options"]
                if v["state"].get("round_settlements"):
                    break
                assert step<680 and c and opts
                page.locator("#tabs").get_by_role("button",name="게임판",exact=True).click()
                if "vote on" in cap:
                    seen_votes+=1
                    if voter is None:voter=c["actor"]
                    page.locator("#tabs").get_by_role("button",name="정치",exact=True).click()
                    expect(page.locator("#board .specialized-card").first).to_be_visible()
                    side="AGAINST" if outcome=="AGAINST" else "FOR"
                    i=opts.index(side)
                    target=page.locator('#board .specialized-card[data-option-index="%s"]'%i)
                    assert target.get_attribute("data-prompt-id")==c["id"]
                    target.click();v=wait(c["id"]);continue
                if "influence votes" in cap:
                    i=opts.index(0)
                    page.locator("#tabs").get_by_role("button",name="정치",exact=True).click()
                    page.locator('#board .specialized-card[data-option-index="%s"]'%i).click()
                    v=wait(c["id"]);continue
                if "additional votes" in cap:
                    amount=1 if c["actor"]==voter and outcome!="TIE_VOID" else 0
                    assert amount in opts
                    i=opts.index(amount)
                    page.locator("#tabs").get_by_role("button",name="정치",exact=True).click()
                    page.locator('#board .specialized-card[data-option-index="%s"]'%i).click()
                    v=wait(c["id"]);continue
                if "industry decision" in cap:
                    assert seen_votes==4
                    assert v["state"]["agenda_result"]==outcome,(outcome,v["state"]["agenda_result"])
                    resolution=next(e for e in session.game.events if e["action"]=="AGENDA_RESOLVE")
                    assert resolution["post_state"]["agenda_result"]==outcome
                    page.locator("#tabs").get_by_role("button",name="정치",exact=True).click()
                    label={"FOR":"FOR 통과","AGAINST":"AGAINST 부결","TIE_VOID":"TIE_VOID 동률 무효"}[outcome]
                    expect(page.locator("#board")).to_contain_text(label)
                    forbidden=("pre_state","post_state","rng","deck","agenda_votes")
                    public=json.dumps(v)
                    assert all(x not in public for x in forbidden)
                    page.screenshot(path=str(out/f"ui3-real-agenda-{outcome}.png"))
                    i=opts.index("pass")
                    page.locator("#tabs").get_by_role("button",name="산업",exact=True).click()
                    page.locator('#board .specialized-card[data-option-index="%s"]'%i).click()
                    v=wait(c["id"]);continue
                if cap.startswith("Draft next") or "public objective" in cap or "choose unclaimed action number" in cap:
                    i=0
                    target=page.locator('#board .setup-card[data-option-index="%s"]'%i)
                    expect(target).to_be_visible()
                    target.click()
                elif "ACTION_BEFORE" in cap:
                    i=next((i for i,o in enumerate(opts) if isinstance(o,str) and o.startswith("place ECON-F ")),0)
                    o=opts[i]
                    assert o.startswith("place "),o
                    aid=o.split()[1]
                    page.locator(".board-categories").get_by_role("button",name="경제",exact=True).click()
                    page.locator('[data-action-id="%s"]'%aid).click()
                elif "ACTION_AFTER" in cap:
                    i=opts.index("finish action")
                    page.locator('#choices button[data-option-index="%s"]'%i).click()
                else:
                    i=0
                    target=page.locator('#choices button[data-option-index="%s"]'%i)
                    for _ in range(10):
                        if target.count():break
                        page.locator(".choice-page button").last.click()
                    expect(target).to_be_visible()
                    target.click()
                v=wait(c["id"])
            else:
                raise AssertionError("no actual ROUND_END")
            rounds=v["state"]["round_settlements"]
            assert len(rounds)==1
            settlement=rounds[0]
            event=next(e for e in session.game.events if e["action"]=="ROUND_END")
            assert settlement["round"]==event["round"]==1
            assert settlement["agenda_result"]==outcome
            assert settlement["U_before"]==event["pre_state"]["U"]
            assert settlement["U_after"]==event["post_state"]["U"]
            assert len([a for a in event["atoms"] if a[1:2]==["UPKEEP"]])==4
            assert any(a[0]=="I_EXPIRE" for a in event["atoms"])
            assert len(settlement["industry"])==4
            assert all(entry["action"]=="INDUSTRY_PASS" for entry in settlement["industry"])
            for n in NAMES:
                before=event["pre_state"]["players"][n]
                after=event["post_state"]["players"][n]
                d=settlement["nations"][n]
                for label,field in (("gold_change","G"),("oil_change","O"),("base_military_change","B"),
                                    ("approval_change","P"),("vp_change","VP")):
                    assert d[label]==after[field]-before[field],(outcome,n,label)
                assert d["next_gold_rate"]==after["rate"]
                assert d["influence_change"]==event["post_state"]["influence"][n]-event["pre_state"]["influence"][n]
                assert d["temp_workers_expired"]==max(0,before["temp"]-after["temp"])
            event_sha_before_ui=digest(session.game.events)
            page.locator("#tabs").get_by_role("button",name="행동 기록",exact=True).click()
            expect(page.locator("#board")).to_contain_text("완료된 라운드 정산")
            page.screenshot(path=str(out/f"ui3-real-round-end-{outcome}.png"))
            assert digest(session.game.events)==event_sha_before_ui
            print("PASS real engine vote and ROUND_END",outcome,seen_votes,
                  "round",event["round"],"step",event["step"],flush=True)
        finally:
            page.close();session.abort("focused political browser test concluded")
            server.shutdown();server.server_close()

if __name__=="__main__":
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch()
        for outcome in ("FOR","AGAINST","TIE_VOID"):
            scenario(browser,outcome)
        browser.close()
