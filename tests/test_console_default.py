"""#357: the new panel is Dream's start page. `/` serves it; it holds the stage (the old panel's page, `/setup?embed=1`)
in a frame, so it computes itself and reads the music and the body without another window; the old panel is that
page's own, shown as the setup over the new one. `/?stage=1` stays the stage alone (dream.sh --stage), `/console`
(the prototype's address) leads to `/`. What is not built yet is not shown."""
import os
import re

from starlette.testclient import TestClient

STATIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")


def read(name: str) -> str:
    with open(os.path.join(STATIC, name), encoding="utf-8") as f:
        return f.read()


def local(server):
    return TestClient(server.app, base_url="http://127.0.0.1:7860", client=("127.0.0.1", 50003))


def test_the_start_page_is_the_new_panel(server):
    c = local(server)
    assert c.get("/").text == read("console.html")
    assert c.get("/?stage=1").text == read("index.html")          # the stage alone, as before (dream.sh --stage)
    assert c.get("/setup").text == read("index.html")             # the old panel: the setup
    r = c.get("/console", follow_redirects=False)
    assert r.status_code == 307 and r.headers["location"] == "/"


def test_the_new_panel_holds_the_stage_and_the_setup_is_its_page():
    page, code = read("console.html"), read("console.js")
    assert '<iframe id="stage"' in page and "camera; microphone; fullscreen" in page   # the stage may use camera and microphone
    assert "$('stage').src = '/setup?embed=1'" in code
    assert "window.opener" not in code, "no second window: the stage is in the frame"
    assert "DreamBridge.console" in code and "contentWindow" in code
    stage = read("index.html")
    # embedded, the stage shows its picture only; its panel only as the setup, and its "new panel" button leads back
    assert "params.get('embed') === '1'" in stage and "setup: on =>" in stage and "embedHost.back()" in stage
    assert "window.open('/console'" not in stage, "never a second stage window beside this one"


def test_what_is_not_built_is_not_shown():
    code = read("console.js")
    assert "cmd: null" not in code, "a trigger without a command (planned) is not offered"
    assert "C.MAIN.filter(m => m.key)" in code, "a main slider without a setting is not drawn"
    assert "not there yet" not in code and "planned" not in read("console.html")


def test_the_fine_settings_are_windows_and_the_layout_fixed():
    page, css = read("console.html"), read("console.css")
    assert '<dialog id="finedlg"' in page
    assert all(d.count('data-title="') == 1 for d in re.findall(r'<details class="fine"[^>]*>', page))
    # on a laptop-sized window and larger the page itself never scrolls; a part scrolls inside itself
    assert "@media (min-width: 1200px) and (min-height: 760px)" in css and "html, body { height: 100%; overflow: hidden; }" in css
