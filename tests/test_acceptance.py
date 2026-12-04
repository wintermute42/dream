"""#315: the guided acceptance – the flow files and their schema, and the runner against a stand-in for Dream's control
line on 127.0.0.1 (never a real Dream): it applies every step's settings, takes a later step's back when the owner goes
back, starts every story from how Dream was, and brings Dream back at the end, on Ctrl-C, after Dream restarted and
after a run that was cut off. The screenshot runs in the runner's own Chrome (skipped without one)."""
import asyncio
import json
import os
import pathlib
import signal
import sys
import urllib.error
import urllib.request

import pytest
from websockets.asyncio.client import connect
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

import settings
from acceptance import flow as fl
from acceptance import runner, shot
from acceptance.link import DreamLink

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLOW_FILES = sorted((ROOT / "acceptance" / "flows").glob("*.json"))


class FakeDream:
    """Dream's /ctl as the runner sees it (ctl.py, hub.apply): greets with the role and the state, takes {"set"} for
    known keys with Dream's own coercion and tells every other line what changed; `others` is a change by someone
    else (the stage reacting, an automatic, the owner's hand); `restart` drops every line as a restart of Dream does."""

    def __init__(self, state: dict | None = None):
        self.state = dict(settings.DEFAULT_STATE if state is None else state)
        self.got: list = []
        self.lines: set = set()

    async def __aenter__(self):
        self.server = await serve(self._line, "127.0.0.1", 0)
        self.port = self.server.sockets[0].getsockname()[1]
        return self

    async def __aexit__(self, *exc):
        self.server.close()
        await self.server.wait_closed()

    async def _line(self, ws):
        self.lines.add(ws)
        try:
            await ws.send(json.dumps({"role": "local", "can": ["set:all"]}))
            await ws.send(json.dumps({"state": self.state, "schema": {}, "live": {"fps": 0}}))   # as ctl.py greets
            await ws.send(json.dumps({"live": {"fps": 12}}))
            await ws.send(json.dumps({"set": {"seed": self.state["seed"]}, "by": "stage"}))   # a change told at once
            async for raw in ws:
                msg = json.loads(raw)
                if isinstance(msg.get("set"), dict):
                    clean = {k: settings.coerce(k, v) for k, v in msg["set"].items() if k in self.state}
                    self.got.append(clean)
                    self.state.update(clean)
                    await self._tell({"set": clean, "by": "remote"}, but=ws)
        except ConnectionClosed:
            pass
        finally:
            self.lines.discard(ws)

    async def _tell(self, msg, but=None):
        for ws in list(self.lines):
            if ws is not but:
                await ws.send(json.dumps(msg))

    async def others(self, changes: dict):
        self.state.update(changes)
        await self._tell({"set": changes, "by": "stage"})

    async def restart(self):
        for ws in list(self.lines):
            await ws.close()


def story(n: int, *steps) -> dict:
    """A flow as the tests need it: its first step is the showcase (unless the test says otherwise)."""
    steps = [dict(s) for s in steps]
    if steps and "showcase" not in steps[0]:
        steps[0]["showcase"] = True
        steps[0].setdefault("see", "It shows.")
    return {"story": n, "title": f"Story {n}", "effect": "It works.", "steps": steps}


def step(**kw) -> dict:
    return {"title": "A step", "do": "Look at the stage.", **kw}


async def settle(cond, secs: float = 3.0):
    for _ in range(int(secs / 0.02)):
        if cond():
            return
        await asyncio.sleep(0.02)
    raise AssertionError("not within time")


async def linked(port: int):
    link = DreamLink(port)
    task = asyncio.create_task(link.run())
    await asyncio.wait_for(link.ready.wait(), 3)
    return link, task


# ---------- the flow files ----------

def test_the_repository_has_flows():
    assert FLOW_FILES, "acceptance/flows/ has no flow"


@pytest.mark.parametrize("path", FLOW_FILES, ids=lambda p: p.name)
def test_every_flow_file_is_valid(path):
    """Schema, real setting keys with values Dream takes as written, and the file named after its story."""
    data = json.loads(path.read_text(encoding="utf-8"))
    assert fl.errors(data, path.name) == []
    assert fl.load(str(path))["story"] == data["story"]


