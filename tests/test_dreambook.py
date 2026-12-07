"""#340 the dream book: a private page of every dream (dreambook.py), started and kept by the subconscious's service,
opened from the menu bar; an AI picture the owner marked as showing no real person may be a dream's start picture
itself. No model, no GPU, no real Claude, no real service: stand-ins; invented dreams, pictures and impressions only."""
import json
import os
import threading
import urllib.error
import urllib.request

import pytest
from PIL import Image

import diary
import dreambook as db
import i18n
import subconscious as ws
from test_subconscious import Painter, acts, invented, made, near, scene  # noqa: F401

pytestmark = pytest.mark.usefixtures("server")


# ---------- an AI picture as the start picture ----------
def test_an_ai_picture_is_marked_only_with_a_picture(tmp_path):
    assert ws.main(["impression", "add", "a lighthouse of folded paper", "--ai"]) == 0
    assert ws.main(["impression", "add", "a paper boat", "--ai", "--picture", invented(tmp_path / "a.jpg", (20, 90, 200))]) == 0
    assert ws.main(["impression", "add", "a harbour at dusk", "--picture", invented(tmp_path / "p.jpg", (200, 90, 20))]) == 0
    marks = [(x["text"], x["ai"]) for x in diary.pending()]
    assert marks == [("a lighthouse of folded paper", False), ("a paper boat", True), ("a harbour at dusk", False)]


def test_an_ai_picture_begins_the_dream_as_it_is(made, tmp_path):  # noqa: F811
    one = ws.add_impression("", invented(tmp_path / "a.jpg", (20, 90, 200), (1200, 1600)), ai=True)
    s = scene(**acts(), influence={"text": "", "kind": "", "picture": one["picture"], "ai": True}, variants=3)
    assert s["own_start"] and not ws.close_to_photo(s)
    ws.enqueue(s)
    parts = [p for p, _, _ in ws.parts_of(s)]
    assert parts[0] == "start" and "memory" not in parts and "pick" not in parts
    p = Painter()
    ws.run_scene(s, p)
    assert not [c for c in p.calls if c[0] in ("still", "restyle", "face")]      # nothing painted over it
    start = Image.open(os.path.join(ws.scene_dir(s["id"]), "start.png"))
    assert start.size == ws.STILL_SIZE and near(start.getpixel((10, 10)), (20, 90, 200))   # fitted, never squeezed
    assert [c[1][0] for c in p.calls if c[0] == "motion"] == ["A", "C"]


def test_a_picture_not_marked_is_never_shown(tmp_path):
    one = ws.add_impression("", invented(tmp_path / "p.jpg", (250, 250, 250)))
    s = scene(**acts(), influence={"text": "", "kind": "", "picture": one["picture"], "ai": False})
    assert not s["own_start"] and ws.close_to_photo(s)                          # painted anew along its outlines


# ---------- the service keeps the book ----------
class Proc:
    def __init__(self):
        self.code = None

    def poll(self):
        return self.code

    def terminate(self):
        self.code = -15

    def wait(self, timeout=None):
        return self.code


def test_the_service_keeps_the_book_running(capsys):
    now, made_ = [1000.0], []

    def spawn(port):
        made_.append(port)
        return Proc()
    b = ws.Book(spawn=spawn, clock=lambda: now[0])
    b.keep(8795)
    b.keep(8795)
    assert made_ == [8795] and b.running()
    now[0] += 60
    b.proc.code = 1                                   # it ended after a while: started again at once
    b.keep(8795)
    assert made_ == [8795, 8795]
    now[0] += 5
    b.proc.code = 1                                   # it ended at once (its port taken): a pause first
    b.keep(8795)
    assert made_ == [8795, 8795] and "again in" in capsys.readouterr().out
    now[0] += ws.Book.PAUSE_S + 1
    b.keep(8795)
    assert made_ == [8795, 8795, 8795]
    old = b.proc
    b.keep(8796)                                      # another port: the old one ends
    assert old.code == -15 and made_[-1] == 8796
    b.keep(0)                                         # off
    assert not b.running() and made_[-1] == 8796
    b.keep(8796)
    b.stop()
    assert not b.running()


