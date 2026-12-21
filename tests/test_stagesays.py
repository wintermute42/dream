"""#372: the hint lines the stage writes into the old panel reach the new panel as `stagesays` – only the known lines,
only short text, kept for a page that comes later, and never told to a guest or an output."""
import json

import pytest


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