def test_a_step_names_only_what_the_owner_can_see_or_do():
    """Every step has a text; a step with something to judge says what to see (the verdict needs it)."""
    for path in FLOW_FILES:
        for s in json.loads(path.read_text(encoding="utf-8"))["steps"]:
            assert s["do"].strip() and s["title"].strip()
            if "compare" in s or "new" in s:
                assert s.get("see"), f"{path.name}: {s['title']} has something to judge but nothing to see"


@pytest.mark.parametrize("path", FLOW_FILES, ids=lambda p: p.name)
def test_a_flow_is_short_and_starts_with_its_showcase(path):
    """The owner's feedback on the first real use: short and efficient. 3–6 steps, the showcase first and setting
    Dream up for the feature's strongest effect."""
    f = json.loads(path.read_text(encoding="utf-8"))
    assert 3 <= len(f["steps"]) <= 6, f"{path.name}: {len(f['steps'])} steps – merge or cut to 3–6"
    assert f["effect"].count(".") + f["effect"].count("!") <= 2, "the effect is one or two sentences"
    show = f["steps"][0]
    assert show.get("showcase") and show.get("see")
    assert show.get("set"), f"{path.name}: the showcase sets Dream up"


BAD = [
    ({"title": "T", "steps": [step()]}, "'story' is missing"),
    (story(1), "needs at least 1 entries"),
    (story(1, {"title": "T"}), "'do' is missing"),
    (story(1, step(colour="red")), "unknown field 'colour'"),
    (story(1, step(set={})), "must not be empty"),
    (story(1, step(set={"Smooth": 0.5})), "does not match"),
    (story(1, step(set={"no_such_setting": 1})), "Dream has no setting 'no_such_setting'"),
    (story(1, step(set={"smooth": 1.5})), "would become 1.0"),
    (story(1, step(set={"smooth": "soft"})), "'smooth' must be float"),
    (story(1, step(set={"quality": 1.0})), "'quality' must be int"),
    (story(1, step(set={"mode": "camera"})), "is not a value Dream takes"),
    (story(1, step(set={"size": 400})), "would become 384"),
    (story(1, step(compare=[{"label": "A", "set": {"smooth": 0.0}}])), "needs at least 2 entries"),
    (story(1, step(compare=[{"label": "A", "set": {"smooth": 0.0}}, {"label": "B", "set": {"rot": 9.0}}])), "variant 2"),
    (story(1, step(new={"label": "x"})), "'selector' is missing"),
    (story(1, step(new={"selector": "#x", "label": "x", "page": "/admin"})), "must be one of"),
    (story(1, step(new={"selector": "#x", "label": "x", "page": "/flowtrack"})), "must be one of"),
    ({**story(1, step()), "story": "1"}, "story: must be integer"),
    ({k: v for k, v in story(1, step()).items() if k != "effect"}, "'effect' is missing"),
    (story(1, step(showcase=False)), "must be one of [True]"),
    (story(1, step(), step(showcase=True)), "only step 1, is the showcase"),
    ({**story(1, step()), "steps": [step(), step(showcase=True, see="x")]}, "only step 1, is the showcase"),
    ({**story(1, step()), "steps": [step(showcase=True)]}, "the showcase says what the owner should see"),
    (story(1, *[step()] * 7), "at most 6 entries"),
    (story(1, step(do="x" * 181)), "longer than 180 characters"),
    (story(1, step(more="")), "must not be empty"),
    # #315: a step that changes what acts only through something else sets that too – never the owner's state
    (story(1, step(set={"rot": 1.5})), "'rot' acts only with an input (mode), a prompt, strength > 0"),
    (story(1, step(set={"mode": "cam", "prompt": "p", "strength": 0.0}), step(set={"zoom": 0.02})), "strength > 0"),
    (story(1, step(set={"mode": "cam", "prompt": "p", "strength": 0.5, "mix": 0.0}), step(set={"hue": 5.0})), "mix > 0"),
    (story(1, step(set={"fx_amt": 1.0})), "'fx_amt' acts only with fx on"),
    (story(1, step(compare=[{"label": "A", "set": {"fx": ""}}, {"label": "B", "set": {"fx": "kaleido"}}], set={"fx_amt": 1.0})),
     "variant 'A': 'fx_amt' acts only with fx on"),
    (story(1, step(set={"touch_amt": 0.8})), "'touch_amt' acts only with move_mode on"),
    (story(1, step(set={"wled_amt": 0.5})), "'wled_amt' acts only with wled on"),
    (story(1, step(set={"wled": True, "wled_beat": True})), "'wled_beat' acts only with music on"),
    (story(1, step(set={"auto_level": 0.9})), "the autopilot on"),
    (story(1, step(set={"clutch": True})), "'clutch' acts only with move_mode dance"),
    (story(1, step(set={"move_mode": "dance", "flow_kind": "on"})), "'flow_kind' acts only with move_mode flowtrack"),
    ({**story(1, step()), "story": True}, "story: must be integer"),
]