def test_the_book_can_be_turned_off_and_opened_from_the_menu(monkeypatch):
    assert ws.book_port() == 8795
    assert ("book", i18n.t("Open the dream book"), True) in ws.menu({"service": None})["actions"]
    assert ws.main(["plan", "--book", "0"]) == 0 and ws.book_port() == 0 and ws.book_url() == ""
    assert ("book", i18n.t("Open the dream book"), False) in ws.menu({"service": None})["actions"]
    assert ws.main(["book"]) == 1
    monkeypatch.setenv("DREAM_BOOK_PORT", "8899")
    assert ws.book_port() == 8899 and ws.book_url() == "http://127.0.0.1:8899/?start"
    monkeypatch.setenv("DREAM_BOOK_PORT", "80")       # never a system port
    assert ws.book_port() == 0


# ---------- the page ----------
@pytest.fixture
def book(monkeypatch):
    """The book on a free port of 127.0.0.1, with one invented dream; the service's command is a stand-in."""
    lib = db.library_dir()
    os.makedirs(lib, exist_ok=True)
    stem = "20261201-210000-a-whale-of-glass-1a2b"
    with open(os.path.join(lib, stem + ".mp4"), "wb") as f:
        f.write(b"mp4")
    q = {"id": "1a2b3c4d", "v": 2, "title": "A whale of glass", "clip": stem, "state": "done", "look": "ink",
         "model": "sdxl", "meaning": "a library breathes", "start": "a whale in a library",
         "acts": [{"prompt": "it swims", "frames": 49, "way": "motion"}, {"prompt": "it opens", "frames": 25, "way": "camera"}]}
    os.makedirs(db.sub_state(), exist_ok=True)
    with open(os.path.join(db.sub_state(), "queue.json"), "w") as f:
        json.dump([q], f)
    calls = []
    monkeypatch.setattr(db, "run_service", lambda *a, **k: (calls.append(a), (True, ""))[1])
    srv = db.ThreadingHTTPServer(("127.0.0.1", 0), db.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield {"url": f"http://127.0.0.1:{srv.server_port}", "stem": stem, "calls": calls}
    srv.shutdown()
    srv.server_close()


def get(url, cookie=""):
    req = urllib.request.Request(url, headers={"Cookie": cookie} if cookie else {})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def post(url, body: dict, headers: dict):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def test_the_pages_show_the_dreams_in_the_owners_language(book):
    for path in ("/", "/q", "/a", f"/d/{book['stem']}"):
        code, html = get(book["url"] + path, "dream-lang=de")
        assert code == 200, path
    assert 'lang="de"' in html and "A whale of glass" in html and "Wie er entstand" in html
    code, html = get(book["url"] + f"/d/{book['stem']}", "dream-lang=en")
    assert "How it came to be" in html and '"Acts": "Acts"' in html
    code, html = get(book["url"] + f"/d/{book['stem']}", "dream-lang=de")
    assert '"Acts": "Akte"' in html                  # the script's texts come translated with the page
    assert get(book["url"] + "/d/nothing-here")[0] == 404
    assert get(book["url"] + "/m/..%2Fsecret.mp4")[0] == 404
    assert get(book["url"] + "/ip/../../x")[0] == 404


def test_changes_come_only_from_the_page_itself(book):
    u, ok = book["url"], {"X-Dreambook": "1", "Origin": book["url"]}
    assert post(u + "/api/i/add", {"text": "a heron"}, {})[0] == 403                     # no header: a form elsewhere
    assert post(u + "/api/i/add", {"text": "a heron"}, {"X-Dreambook": "1", "Origin": "http://example.test"})[0] == 403
    assert post(u + "/api/i/add", {"text": ""}, ok)[0] == 400
    assert post(u + "/api/i/add", {"text": "a heron", "kind": "scene", "ai": True}, ok) == (200, {"ok": True})
    assert book["calls"][-1] == ("impression", "add", "--kind", "scene", "--", "a heron")   # no picture: no --ai
    pic = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    assert post(u + "/api/i/add", {"text": "", "picture": pic, "ai": True}, ok)[0] == 200
    args = book["calls"][-1]
    assert args[:2] == ("impression", "add") and "--ai" in args and "--picture" in args
    assert not os.path.exists(args[args.index("--picture") + 1])                         # the copy here is gone at once
    assert post(u + "/api/i/zzzz/remove", {}, ok)[0] == 404
