"""#262: which code this Dream runs. At the start Dream reads its own code once – every page, script and style of
static/ and every part (*.py) beside server.py – and names it with a short fingerprint (`ID`). A page asks for it when
it loads (`GET /build`, every role: the stage, Dream Control, a guest's remote, the output window, Dreamy Eyes, a dream
window) and again now and then (static/reloadnote.js): when the answer differs from the one it was loaded with, Dream
was updated and restarted since, and the page still runs the old code. Only code changes the fingerprint – a restart
without an update, a setting, a picture or a saved file never does.

`AUTO`: whether the pages nobody operates (output window, Dreamy Eyes, dream windows) reload by themselves in a quiet
moment after an update (the default) – DREAM_RELOAD=manual makes them show the note like every other page."""
import hashlib
import os

import config
from web import app

CODE = (".py", ".js", ".mjs", ".html", ".css", ".json", ".webmanifest", ".svg")


def compute(root: str) -> str:
    """The fingerprint of the code under root: its parts (*.py) and everything in static/ – 12 hex digits."""
    h = hashlib.sha256()
    files = [f for f in os.listdir(root) if f.endswith(".py")]
    for base, dirs, names in os.walk(os.path.join(root, "static")):
        dirs.sort()
        files += [os.path.relpath(os.path.join(base, n), root) for n in names if n.endswith(CODE)]
    for rel in sorted(files):
        try:
            with open(os.path.join(root, rel), "rb") as f:
                data = f.read()
        except OSError:                                # gone between listing and reading: counted as nothing
            continue
        h.update(rel.replace(os.sep, "/").encode() + b"\0" + hashlib.sha256(data).digest())
    return h.hexdigest()[:12]


ID = compute(config.HERE)
AUTO = os.environ.get("DREAM_RELOAD", "auto").strip().lower() != "manual"


@app.get("/build")
def build():
    """#262: the fingerprint of the code this Dream runs, and whether unattended pages reload by themselves."""
    return {"build": ID, "auto": AUTO}