@pytest.mark.parametrize("flow,error", BAD, ids=[e for _, e in BAD])
def test_the_schema_finds_what_is_wrong(flow, error):
    assert any(error in e for e in fl.errors(flow)), fl.errors(flow)


def test_a_flow_file_is_named_after_its_story():
    assert fl.errors(story(282, step()), "279.json") == ["the file of story 282 is named 282.json, not 279.json"]
    assert fl.errors(story(282, step()), "282.json") == []


def test_a_step_that_sets_up_what_it_acts_through_is_valid():
    """The same settings, declared by the flow: in the step, in an earlier step, or in the variant itself."""
    ai = {"mode": "dream", "prompt": "large soft shapes", "strength": 0.5}
    assert fl.errors(story(1, step(set={**ai, "rot": 1.5}))) == []
    assert fl.errors(story(1, step(set=ai), step(compare=[{"label": "A", "set": {"rot": 0.0}},
                                                          {"label": "B", "set": {"rot": 1.5}}], see="Turns."))) == []
    assert fl.errors(story(1, step(set={"mode": "cam", "prompt": "p", "strength": 0.5, "mix": 0.4, "zoom": 0.02}))) == []
    assert fl.errors(story(1, step(compare=[{"label": "A", "set": {"fx": ""}},
                                            {"label": "B", "set": {"fx": "kaleido", "fx_amt": 1.0}}]))) == []
    assert fl.errors(story(1, step(set={"music": "mic", "wled": True, "wled_beat": True, "auto": True, "auto_level": 0.9}))) == []


def test_what_a_setting_acts_through_names_real_settings():
    """The table of preconditions (flow.NEEDS) speaks of Dream's settings – or of a story branch's that is named."""
    branch_only = {"move_now", "star_laser", "stars_amt"}      # #282, #271: not in every checkout yet
    assert set(fl.NEEDS) - set(settings.SETTINGS) <= branch_only
    assert {"rot", "zoom", "hue", "morph", "move_now", "wled_amt", "hue_lamps_amt", "star_laser"} <= set(fl.NEEDS)


def test_the_schema_uses_only_checked_keywords():
    """An unknown keyword in the schema is an error, so a rule never stands in it unchecked."""
    root = fl.schema()
    with pytest.raises(ValueError):
        fl.schema_errors("x", {"format": "email"}, root)
    assert fl.errors(json.loads(FLOW_FILES[0].read_text(encoding="utf-8"))) == []


def test_what_is_kept_are_real_settings():
    assert fl.KEEP - set(settings.SETTINGS) <= {"stars_sel"}               # #271's projectors: not in every checkout yet
    # what the stage changes along with "fast" (static/index.html, FAST and fast_prev) comes back at the end
    page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    assert "const FAST = { smooth: 0, quality: 1, size: 384 }" in page and "fast_prev" in page
    assert not {"fast", "fast_prev", "smooth", "quality", "size", "mix"} & fl.KEEP
    # a setting that looks like the owner's setup (a device, a selection, a profile) is kept – a new one too
    setup = {k for k in settings.SETTINGS if k.endswith(("_host", "_bridge", "_sel", "_device", "_profile")) or k == "calib"}
    assert setup <= fl.KEEP, f"add to acceptance/flow.py KEEP (or decide otherwise there): {sorted(setup - fl.KEEP)}"


