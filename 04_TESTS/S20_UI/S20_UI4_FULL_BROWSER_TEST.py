"""Replay independent S19 full-match policies through actual Chromium clicks."""
import argparse
import json
import random
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from S19_HUMAN_CLI import Terminal, NAMES, digest
from S19_INPUT_PATH_TESTS import first_or_matching
from S19_MILITARY_NUMERIC_PATH import NumericMilitaryPolicy, state_ledger
from S20_WEB_SERVER import Session, make_server
from S20_PLAYTEST_RECORDS import SCHEMA


def oracle(mode):
    seed = 18210 if mode == "MILITARY" else 19001
    military = NumericMilitaryPolicy(seed, rotation=0) if mode == "MILITARY" else None
    draft = list(NAMES)
    random.Random(seed).shuffle(draft)
    objectives = dict(zip(NAMES, ("NO-01", "NO-02", "NO-07", "NO-08")))
    trace = []

    def choose(caption, options):
        if military is None:
            value = first_or_matching(caption, options)
            if mode == "TX" and caption.startswith("N04 ACTION_BEFORE"):
                for action in ("NU-07", "TECH-H", "TECH-U", "TECH-M1", "TECH-M2", "TECH-F"):
                    match = next((i for i, option in enumerate(options)
                                  if str(option).startswith(f"place {action} ")), None)
                    if match is not None:
                        value = str(match + 1)
                        break
        elif caption.startswith("Draft next"):
            value = str(options.index(draft[len(trace)]) + 1)
        elif "public objective" in caption:
            value = str(options.index(objectives[caption.split()[0]]) + 1)
        else:
            value = military(caption, options)
        trace.append((caption, list(options), int(value) - 1))
        return value

    if military is not None:
        choose.bind = military.bind
    terminal = Terminal(scripted=choose, output=lambda _: None)
    game = terminal.run(seed=seed)
    assert game.ended == ("NORMAL" if mode == "TX" else mode)
    state_ledger(game)
    historical_events = {
        "NORMAL": "494dad0a9bf35e81feb993c438ae64801670e38cd5ebac10c8b72cf580ac7778",
        "MILITARY": "edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a",
    }
    if mode in historical_events:
        assert digest(game.events) == historical_events[mode]
    if mode == "NORMAL":
        assert (game.r, len(trace), len(game.events)) == (6, 320, 272)
    elif mode == "MILITARY":
        assert (game.r, game.events[-1]["action"], game.events[-1]["player"]) == (5, "MILITARY_AUTO_END", "N03")
        assert len(trace) == 318  # historical 310 excludes draft and objective prompts
    return seed, game, trace


def check_public(value):
    if isinstance(value, dict):
        assert not {"seed", "rng", "deck", "discard_pile", "pre_state", "post_state",
                    "operator_only_seed", "participant_id"}.intersection(value)
        for child in value.values():
            check_public(child)
    elif isinstance(value, list):
        for child in value:
            check_public(child)


