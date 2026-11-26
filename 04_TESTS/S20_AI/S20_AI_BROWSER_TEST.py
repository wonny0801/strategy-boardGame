"""Actual Chromium and original-engine tests. Browser inputs use test provenance."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from unittest.mock import patch

from PIL import Image
from playwright.sync_api import expect, sync_playwright

from S19_HUMAN_CLI import Terminal, digest
from S20_AI_POLICY_BRIDGE import BrowserPolicy
from S20_AI_INTEGRATION_TEST import get_prompt, human_index
from S20_UI4_FULL_BROWSER_TEST import oracle
from S20_WEB_SERVER import Session, make_server


def capture(page, output, name):
    assert page.evaluate("document.documentElement.scrollWidth === 1920 && document.documentElement.scrollHeight === 1080")
    panels = page.locator("#nations [data-nation]")
    if panels.count():
        assert panels.evaluate_all("""els => els.length === 4 && els.every((e,i) => {
            const r=e.getBoundingClientRect();
            return r.width > 0 && r.height > 0 && ((r.x<960)===(i%2===0)) &&
                ((r.y<540)===(i<2)) && r.right<=1920 && r.bottom<=1080 &&
                els.slice(i+1).every(other => {
                    const a=other.getBoundingClientRect();
                    return a.x>=r.right || a.right<=r.x || a.y>=r.bottom || a.bottom<=r.y;
                });
        })""")
    destination = output / (name + ".png")
    record_value = page.locator("#board p").filter(
        has=page.locator("strong", has_text="운영 기록 ID")).locator("span")
    page.screenshot(path=destination, mask=[record_value], mask_color="#1e2c3d")
    with Image.open(destination) as image:
        image.load()
        assert image.size == (1920, 1080)
    from hashlib import sha256
    print("PNG", destination.name, "1920x1080", sha256(destination.read_bytes()).hexdigest())


def normal(page, session, output):
    original = BrowserPolicy.propose
    first_ai = Event()
    release = Event()

    def allow_visible_status(policy, observation):
        if not first_ai.is_set():
            first_ai.set()
            release.wait(2.5)
        return original(policy, observation)

    capture(page, output, "AI-menu")
    ai_start = page.get_by_role("button", name="AI 대전 시작", exact=True)
    expect(ai_start).to_be_disabled()
    page.get_by_role("button", name="N01", exact=True).click()
    expect(page.get_by_role("button", name="N01", exact=True)).to_have_attribute("aria-pressed", "true")
    capture(page, output, "AI-country")
    with patch.object(BrowserPolicy, "propose", allow_visible_status):
        ai_start.click()
        assert first_ai.wait(3)
        try:
            expect(page.locator("#prompt")).to_contain_text("AI 선택 중", timeout=2000)
            expect(page.locator("button[data-option-index]")).to_have_count(0)
            capture(page, output, "AI-progress")
        finally:
            release.set()

    previous = None
    reloaded = False
    human_count = 0
    for _ in range(160):
        prompt = get_prompt(session, previous)
        if not prompt:
            break
        assert prompt["actor"] == "N01"
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id", prompt["id"])
        index = human_index(prompt)
        if prompt["kind"] == "OBJECTIVE":
            button = page.locator(f'#board button[data-option-index="{index}"]')
            capture(page, output, "AI-objective")
        else:
            if not reloaded and prompt["kind"] == "ACTION_BEFORE":
                page.get_by_role("button", name="정치", exact=True).click()
                page.reload()
                expect(page.locator("#choices")).to_have_attribute("data-prompt-id", prompt["id"])
                expect(page.locator("#tabs button")).to_have_count(10)
                expect(page.locator("#nations article")).to_have_count(4)
                expect(page.locator("#board")).to_contain_text("시작")
                capture(page, output, "AI-reloaded-action")
                reloaded = True
            settings = page.get_by_role("button", name="설정", exact=True)
            if settings.get_attribute("class") != "active":
                settings.click()
            button = page.locator(f'#choices button[data-option-index="{index}"]')
            while not button.count():
                next_page = page.locator(".choice-page").get_by_role("button", name="다음")
                assert next_page.is_enabled(), index
                next_page.click()
        expect(button).to_be_visible()
        expect(button).to_be_in_viewport()
        button.click()
        previous = prompt["id"]
        human_count += 1
    else:
        raise AssertionError("Human input count exceeded")
    expect(page.locator("#prompt")).to_contain_text("게임 종료 NORMAL")
    expect(page.get_by_role("heading", name="정상 6라운드 경기 종료")).to_be_visible()
    assert reloaded
    capture(page, output, "AI-normal")
    record = json.loads(Path(session.record.path).read_text())
    assert record["outcome"] == "NORMAL"
    assert sum(e["action"] == "FINAL_6R" for e in record["events"]) == 1
    receipts = [i for i in record["inputs"] if i["input_receipt"]]
    assert len(receipts) == human_count and all(i["input_source"] == "TEST_AUTOMATION" for i in receipts)
    assert (record["state_sha256"], record["event_sha256"], record["ai_decision_sha256"]) == (
        "751d49ec61726d25cb903e7f4e68154c95af30ef8d4af1d25b6e27223bd42ccb",
        "ee601a3c47d9ca236d8fa6a926210d80d2aedc07910e39f149c29f80600a08b9",
        "9470f1d0ed9c5295d92c28cd3768e30c28df6ce1643538b35e2d6e8ddc28344e",
    )
    print("NORMAL", human_count, len(record["inputs"]), record["state_sha256"],
          record["event_sha256"], record["ai_decision_sha256"])


class StopBeforeFinalInput(Exception):
    pass


def military_fixture():
    seed, expected, trace = oracle("MILITARY")

    def scripted(caption, options):
        i = scripted.index
        assert trace[i][:2] == (caption, list(options))
        if i == len(trace)-2:
            raise StopBeforeFinalInput
        scripted.index += 1
        return str(trace[i][2]+1)

    scripted.index = 0

    def bind(game):
        scripted.game = game

    scripted.bind = bind
    try:
        Terminal(scripted=scripted, output=lambda _: None).run(seed)
    except StopBeforeFinalInput:
        pass
    assert scripted.game.current() == "N03"
    assert scripted.game.ended is None
    assert trace[-2][1][trace[-2][2]].startswith("place MIL-M-B1")
    return scripted.game, expected


def military(page, session, output):
    game, expected = military_fixture()
    finished_engine = Event()
    release_engine = Event()

    def play(terminal):
        terminal.actions(game)
        assert game.ended == "MILITARY"
        finished_engine.set()
        assert release_engine.wait(8)
        return game

    # Legally replayed prefix plus one real mixed-policy engine action.
    # Stop races with reporting after the engine terminal event already exists.
    with patch.object(session, "play", play):
        assert session.start(["N01"])
        try:
            assert finished_engine.wait(8)
            stopper = Thread(target=session.abort, daemon=True)
            stopper.start()
            with session.cv:
                assert session.cv.wait_for(lambda: session.status == "stopping", 5)
            release_engine.set()
            stopper.join(8)
            assert not stopper.is_alive()
        finally:
            release_engine.set()
    expect(page.locator("#prompt")).to_contain_text("게임 종료 MILITARY")
    expect(page.get_by_role("heading", name="군사 즉시 종료")).to_be_visible()
    capture(page, output, "AI-military")
    record = json.loads(Path(session.record.path).read_text())
    assert record["outcome"] == "MILITARY"
    assert [e["kind"] for e in record["errors"]] == ["OPERATOR_ABORT"]
    assert record["checkpoint_kind"] == "TERMINAL_ENGINE_BOUNDARY"
    assert record["state_sha256"] == digest(expected.snap())
    assert record["event_sha256"] == digest(expected.events)
    assert record["events"][-1]["action"] == "MILITARY_AUTO_END"
    assert record["events"][-1]["player"] == "N03"
    assert not any(e["action"] == "FINAL_6R" for e in record["events"])
    proposal, continuation = record["inputs"]
    assert continuation["kind"] == "ATOMIC" and continuation["parent_sequence"] == proposal["sequence"]
    assert proposal["input_source"] == "AI_POLICY"
    assert proposal["decision_owner"] == "N03" and proposal["option"].startswith("place MIL-M-B1")
    print("MILITARY replay prefix plus real final AI proposal", record["state_sha256"], record["event_sha256"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=("normal", "military"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as private, sync_playwright() as playwright:
        session = Session(19001 if args.case == "normal" else 18210, record_dir=private)
        server = make_server(session, 0, test_automation=True)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        browser = playwright.chromium.launch()
        print("Chromium", browser.version, args.case)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        try:
            page.goto(f"http://127.0.0.1:{server.server_port}")
            expect(page.get_by_role("button", name="새 게임 시작")).to_be_visible()
            (normal if args.case == "normal" else military)(page, session, args.output)
        finally:
            session.abort()
            browser.close()
            server.shutdown()
            server.server_close()
            thread.join(5)


if __name__ == "__main__":
    main()
