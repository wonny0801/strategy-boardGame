"""Actual legal browser interaction and fixed-seat geometry; no state injection."""
import json, threading, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from S20_WEB_SERVER import Session, make_server
from S19_HUMAN_CLI import digest
MENUS=["게임판","거래소","군사","기술","정치","산업","국가 정보","행동 기록","규칙 도움말","설정"]
def main():
    out=Path("s20-evidence");out.mkdir(exist_ok=True)
    session=Session(19001);server=make_server(session,0)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url="http://127.0.0.1:"+str(server.server_port)
    def state():
        with urllib.request.urlopen(url+"/api/state",timeout=5) as res:return json.load(res)
    def wait(old=None):
        for _ in range(500):
            v=state()
            assert v["status"]!="blocked",v["feedback"]
            if v["choice"] and v["choice"]["id"]!=old:return v
            time.sleep(.02)
        raise AssertionError("prompt timeout")
    def oracle():
        return digest(session.game.snap()),digest(session.game.events),state()["choice"]["id"]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":1920,"height":1080})
        page.goto(url)
        page.get_by_role("button",name="새 게임 시작").click()
        v=wait()
        def click(v,i):
            c=v["choice"]
            expect(page.locator("#choices")).to_have_attribute("data-prompt-id",c["id"])
            option=c["options"][i]
            if isinstance(option,str) and option.startswith("place "):
                aid=option.split()[1]
                prefix=aid.split("-")[0]
                category={"ECON":"경제","POL":"정치","MIL":"군사","TECH":"기술","REINFORCE":"증원","NU":"궁극기"}[prefix]
                page.locator(".board-categories").get_by_role("button",name=category,exact=True).click()
                page.locator('[data-action-id="%s"]' % aid).click()
            else:
                page.locator('#choices button[data-option-index="%s"]' % i).click()
            return wait(c["id"])
        while not any(str(o).startswith("place ") for o in v["choice"]["options"]):
            v=click(v,0)
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",v["choice"]["id"])
        def geometry():
            dims=page.locator("body").evaluate("(b)=>({w:innerWidth,h:innerHeight,bw:b.scrollWidth,bh:b.scrollHeight,dw:document.documentElement.scrollWidth,dh:document.documentElement.scrollHeight})")
            assert dims==dict(w=1920,h=1080,bw=1920,bh=1080,dw=1920,dh=1080),dims
            boxes={}
            for n in ["N01","N02","N03","N04"]:
                loc=page.locator('[data-nation="'+n+'"]')
                expect(loc).to_be_visible()
                box=loc.bounding_box();assert box and box["x"]>=0 and box["y"]>=0 and box["x"]+box["width"]<=1920 and box["y"]+box["height"]<=1080,box
                assert loc.locator(".stats span").count()==9
                for stat in loc.locator(".stats span").all():
                    rect=stat.bounding_box()
                    assert rect and rect["x"]>=box["x"] and rect["y"]>=box["y"],(n,rect,box)
                    assert rect["x"]+rect["width"]<=box["x"]+box["width"]+1,(n,rect,box)
                    assert rect["y"]+rect["height"]<=box["y"]+box["height"]+1,(n,rect,box)
                boxes[n]=box
            assert boxes["N01"]["x"]<300 and boxes["N02"]["x"]>1500
            assert boxes["N03"]["x"]<300 and boxes["N04"]["x"]>1500
            assert boxes["N01"]["y"]<200 and boxes["N02"]["y"]<200
            assert boxes["N03"]["y"]>700 and boxes["N04"]["y"]>700
            for sel in ["#board","#decision","#tabs","#phase","#prompt","#choices"]:
                expect(page.locator(sel)).to_be_visible()
            return boxes
        boxes=geometry();print("TABLE_GEOMETRY",json.dumps(boxes),flush=True)
        for n in boxes:
            expect(page.locator('[data-nation="%s"] .nation-title'%n)).to_contain_text(n)
            assert page.locator('[data-nation="%s"] .nation-title'%n).inner_text().count(n)==1
        place_indices=[i for i,o in enumerate(v["choice"]["options"]) if isinstance(o,str) and o.startswith("place ")]
        visible_indices=[int(x.get_attribute("data-option-index")) for x in page.locator('#choices button[data-option-index]').all()]
        assert all(i not in visible_indices for i in place_indices)
        assert all(page.locator('[data-action-id="%s"]' % v["choice"]["options"][i].split()[1]).count()==1
                   for i in place_indices if v["choice"]["options"][i].split()[1].startswith("ECON-"))
        page.screenshot(path=str(out/"table-board.png"))
        before=oracle()
        for i,menu in enumerate(MENUS):
            page.get_by_role("button",name=menu,exact=True).click()
            if menu=="거래소":
                expect(page.locator("#board")).to_contain_text("거래소 인수 조건")
                expect(page.locator("#board")).to_contain_text("누적 수수료 U")
            if menu=="군사":
                expect(page.locator("#board")).to_contain_text("유효 군사력")
                expect(page.locator("#board")).to_contain_text("원유 유지비")
            if menu=="기술":
                expect(page.locator("#board")).to_contain_text("기술 단계")
                expect(page.locator("#board")).to_contain_text("TX-01 · 독점 최상위 기술")
                expect(page.locator("#board")).to_contain_text("연구력 R × 20%")
                expect(page.locator("#board")).to_contain_text("미소유")
                assert not any(a["id"]=="TX-01" for tier in v["state"]["public_catalog"]["technology_tiers"] for a in tier["cards"])
            assert oracle()==before
            assert geometry()==boxes
            page.screenshot(path=str(out/("table-menu-%02d.png"%i)))
        for n in boxes:
            page.locator('[data-nation="'+n+'"] button').click()
            expect(page.locator("#detail")).to_be_visible()
            for heading in ("국가 특성 및 공개 목표","궁극기 (국가당 2종)","보유 기술","자원·생산력·정치","군사·원유 유지비","점수 원천"):
                expect(page.locator("#detail")).to_contain_text(heading)
            expect(page.locator("#detail h2")).to_have_text(n+" 공개 정보")
            expect(page.locator("#detail")).to_contain_text("TX-01 독점 기술")
            expect(page.locator("#detail")).to_contain_text("초기 VP")
            expect(page.locator("#detail")).to_contain_text("원장 합산 일치")
            assert page.locator("#detail").inner_text().count(n+" "+n)==0
            assert v["state"]["public_catalog"]["nations"][n]["vp_reconciled"] is True
            page.screenshot(path=str(out/("table-detail-"+n+".png")))
            page.get_by_role("button",name="닫기",exact=True).click()
            assert oracle()==before and geometry()==boxes
        page.get_by_role("button",name="게임판",exact=True).click()
        tile=page.locator('[data-action-id="ECON-GROWTH"]')
        expect(tile).to_be_enabled()
        tile.click();v=wait(v["choice"]["id"])
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",v["choice"]["id"])
        assert v["state"]["occupied"]["ECON-GROWTH"]==session.game.current()
        expect(page.locator("#board button").filter(has_text="ECON-GROWTH")).to_contain_text("점유")
        page.screenshot(path=str(out/"table-occupied.png"))
        print("TABLE_ACTION",json.dumps({"actor":session.game.current(),"snap":digest(session.game.snap()),"events":digest(session.game.events)}),flush=True)
        assert geometry()==boxes
        frozen=oracle()
        for title in ("경제","정치","군사","기술","증원","궁극기"):
            page.locator(".board-categories").get_by_role("button",name=title,exact=True).click()
            tiles=page.locator("#board-groups button")
            assert tiles.count() >= (2 if title in ("증원","궁극기") else 4)
            board_rect=page.locator("#board").bounding_box()
            for tile in tiles.all():
                rect=tile.bounding_box()
                assert rect and board_rect
                assert rect["x"]>=board_rect["x"] and rect["y"]>=board_rect["y"],(title,rect,board_rect)
                assert rect["x"]+rect["width"]<=board_rect["x"]+board_rect["width"]+1,(title,rect,board_rect)
                assert rect["y"]+rect["height"]<=board_rect["y"]+board_rect["height"]+1,(title,rect,board_rect)
            assert oracle()==frozen
        browser.close()
    server.shutdown();server.server_close()
if __name__=="__main__":main()
