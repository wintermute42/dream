"""The quiet tap for a local logbook (logtap.py): nothing without DREAM_LOGBOOK, never for another device, at most one
picture a second, hints of what the dream does."""
import io
import json

import pytest
from PIL import Image
from starlette.testclient import TestClient
from starlette.websockets import WebSocketDisconnect


def jpeg(colour: str) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (32, 18), colour).save(buf, "JPEG")
    return buf.getvalue()


def local(server):
    return TestClient(server.app, base_url="http://127.0.0.1:7860", client=("127.0.0.1", 50002))


def test_without_the_variable_nothing_is_tapped(server, monkeypatch):
    monkeypatch.delenv("DREAM_LOGBOOK", raising=False)
    with pytest.raises(WebSocketDisconnect):
        with local(server).websocket_connect("ws://127.0.0.1:7860/view?as=log") as tap:
            tap.receive_text()
    assert not server.logtap.taps


def test_another_device_gets_no_tap(server, monkeypatch):
    monkeypatch.setenv("DREAM_LOGBOOK", "1")
    other = TestClient(server.app, base_url="http://192.168.0.20:7860", client=("192.168.0.20", 50003))
    with pytest.raises(WebSocketDisconnect):
        with other.websocket_connect("ws://192.168.0.20:7860/view?as=log") as tap:
            tap.receive_text()


def test_the_tap_hears_the_dream_and_one_picture_a_second(server, monkeypatch):
    monkeypatch.setenv("DREAM_LOGBOOK", "1")
    monkeypatch.setitem(server.hub.state, "syphon", False)
    monkeypatch.setitem(server.output.shown, "frame", None)
    monkeypatch.setitem(server.logtap.last, "at", 0.0)
    c = local(server)
    with c.websocket_connect("ws://127.0.0.1:7860/out") as stage, c.websocket_connect("ws://127.0.0.1:7860/view?as=log") as tap:
        hello = json.loads(tap.receive_text())["log"]
        assert hello["kind"] == "hello" and hello["world"] == server.hub.state["world"]
        stage.send_bytes(jpeg("red"))
        stage.send_bytes(jpeg("blue"))           # within the second: not passed on
        stage.send_text(json.dumps({"fx": {}}))  # a word of the stage is not for the tap
        first = tap.receive()
        assert first.get("bytes")
        server.logtap.hint("drop")
        assert json.loads(tap.receive_text())["log"]["kind"] == "drop"
        server.logtap.changed(server.hub.state, ("prompt",))
        said = json.loads(tap.receive_text())["log"]
        assert said["kind"] == "set" and said["prompt"] == server.hub.state["prompt"] and "world" not in said
    assert not server.logtap.taps
