"""What a hand sets while a playlist runs stays: its scenes leave that slider alone."""
import asyncio

import pytest


@pytest.fixture
def play(server, monkeypatch):
    hub, sent = server.hub, []
    monkeypatch.setattr(hub, "save_soon", lambda: None)

    async def broadcast(msg, exclude=None):
        sent.append(msg)
    monkeypatch.setattr(hub, "broadcast", broadcast)
    before = dict(hub.state)

    def run(*steps):
        async def go():
            await hub.apply({"playlist": "Journey: Cosmos"}, by="stage")
            for step in steps:
                await (server.scenes.next_scene(force=True) if step == "next" else hub.apply(step[0], by=step[1]))
            await asyncio.sleep(0)
        sent.clear()
        asyncio.run(go())
        return hub.state, sent
    yield run
    hub.state.update(before)
    hub.held.clear()


def test_a_scene_brings_its_values(play):
    state, _ = play("next", "next")
    assert state["strength"] == 0.6 and state["hue"] == 4


@pytest.mark.parametrize("by", ["stage", "remote", "midi"])
def test_the_hand_keeps_its_slider(play, by):
    state, sent = play("next", ({"strength": 1.0}, by), "next", "next")
    assert state["strength"] == 1.0
    assert state["hue"] == 6 and state["prompt"].startswith("planet")      # everything else goes on with the journey
    assert {"held": ["Transformation"]} in sent


def test_what_no_hand_set_is_not_kept(play):
    state, _ = play("next", ({"strength": 0.9}, None), "next")             # the autopilot
    assert state["strength"] == 0.6


def test_another_playlist_or_the_reset_lets_go(play):
    state, sent = play(({"strength": 1.0}, "stage"), ({"playlist": "Journey: Cosmos"}, "stage"), "next")
    assert state["strength"] == 0.45 and {"held": []} in sent
    state, _ = play(({"strength": 1.0}, "stage"), ({"hue": 0.0}, "reset"), "next")
    assert state["strength"] == 0.45
