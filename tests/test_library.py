"""#316, #329: the clip library (library.py) – the one list of the input "Video": the subconscious's clips (#326), any
video put into the library folder (its title from the file name, its picture and length made by Dream), the clips made
from the dream (temporary until kept with 💾); favourites and collections in the config folder; deleting; the folder and
a clip in the Finder; moving earlier test folders in once (`library.py gather`). Clips are never made from a page.
Guests reach none of it (tests/test_rights.py has the routes). No model, no GPU."""
import io
import json
import os
import shutil
import subprocess

import pytest
from PIL import Image

from test_rights import client, key_of

FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


@pytest.fixture
def lib(server, monkeypatch):
    """An empty library; what Dream tells the pages, recorded; without ffmpeg the video is a stand-in file."""
    told = []
    library = server.library
    shutil.rmtree(library.folder(), ignore_errors=True)
    shutil.rmtree(library._thumbs(), ignore_errors=True)
    with __import__("contextlib").suppress(OSError):
        os.remove(library._store_file())
    library.temps.clear()

    async def broadcast(msg, exclude=None, only=None):
        told.append(json.loads(json.dumps(msg)))
    monkeypatch.setattr(server.hub, "broadcast", broadcast)
    if not FFMPEG:
        def encode(frames, fps, out, loop="pingpong", smooth=1):
            with open(out, "wb") as f:
                f.write(b"fake mp4 " + str(len(frames)).encode())
        monkeypatch.setattr(server.media, "encode_clip", encode)
    yield type("Lib", (), {"told": told, "lib": library, "server": server})
    library.temps.clear()


def post(server, path, body=None, role="local"):
    return client(server, role).post(path, json=body or {}, params=key_of(server, role))


def get(server, path, role="local"):
    return client(server, role).get(path, params=key_of(server, role))


def _jpeg(colour, size=(64, 48)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, colour).save(buf, "JPEG")
    return buf.getvalue()


def made(lib, prompt="a mushroom cathedral", frames=24, world="mushroom"):
    """A dream scene as the subconscious hands it over (#326: plays once, forward, its start picture as the tile)."""
    cid = lib.lib.new_id(prompt, "")
    lib.lib.add(cid, [_jpeg((i * 9 % 256, 40, 90)) for i in range(frames)],
                {"prompt": prompt, "method": "scene", "loop": "plain", "secs": frames / 24, "world": world,
                 "acts": {"action": "the cathedral breathes slowly"}}, 24, thumb=_jpeg((200, 0, 0)))
    return cid + ".mp4"


def dropped(lib, name, secs=2):
    """A video the owner put into the library folder by hand – nothing beside it."""
    os.makedirs(lib.lib.folder(), exist_ok=True)
    path = os.path.join(lib.lib.folder(), name)
    if FFMPEG:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"testsrc=size=160x90:rate=12:duration={secs}",
                        "-pix_fmt", "yuv420p", path], check=True)
    else:
        with open(path, "wb") as f:
            f.write(b"fake video " + name.encode())
    return name


def listed(server):
    return get(server, "/library", "control").json()


def test_a_workshop_clip_is_listed_with_its_title_world_and_scene(lib, server):
    cid = made(lib)
    r = listed(server)
    [c] = r["clips"]
    assert c["id"] == cid and c["title"] == "a mushroom cathedral" and c["world"] == "mushroom" and not c["temp"]
    assert "breathes slowly" in c["text"]                 # the search finds the scene's text too
    assert c["url"] == f"/library/file/{cid}" and c["thumb"] == f"/library/file/{cid[:-4]}.jpg"
    assert r["folder"].endswith("Library") and r["favs"] == [] and r["colls"] == []
    assert get(server, c["thumb"], "control").headers["content-type"] == "image/jpeg"
    assert get(server, c["url"], "control").headers["content-type"] == "video/mp4"
    assert get(server, c["url"], "guest").status_code == 403


