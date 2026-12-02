"""What the stage tells Dream about the room, every few seconds (#295, #297): the music's numbers (tempo, how loud
against the last minutes, a break or a drop, its character) and the movement's energy – numbers only, never a sound,
never a picture. The parts that ask Claude read them from here (`now`); nothing here asks anyone."""
import math
import time

STALE = 20.0                       # seconds after which what the stage said no longer counts (stage gone, music off)
SECTIONS = ("", "break", "drop")
CHARS = ("", "calm", "driving", "broken", "dark", "bright")

room: dict = {"t": 0.0, "music": None, "move": None, "history": []}


def _unit(v) -> float:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return 0.0
    return min(1.0, max(0.0, f)) if math.isfinite(f) else 0.0


def take(m) -> None:
    """One report of the stage: {"music": {on, bpm, energy, section, char} | null, "move": {e, c} | null}."""
    if not isinstance(m, dict):
        return
    mu, mv = m.get("music"), m.get("move")
    music = None
    if isinstance(mu, dict) and mu.get("on"):
        try:
            bpm = float(mu.get("bpm") or 0)
        except (TypeError, ValueError):
            bpm = 0.0
        music = {"bpm": round(bpm) if math.isfinite(bpm) and 40 <= bpm <= 220 else 0, "energy": round(_unit(mu.get("energy")), 2),
                 "section": mu.get("section") if mu.get("section") in SECTIONS else "",
                 "char": mu.get("char") if mu.get("char") in CHARS else ""}
    move = {"energy": round(_unit(mv.get("e")), 2), "conf": round(_unit(mv.get("c")), 2)} if isinstance(mv, dict) else None
    now = time.time()
    hist = [h for h in room["history"] if now - h[0] < 60][-11:]
    if music:
        hist.append((now, music["energy"]))
    room.update(t=now, music=music, move=move, history=hist)


def trend(hist: list) -> str:
    """The music's energy over the last minute: rising, falling or flat (the first third against the last)."""
    if len(hist) < 3:
        return "flat"
    k = max(1, len(hist) // 3)
    a = sum(e for _, e in hist[:k]) / k
    b = sum(e for _, e in hist[-k:]) / k
    return "rising" if b - a > 0.12 else "falling" if a - b > 0.12 else "flat"


def now() -> dict:
    """What is true in the room right now: {"music": {...} or None, "movement": {...} or None}."""
    if time.time() - room["t"] > STALE:
        return {"music": None, "movement": None}
    music = {**room["music"], "trend": trend(room["history"])} if room["music"] else None
    return {"music": music, "movement": room["move"]}