# ---------- what a step wants ----------

def test_a_step_wants_what_its_story_set_up_to_it():
    f = story(1, step(set={"smooth": 0.8}), step(set={"rot": 1.0}),
              step(compare=[{"label": "A", "set": {"rot": 0.0}}, {"label": "B", "set": {"rot": 2.0, "zoom": 0.02}}]))
    start = dict(settings.DEFAULT_STATE)
    base = fl.BASE
    assert fl.keys(f) == [*base, "smooth", "rot", "zoom"]
    assert fl.target(f, 0, 0, start) == {**base, "smooth": 0.8, "rot": start["rot"], "zoom": start["zoom"]}
    assert fl.target(f, 1, 0, start) == {**base, "smooth": 0.8, "rot": 1.0, "zoom": start["zoom"]}
    assert fl.target(f, 2, 0, start) == {**base, "smooth": 0.8, "rot": 0.0, "zoom": start["zoom"]}
    assert fl.target(f, 2, 1, start) == {**base, "smooth": 0.8, "rot": 2.0, "zoom": 0.02}
    assert fl.target(f, 2, 9, start)["rot"] == 2.0          # a variant that is not there: the last one


def test_every_story_starts_from_a_dream_that_shows_it():
    """However the owner left Dream – the autopilot on, a playlist running, paused, blacked out, a style, movement
    painting – a step wants it out of the way, unless its flow sets it itself; the end brings it back."""
    start = {**settings.DEFAULT_STATE, "auto": True, "playlist": "Cosmos", "running": False, "master": 0.0,
             "style": "watercolour", "move_mode": "dance", "fx": "glitch"}
    f = story(1, step(set={"mode": "dream", "prompt": "p", "strength": 0.5}), step(set={"auto": True, "auto_level": 0.9}))
    first = fl.target(f, 0, 0, start)
    assert {k: first[k] for k in fl.BASE} == fl.BASE
    assert fl.target(f, 1, 0, start)["auto"] is True                  # the flow's own value wins
    back = fl.restore({**start, **first}, start, set(first))
    assert {k: back[k] for k in fl.BASE if start[k] != fl.BASE[k]} == {k: start[k] for k in fl.BASE if start[k] != fl.BASE[k]}
    assert set(fl.BASE) <= set(settings.SETTINGS) and not set(fl.BASE) & fl.KEEP


def test_restore_leaves_the_owners_setup_alone_unless_the_flow_set_it():
    start = dict(settings.DEFAULT_STATE)
    now = {**start, "smooth": 0.9, "calib": '{"h": 1}', "wled_host": "wled-room.local"}
    assert fl.restore(now, start) == {"smooth": start["smooth"]}
    assert fl.restore(now, start, {"wled_host"}) == {"smooth": start["smooth"], "wled_host": ""}
    assert fl.restore(start, start) == {}


# ---------- the runner against a stand-in for Dream ----------