def test_any_video_in_the_folder_is_a_clip(lib, server):
    """#329: no import – a video dropped into the folder is listed, its title from the file name."""
    dropped(lib, "Office_man with a mushroom head.mp4")
    dropped(lib, "old take.mov")
    for junk in (".hidden.mp4", "half.part.mp4", "notes.txt", "picture.jpg"):
        with open(os.path.join(lib.lib.folder(), junk), "wb") as f:
            f.write(b"x")
    titles = sorted(c["title"] for c in listed(server)["clips"])
    assert titles == ["Office man with a mushroom head", "old take"]
    c = next(c for c in listed(server)["clips"] if c["title"] == "old take")
    assert c["thumb"] == "/library/thumb/old%20take.mov"
    assert get(server, "/library/file/old%20take.mov", "control").status_code == 200
    assert get(server, "/library/file/picture.jpg", "control").status_code == 404     # not a clip's picture
    assert get(server, "/library/file/notes.txt", "control").status_code == 404


@pytest.mark.skipif(not FFMPEG, reason="needs ffmpeg")
def test_dream_makes_the_picture_and_the_length_of_a_dropped_video(lib, server):
    dropped(lib, "A fish city.mp4", secs=3)
    [c] = listed(server)["clips"]
    assert c["secs"] == pytest.approx(3, abs=0.2)
    r = get(server, c["thumb"], "control")
    assert r.status_code == 200 and r.headers["content-type"] == "image/jpeg"
    assert Image.open(io.BytesIO(r.content)).size[0] == 240
    assert len(os.listdir(lib.lib._thumbs())) == 2       # the picture and the lengths, kept – made once
    get(server, c["thumb"], "control")
    assert len(os.listdir(lib.lib._thumbs())) == 2
    assert os.listdir(lib.lib.folder()) == ["A fish city.mp4"]      # nothing written beside the owner's video


@pytest.mark.parametrize("name", ["../state.json", "..%2Fstate.json", "x.mp4", ".hidden.mp4"])
def test_only_the_librarys_own_files(lib, server, name):
    dropped(lib, ".hidden.mp4")
    assert client(server, "local").get(f"/library/file/{name}").status_code == 404
    assert client(server, "local").get(f"/library/thumb/{name}").status_code == 404


def test_a_sharpened_copy_is_not_a_clip_of_its_own(lib, server):
    cid = made(lib)
    shutil.copyfile(os.path.join(lib.lib.folder(), cid), os.path.join(lib.lib.folder(), cid[:-4] + "-1080p.mp4"))
    assert [c["id"] for c in listed(server)["clips"]] == [cid]


def test_favourites_and_collections(lib, server):
    a, b = made(lib, "a lighthouse breathes"), dropped(lib, "Ink raven.mp4")
    assert post(server, "/library/fav", {"id": a, "on": True}, "control").json() == {"ok": True}
    k = post(server, "/library/colls", {"op": "add", "name": "  Forest spirits\n"}, "control").json()["id"]
    assert post(server, "/library/colls", {"op": "put", "coll": k, "id": b, "on": True}, "control").status_code == 200
    assert post(server, "/library/colls", {"op": "put", "coll": k, "id": a, "on": True}, "control").status_code == 200
    r = listed(server)
    assert r["favs"] == [a] and r["colls"] == [{"id": k, "name": "Forest spirits", "clips": [b, a]}]
    assert {"library": {"rev": lib.lib.rev["n"]}} in lib.told
    # kept in the config folder, by file name
    with open(server.library._store_file(), encoding="utf-8") as f:
        assert json.load(f)["favs"] == [a]
    post(server, "/library/colls", {"op": "put", "coll": k, "id": b, "on": False}, "control")
    post(server, "/library/fav", {"id": a, "on": False}, "control")
    r = listed(server)
    assert r["favs"] == [] and r["colls"][0]["clips"] == [a]
    # what is refused: an unknown clip, an empty name, an unknown collection
    assert post(server, "/library/fav", {"id": "nothing.mp4", "on": True}, "control").status_code == 404
    assert post(server, "/library/fav", {"id": "../library.json", "on": True}, "control").status_code == 404
    assert post(server, "/library/colls", {"op": "add", "name": " "}, "control").status_code == 400
    assert post(server, "/library/colls", {"op": "put", "coll": "k00000000", "id": a, "on": True}, "control").status_code == 404
    assert post(server, "/library/colls", {"op": "remove", "coll": k}, "control").json() == {"ok": True}
    assert listed(server)["colls"] == [] and len(listed(server)["clips"]) == 2      # the clips stay


