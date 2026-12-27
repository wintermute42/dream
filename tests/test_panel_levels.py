"""#372: the panel in three levels (/panel). Its table (static/panel/levels.js) gives every setting of
settings.SETTINGS a place – on the surface, in the detail tray or on the settings page – and the page is this Mac's."""
import json
import os
import shutil
import subprocess

import pytest

import settings
from test_rights import client  # noqa: F401

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASK = """
import * as L from './static/panel/levels.js';
const keys = JSON.parse(process.argv[1]);
const named = L.ITEMS.map(L.settingOf).filter(Boolean);
console.log(JSON.stringify({ missing: L.missing(keys),
  unknown: [...named, ...Object.keys(L.BY_PART), ...L.INTERNAL, ...Object.keys(L.DROPPED)].filter(k => !keys.includes(k)) }));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_every_setting_has_a_place_in_the_table():
    out = subprocess.run(["node", "--input-type=module", "-e", ASK, json.dumps(list(settings.SETTINGS))],
                         cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    told = json.loads(out.stdout)
    assert told["missing"] == [], "a new setting gets a row in static/panel/levels.js"
    assert told["unknown"] == [], "the table names a setting that does not exist"


def test_the_page_is_served_and_loads_its_parts(server):
    with open(os.path.join(ROOT, "static", "panel.html"), encoding="utf-8") as f:
        page = f.read()
    for part in ("/static/panel/panel.js", "/static/panel/panel.css", "/static/statusbar.js", "/static/resting.js"):
        assert part in page
        assert os.path.exists(os.path.join(ROOT, part.lstrip("/")))
    assert client(server, "local").get("/panel").status_code == 200
    for role in ("control", "guest", "eyes"):
        assert client(server, role).get("/panel").status_code in (403, 404)
