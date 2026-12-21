"""#306: the output windows show one stage only – the stage window the owner used last. A second stage window (a
forgotten tab, another browser with another camera) must not feed the beamer."""
import io
import json

from PIL import Image
from starlette.testclient import TestClient


def jpeg(colour: str) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (64, 36), colour).save(buf, "JPEG")
    return buf.getvalue()


def colour_of(data: bytes) -> tuple:
    return Image.open(io.BytesIO(data)).convert("RGB").getpixel((32, 18))


def feeds(ws) -> bool:
    """The stage's next word about whether it feeds the outputs."""
    while True:
        m = json.loads(ws.receive_text())
        if "feeds" in m:
            return m["feeds"]


def picture(view) -> bytes:
    while True:
        m = view.receive()
        if m.get("bytes"):
            return m["bytes"]


def test_only_one_stage_feeds_the_outputs(server, monkeypatch):
    monkeypatch.setitem(server.hub.state, "syphon", False)
    monkeypatch.setitem(server.output.shown, "frame", None)
    local = TestClient(server.app, base_url="http://127.0.0.1:7860", client=("127.0.0.1", 50001))
    with local.websocket_connect("ws://127.0.0.1:7860/out") as one, local.websocket_connect("ws://127.0.0.1:7860/view") as view:
        assert feeds(one) is True                      # the first stage feeds
        with local.websocket_connect("ws://127.0.0.1:7860/out") as two:
            assert feeds(two) is False                 # a second one waits
            assert feeds(one) is True
            two.send_text(json.dumps({"morph": None, "n": 1}))
            two.send_bytes(jpeg("red"))                # not passed on
            one.send_text(json.dumps({"morph": None, "n": 7}))
            one.send_bytes(jpeg("blue"))
            words = []
            while (m := view.receive()).get("text"):
                words.append(json.loads(m["text"]))
            assert {"morph": None, "n": 1} not in words and {"morph": None, "n": 7} in words   # the feeding stage's word only
            assert colour_of(m["bytes"])[2] > 200
            two.send_text('{"lead":true}')             # the owner clicks into the second window: it takes over
            assert feeds(two) is True and feeds(one) is False
            one.send_bytes(jpeg("blue"))
            two.send_bytes(jpeg("red"))
            assert colour_of(picture(view))[0] > 200
        # the feeding stage closed: the next one that sends takes over
        one.send_bytes(jpeg("lime"))
        assert colour_of(picture(view))[1] > 200


def stage_word(view):
    """The output window's next word about whether a stage is open (#362)."""
    while True:
        m = view.receive()
        if m.get("text") and "stage" in json.loads(m["text"]):
            return json.loads(m["text"])["stage"]


def test_outputs_hear_whether_a_stage_is_open(server, monkeypatch):
    """#362: "waiting for pictures" shows only while no stage is open – a picture that stands still is no reason."""
    monkeypatch.setitem(server.hub.state, "syphon", False)
    monkeypatch.setitem(server.output.shown, "frame", None)
    local = TestClient(server.app, base_url="http://127.0.0.1:7860", client=("127.0.0.1", 50001))
    with local.websocket_connect("ws://127.0.0.1:7860/view") as view:
        assert stage_word(view) is False               # nobody sends yet
        with local.websocket_connect("ws://127.0.0.1:7860/out") as one:
            assert feeds(one) is True
            assert stage_word(view) is True
            with local.websocket_connect("ws://127.0.0.1:7860/out") as two:
                assert feeds(two) is False
            one.send_bytes(jpeg("blue"))
            words = []
            while (m := view.receive()).get("text"):
                words.append(json.loads(m["text"]))
            assert not [w for w in words if "stage" in w], "a second stage leaving says nothing: one is still open"
            assert colour_of(m["bytes"])[2] > 200
        assert stage_word(view) is False               # the last stage closed
    page = open(server.config.HERE + "/static/output.html", encoding="utf-8").read()
    assert "hideHint" not in page and "'stage' in m && !m.stage" in page