def test_a_selection_goes_into_a_collection_at_once(lib, server):
    a, b, c = made(lib, "a lighthouse breathes"), dropped(lib, "Ink raven.mp4"), dropped(lib, "Smoke dancer.mp4")
    k = post(server, "/library/colls", {"op": "add", "name": "Night club"}, "control").json()["id"]
    post(server, "/library/colls", {"op": "put", "coll": k, "id": b, "on": True}, "control")
    r = post(server, "/library/colls", {"op": "put", "coll": k, "ids": [a, b, c, a, "nothing.mp4", "../x"], "on": True},
             "control")
    assert r.json() == {"ok": True, "n": 4}                         # a twice, b already in: each once, in place
    assert listed(server)["colls"][0]["clips"] == [b, a, c]
    post(server, "/library/colls", {"op": "put", "coll": k, "ids": [a, c], "on": False}, "control")
    assert listed(server)["colls"][0]["clips"] == [b]
    assert post(server, "/library/colls", {"op": "put", "coll": k, "ids": ["nothing.mp4"], "on": True},
                "control").status_code == 404
    assert post(server, "/library/colls", {"op": "put", "coll": k, "ids": [a], "on": True}, "guest").status_code == 403


def test_deleting_a_clip_takes_it_out_everywhere(lib, server):
    a = made(lib)
    k = post(server, "/library/colls", {"op": "add", "name": "Night club"}, "control").json()["id"]
    post(server, "/library/colls", {"op": "put", "coll": k, "id": a, "on": True}, "control")
    post(server, "/library/fav", {"id": a, "on": True}, "control")
    assert post(server, "/library/delete", {"id": a}, "control").json() == {"ok": True}
    assert {"cmd": "gallery_removed", "arg": {"urls": [f"/library/file/{a}"]}} in lib.told   # was it the input: dream on
    assert os.listdir(lib.lib.folder()) == []                   # video, picture and description gone
    assert lib.lib.store() == {"favs": [], "colls": [{"id": k, "name": "Night club", "clips": []}]}
    assert post(server, "/library/delete", {"id": a}, "control").status_code == 404


def no_ffmpeg_needed(server, monkeypatch):
    """Without ffmpeg (the CI): the clip from the dream is encoded by a stand-in that writes a small file."""
    if FFMPEG:
        return
    real = server.media.shutil.which
    monkeypatch.setattr(server.media.shutil, "which", lambda n: "/usr/bin/" + n if n == "ffmpeg" else real(n))

    def encode(datas, fps, path, **kw):
        with open(path, "wb") as f:
            f.write(b"stand-in video")
    monkeypatch.setattr(server.media, "encode_clip", encode)


def clip_from_the_dream(server, frames=6, auto=False):
    files = [("files", (f"f{i}.jpg", _jpeg((i * 30, 80, 120), (128, 96)), "image/jpeg")) for i in range(frames)]
    return client(server, "local").post("/gallery", data={"kind": "clip", "prompt": "glass jellyfish in a sea of stars",
                                                         "fps": "12", "use": "0" if auto else "1",
                                                         "auto": "1" if auto else "0"}, files=files)