def test_the_runner_sets_each_step_and_brings_dream_back(tmp_path):
    """Two stories: each step's settings, back and forth, a variant, the next story starting from how Dream was, the
    stage's own changes along the way – and at the end every setting as before, except the owner's setup."""
    a = story(1, step(set={"smooth": 0.8, "fast": True}, see="Soft."), step(set={"rot": 1.0}, see="Turns."),
              step(compare=[{"label": "A", "set": {"zoom": 0.0}}, {"label": "B", "set": {"zoom": 0.03}}], see="Zooms."))
    b = story(2, step(set={"strength": 0.7}, see="Stronger."))

    async def main():
        async with FakeDream() as dream:
            before = dict(dream.state)
            link, task = await linked(dream.port)
            s = runner.Session([a, b], link, base=str(tmp_path / "run"))
            await s.apply()
            await settle(lambda: dream.state["smooth"] == 0.8 and dream.state["fast"] is True)
            restore = json.loads(pathlib.Path(runner.restore_file()).read_text())
            assert restore["start"] == before and restore["port"] == dream.port
            # the stage answers "fast" as index.html does: its own values, and what they replaced
            await dream.others({"quality": 1, "size": 384, "mix": 0.15, "fast_prev": '{"quality": 2}'})
            await dream.others({"calib": '{"h": [1, 0, 0]}'})                # the owner calibrates meanwhile
            await settle(lambda: link.state["fast_prev"] != "")
            await s.go(1)
            await settle(lambda: dream.state["rot"] == 1.0 and dream.state["smooth"] == 0.8)
            await s.go(2)
            await settle(lambda: dream.state["zoom"] == 0.0)
            await s.pick(1)
            await settle(lambda: dream.state["zoom"] == 0.03)
            await s.go(1)                                                     # back: the variant's zoom goes back too
            await settle(lambda: dream.state["zoom"] == before["zoom"] and dream.state["rot"] == 1.0)
            await s.go(3)                                                     # story 2 starts from how Dream was
            await settle(lambda: dream.state["strength"] == 0.7)
            assert all(dream.state[k] == before[k] for k in ("smooth", "fast", "rot", "zoom", "quality", "size", "mix", "fast_prev"))
            assert dream.got[-1] == {**{k: before[k] for k in ("smooth", "fast", "rot", "quality", "size", "mix", "fast_prev")}, "strength": 0.7}
            s.judge(0, "pass")
            s.write_note(0, "softer than I thought")
            s.judge(1, "fail")
            s.judge(3, "pass")
            await s.finish("done")
            await settle(lambda: dream.state == {**before, "calib": '{"h": [1, 0, 0]}'})   # the calibration is the owner's
            assert s.restored == 1 and not os.path.exists(runner.restore_file())
            await link.close()
            task.cancel()
        result = json.loads((tmp_path / "run.json").read_text())
        assert [r["verdict"] for r in result["results"]] == ["fail", "pass"]
        assert result["results"][0]["steps"][0] == {"step": 1, "title": "A step", "check": True, "verdict": "pass",
                                                    "note": "softer than I thought"}
        assert result["results"][0]["steps"][2]["variant"] == "B"                 # the one last shown
        assert result["finished"] == "done" and result["restored"] == 1
        md = (tmp_path / "run.md").read_text()
        assert "## #1 Story 1" in md and "softer than I thought" in md
    asyncio.run(main())


def test_the_greeting_kept_for_screenshots_holds_the_state_and_no_later_change():
    async def main():
        async with FakeDream() as dream:
            link, task = await linked(dream.port)
            await asyncio.sleep(0.3)
            assert [list(m)[0] for m in link.greeting] == ["role", "state"]
            await link.close()
            task.cancel()
    asyncio.run(main())


def test_settings_this_dream_does_not_know_are_named_not_sent(tmp_path):
    state = {k: v for k, v in settings.DEFAULT_STATE.items() if k != "smooth"}

    async def main():
        async with FakeDream(state) as dream:
            link, task = await linked(dream.port)
            s = runner.Session([story(1, step(set={"smooth": 0.8, "rot": 1.0}))], link, base=str(tmp_path / "run"))
            await s.apply()
            assert s.unknown == ["smooth"] and s.view()["unknown"] == ["smooth"]
            await settle(lambda: dream.got == [{"rot": 1.0}])
            await s.finish()
            await link.close()
            task.cancel()
    asyncio.run(main())


