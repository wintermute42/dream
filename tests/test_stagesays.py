"""#372: the hint lines the stage writes into the old panel reach the new panel as `stagesays` – only the known lines,
only short text, kept for a page that comes later, and never told to a guest or an output."""
import json

import pytest

from test_rights import client, no_ghost_sockets, saved_state, wait_until, ws_url  # noqa: F401  (the roles' devices; nothing left behind)


def test_only_the_known_lines_pass(server):
    says = server.ctl.stage_says
    got = says({"srchint": {"t": "⚠ No picture", "warn": 1}, "autohint": {"t": "x" * 999}, "evil": {"t": "<b>"},
                "guideline": "not a dict", "fxstate": {}})
    assert got == {"srchint": {"t": "⚠ No picture", "warn": True}, "autohint": {"t": "x" * 300, "warn": False},
                   "fxstate": {"t": "", "warn": False}}
    assert says(None) == {} and says(["srchint"]) == {}


@pytest.mark.parametrize("role", ["guest", "eyes", "window", None, "stranger"])
def test_a_role_without_names_hears_none_of_it(role):
    import rights
    assert rights.scrub(role, {"cmd": "stagesays", "arg": {"srchint": {"t": "a", "warn": False}}}) is None
    got = rights.scrub(role, {"stagesays": {"srchint": {"t": "a"}}, "state": {"master": 1.0}})
    assert "stagesays" not in json.dumps(got)


@pytest.mark.parametrize("role", ["local", "control"])
def test_this_mac_and_dream_control_hear_it(role):
    import rights
    msg = {"cmd": "stagesays", "arg": {"srchint": {"t": "a", "warn": False}}}
    assert rights.scrub(role, msg) == msg



def test_kept_for_a_later_page_and_gone_with_the_last_stage(server, monkeypatch, saved_state):  # noqa: F811
    monkeypatch.setattr(server.hub, "live", dict(server.hub.live))
    line = {"srchint": {"t": "⚠ No picture", "warn": True}}
    with client(server, "local").websocket_connect(ws_url(server, "/ctl", "local") + "?role=stage") as stage:
        stage.receive_json()
        stage.send_text(json.dumps({"cmd": "stagesays", "arg": line}))
        wait_until(lambda: server.hub.live.get("stagesays") == line)
        with client(server, "control").websocket_connect(ws_url(server, "/ctl", "control")) as ctl:
            first = [ctl.receive_json() for _ in range(12)]
            assert any(m.get("stagesays") == line for m in first), [list(m) for m in first]       # a page that comes later hears it at once
    wait_until(lambda: "stagesays" not in server.hub.live)           # the last stage went: its lines go with it