def test_a_clip_from_the_dream_is_temporary_until_kept(lib, server, monkeypatch):
    """#329: ✨ – not in the gallery (pictures only) but on top of the library, with ⌛ until 💾 keeps it."""
    no_ffmpeg_needed(server, monkeypatch)
    old = made(lib)
    r = clip_from_the_dream(server)
    assert r.status_code == 200, r.text
    gallery = server.media.gallery_list()
    assert all(g["kind"] == "img" for g in gallery)
    clips = listed(server)["clips"]
    t = clips[0]
    assert t["temp"] and t["id"].startswith("t-") and clips[1]["id"] == old
    assert t["url"].startswith("/media/g-") and "jellyfish" in t["text"] and t["secs"] == pytest.approx(10 / 12, abs=0.1)
    use = next(m for m in lib.told if m.get("cmd") == "media")
    assert use["arg"]["kind"] == "vid" and use["arg"]["clip"]["id"] == t["id"]          # the stage plays it as a clip
    # a temporary clip is no favourite and in no collection
    assert post(server, "/library/fav", {"id": t["id"], "on": True}, "control").status_code == 404
    kept = post(server, "/library/keep", {"id": t["id"]}, "control").json()["id"]
    assert kept.endswith(".mp4") and kept in os.listdir(lib.lib.folder())
    stem = kept[:-4]
    assert {stem + ".jpg", stem + ".json"} <= set(os.listdir(lib.lib.folder()))
    after = listed(server)["clips"]
    assert not any(c["temp"] for c in after)
    k = next(c for c in after if c["id"] == kept)
    assert "jellyfish" in k["text"] and k["thumb"] == f"/library/file/{server.library._q(stem + '.jpg')}"
    assert {"library": {"rev": lib.lib.rev["n"], "kept": {"from": t["id"], "to": kept}}} in lib.told
    assert post(server, "/library/keep", {"id": t["id"]}, "control").status_code == 404


def test_a_temporary_clip_can_be_deleted_and_old_ones_go(lib, server, monkeypatch):
    monkeypatch.setattr(server.library, "TEMPS_MAX", 2)
    no_ffmpeg_needed(server, monkeypatch)
    ids = [None] * 3
    for i in range(3):
        assert clip_from_the_dream(server).status_code == 200
        ids[i] = listed(server)["clips"][0]
    assert [c["id"] for c in listed(server)["clips"]] == [ids[2]["id"], ids[1]["id"]]
    gone = os.path.join(server.media.MEDIA_DIR, os.path.basename(ids[0]["url"]))
    assert not os.path.exists(gone)
    assert post(server, "/library/delete", {"id": ids[2]["id"]}, "control").json() == {"ok": True}
    assert not os.path.exists(os.path.join(server.media.MEDIA_DIR, os.path.basename(ids[2]["url"])))
    assert [c["id"] for c in listed(server)["clips"]] == [ids[1]["id"]]


def test_the_finder_only_on_this_mac(lib, server, monkeypatch):
    opened = []
    monkeypatch.setattr(server.library.sys, "platform", "darwin")
    monkeypatch.setattr(server.library, "_reveal", lambda path, select: opened.append((os.path.basename(path), select)))
    a = made(lib)
    assert post(server, "/library/reveal", {"id": a}).json() == {"ok": True}
    assert post(server, "/library/folder").json() == {"ok": True}
    assert opened == [(a, True), ("Library", False)]
    assert post(server, "/library/reveal", {"id": a}, "control").status_code == 403
    assert post(server, "/library/folder", role="control").status_code == 403