def test_dream_restarting_in_between_changes_nothing(tmp_path):
    """Dream restarts (an update, #262): the line comes back by itself, the step's settings are given again, and the end
    still restores."""
    async def main():
        async with FakeDream() as dream:
            before = dict(dream.state)
            link = DreamLink(dream.port)
            s = runner.Session([story(1, step(set={"smooth": 0.8}), step(set={"rot": 1.0}))], link, base=str(tmp_path / "run"))
            link.on_change = lambda: asyncio.ensure_future(s.apply())
            task = asyncio.create_task(link.run())
            await settle(lambda: dream.state["smooth"] == 0.8)
            await dream.restart()
            dream.state["smooth"] = before["smooth"]                         # say the restart lost it
            await settle(lambda: not link.connected)
            await settle(lambda: link.connected and dream.state["smooth"] == 0.8)
            await s.go(1)
            await settle(lambda: dream.state["rot"] == 1.0)
            await s.finish()
            await settle(lambda: dream.state == before)
            await link.close()
            task.cancel()
    asyncio.run(main())


def test_a_run_that_was_cut_off_is_undone_next_time(tmp_path):
    async def main():
        async with FakeDream() as dream:
            before = dict(dream.state)
            link, task = await linked(dream.port)
            s = runner.Session([story(1, step(set={"smooth": 0.8, "wled_host": "wled-room.local"}))], link, base=str(tmp_path / "run"))
            await s.apply()
            await settle(lambda: dream.state["smooth"] == 0.8)
            await link.close()                                                # killed: no finish
            task.cancel()
            assert os.path.exists(runner.restore_file())
            assert await runner.restore_left(dream.port, full=True) == (True, dream.port)
            await settle(lambda: dream.state == before)
            assert not os.path.exists(runner.restore_file())
            assert await runner.restore_left(dream.port) == (None, dream.port)
    asyncio.run(main())


def test_a_cut_off_run_found_later_undoes_only_what_still_stands(tmp_path):
    """Days later the owner has changed things: the next acceptance takes back only what the runner set and what
    still stands as it set it – never the owner's newer settings, nor what someone else changed along the way."""
    async def main():
        async with FakeDream() as dream:
            before = dict(dream.state)
            link, task = await linked(dream.port)
            s = runner.Session([story(1, step(set={"smooth": 0.8, "rot": 1.0, "fast": True}))], link, base=str(tmp_path / "run"))
            await s.apply()
            await settle(lambda: dream.state["rot"] == 1.0)
            await dream.others({"quality": 1})                                  # the stage, answering "fast"
            await link.close()                                                # killed: no finish
            task.cancel()
            dream.state.update(rot=2.0, prompt="the owner's new prompt", mix=0.7)   # the days after
            assert await runner.restore_left(dream.port) == (True, dream.port)
            await settle(lambda: dream.state["smooth"] == before["smooth"] and dream.state["fast"] is before["fast"])
            assert dream.state == {**before, "rot": 2.0, "prompt": "the owner's new prompt", "mix": 0.7, "quality": 1}
            assert not os.path.exists(runner.restore_file())
    asyncio.run(main())


def test_without_dream_nothing_is_lost(tmp_path, monkeypatch):
    """Dream does not answer at the end: the settings to restore stay in the state folder for the next run."""
    monkeypatch.setattr(runner, "DREAM_WAIT", 0.3)

    async def main():
        async with FakeDream() as dream:
            link, task = await linked(dream.port)
            s = runner.Session([story(1, step(set={"smooth": 0.8}))], link, base=str(tmp_path / "run"))
            await s.apply()
            port = dream.port
        await settle(lambda: not link.connected)
        await s.finish("stopped")
        assert s.restored is None and os.path.exists(runner.restore_file())
        assert json.loads((tmp_path / "run.json").read_text())["restored"] is None
        assert await runner.restore_left(port) == (False, port) and os.path.exists(runner.restore_file())
        await link.close()
        task.cancel()
    asyncio.run(main())


