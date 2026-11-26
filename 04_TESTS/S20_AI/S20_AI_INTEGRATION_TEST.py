"""Mixed-controller tests on the original engine. Human roles are automated."""
from collections import Counter
from dataclasses import FrozenInstanceError, fields
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from unittest.mock import patch
import json
import unittest

import S20_WEB_SERVER as web
from S19_HUMAN_CLI import NAMES, S19HumanGame, digest
from S19_R1_LIVE_CHOICE_BOUNDARIES import Scenario, new_game, one_round
from S20_AI_CONTROLLERS import ChoiceProposal, DecisionContext, mixed_setup
from S20_AI_POLICY_BRIDGE import BrowserPolicy, observe


def get_prompt(session, previous=None, *, human_only=True):
    with session.cv:
        ready = session.cv.wait_for(
            lambda: session.status in ("ended", "aborted", "blocked")
            or (session.pending and session.pending["id"] != previous and
                (not human_only or session.pending["controller"] == "HUMAN")), timeout=15)
        assert ready, session.status
        return session.snapshot()["choice"]


def human_index(prompt):
    prefixes = ("place ECON-F", "finish action", "continue action", "pass")
    return next((i for i, option in enumerate(prompt["options"])
                 if str(option).startswith(prefixes)), 0)


def drive(session):
    previous = None
    for _ in range(500):
        prompt = get_prompt(session, previous)
        if prompt is None:
            break
        previous = prompt["id"]
        assert session.choose(dict(prompt, index=human_index(prompt)), automation=True) == 200
    else:
        raise AssertionError("Human prompt bound exceeded")
    session.worker.join(5)
    assert not session.worker.is_alive()
    assert session.record.saved
    return json.loads(Path(session.record.path).read_text())


def post(server, path, body, token):
    client = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
    try:
        client.request("POST", path, json.dumps(body), {"X-Session-Token": token})
        response = client.getresponse()
        response.read()
        return response.status
    finally:
        client.close()