def test_gather_moves_earlier_clips_in_once_without_duplicates(lib, server, tmp_path):
    a = made(lib)
    old = tmp_path / "tests" / "measure"
    old.mkdir(parents=True)
    shutil.copyfile(os.path.join(lib.lib.folder(), a), old / "same-as-the-library.mp4")     # there already
    (old / "office man.mp4").write_bytes(b"one video")
    (old / "office man.json").write_text('{"prompt": "an office man with a mushroom head"}')
    (old / "deeper").mkdir()
    (old / "deeper" / "office man.mp4").write_bytes(b"another video, same name")
    (old / "deeper" / "copy.mp4").write_bytes(b"one video")                                 # the same content twice
    (old / "notes.txt").write_text("x")
    plan = lib.lib.gather([str(tmp_path)], move=False, say=lambda s: None)
    assert len(plan) == 2                                       # the copy of the same content counted once
    assert (old / "office man.mp4").exists()                    # only listed
    lib.lib.gather([str(tmp_path)], move=True, say=lambda s: None)
    names = set(os.listdir(lib.lib.folder()))
    assert {"office man.mp4", "office man.json", "office man 2.mp4"} <= names
    assert not (old / "office man.mp4").exists() and (old / "deeper" / "copy.mp4").exists()
    assert "same-as-the-library.mp4" not in names
    titles = {c["title"] for c in listed(server)["clips"]}
    assert "an office man with a mushroom head" in titles and "office man 2" in titles
    assert lib.lib.gather([str(tmp_path)], move=True, say=lambda s: None) == []       # once: nothing more to move


@pytest.mark.parametrize("path", ["/library/jobs", "/library/hold", "/library/20261204-010203-sea-ab12/replace",
                                  "/library/20261204-010203-sea-ab12/sharpen", "/library/x/use"])
def test_no_page_makes_a_clip(lib, server, path):
    """The concept of 2026-12-04: clips are made in the background by the subconscious only (dream-subconscious)."""
    assert post(server, path, {"method": "camera", "prompt": "a fish city"}).status_code in (404, 405)
    assert not hasattr(server, "clipqueue")


def test_guests_never_hear_what_the_deck_plays(server):
    """The titles of the owner's clips reach this Mac and Dream Control only (rights.scrub)."""
    st = {"cmd": "clipdeck", "arg": {"id": "Lantern keeper.mp4", "title": "Lantern keeper"}}
    assert server.rights.scrub("guest", st) is None and server.rights.scrub("control", st) == st
    m = {"cmd": "media", "arg": {"kind": "vid", "url": "/media/g-1.mp4", "clip": {"title": "x"}}}
    assert server.rights.scrub("guest", m) == {"cmd": "media", "arg": {"kind": "vid", "url": "/media/g-1.mp4"}}


@pytest.mark.skipif(not FFMPEG, reason="needs ffmpeg")
def test_a_scene_is_a_real_video_that_plays_once(lib, server):
    cid = made(lib, frames=48)
    path = os.path.join(lib.lib.folder(), cid)
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                            "stream=nb_read_frames,codec_name,pix_fmt", "-of", "json", path],
                           capture_output=True, text=True, check=True)
    s = json.loads(probe.stdout)["streams"][0]
    assert int(s["nb_read_frames"]) == 48                    # forward only, no way back
    assert s["codec_name"] == "h264" and s["pix_fmt"] == "yuv420p"   # what every browser plays


def test_the_stage_plays_through_the_clip_deck():
    """The stage's side: the deck in the card "Input", its player on the video input, Dream Control's commands, the
    crossfade of every change, the status for Dream Control."""
    page = open(os.path.join(os.path.dirname(__file__), "..", "static", "index.html"), encoding="utf-8").read()
    assert 'id="clipdeck"' in page and "DreamClipDeck.mount($('clipdeck')" in page and "DreamClipPlay.create(" in page
    assert "switchTo: secs => softSwitch(false, secs)" in page and "DreamSoft.oldShare(now - (soft.start || (soft.start = now)), soft.secs)" in page
    assert "if (c === 'clip' && arg)" in page and "sendCtl({ cmd: 'clipdeck', arg: st })" in page
    assert "addEventListener('ended', () => clipPlay.ended())" in page
    assert "library.js" not in page and "DreamLibrary" not in page


def picture(server, auto=False, shade=0):
    files = [("files", ("p.jpg", _jpeg((shade, 80, 120), (128, 96)), "image/jpeg"))]
    return client(server, "local").post("/gallery", data={"kind": "img", "prompt": "a lighthouse at night",
                                                         "use": "0", "auto": "1" if auto else "0"}, files=files)