def test_ctrl_c_ends_the_acceptance_and_restores(tmp_path):
    """The command itself, with the real flow of #315: the Presenter's line drives it, Ctrl-C ends it."""
    async def main():
        async with FakeDream() as dream:
            before = dict(dream.state)
            env = {**os.environ, "DREAM_PORT": str(dream.port), "CHROME_BIN": str(tmp_path / "no-chrome"), "DREAM_LANG": "en"}
            proc = await asyncio.create_subprocess_exec(sys.executable, "-m", "acceptance.runner", "315", "--no-window",
                                                        cwd=str(ROOT), env=env, stdout=asyncio.subprocess.PIPE)
            line = (await asyncio.wait_for(proc.stdout.readline(), 15)).decode()
            url = line.split("Presenter: ", 1)[1].split(" ", 1)[0]
            port, token = url.split(":")[2].split("/")[0], url.split("t=")[1]
            assert urllib.request.urlopen(url, timeout=3).status == 200
            for bad in (f"http://127.0.0.1:{port}/", f"http://127.0.0.1:{port}/shot/0-0.png?t={token}"):
                with pytest.raises(urllib.error.HTTPError):
                    urllib.request.urlopen(bad, timeout=3)
            req = urllib.request.Request(url, headers={"Host": f"rebound.example:{port}"})
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(req, timeout=3)
            async with connect(f"ws://127.0.0.1:{port}/guide?t={token}") as ws:
                view = json.loads(await ws.recv())
                assert view["story"]["story"] == 315 and view["total"] == 4
                assert view["story"]["effect"] and view["step"]["showcase"] is True and view["step"]["more"]
                await ws.send(json.dumps({"go": 1}))
                await settle(lambda: dream.state["strength"] == 0.6)
                await ws.send(json.dumps({"verdict": "pass", "step": 1}))
                await ws.send(json.dumps({"note": "found it at once", "step": 1}))
                await asyncio.sleep(0.2)
                proc.send_signal(signal.SIGINT)
                assert await asyncio.wait_for(proc.wait(), 15) == 0
            assert dream.state == before
            out = (await proc.stdout.read()).decode()
            assert "back as before (2 changed back)" in out
        results = list(pathlib.Path(runner.folder()).glob("*-315.json"))
        assert len(results) == 1
        data = json.loads(results[0].read_text())
        assert data["finished"] == "stopped" and data["results"][0]["steps"][1]["note"] == "found it at once"
    asyncio.run(main())


def run_runner(dream, tmp_path, *args):
    env = {**os.environ, "DREAM_PORT": str(dream.port), "CHROME_BIN": str(tmp_path / "no-chrome"), "DREAM_LANG": "en"}
    return asyncio.create_subprocess_exec(sys.executable, "-m", "acceptance.runner", *args, cwd=str(ROOT), env=env,
                                          stdout=asyncio.subprocess.PIPE)


async def guide_of(proc):
    line = (await asyncio.wait_for(proc.stdout.readline(), 15)).decode()
    url = line.split("Presenter: ", 1)[1].split(" ", 1)[0]
    return url.split(":")[2].split("/")[0], url.split("t=")[1]


@pytest.mark.parametrize("how", ["done", "sigterm", "window closed"])
def test_every_ending_restores(tmp_path, monkeypatch, how):
    """Done (the last step's button or End), SIGTERM, and a Presenter window that is closed and does not come back."""
    async def main():
        async with FakeDream() as dream:
            before = dict(dream.state)
            proc = await run_runner(dream, tmp_path, "315", "--no-window")
            port, token = await guide_of(proc)
            ws = await connect(f"ws://127.0.0.1:{port}/guide?t={token}")
            await ws.recv()
            await ws.send(json.dumps({"go": 1}))
            await ws.send(json.dumps({"variant": 1}))
            await settle(lambda: dream.state["strength"] == 0.6 and dream.state["fx"] == "kaleido")
            if how == "done":
                await ws.send(json.dumps({"finish": True}))
                await settle(lambda: dream.state == before)
                last = json.loads(await ws.recv())
                while not last["finished"]:
                    last = json.loads(await ws.recv())
                assert last["restored"] == 4 and last["results"][0]["story"] == 315
                await ws.close()
            elif how == "sigterm":
                proc.send_signal(signal.SIGTERM)
                await ws.close()
            else:
                await ws.close()                                              # the window is gone, nobody comes back
            assert await asyncio.wait_for(proc.wait(), 30) == 0
            assert dream.state == before
    asyncio.run(main())


