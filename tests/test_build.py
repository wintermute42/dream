"""#262: which code this Dream runs (build.py) – the fingerprint every page asks for when it loads and now and then:
only code changes it; every role reaches it; DREAM_RELOAD=manual keeps unattended pages from reloading by themselves."""
import os

from test_rights import client, key_of  # noqa: F401


def tree(base, files: dict) -> str:
    for rel, text in files.items():
        path = os.path.join(base, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
    return str(base)


def test_the_fingerprint_follows_the_code_and_nothing_else(server, tmp_path):
    b = server.build
    root = tree(tmp_path, {"server.py": "x = 1\n", "static/index.html": "<p>stage</p>", "static/world-a.js": "a()",
                           "static/i18n/de.json": "{}", "notes.txt": "not code", "tests/test_x.py": "pass"})
    first = b.compute(root)
    assert len(first) == 12 and int(first, 16) >= 0
    assert b.compute(root) == first                                       # read again (a restart): the same
    tree(tmp_path, {"notes.txt": "changed", "tests/test_x.py": "changed", "static/picture.jpg": "a picture"})
    assert b.compute(root) == first                                       # neither notes, tests nor pictures count
    for rel in ("server.py", "static/index.html", "static/world-a.js", "static/i18n/de.json"):
        before = b.compute(root)
        with open(os.path.join(root, rel), "a") as f:
            f.write(" ")
        assert b.compute(root) != before, rel                             # every part, page, script and translation
    before = b.compute(root)
    tree(tmp_path, {"static/new.js": "n()"})
    assert b.compute(root) != before                                      # a new file too
    os.rename(os.path.join(root, "static/new.js"), os.path.join(root, "static/renamed.js"))
    assert b.compute(root) != before


def test_dream_runs_its_own_code(server):
    assert server.build.ID == server.build.compute(os.path.dirname(server.build.__file__))


def test_every_page_may_ask(server):
    for role in ("local", "guest", "eyes", "window"):         # (Dream Control: tests/test_rights.py, over https)
        r = client(server, role).get("/build", params=key_of(server, role))
        assert r.status_code == 200, role
        assert r.json() == {"build": server.build.ID, "auto": server.build.AUTO}
    assert client(server, "none").get("/build", params=key_of(server, "none")).status_code in (401, 403)


def test_reload_manual(server, monkeypatch):
    monkeypatch.setattr(server.build, "AUTO", False)
    assert client(server, "local").get("/build").json()["auto"] is False
