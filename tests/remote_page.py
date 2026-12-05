"""#256: what Dream Control (static/remote.html) draws from the settings' schema – read from the page's marks
(`data-ui`, `data-ui-card`) and static/ui/remote.js, for the tests that hold the page against the panel and the table.
The widget a setting gets follows static/ui/setting.js: as the mark says, else a switch for a bool, a list for a text
with values or a number with names or steps, a text field for a text, a slider for a number."""
import os
import re
from html.parser import HTMLParser

import settings

STATIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")


def read(name: str) -> str:
    with open(os.path.join(STATIC, name), encoding="utf-8") as f:
        return f.read()


def kind(key: str, as_: str | None) -> str:
    s = settings.SETTINGS[key]
    if as_:
        return as_
    if s.kind == "bool":
        return "check"
    if s.kind == "text":
        return "select" if s.names or s.choices or s.listed else "text"
    return "select" if s.names or s.steps else "slider"


class Marks(HTMLParser):
    """Every mark of the page: its settings, their ids, how they are drawn, and whether it stands where only Dream
    Control looks (data-only="control" on it or around it)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.open, self.marks = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        only = a.get("data-only") == "control" or any(o for _, o in self.open)
        if "data-ui" in a:
            names, ids, as_ = a["data-ui"].split(), (a.get("data-ids") or "").split(), (a.get("data-as") or "").split()
            for i, k in enumerate(names):
                how = (as_[i] if len(as_) > 1 else as_[0]) if as_ else None
                self.marks.append({"key": k, "id": ids[i] if i < len(ids) else k, "kind": kind(k, how),
                                   "values": (a.get("data-values") or "").split() or None, "control_only": only})
        if "data-ui-card" in a:
            self.marks += card(a["data-ui-card"], only or a.get("data-only") == "control")
        if tag not in ("input", "br", "img", "meta", "link", "hr"):
            self.open.append((tag, a.get("data-only") == "control"))

    def handle_endtag(self, tag):
        while self.open and self.open.pop()[0] != tag:
            pass


def card(name: str, only: bool) -> list:
    """The settings of a card that static/ui/remote.js draws whole (CARDS)."""
    src = read("ui/remote.js")
    body = re.search(r"\n  " + name + r": \(.*?\n  </\$\{Card\}>`,", src, re.S).group(0)
    card_only = 'only="control"' in body.split("\n")[1] or only
    return [{"key": k, "id": i or k, "kind": kind(k, a or None), "values": None, "control_only": card_only}
            for k, a, i in re.findall(r'<\$\{Setting\} store=\$\{store\} name="(\w+)"(?: as="(\w+)")?(?: id="([\w-]+)")?', body)]


def drawn() -> list:
    m = Marks()
    m.feed(read("remote.html"))
    return m.marks


def ids() -> set:
    """The ids of the drawn controls (a row of buttons is a group, not a control of its own)."""
    return {d["id"] for d in drawn() if d["kind"] != "seg"}


def options(key: str) -> list:
    """The values the drawn control of a setting offers (as text, as in an <option>)."""
    s = settings.SETTINGS[key]
    vals = [v for v, _ in s.names] if s.names else list(s.choices or s.steps or ())
    return [str(v) for v in vals]


def seg_values(key: str) -> list:
    """The values of a setting's rows of buttons on the page."""
    out = []
    for d in drawn():
        if d["key"] == key and d["kind"] == "seg":
            out += d["values"] or options(key)
    return out