def test_the_screenshot_page_answers_only_its_own_pages():
    """A web page elsewhere in the owner's browser must not read the replayed greeting (the full state, names)."""
    async def main():
        pages = shot.PageServer()
        pages.greeting, pages.state = [{"role": "local"}, {"state": {}}], {"prompt": "private"}
        await pages.start()
        try:
            here = f"127.0.0.1:{pages.port}"
            async with connect(f"ws://{here}/ctl", origin=f"http://{here}") as ws:
                assert json.loads(await ws.recv()) == {"role": "local"}
            for kw in ({"origin": "https://evil.example"}, {"additional_headers": {"Host": f"evil.example:{pages.port}"}}):
                with pytest.raises(Exception):
                    async with connect(f"ws://{here}/ctl", **kw) as ws:
                        await ws.recv()
            req = urllib.request.Request(f"http://{here}/", headers={"Host": f"evil.example:{pages.port}"})
            with pytest.raises(urllib.error.HTTPError):               # (the server runs in this loop: ask beside it)
                await asyncio.get_running_loop().run_in_executor(None, lambda: urllib.request.urlopen(req, timeout=3))
        finally:
            await pages.stop()
    asyncio.run(main())


def test_a_story_without_flow_is_refused(capsys):
    assert runner.main(["9999", "--no-window"]) == 2
    assert "No flow file" in capsys.readouterr().out


# ---------- what is new, framed ----------

def test_the_screenshot_page_serves_only_dreams_own_files():
    full = shot.static_file("/static/i18n.js")
    assert full and full.endswith(os.path.join("static", "i18n.js"))
    assert shot.static_file("/static/../server.py") is None
    assert shot.static_file("/static/%2e%2e/server.py") is None
    assert shot.static_file("/server.py") is None


@pytest.mark.skipif(not shot.find_chrome(), reason="no Chrome or Chromium on this computer")
def test_the_new_element_is_framed_in_a_screenshot(tmp_path):
    """The panel in the runner's own headless Chrome, greeted with the state of the stand-in Dream – never a real one."""
    async def main():
        async with FakeDream() as dream:
            link, task = await linked(dream.port)
            shooter = shot.Shooter()
            out = tmp_path / "new.png"
            try:
                await shooter.shot("/", "label[for=smooth], #smooth", "New: smoothing", link.greeting, link.state, str(out))
                with pytest.raises(RuntimeError):
                    await shooter.shot("/", "#no-such-element", "x", link.greeting, link.state, str(tmp_path / "x.png"), wait=1)
            finally:
                await shooter.close()
                await link.close()
                task.cancel()
        data = out.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) > 5000
    asyncio.run(main())


def test_all_without_a_note_fit_leaves_noted_and_judged_steps_alone(tmp_path):
    """The end of a run with unjudged steps: "all without a note fit" passes those only – a step with a note stays
    open, a step judged "does not fit" stays so, and a step with nothing to see gets no verdict."""
    a = story(1, step(see="One."), step(see="Two."), step(see="Three."), step(see="Four."))
    a["steps"].append({"title": "Only do", "do": "Look."})

    async def main():
        async with FakeDream() as dream:
            link, task = await linked(dream.port)
            s = runner.Session([a], link, base=str(tmp_path / "run"))
            s.write_note(1, "a bit too wild")
            s.judge(2, "fail")
            view = s.view()
            assert [x["check"] for x in view["steps"]] == [True, True, True, True, False]
            assert [x["noted"] for x in view["steps"]] == [False, True, False, False, False]
            s.pass_unjudged()
            assert [s.verdict.get(n) for n in range(5)] == ["pass", None, "fail", "pass", None]
            await s.finish("done")
            s.pass_unjudged()                                      # after the end nothing changes any more
            assert s.verdict.get(1) is None
            await link.close()
            task.cancel()
        result = json.loads((tmp_path / "run.json").read_text())
        assert result["results"][0]["verdict"] == "fail"
    asyncio.run(main())
