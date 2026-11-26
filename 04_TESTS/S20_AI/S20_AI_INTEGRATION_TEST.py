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
            self.assertEqual([e["kind"] for e in record["errors"]],
                             ["OPERATOR_ABORT"] if replay else [])
            self.assertEqual(record["checkpoint_kind"], "TERMINAL_ENGINE_BOUNDARY")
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
        self.assertEqual(logs[0], (
            "751d49ec61726d25cb903e7f4e68154c95af30ef8d4af1d25b6e27223bd42ccb",
            "ee601a3c47d9ca236d8fa6a926210d80d2aedc07910e39f149c29f80600a08b9",
            "9470f1d0ed9c5295d92c28cd3768e30c28df6ce1643538b35e2d6e8ddc28344e",
        ))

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
        self.assertEqual((record["state_sha256"], record["event_sha256"]), (
            "ee619bdf0351706945b05008dbf80935a343576ba91413444e346a4176f27526",
            "b15e94c07e7c9c17ed6662898f92c89de2e708754bff44af0b9fb52896d9d269",
        ))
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

        confirmed = Event()

        def stop():
            if confirmed.wait(10):
                session.abort()

        stopper = Thread(target=stop, daemon=True)
        with patch.object(S19HumanGame, "place", reject_ai), self.pause_at_fault(session, confirmed):
            stopper.start()
            session.start(["N01"])
            record = drive(session)
            stopper.join(5)
        self.assertTrue(confirmed.is_set())
        self.assertEqual([e["kind"] for e in record["errors"]],
                         ["ENGINE_REJECTED", "ENGINE_REJECTED", "AI_POLICY_FAILURE", "OPERATOR_ABORT"])
        self.assertEqual(record["outcome"], "BLOCKED")
        self.assertEqual(record["reason"], "Engine repeatedly rejected AI inputs")
        rejected = [i for i in record["inputs"] if i["engine_outcome"] == "ENGINE_REJECTED"]
        self.assertEqual(len(rejected), 2)
        self.assertTrue(all(i["input_source"] == "AI_POLICY" for i in rejected))
        self.assertEqual(record["checkpoint_kind"], "COMPLETED_ENGINE_SUBMIT_BOUNDARY")

    def pause_at_fault(self, session, confirmed):
        original = session._confirm_policy_failure

        def confirm(reason, **kwargs):
            failure = original(reason, **kwargs)
            confirmed.set()
            self.assertTrue(session.cv.wait_for(lambda: session.stop_requested, 10))
            return failure

        return patch.object(session, "_confirm_policy_failure", confirm)

    def test_confirmed_policy_fault_then_stop(self):
        def crash(*_):
            raise ValueError("test policy exception")

        for proposal, deadline, expected in (
            (crash, 3, "AI policy returned no valid proposal"),
            (lambda *_: None, 3, "AI policy returned no valid proposal"),
            (None, .05, "AI decision timed out"),
        ):
            with self.subTest(expected=expected, proposal=proposal):
                session = self.session()
                confirmed, release = Event(), Event()
                _, draft, _ = mixed_setup(session.seed, ["N01"], session.record.participants)
                human = next(n for n in NAMES if n != draft[0])
                try:
                    with self.pause_at_fault(session, confirmed), \
                            patch.object(web, "AI_TIMEOUT_SECONDS", deadline), \
                            patch.object(BrowserPolicy, "propose", proposal or (lambda *_: release.wait(10))):
                        session.start([human])
                        self.assertTrue(confirmed.wait(10))
                        pending = session.pending
                        controller = session.controllers[pending["actor"]]
                        self.assertTrue(session.abort("test concurrent stop"))
                    record = drive(session)
                    self.assertEqual((record["outcome"], record["reason"], record["checkpoint_kind"]),
                                     ("BLOCKED", expected, "NO_ENGINE"))
                    self.assertEqual([e["kind"] for e in record["errors"]],
                                     ["AI_POLICY_FAILURE", "OPERATOR_ABORT"])
                    self.assertEqual(record["errors"][0]["prompt_id"], pending["id"])
                    self.assertFalse(session._accept_policy(pending, controller, None, None, 0))
                    self.assertEqual(record["inputs"], [])
                    path = Path(session.record.path)
                    before = path.stat().st_mtime_ns, path.read_bytes()
                    session._finish("aborted", "ABORTED", checkpoint=None)
                    self.assertEqual((path.stat().st_mtime_ns, path.read_bytes()), before)
                finally:
                    release.set()

    def test_stop_then_late_policy_exception(self):
        session = self.session()
        entered, release, delivered = Event(), Event(), Event()
        original = session._accept_policy
        result = []

        def crash(*_):
            entered.set()
            release.wait(10)
            raise ValueError("late")

        def accept(*args, **kwargs):
            result.append(original(*args, **kwargs))
            delivered.set()
            return result[-1]

        _, draft, _ = mixed_setup(session.seed, ["N01"], session.record.participants)
        human = next(n for n in NAMES if n != draft[0])
        with patch.object(BrowserPolicy, "propose", crash), patch.object(session, "_accept_policy", accept):
            try:
                session.start([human])
                self.assertTrue(entered.wait(5))
                session.abort()
            finally:
                release.set()
            self.assertTrue(delivered.wait(5))
        record = drive(session)
        self.assertEqual((record["outcome"], record["inputs"], result), ("ABORTED", [], [False]))
        self.assertEqual([e["kind"] for e in record["errors"]], ["OPERATOR_ABORT"])
        self.assertEqual(record["checkpoint_kind"], "NO_ENGINE")

    def test_automatic_industry_pass_attribution(self):
        for first, humans in (("HUMAN", ["N03", "N02"]), ("AI", ["N01", "N04"])):
            with self.subTest(previous=first):
                scenario = Scenario("OIL")
                scenario.rejected_wrong_actor = True
                legacy, game, _ = new_game(19331, scenario)
                one_round(legacy, game, with_agenda=False)
                legacy.agenda(game)
                # Synthetic levels in a genuine industry phase. Exercise two consecutive
                # automatic passes between real prompts, reversing each prompt's owner type.
                game.industry_levels.update(N04=5, N02=5)
                for n in NAMES:
                    game.p(n).G = game.p(n).O = 0
                self.assertEqual(game.order, ["N03", "N04", "N02", "N01"])
                session = self.session(19331)

                def play(mixed):
                    mixed.industry(game)
                    session.abort()
                    return game

                with patch.object(session, "play", play):
                    session.start(humans)
                    record = drive(session)
                first_input, last_input = record["inputs"]
                self.assertEqual([i["engine_event_actor"] for i in (first_input, last_input)], ["N03", "N01"])
                self.assertEqual(first_input["input_source"], "AI_POLICY" if first == "AI" else "TEST_AUTOMATION")
                self.assertNotEqual(first_input["input_source"], last_input["input_source"])
                passes = [e for e in record["events"] if e["action"] == "INDUSTRY_PASS"]
                self.assertEqual([e["player"] for e in passes], game.order)
                self.assertEqual([e["engine_event_actor"] for e in record["automatic_events"]], ["N04", "N02"])
                self.assertEqual([e["engine_event_step"] for e in record["automatic_events"]],
                                 [e["step"] for e in passes[1:3]])
                self.assertEqual([i["engine_outcome"] for i in record["inputs"]], ["ENGINE_ACCEPTED"]*2)
                self.assertEqual([i["engine_event_step"] for i in record["inputs"]], [passes[0]["step"], passes[-1]["step"]])
                self.assertEqual(digest(record["events"]), record["event_sha256"])
                self.assertEqual(digest(record["game_state"]), record["state_sha256"])

    def test_automatic_industry_without_input_sequence(self):
        scenario = Scenario("OIL")
        scenario.rejected_wrong_actor = True
        legacy, game, _ = new_game(19331, scenario)
        one_round(legacy, game, with_agenda=False)
        legacy.agenda(game)
        game.industry_levels.update(dict.fromkeys(NAMES, 5))
        session = self.session(19331)

        def play(mixed):
            mixed.industry(game)
            session.abort()
            return game

        with patch.object(session, "play", play):
            session.start(["N01"])
            record = drive(session)
        self.assertEqual(record["outcome"], "ABORTED")
        self.assertEqual(record["inputs"], [])
        self.assertEqual([e["engine_event_actor"] for e in record["automatic_events"]], game.order)
        self.assertEqual(sum(e["action"] == "INDUSTRY_PASS" for e in record["events"]), 4)
        self.assertEqual(record["checkpoint_kind"], "TERMINAL_ENGINE_BOUNDARY")

    def test_real_policy_approval_windows(self):
        scenarios = (
            ("ECON-GROWTH", "ACTION_BEFORE"),
            ("TECH-INNOV", "ACTION_AFTER"),
            ("POL-SPECIAL", "ATOMIC"),
            ("ECON-MARKET-TAKEOVER", "ATOMIC"),
        )
        for action, window in scenarios:
            with self.subTest(action=action, window=window):
                game = S19HumanGame(seed=19332)
                game.r = 3
                game.start_round(order_choices=dict(zip(NAMES, (1, 2, 3, 4))))
                for n in NAMES[1:]:
                    game.p(n).workers = 0
                p = game.p("N01")
                # Synthetic affordability and thresholds. Reserve via the original
                # placement boundary, then submit actual policy approvals.
                p.G, p.O, p.P, p.Q, p.R, p.B = 500, 20, 95, 115, 160, 61
                game.refresh()
                self.assertIn(action, game.legal_actions("N01"))
                self.assertTrue(game.place("N01", action))
                if window != "ACTION_AFTER":
                    game.finish_action("N01")
                session = self.session(19332)
                original = game.approve
                rejected_snapshots = []

                def reject_first(n, option, boundary=None):
                    if action == "ECON-GROWTH" and not rejected_snapshots:
                        before = game.snap()
                        result = original(n, option, boundary="action_after")
                        rejected_snapshots.extend((digest(before), digest(game.snap())))
                        return result
                    return original(n, option, boundary=boundary)

                def play(mixed):
                    mixed.public(game)
                    if window == "ACTION_AFTER":
                        mixed.post_action(game, "N01")
                    elif window == "ATOMIC":
                        self.assertTrue(game.place("N01", "ECON-H-CASH", boundary_hook=mixed.atomic_boundary))
                        game.finish_action("N01")
                    else:
                        mixed.actions(game)
                    session.abort()
                    return game

                with patch.object(game, "approve", reject_first), patch.object(session, "play", play):
                    session.start(["N04"])
                    record = drive(session)
                approvals = [e for e in record["events"] if e["action"] == "APPROVE_"+action]
                legal, = [e for e in approvals if e["legality"]]
                accepted, = [i for i in record["inputs"] if i["engine_event_step"] == legal["step"]]
                self.assertEqual((accepted["kind"], accepted["input_source"], accepted["engine_event_actor"]),
                                 (window, "AI_POLICY", "N01"))
                self.assertIn(action, record["game_state"]["closed"])
                self.assertEqual(len(approvals), 2 if action == "ECON-GROWTH" else 1)
                if rejected_snapshots:
                    self.assertEqual(*rejected_snapshots)
                    error, = [e for e in record["errors"] if e["kind"] == "ENGINE_REJECTED"]
                    self.assertEqual(error["followup_legal_input_sequence"], accepted["sequence"])
                print("POLICY APPROVAL", action, window, "accepted", legal["step"])

    def test_real_policy_atomic_oil_and_technology_parent(self):
        game = S19HumanGame(seed=19351)
        game.start_round(order_choices=dict(zip(NAMES, (2, 3, 4, 1))))
        p = game.p("N04")
        # Synthetic upkeep deficit and a reachable tier crossing. TECH-H is
        # legal, and every child runs through the real policy and S19 boundary.
        p.G, p.O, p.B, p.R = 400, 0, 41, 10
        game.refresh()
        session = self.session(19351)

        def play(mixed):
            mixed.public(game)
            game._human_decision_provider = mixed.live_tech_choice
            self.assertIn("TECH-H", game.legal_actions("N04"))
            mixed.decide("N04", "ACTION_BEFORE", "Focused TECH-H placement", ["place TECH-H"])
            self.assertTrue(mixed.submit(game, "place", "N04", "TECH-H", boundary_hook=mixed.atomic_boundary))
            game.finish_action("N04")
            session.abort()
            return game

        with patch.object(session, "play", play):
            session.start(["N01"])
            record = drive(session)
        self.assertEqual(record["outcome"], "ABORTED")
        parent, buy, quantity, cont, child = record["inputs"]
        self.assertEqual([i["kind"] for i in (parent, buy, quantity, cont, child)],
                         ["ACTION_BEFORE", "ATOMIC", "OIL_QUANTITY", "ATOMIC", "TECH_LIVE"])
        self.assertTrue(all(i["input_source"] == "AI_POLICY" for i in record["inputs"]))
        self.assertEqual((buy["option"], quantity["option"], cont["option"]),
                         ("purchase oil", game.oil_cost(p.B), "continue action"))
        self.assertEqual(quantity["parent_sequence"], buy["sequence"])
        self.assertEqual([i["parent_sequence"] for i in (buy, cont, child)], [parent["sequence"]]*3)
        oil, = [e for e in record["events"] if e["action"] == "PURCHASE_OIL"]
        self.assertIn("between_completed_atoms", oil["legal_boundaries"])
        self.assertEqual(quantity["engine_event_step"], oil["step"])
        self.assertEqual(child["engine_event_step"], parent["engine_event_step"])
        event = next(e for e in record["events"] if e["step"] == child["engine_event_step"])
        self.assertIn(["CLAIM", child["option"].split()[0]], event["atoms"])
        self.assertEqual((child["engine_event_actor"], child["decision_owner"]), ("N04", "N04"))
        print("POLICY ATOMIC OIL AND TECH CHILD", oil["step"], event["step"], record["event_sha256"])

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