class MixedIntegration(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def session(self, seed=19001):
        session = web.Session(seed, record_dir=self.folder)
        self.addCleanup(session.abort)
        return session

    def test_real_normal_replay(self):
        logs = []
        for replay in range(2):
            session = self.session()
            original = session.play

            def stop_after_normal(terminal):
                game = original(terminal)
                self.assertEqual(game.ended, "NORMAL")
                self.assertTrue(session.abort())
                return game

            with patch.object(session, "play", stop_after_normal if replay else original):
                self.assertTrue(session.start(["N01"]))
                record = drive(session)
            self.assertEqual((record["schema_version"], record["outcome"], record["game_state"]["round"]),
                             ("s20-ai-record-v1", "NORMAL", 6))
            events = {e["step"]: e for e in record["events"]}
            actions = Counter(e["action"] for e in events.values())
            self.assertEqual(actions["FINAL_6R"], 1)
            self.assertEqual(actions["ROUND_END"], 6)
            self.assertEqual(digest(record["game_state"]), record["state_sha256"])
            self.assertEqual(digest(record["events"]), record["event_sha256"])
            inputs = {i["sequence"]: i for i in record["inputs"]}
            ai = [i for i in inputs.values() if i["input_source"] == "AI_POLICY"]
            human = [i for i in inputs.values() if i["input_source"] == "TEST_AUTOMATION"]
            self.assertEqual({i["decision_owner"] for i in human}, {"N01"})
            self.assertEqual({i["policy_id"] for i in ai}, {"politics", "military", "research"})
            for i in ai:
                self.assertFalse(i["input_receipt"])
                self.assertIsNone(i["human_ui_elapsed_s"])
                self.assertGreaterEqual(i["ai_policy_elapsed_s"], 0)
                if i["kind"] == "TECH_LIVE":
                    self.assertIn(["CLAIM", i["option"].split()[0]], events[i["engine_event_step"]]["atoms"])
                if i["kind"] in ("OIL_QUANTITY", "VOTE_BASE", "VOTE_EXTRA"):
                    parent = inputs[i["parent_sequence"]]
                    self.assertEqual(parent["decision_owner"], i["decision_owner"])
                    if i["kind"] == "OIL_QUANTITY":
                        self.assertEqual(parent["planned_quantity"], i["option"])
                    else:
                        self.assertEqual(parent["kind"], "VOTE_SIDE")
            self.assertEqual(record["errors"], [])
            used = {i["policy_id"]: {i2["option"].split()[1] for i2 in ai
                    if i2["policy_id"] == i["policy_id"] and str(i2["option"]).startswith("place ")}
                    for i in ai}
            self.assertIn("POL-U", used["politics"])
            self.assertIn("MIL-H-S", used["military"])
            self.assertTrue(any(a.startswith("TECH-") for a in used["research"]))
            print("NORMAL", len(inputs), len(events), len(ai), Counter(i["kind"] for i in ai),
                  record["state_sha256"], record["event_sha256"], record["ai_decision_sha256"])
            logs.append(tuple(record[k] for k in ("state_sha256", "event_sha256", "ai_decision_sha256")))
        self.assertEqual(logs[0], logs[1])

    def test_each_nation_draft_and_2h2ai(self):
        positions = set()
        for seed, nation in zip(range(19000, 19004), NAMES):
            with self.subTest(nation=nation):
                session = self.session(seed)
                session.start([nation])
                p = get_prompt(session)
                self.assertEqual((p["actor"], p["kind"]), (nation, "OBJECTIVE"))
                view = session.snapshot()["match"]
                self.assertEqual(set(view["draft"]), set(NAMES))
                positions.add(view["draft"].index(nation))
                self.assertEqual([n for n in NAMES if view["controllers"][n] == "HUMAN"], [nation])
                ai_seeds = {c.policy_seed for c in session.controllers.values() if c.policy_seed}
                self.assertEqual(len(ai_seeds | {seed, session.record.mixed_setup["operator_only_draft_seed"]}), 5)
                index = len(p["options"])-1
                self.assertEqual(p["options"][index], "NO-%02d" % (int(nation[-1])+4))
                self.assertEqual(session.choose(dict(p, index=index), automation=True), 200)
                order_prompt = get_prompt(session, p["id"])
                self.assertEqual((order_prompt["actor"], order_prompt["kind"]), (nation, "ORDER"))
                expected_rng = S19HumanGame(seed=seed, draft=view["draft"],
                                            objectives=session.objectives).rng.getstate()
                self.assertEqual(session.game.rng.getstate(), expected_rng)
                for i, n in enumerate(view["draft"]):
                    goal = session.game.p(n).objective
                    self.assertEqual(session.game.p(n).initial_vp, (10 if int(goal[-2:]) <= 4 else 0)+2*i)
                goals = [g for g in session.objectives.values() if int(g[-2:]) <= 4]
                self.assertEqual(len(goals), len(set(goals)))
                session.abort()
        self.assertGreater(len(positions), 1)
        session = self.session()
        for invalid in ([], ["N02", "N02"], ["N05"], list(NAMES[:3]), [{}]):
            with self.assertRaises(ValueError):
                session.start(invalid)
        session.start(["N02", "N04"])
        record = drive(session)
        self.assertEqual((record["match"]["mode"], record["outcome"]), ("LOCAL_2H2AI", "NORMAL"))
        human = {i["decision_owner"]: i["participant_id"] for i in record["inputs"]
                 if i["input_source"] == "TEST_AUTOMATION"}
        self.assertEqual(set(human), {"N02", "N04"})
        self.assertEqual(len(set(human.values())), 2)
        print("LOCAL_2H2AI", len(record["inputs"]), len(record["events"]),
              record["state_sha256"], record["event_sha256"])

    def test_http_ownership_and_late_result(self):
        session = self.session()
        entered, release, exited = Event(), Event(), Event()
        original = BrowserPolicy.propose

        def delayed(policy, observation):
            entered.set()
            release.wait(5)
            try:
                return original(policy, observation)
            finally:
                exited.set()

        _, order, _ = mixed_setup(session.seed, ["N01"], session.record.participants)
        human = next(n for n in NAMES if n != order[0])
        server = web.make_server(session, 0)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with patch.object(BrowserPolicy, "propose", delayed):
                self.assertEqual(post(server, "/api/start", {"mode": "SINGLE_PLAYER", "nation": human},
                                      session.token), 200)
                self.assertTrue(entered.wait(5))
                p = session.snapshot()["choice"]
                self.assertEqual(p["controller"], "AI")
                pending = session.pending
                correct = session.controllers[p["actor"]]
                wrong = next(c for c in session.controllers.values()
                             if c.controller_type == "AI" and c != correct)
                proposal = ChoiceProposal(0, correct.policy_id, correct.policy_version, "OBJECTIVE")
                self.assertFalse(session._accept_policy(pending, wrong, proposal, None, 0))
                forged = dict(p, index=0, controller="HUMAN", source="AI_POLICY", owner=human)
                self.assertEqual(post(server, "/api/choice", forged, session.token), 409)
                self.assertTrue(session.abort())
                self.assertFalse(session._accept_policy(pending, correct, proposal, None, 0))
                release.set()
                self.assertTrue(exited.wait(5))
                self.assertEqual((session.status, session.record.inputs), ("aborted", []))
        finally:
            release.set()
            server.shutdown()
            server.server_close()
            thread.join(5)

        session = self.session()
        session.start([order[0]])
        p = get_prompt(session)
        fake = ChoiceProposal(0, "research", "wrong", "fake")
        self.assertFalse(session._accept_policy(session.pending, session.controllers[p["actor"]], fake, None, 0))
        for field in ("generation", "revision"):
            self.assertEqual(session.choose(dict(dict(p, index=0), **{field: -1})), 409)
        self.assertEqual(session.choose(dict(p, index=True)), 400)
        self.assertEqual(session.choose(dict(p, index=0), automation=True), 200)
        self.assertEqual(session.choose(dict(p, index=0), automation=True), 409)

    def test_policy_faults(self):
        _, order, _ = mixed_setup(19001, ["N01"], self.session().record.participants)
        human = next(n for n in NAMES if n != order[0])

        def failure(*_):
            raise RuntimeError("private failure text")

        release = Event()
        self.addCleanup(release.set)
        for propose, reason in (
            (failure, "AI policy returned no valid proposal"),
            (lambda *_: ChoiceProposal(-1, "forged", "stale", "fake"),
             "AI policy returned no valid proposal"),
            (lambda *_: release.wait(3), "AI decision timed out"),
        ):
            with self.subTest(reason=reason), patch.object(BrowserPolicy, "propose", propose), \
                    patch.object(web, "AI_TIMEOUT_SECONDS", .15):
                session = self.session()
                session.start([human])
                session.worker.join(3)
                self.assertFalse(session.worker.is_alive())
                self.assertEqual((session.status, session.record.inputs), ("blocked", []))
                record = json.loads(Path(session.record.path).read_text())
                self.assertEqual(record["reason"], reason)
        release.set()

    def test_ag04_resume_with_distinct_deciders(self):
        scenario = Scenario("AG04")
        terminal, game, _ = new_game(19341, scenario)
        one_round(terminal, game)
        one_round(terminal, game, with_agenda=False)
        game._s19_pause_stage = "card"
        session = self.session(19341)

        def play(mixed):
            game._human_decision_provider = mixed.live_tech_choice
            mixed.agenda(game)
            self.assertEqual(game.phase, "industry")
            self.assertTrue(session.abort())
            return game

        with patch.object(session, "play", play):
            session.start(["N01", "N02"])
            previous = None
            while (p := get_prompt(session, previous)):
                self.assertIn(p["actor"], ("N01", "N02"))
                index = len(p["options"])-1 if p["kind"] == "VOTE_BASE" else 0
                self.assertEqual(session.choose(dict(p, index=index), automation=True), 200)
                previous = p["id"]
            session.worker.join(5)
        record = json.loads(Path(session.record.path).read_text())
        self.assertEqual(record["outcome"], "ABORTED")
        r2 = [e for e in record["events"] if e["round"] == 2]
        self.assertEqual(sum(e["action"] == "AGENDA_VOTE" for e in r2), 4)
        self.assertEqual(sum(e["action"] == "AG04_RESEARCH_SIMULTANEOUS" for e in r2), 1)
        self.assertEqual(sum(e["action"] == "AGENDA_RESOLVE" for e in r2), 1)
        resume, = [i for i in record["inputs"] if i["kind"] == "AGENDA_RESUME"]
        children = [i for i in record["inputs"] if i["kind"] == "TECH_LIVE"]
        self.assertEqual({i["decision_owner"] for i in children}, {"N01", "N03"})
        self.assertEqual({i["input_source"] for i in children}, {"AI_POLICY", "TEST_AUTOMATION"})
        self.assertTrue(any(i["decision_owner"] != i["engine_actor"] for i in children))
        for child in children:
            self.assertEqual(child["parent_sequence"], resume["sequence"])
            self.assertEqual(child["engine_event_actor"], child["decision_owner"])
            self.assertEqual(child["engine_event_action"], "AG04_TECH_CARD")
        self.assertNotEqual(children[0]["option"].split()[0], children[1]["option"].split()[0])
        print("AG04 legal focused resume", [i["decision_owner"] for i in children], record["event_sha256"])

    def test_legal_parent_resume_and_discard_owner(self):
        _, game, _ = new_game(19331, Scenario("OIL"))
        game.start_round(order_choices=dict(zip(NAMES, (1, 2, 3, 4))))
        session = self.session(19331)
        interrupted = False

        def play(mixed):
            nonlocal interrupted
            original_hook = mixed.atomic_boundary
            original_post = mixed.post_action

            def interrupt_after_purchase(game, n, position):
                nonlocal interrupted
                original_hook(game, n, position)
                if not interrupted:
                    interrupted = True
                    raise EOFError("test interruption after legal child")

            def stop_after_post(game, n):
                original_post(game, n)
                session.abort()

            mixed.atomic_boundary = interrupt_after_purchase
            mixed.post_action = stop_after_post
            try:
                mixed.actions(game)
            except web.OperatorAbort:
                return game
            return game

        steps = [
            ("ACTION_BEFORE", "place ECON-H-CASH"),
            ("ATOMIC", "purchase oil"),
            ("OIL_QUANTITY", 1),
            ("ATOMIC", "continue action"),
            ("PLACE_RESUME", "resume interrupted parent action"),
            ("ATOMIC", "continue action"),
            ("ACTION_AFTER", "discard resource"),
            ("DISCARD_RESOURCE", "O"),
            ("DISCARD_QUANTITY", 1),
            ("ACTION_AFTER", "finish action"),
        ]
        with patch.object(session, "play", play):
            session.start(["N01"])
            previous = None
            for kind, option in steps:
                p = get_prompt(session, previous)
                self.assertEqual((p["actor"], p["kind"]), ("N01", kind))
                if kind == "ACTION_BEFORE":
                    index = next(i for i, o in enumerate(p["options"]) if o.startswith(option))
                else:
                    index = p["options"].index(option)
                self.assertEqual(session.choose(dict(p, index=index), automation=True), 200)
                previous = p["id"]
            session.worker.join(5)
        self.assertTrue(interrupted)
        record = json.loads(Path(session.record.path).read_text())
        self.assertEqual(record["outcome"], "ABORTED")
        entries = record["inputs"]
        self.assertEqual(entries[4]["parent_sequence"], entries[0]["sequence"])
        self.assertEqual(entries[5]["parent_sequence"], entries[4]["sequence"])
        self.assertEqual(entries[2]["engine_event_action"], "PURCHASE_OIL")
        self.assertTrue(entries[8]["engine_event_action"].startswith("DISCARD"))
        self.assertEqual(sum(e["action"] == "ECON-H-CASH" for e in record["events"]), 1)
        self.assertEqual(sum(e["action"] == "PURCHASE_OIL" for e in record["events"]), 1)
        print("Legal atomic oil, parent resume and discard", record["event_sha256"])

    def test_oil_purchase_then_develop(self):
        scenario = Scenario("OIL")
        scenario.rejected_wrong_actor = True
        terminal, game, _ = new_game(19331, scenario)
        one_round(terminal, game, with_agenda=False)
        terminal.agenda(game)
        # Synthetic resource deficit at a genuine industry boundary.
        game.p("N01").O = 0
        game.p("N01").G = 150
        session = self.session(19331)

        def play(mixed):
            mixed.industry(game)
            self.assertTrue(session.abort())
            return game

        with patch.object(session, "play", play):
            session.start(["N04"])
            record = drive(session)
        n01 = [i for i in record["inputs"] if i["decision_owner"] == "N01"]
        self.assertEqual([i["option"] for i in n01], ["purchase oil", 1, "develop"])
        self.assertEqual(n01[1]["parent_sequence"], n01[0]["sequence"])
        self.assertEqual(n01[1]["engine_event_action"], "INDUSTRY_OIL_PURCHASE")
        self.assertEqual(n01[2]["engine_event_action"], "INDUSTRY_DEVELOP")
        print("Synthetic industry deficit", record["event_sha256"])

    def test_repeat_engine_rejection_stops(self):
        session = self.session()
        original = S19HumanGame.place

        def reject_ai(game, n, *args, **kwargs):
            return False if n != "N01" else original(game, n, *args, **kwargs)

        with patch.object(S19HumanGame, "place", reject_ai):
            session.start(["N01"])
            record = drive(session)
        self.assertEqual(record["outcome"], "BLOCKED")
        self.assertEqual(record["reason"], "Engine repeatedly rejected AI inputs")
        rejected = [i for i in record["inputs"] if i["engine_outcome"] == "ENGINE_REJECTED"]
        self.assertEqual(len(rejected), 2)
        self.assertTrue(all(i["input_source"] == "AI_POLICY" for i in rejected))
        self.assertEqual(record["checkpoint_kind"], "COMPLETED_ENGINE_SUBMIT_BOUNDARY")

    def test_detached_allowlist(self):
        game = S19HumanGame(seed=19341)
        before = digest(game.snap()), digest(game.events), game.rng.getstate()
        context = DecisionContext("N01", "ORDER", None)
        observation = observe(game, context, [1, 2, 3, 4])
        self.assertEqual(set(field.name for field in fields(observation)), {
            "context", "options", "round", "own", "rivals", "occupied", "tech_owners",
            "tx_owner", "market_owner", "industry_level", "influence", "upkeep", "price",
            "industry_cost", "industry_oil", "industry_discount", "ready_approvals", "military_ready",
            "military_finishes",
        })
        self.assertTrue(all(set(dict(v)) == {"M", "R"} for _, v in observation.rivals))
        with self.assertRaises(FrozenInstanceError):
            observation.options = ()
        dict(observation.own)["G"] = 10**6
        self.assertEqual((digest(game.snap()), digest(game.events), game.rng.getstate()), before)
        game.agenda_votes["N02"] = {"side": "FOR", "count": 99}
        game.deck.reverse()
        self.assertEqual(observe(game, context, [1, 2, 3, 4]), observation)


if __name__ == "__main__":
    unittest.main(verbosity=2)