def test_pictures_made_by_themselves_go_onto_a_stack_of_five_not_into_the_gallery(lib, server, monkeypatch):
    """#352: the automatic's stack – at most STACK_MAX, a new one replaces the oldest (its files go); the gallery keeps
    what was made by hand; a picture of the stack can be shown and saved like one of the gallery."""
    media = server.media
    monkeypatch.setattr(media, "stack", [])
    monkeypatch.setattr(media, "gallery", [])
    assert media.STACK_MAX == 5 and server.library.AUTO_TEMPS_MAX == 5
    by_hand = picture(server).json()["id"]
    autos = [picture(server, auto=True, shade=i * 20).json() for i in range(media.STACK_MAX + 2)]
    assert [g["id"] for g in media.gallery_list()] == [by_hand]
    assert [g["id"] for g in media.stack_list()] == [a["id"] for a in reversed(autos[-media.STACK_MAX:])]
    assert {"stack": media.stack_list()} in lib.told
    for a in autos[:2]:
        assert not os.path.exists(os.path.join(media.MEDIA_DIR, os.path.basename(a["url"])))
    assert os.path.exists(os.path.join(media.MEDIA_DIR, os.path.basename(autos[-1]["url"])))
    lib.told.clear()
    assert client(server, "local").post(f"/gallery/{autos[-1]['id']}/use").status_code == 200
    assert any(m.get("cmd") == "media" and m["arg"]["url"] == autos[-1]["url"] for m in lib.told)
    monkeypatch.setattr(media, "SAVE_DIR", os.path.join(media.MEDIA_DIR, "saved-for-good"))
    assert client(server, "local").post(f"/gallery/{autos[-1]['id']}/save").json()["saved"]
    assert media.stack_list()[0]["saved"] and lib.told[-1] == {"stack": media.stack_list()}
    assert client(server, "local").post(f"/gallery/{autos[0]['id']}/use").status_code == 404     # replaced: gone
    # clips made by themselves are on the stack too, and a guest never hears the stack
    no_ffmpeg_needed(server, monkeypatch)
    c = clip_from_the_dream(server, auto=True).json()
    assert [g["id"] for g in media.stack_list() if g["kind"] == "clip"] == [c["id"]]
    assert server.rights.scrub("guest", {"stack": media.stack_list()}) is None
    assert server.rights.scrub("control", {"stack": media.stack_list()}) == {"stack": media.stack_list()}


def test_clips_made_by_themselves_keep_only_the_last_few(lib, server, monkeypatch):
    """#352: the stage shows them itself when their moment comes (not fed in at once); only the newest
    AUTO_TEMPS_MAX stay – their files go –, a clip made by hand stays beside them, and 💾 keeps one for good."""
    no_ffmpeg_needed(server, monkeypatch)
    by_hand = clip_from_the_dream(server).json()["id"]
    lib.told.clear()
    autos = [clip_from_the_dream(server, auto=True).json() for _ in range(server.library.AUTO_TEMPS_MAX + 2)]
    assert all(a["clip"]["id"] == a["id"] and a["clip"]["temp"] for a in autos)       # the stage plays it as a clip
    assert not any(m.get("cmd") == "media" for m in lib.told)                          # … when its moment comes
    temps = [c["id"] for c in listed(server)["clips"] if c["temp"]]
    assert temps == [a["id"] for a in reversed(autos[-server.library.AUTO_TEMPS_MAX:])] + [by_hand]
    for a in autos[:2]:
        assert not os.path.exists(os.path.join(server.media.MEDIA_DIR, os.path.basename(a["url"])))
    kept = post(server, "/library/keep", {"id": autos[-1]["id"]}, "control").json()["id"]
    assert kept in os.listdir(lib.lib.folder())
    clip_from_the_dream(server, auto=True)
    assert kept in [c["id"] for c in listed(server)["clips"]]                          # kept: no longer counted
