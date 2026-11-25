"""Actual local browser industry prompt exercise with real engine options.

This is a first-round legal path, not a six-round browser completion.
"""
import json
import tempfile
import threading
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from S20_WEB_SERVER import Session, make_server
from S19_HUMAN_CLI import digest

def main():
    out=Path("s20-evidence");out.mkdir(exist_ok=True)
    private=tempfile.TemporaryDirectory(prefix='ui3-private-')
    discarded=False
    setup_kinds=set()
    session=Session(19001,record_dir=private.name,aliases={'N02':'test_n02'})
    server=make_server(session,0)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base="http://127.0.0.1:"+str(server.server_port)
    def state():
        with urllib.request.urlopen(base+"/api/state",timeout=5) as res:
            return json.load(res)
    def wait(old=None):
        for _ in range(700):
            v=state()
            if v["status"]=="blocked":
                raise AssertionError("real engine blocked: "+str(v["feedback"]))
            if v["choice"] is not None and v["choice"]["id"]!=old:
                return v
            time.sleep(.01)
        raise AssertionError("prompt did not advance")
    def assert_layout(page,selector):
        geometry=page.evaluate("""selector => ({
            docWidth:document.documentElement.scrollWidth,
            docHeight:document.documentElement.scrollHeight,
            bodyWidth:document.body.scrollWidth,
            bodyHeight:document.body.scrollHeight,
            viewport:[innerWidth,innerHeight],
            cards:[...document.querySelectorAll(selector)].map(e=>{
              const r=e.getBoundingClientRect();
              return {x:r.x,y:r.y,w:r.width,h:r.height};
            })
        })""",selector)
        assert geometry["viewport"]==[1920,1080]
        assert geometry["docWidth"]<=1921 and geometry["docHeight"]<=1081,geometry
        assert geometry["bodyWidth"]<=1921 and geometry["bodyHeight"]<=1081,geometry
        assert geometry["cards"],selector
        for i,a in enumerate(geometry["cards"]):
            assert a["w"]>30 and a["h"]>24
            assert 0<=a["x"] and 0<=a["y"]
            assert a["x"]+a["w"]<=1921 and a["y"]+a["h"]<=1081,a
            for b in geometry["cards"][i+1:]:
                overlap_x=min(a["x"]+a["w"],b["x"]+b["w"])-max(a["x"],b["x"])
                overlap_y=min(a["y"]+a["h"],b["y"]+b["h"])-max(a["y"],b["y"])
                assert overlap_x<=1 or overlap_y<=1,(a,b)

    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":1920,"height":1080})
        try:
            page.goto(base)
            page.get_by_role("button",name="새 게임 시작").click()
            v=wait()
            for step in range(400):
                c=v["choice"];cap=c["caption"];opts=c["options"]
                assert c and opts and v["status"]=="running"
                expect(page.locator("#choices")).to_have_attribute("data-prompt-id",c["id"])
                if step==0:
                    assert_layout(page,"#board .setup-card")
                    setup=page.locator("#board .setup-card")
                    expect(setup).to_have_count(4)
                    assert sum(x.get_attribute("data-available")=="true" for x in setup.all())==len(opts)
                    page.screenshot(path=str(out/"ui3-setup-nations.png"))
                if "public objective" in cap and not (out/"ui3-setup-objective.png").exists():
                    assert_layout(page,"#board .setup-card")
                    expect(page.locator("#board .setup-card")).to_have_count(8)
                    page.screenshot(path=str(out/"ui3-setup-objective.png"))
                if "choose unclaimed action number" in cap and not (out/"ui3-setup-order.png").exists():
                    assert_layout(page,"#board .setup-card")
                    expect(page.locator("#board .setup-card")).to_have_count(4)
                    page.screenshot(path=str(out/"ui3-setup-order.png"))
                if "industry decision" in cap and c["actor"]!="N02":
                    page.get_by_role("button",name="산업",exact=True).click()
                    page.locator('#board .specialized-card[data-option-index="%s"]'%opts.index("pass")).click()
                    v=wait(c["id"])
                    continue
                if "industry decision" in cap:
                    assert c["actor"]=="N02"
                    assert c["actor"]==session.game.industry_current()
                    assert c["actor_source"]=="ENGINE_INDUSTRY_CURRENT" or c["actor_source"]=="EXPLICIT_NATION_PROMPT"
                    preview=v["state"]["industry_previews"][c["actor"]]
                    short_g=max(0,preview["total_gold_cost"]-preview["gold_owned"])
                    short_o=max(0,preview["oil_cost"]-preview["oil_owned"])
                    assert session.game.p("N02").O==preview["oil_owned"]==0
                    assert any(e["action"]=="DISCARD" and e["player"]=="N02" and e["legality"]
                               and e["legal_boundaries"].startswith("action_after") and e["atoms"][0][0]=="O"
                               and e["post_state"]["players"]["N02"]["O"]==0
                               for e in session.game.events)
                    assert short_o>=1,(preview,opts)
                    assert "develop" not in opts
                    if short_g or short_o:
                        page.get_by_role("button",name="산업",exact=True).click()
                        expect(page.locator("#board")).to_contain_text("총 발전 골드 비용")
                        actor_preview=page.locator("#board .detail-section").filter(has_text="N02 · 현재")
                        expect(actor_preview).to_contain_text(f"원유 부족량 : {short_o}")
                        page.screenshot(path=str(out/"ui3-industry-insufficient.png"))
                    before_snap=digest(session.game.snap())
                    before_events=digest(session.game.events)
                    page.get_by_role("button",name="산업",exact=True).click()
                    assert_layout(page,"#board .specialized-card")
                    buttons=page.locator("#board .specialized-card")
                    assert buttons.count()==len(opts),(opts,buttons.count())
                    indices=sorted(int(x.get_attribute("data-option-index")) for x in buttons.all())
                    assert indices==list(range(len(opts))),indices
                    for i in indices:
                        assert page.locator('#board .specialized-card[data-option-index="%s"]'%i).get_attribute("data-prompt-id")==c["id"]
                    assert digest(session.game.snap())==before_snap
                    assert digest(session.game.events)==before_events
                    page.screenshot(path=str(out/"ui3-industry-real-options.png"))
                    actor=c["actor"]
                    assert actor in session.game.industry_levels
                    start_level=session.game.industry_levels[actor]
                    start_o=session.game.p(actor).O
                    start_g=session.game.p(actor).G
                    start_i=session.game.influence[actor]
                    start_vp=session.game.p(actor).VP
                    start_u=session.game.U
                    price=v['state']['oil_prices'][actor]
                    # Execute actual engine-legal oil purchase first if exposed.
                    assert "purchase oil" in opts,(opts,preview)
                    if "purchase oil" in opts:
                        buy_index=opts.index("purchase oil")
                        page.locator('#board .specialized-card[data-option-index="%s"]'%buy_index).click()
                        quantity=wait(c["id"])
                        assert "industry oil buy" in quantity["choice"]["caption"],quantity["choice"]
                        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",quantity["choice"]["id"])
                        expect(page.locator("#board .specialized-card").first).to_be_visible()
                        assert quantity["choice"]["actor"]==actor
                        assert quantity["choice"]["actor_source"]=="ENGINE_INDUSTRY_CURRENT"
                        assert quantity["choice"]["actor_role"]=="NATION"
                        assert not quantity["choice"]["caption"].startswith(actor)
                        expect(page.locator("#phase")).to_contain_text("결정권자 "+actor)
                        expect(page.locator('[data-nation="%s"]'%actor)).to_have_attribute("data-decider","true")
                        quantity_snap=digest(session.game.snap())
                        quantity_events=digest(session.game.events)
                        page.get_by_role("button",name="거래소",exact=True).click()
                        expect(page.locator("#phase")).to_contain_text("결정권자 "+actor)
                        assert state()==quantity
                        page.reload()
                        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",quantity["choice"]["id"])
                        expect(page.locator('[data-nation="%s"]'%actor)).to_have_attribute("data-decider","true")
                        page.get_by_role("button",name="산업",exact=True).click()
                        assert state()==quantity
                        assert digest(session.game.snap())==quantity_snap
                        assert digest(session.game.events)==quantity_events
                        print("PASS same prefix-free N02 quantity pending after menu and reload",flush=True)
                        assert 1 in quantity["choice"]["options"]
                        one_index=quantity["choice"]["options"].index(1)
                        assert_layout(page,"#board .specialized-card")
                        page.screenshot(path=str(out/"ui3-industry-quantity.png"))
                        page.locator('#board .specialized-card[data-option-index="%s"]'%one_index).click()
                        next_decision=wait(quantity["choice"]["id"])
                        assert session.game.p(actor).O==start_o+1
                        assert session.game.p(actor).G<start_g
                        assert session.record.inputs[-1]["actor"]==actor
                        assert session.record.inputs[-1]["participant_id"]==session.record.participants[actor]["id"]
                        assert session.record.inputs[-1]["choice_elapsed_s"]>=0
                        assert session.record.inputs[-1]["option_index"]==one_index
                        assert session.record.inputs[-1]["prompt_id"]==quantity["choice"]["id"]
                        assert any(e.get("action")=="INDUSTRY_OIL_PURCHASE" for e in session.game.events)
                        print("PASS actual Chromium industry oil buy +1 with original quantity input",flush=True)
                    else:
                        next_decision=v
                    c2=next_decision["choice"]
                    assert "industry decision" in c2["caption"]
                    assert "develop" in c2["options"],("purchase did not cure oil shortage",c2,preview)
                    if "develop" in c2["options"]:
                        dev_index=c2["options"].index("develop")
                        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",c2["id"])
                        expect(page.locator('#board .specialized-card[data-option-index="%s"]'%dev_index)).to_be_visible()
                        page.screenshot(path=str(out/"ui3-industry-develop.png"))
                        page.locator('#board .specialized-card[data-option-index="%s"]'%dev_index).click()
                        after_develop=wait(c2["id"])
                        assert session.game.industry_levels[actor]==start_level+1
                        post=session.game.p(actor)
                        assert post.G==start_g-price-preview["total_gold_cost"],(start_g,post.G,preview)
                        assert post.O==start_o+1-preview["oil_cost"]
                        assert session.game.influence[actor]==start_i-preview["influence_spent"]
                        assert post.VP==start_vp+preview["reward_vp"]
                        assert session.game.U==start_u+3
                        assert any(e["action"]=="INDUSTRY_OIL_PURCHASE" and e["player"]==actor for e in session.game.events)
                        assert "develop" not in opts and "develop" in c2["options"]
                        print("PASS real shortage, legal oil purchase, development and G/O/I/VP/U ledger",flush=True)
                        assert session.record.inputs[-1]["option_index"]==dev_index
                        assert session.record.inputs[-1]["option"]=="develop"
                        assert any(e.get("action")=="INDUSTRY_DEVELOP" and e.get("player")==actor
                                   for e in session.game.events)
                        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",after_develop["choice"]["id"])
                        assert start_level == 0 and after_develop["state"]["industry_levels"][actor] == 1
                        stats = page.locator('[data-nation="%s"] .stats' % actor)
                        for label, value in [("산업",1), ("● 골드",post.G), ("◆ 원유",post.O), ("★ VP",post.VP)]:
                            expect(stats.get_by_text(label+" "+str(value),exact=True)).to_be_visible()
                        page.screenshot(path=str(out/"ui3-industry-developed.png"))
                        print("PASS actual Chromium industry develop event and level transition",flush=True)
                    else:
                        assert "pass" in c2["options"],c2
                        pass_index=c2["options"].index("pass")
                        page.locator('#board .specialized-card[data-option-index="%s"]'%pass_index).click()
                        after_develop=wait(c2["id"])
                        print("PASS actual industry pass when develop not offered",flush=True)
                    assert after_develop["revision"]>next_decision["revision"]
                    assert digest(session.game.events)!=before_events
                    assert setup_kinds=={"nation","objective","order"}
                    print("PASS actual industry original option index, no pre-click engine mutation",
                          before_snap,before_events,flush=True)
                    return
                # Deterministic legal first-choice policy for the first round.
                index=0
                if "industry" in cap and "pass" in opts:
                    index=opts.index("pass")
                if "ACTION_AFTER" in cap and "finish action" in opts:
                    index=opts.index("finish action")
                if "BETWEEN_COMPLETED_ATOMS" in cap and "continue action" in opts:
                    index=opts.index("continue action")
                # Legal targeted O discard on first N02 ACTION_AFTER enables a
                # real industrial shortage without altering any game rule.
                if cap.startswith("N02 ACTION_AFTER") and not discarded and "discard resource" in opts:
                    index=opts.index("discard resource")
                    discarded=True
                if cap=="resource to discard" and "O" in opts and discarded:
                    index=opts.index("O")
                if cap=="discard O" and discarded:
                    index=opts.index(max(opts))
                if "ACTION_BEFORE" in cap:
                    index=next((i for i,o in enumerate(opts) if isinstance(o,str) and o.startswith("place ECON-F :")),index)
                option=opts[index]
                if isinstance(option,str) and option.startswith("place "):
                    action=option.split()[1]
                    area={"ECON":"경제","POL":"정치","MIL":"군사","TECH":"기술","REINFORCE":"증원","NU":"궁극기"}[action.split("-")[0]]
                    page.get_by_role("button",name="게임판",exact=True).click()
                    page.locator(".board-categories").get_by_role("button",name=area,exact=True).click()
                    page.locator('[data-action-id="%s"]'%action).click()
                elif "Draft next nation" in cap or "public objective" in cap or "choose unclaimed action number" in cap:
                    kind=("nation" if "Draft next nation" in cap else
                          "objective" if "public objective" in cap else "order")
                    if kind not in setup_kinds:
                        page.get_by_role("button",name="설정",exact=True).click()
                        fallback=page.locator('#choices button[data-option-index]')
                        expect(fallback).to_have_count(len(opts))
                        assert [int(b.get_attribute("data-option-index")) for b in fallback.all()]==list(range(len(opts)))
                        assert all(b.get_attribute("data-prompt-id")==c["id"] and b.is_enabled() for b in fallback.all())
                        assert state()==v
                        page.get_by_role("button",name="게임판",exact=True).click()
                        setup_kinds.add(kind)
                    card=page.locator('#board .setup-card[data-option-index="%s"]'%index)
                    expect(card).to_be_visible()
                    assert card.get_attribute("data-prompt-id")==c["id"]
                    assert card.is_enabled()
                    available=page.locator('#board .setup-card[data-available="true"]')
                    expect(available).to_have_count(len(opts))
                    for i,option in enumerate(opts):
                        mapped=page.locator(f'#board .setup-card[data-available="true"][data-option-index="{i}"]')
                        expect(mapped.locator("strong")).to_have_text(f"{option} · 선택 가능")
                        expect(mapped).to_have_attribute("data-prompt-id",c["id"])
                        expect(mapped).to_be_enabled()
                    assert all(x.is_disabled() for x in page.locator('#board .setup-card[data-available="false"]').all())
                    card.click()
                else:
                    target=page.locator('#choices button[data-option-index="%s"]'%index)
                    for _ in range(50):
                        if target.count():
                            target.click();break
                        page.locator(".choice-page button").last.click()
                    else:
                        raise AssertionError("missing shared input "+str(index))
                v=wait(c["id"])
            raise AssertionError("did not reach real industry prompt")
        finally:
            page.close();browser.close()
            session.abort("browser focused scenario concluded")
            assert session.record.saved,session.record.save_error
            raw=json.loads(Path(session.record.path).read_text(encoding="utf-8"))
            quantity_inputs=[entry for entry in raw["inputs"] if "industry oil buy" in entry["prompt_caption"]]
            if quantity_inputs:
                assert len(quantity_inputs)>=1
                assert all(e["actor"] in session.record.participants and e["participant_id"] for e in quantity_inputs)
                assert all(e["choice_elapsed_s"]>0 for e in quantity_inputs)
                assert all(e["actor_source"]=="ENGINE_INDUSTRY_CURRENT" for e in quantity_inputs)
                assert all(e["engine_outcome"]=="ENGINE_ACCEPTED" for e in quantity_inputs)
                assert all(e["engine_event_action"]=="INDUSTRY_OIL_PURCHASE" for e in quantity_inputs)
                assert all(e["participant_id"]==raw["participants"][e["actor"]]["id"] for e in quantity_inputs)
                print("PASS actual operator JSON industry quantity attribution",[(e["actor"],e["actor_source"],e["engine_outcome"]) for e in quantity_inputs],flush=True)
            server.shutdown();server.server_close();private.cleanup()

if __name__=="__main__":
    main()