def replay(mode, output):
    seed, expected, trace = oracle(mode)
    with tempfile.TemporaryDirectory() as private, sync_playwright() as playwright:
        session = Session(seed, record_dir=private)
        server = make_server(session, 0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = playwright.chromium.launch()
        print("Chromium", browser.version, mode, flush=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        rounds = set()
        tx_captured = False
        prompts = []
        try:
            page.goto(f"http://127.0.0.1:{server.server_port}")
            page.screenshot(path=output / f"{mode}-start.png")
            page.get_by_role("button", name="새 게임 시작").click()
            previous = None
            for sequence, (caption, options, index) in enumerate(trace, 1):
                with session.cv:
                    assert session.cv.wait_for(
                        lambda: session.pending and session.pending["id"] != previous, timeout=10
                    ), (sequence, caption, session.status)
                    view = session.snapshot()
                prompt = view["choice"]
                prompts.append(prompt)
                assert (prompt["caption"], prompt["options"]) == (caption, options), sequence
                expect(page.locator("#choices")).to_have_attribute("data-prompt-id", prompt["id"])
                round_number = view["state"].get("round")
                if round_number and round_number not in rounds and view["state"].get("players"):
                    rounds.add(round_number)
                    check_public(view)
                    expect(page.locator("#tabs button")).to_have_count(10)
                    assert page.locator("#nations [data-nation]").evaluate_all(
                        "(els) => els.length === 4 && els.every((e,i) => { const r=e.getBoundingClientRect(); return ((r.x<960)===(i%2===0)) && ((r.y<540)===(i<2)); })"
                    )
                    assert page.evaluate("document.documentElement.scrollWidth === 1920 && document.documentElement.scrollHeight === 1080")
                    expect(page.locator("#nations [data-nation]")).to_have_count(4)
                    page.get_by_role("button", name="행동 기록", exact=True).click()
                    page.reload()
                    expect(page.locator("#choices")).to_have_attribute("data-prompt-id", prompt["id"])
                    assert session.snapshot() == view
                    page.get_by_role("button", name="행동 기록", exact=True).click()
                    page.screenshot(path=output / f"{mode}-round-{round_number}.png")
                if mode == "TX" and not tx_captured and view["state"].get("public_catalog", {}).get("tx01", {}).get("owner"):
                    assert view["state"]["public_catalog"]["tx01"]["owner"] == "N04"
                    page.get_by_role("button", name="기술", exact=True).click()
                    heading = page.get_by_role("heading", name="TX-01 · 독점 최상위 기술 (일반 단계 카드와 별개)")
                    heading.scroll_into_view_if_needed()
                    expect(heading.locator("..")).to_contain_text("소유국 : N04")
                    page.screenshot(path=output / "TX-claim.png")
                    tx_captured = True
                if mode == "MILITARY" and sequence == len(trace):
                    page.screenshot(path=output / "MILITARY-before-end.png")
                if prompt["actor"]:
                    expect(page.locator("#phase")).to_contain_text("결정권자 " + prompt["actor"])
                settings = page.get_by_role("button", name="설정", exact=True)
                if settings.get_attribute("class") != "active":
                    settings.click()
                button = page.locator(f'#choices button[data-option-index="{index}"]')
                while not button.count():
                    page.locator(".choice-page").get_by_role("button", name="다음").click()
                expect(button).to_have_attribute("data-prompt-id", prompt["id"])
                button.click()
                previous = prompt["id"]
            expect(page.locator("#prompt")).to_contain_text("게임 종료 " + expected.ended)
            final = session.snapshot()["state"]
            check_public(final)
            settlements = [e for e in expected.events if e["action"] == "ROUND_END"]
            assert len(final["round_settlements"]) == len(settlements)
            expect(page.locator(".settlement-entry")).to_have_count(len(settlements))
            fields = dict(G="gold_change", O="oil_change", B="base_military_change",
                          P="approval_change", VP="vp_change")
            for event, summary in zip(settlements, final["round_settlements"]):
                assert (summary["round"], summary["step"]) == (event["round"], event["step"])
                before, after = event["pre_state"], event["post_state"]
                assert (summary["U_before"], summary["U_after"]) == (before["U"], after["U"])
                atom_names = {"U_PAID_MARKET_OWNER", "U_PAID", "U_DESTROY_TIE", "U_CARRIED", "I_EXPIRE"}
                assert summary["atoms"] == [a for a in event["atoms"] if len(a) >= 2
                    and (a[0] in atom_names or (a[0] in NAMES and a[1] in {"UPKEEP", "RIOT", "CAUTION"}))]
                round_events = [e for e in expected.events if e["round"] == event["round"]]
                assert [(a["nation"], a["action"]) for a in summary["industry"]] == [
                    (e["player"], e["action"]) for e in round_events
                    if e["action"] in {"INDUSTRY_DEVELOP", "INDUSTRY_PASS"}]
                agenda = next(e for e in round_events if e["action"] == "AGENDA_RESOLVE")
                assert summary["agenda_result"] == agenda["post_state"]["agenda_result"]
                for nation, projected in summary["nations"].items():
                    old, new = before["players"][nation], after["players"][nation]
                    for field, label in fields.items():
                        assert projected[label] == new[field] - old[field]
                    assert projected["next_gold_rate"] == new["rate"]
                    assert projected["influence_change"] == after["influence"][nation] - before["influence"][nation]
                    assert projected["temp_workers_expired"] == max(0, old["temp"] - new["temp"])
                print("ROUND_END", summary["round"], "atoms", [a[:2] for a in summary["atoms"]],
                      "industry", [a["action"] for a in summary["industry"]],
                      "U creation", len(summary["U_created_events"]),
                      "temporary worker expiration", len(summary["temp_expire_events"]), flush=True)
            assert final["terminal_outcome"]["source_event_step"] == expected.events[-1]["step"]
            if expected.ended == "NORMAL":
                result=final["terminal_outcome"]
                assert result["status"]=="CONFIRMED" and result["rule_id"].startswith("DEC-057")
                independent=sorted(NAMES,key=lambda n:(-expected.p(n).VP,expected.p(n).initial_vp,-expected.p(n).action_order))
                assert [x["nation"] for x in result["ranking"]]==independent
                assert result["winner"]==independent[0]
                if mode=="NORMAL":assert independent==["N02","N03","N04","N01"]
                for nation in NAMES:
                    catalog = final["public_catalog"]["nations"][nation]
                    assert catalog["vp_reconciled"]
                    assert catalog["initial_vp"] + catalog["vp_event_sum"] == expected.p(nation).VP
                    assert catalog["vp_breakdown"] == expected.p(nation).final_breakdown
                if mode == "TX":
                    claims = [(e, atom) for e in expected.events for atom in e["atoms"]
                              if atom[0] == "TX-01_CLAIM"]
                    assert tx_captured and len(claims) == 1 and claims[0][1][1] == "N04"
                    assert claims[0][0]["post_state"]["players"]["N04"]["R"] >= 320
                    awards = {atom[0]: atom[2] for atom in expected.events[-1]["atoms"] if atom[1] == "TX"}
                    assert awards == {n: expected.p(n).R // 5 if n == "N04" else 0 for n in NAMES}
                    print("TX", claims[0][0]["step"], awards, flush=True)
            else:
                assert final["terminal_outcome"]["winner"] == "N03"
                expect(page.get_by_role("heading", name="군사 즉시 승리 · N03")).to_be_visible()
            assert session.record.saved
            raw = json.loads(Path(session.record.path).read_bytes())
            assert raw["schema_version"] == SCHEMA and raw["game_id"] == session.record.id
            assert raw["input_mode"] == "browser_unverified"
            assert raw["actual_human_participants"] == "NOT VERIFIED"
            for item, prompt in zip(raw["inputs"], prompts):
                assert item["prompt_id"] == prompt["id"] and item["actor"] == prompt["actor"]
                assert item["participant_id"] == raw["participants"].get(prompt["actor"], {}).get("id")
            assert raw["game_state"] == json.loads(json.dumps(expected.snap()))
            assert raw["events"] == json.loads(json.dumps(expected.events))
            assert raw["state_sha256"] == digest(expected.snap())
            assert raw["event_sha256"] == digest(expected.events)
            assert raw["outcome"] == expected.ended and raw["record_completeness"] == "FULL_END"
            assert raw["official_result"]==(final["terminal_outcome"] if expected.ended=="NORMAL" else None)
            assert [(i["prompt_caption"], i["option_index"]) for i in raw["inputs"]] == [
                (caption, index) for caption, _, index in trace
            ]
            assert [i["sequence"] for i in raw["inputs"]] == list(range(1, len(trace) + 1))
            assert all(i["input_receipt"] for i in raw["inputs"])
            assert page.locator("#choices button[data-option-index]").count() == 0
            assert not session.abort()
            assert len(list(Path(private).glob("*.json"))) == 1
            page.get_by_role("button",name="행동 기록",exact=True).click()
            if expected.ended=="NORMAL":
                expect(page.locator("#board")).to_contain_text("공식 승자 "+final["terminal_outcome"]["winner"])
                expire=next(a[1] for a in final["round_settlements"][-1]["atoms"] if a[0]=="I_EXPIRE")
                expect(page.locator("#board")).to_contain_text("I_EXPIRE · "+" / ".join(f"{n}: {expire[n]}" for n in NAMES))
                assert "[object Object]" not in page.locator("#board").inner_text()
            page.screenshot(path=output / f"{mode}-result.png")
            if expected.ended == "NORMAL":
                label = f"N04 · 최종 VP {expected.p('N04').VP}"
                heading = page.get_by_role("heading", name=label, exact=False)
                heading.scroll_into_view_if_needed()
                section = heading.locator("..")
                expect(section).to_contain_text("점수 원장 대조")
                expect(page.locator("#board")).to_contain_text("공식 승자 "+final["terminal_outcome"]["winner"])
                if mode == "TX":
                    expect(section).to_contain_text('"TX":101')
                page.screenshot(path=output / f"{mode}-score.png")
            print(json.dumps(dict(mode=mode, seed=seed, inputs=len(trace), events=len(expected.events),
                                  state_sha256=raw["state_sha256"], event_sha256=raw["event_sha256"])))
        finally:
            browser.close()
            session.abort()
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["NORMAL", "MILITARY", "TX"])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    replay(args.mode, args.output)
