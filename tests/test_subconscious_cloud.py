"""#319 the subconscious on RunPod (subconscious_cloud.py) with a fake pod: no GPU, no money, no SSH. What is checked:
only scenes marked for RunPod go there and the Mac's service never takes them; the offer Claude names (count, hours,
dollars, cap); nothing starts without --cap and --ok; the pod is the subconscious's own (never the live dream's) and is
deleted after the batch, at the cap, on stop and on an error; only the reference pictures and memories the scenes need
go along; finished clips land in the Mac's library and the scenes are marked done; the batch on the pod (one scene
after the other, `batch.stop` lets no new one start); the price per scene; the model chosen by DREAM_MOTION_MODEL."""
import json
import os

import pytest
from PIL import Image

import subconscious as ws
import subconscious_cloud as wc


def scene(where="runpod", **kw):
    kw.setdefault("way", "motion")                  # #335: the rule mixes the ways; the pod's numbers are for motion
    s, _ = ws.new_scene(kw.pop("story", "a whale of glass swims through a library"), "smoke", where=where, **kw)
    ws.enqueue(s)
    return s


class Clock:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


class FakePod:
    """RunPod as far as the run sees it: a list of pods and what was asked."""
    def __init__(self, price=0.89, starts_after=2, there=None):
        self.pods, self.calls, self.price, self.polls = ({} if there is None else there), [], price, 0
        self.starts_after = starts_after

    def find(self):
        self.polls += 1
        for pid, p in self.pods.items():
            running = self.polls > self.starts_after
            return {"id": pid, "status": "RUNNING" if running else "CREATED", "host": "pod.test" if running else "-",
                    "port": 2222 if running else 0, "price_h": self.price}
        return None

    def create(self, gpu, disk):
        self.calls.append(("create", gpu, disk))
        self.pods["p1"] = {}
        return "p1"

    def delete(self, pid):
        self.calls.append(("delete", pid))
        self.pods.pop(pid, None)


class FakeRemote:
    """The pod's side: `steps` are what batch.json says at each poll; fetch writes the clip's files."""
    made = []

    def __init__(self, steps, fail_at=None):
        self.steps, self.fail_at, self.calls, self.uploaded = list(steps), fail_at, [], {}

    def __call__(self, pid, host, port):
        self.calls.append(("connect", pid, host, port))
        return self

    def reachable(self):
        return True

    def setup(self, model, deadline_s):
        self.calls.append(("setup", model, deadline_s))
        if self.fail_at == "setup":
            raise RuntimeError("uv sync failed")

    def upload(self, root):
        for base, _, files in os.walk(root):
            for f in files:
                p = os.path.join(base, f)
                self.uploaded[os.path.relpath(p, root)] = open(p, "rb").read()

    def start(self, model):
        self.calls.append(("start", model))

    def progress(self):
        return self.steps.pop(0) if len(self.steps) > 1 else self.steps[0]

    def fetch(self, cid, dest):
        self.calls.append(("fetch", cid))
        for ext in (".mp4", ".jpg", ".json"):
            open(os.path.join(dest, cid + ext), "wb").write(b"x")

    def no_more(self):
        self.calls.append(("no_more",))


def run(steps, cap=5.0, model="ti2v-5b", pod=None, stop=lambda: False, **kw):
    clock, pod = Clock(), pod or FakePod()
    remote = FakeRemote(steps, **kw)
    st = wc.Run(model, cap, pod=pod, remote=remote, clock=clock, sleep=clock.sleep).go(stop=stop)
    return st, pod, remote, clock


def test_only_runpod_scenes_go_there_and_the_mac_never_takes_them():
    mac, cloud = scene("mac"), scene()
    assert ws.next_scene()["id"] == mac["id"] and [s["id"] for s in wc.scenes()] == [cloud["id"]]
    ws.remove(mac["id"])
    assert ws.next_scene() is None and ws.status()["waiting"] == 0
    assert ws.place(cloud["id"], "mac") and ws.next_scene()["id"] == cloud["id"] and wc.scenes() == []
    with pytest.raises(ValueError):
        ws.new_scene("x", "smoke", where="moon")
    assert ws.main(["add", "a moth reads a map", "--world", "ink", "--where", "runpod"]) == 0
    assert ws.queue()[-1]["where"] == "runpod" and ws.plan()["runpod"][0]["title"]


def test_the_offer_names_count_hours_cost_and_cap(capsys):
    assert wc.offer()["scenes"] == 0 and wc.offer()["cap"] == 0.0
    a, b = scene(), scene(climax="it opens like a book")
    o = wc.offer()
    assert o["scenes"] == 2 and o["gpu"] == "RTX-4090" and o["price_h"] == wc.PRICE["RTX-4090"]
    secs = wc.MODELS["ti2v-5b"]["setup_min"] * 60 + (ws.estimate_s(a) + ws.estimate_s(b)) / wc.MODELS["ti2v-5b"]["speed"]
    assert o["hours"] == pytest.approx(secs / 3600, abs=0.01) and o["cost"] == pytest.approx(secs / 3600 * 0.89, abs=0.01)
    assert o["cap"] >= o["cost"] * 1.3 - 1e-9 and wc.offer(cap=4)["cap"] == 4.0
    h = wc.offer("a14b")
    assert h["gpu"] == "H100" and h["cost"] > o["cost"]
    assert 0.05 < o["per_scene"] < 1.0                           # an estimate in the right range, see README
    assert wc.main(["plan"]) == 0 and "cap" in capsys.readouterr().out


def test_nothing_starts_without_the_owners_ok(capsys, monkeypatch):
    started = []
    monkeypatch.setattr(wc, "detach", lambda argv: started.append(argv) or 4242)
    assert wc.main(["run", "--cap", "5", "--ok"]) == 2                 # nothing waits for RunPod
    scene()
    assert wc.main(["run", "--cap", "5"]) == 2 and wc.main(["run", "--ok"]) == 2 and not started
    assert "--ok" in capsys.readouterr().out
    assert wc.main(["run", "--cap", "5", "--ok"]) == 0 and started and wc.status()["pid"] == 4242
    monkeypatch.setattr(wc, "_alive", lambda pid: True)
    assert wc.main(["run", "--cap", "5", "--ok"]) == 2                 # one run at a time
    monkeypatch.setattr(wc, "_alive", lambda pid: False)
    assert wc.main(["run", "--cap", "5", "--ok"]) == 0                 # … unless that one is gone


def test_a_batch_runs_on_its_own_pod_and_lands_in_the_library(tmp_path):
    import library
    a, b = scene(), scene()
    done = lambda *ids: {i: {"clip": f"2026-{i}", "secs": 900.0} for i in ids}   # noqa: E731
    st, pod, remote, _ = run([{"done": {}, "current": a["id"]}, {"done": done(a["id"]), "current": b["id"]},
                              {"done": done(a["id"], b["id"]), "finished": True}])
    assert pod.calls[0] == ("create", "RTX-4090", 100) and pod.calls[-1] == ("delete", "p1") and not pod.pods
    assert st["state"] == "done" and st["reason"] == "done" and st["made"] == 2 and not st["pod_left"]
    assert ("start", "ti2v-5b") in remote.calls and remote.calls[1][0] == "setup"
    assert remote.calls[1][2] == int(5.0 / 0.89 * 3600)                # the pod's own deadline: the cap
    for s in (a, b):
        q = next(x for x in ws.queue() if x["id"] == s["id"])
        assert q["state"] == "done" and q["clip"] == f"2026-{s['id']}"
        assert os.path.isfile(os.path.join(library.folder(), q["clip"] + ".mp4"))
    assert wc.POD_NAME == "dream-clips"                                # never the live dream's "dream-gpu"


def test_only_what_the_scenes_need_goes_to_the_pod(tmp_path):
    for i, name in enumerate(("Fern witch", "Moth clerk")):
        ws.add_archetype(name, "x", [Image.new("RGB", (64, 64), (i, 0, 0))])
    pic = tmp_path / "p.jpg"
    Image.new("RGB", (64, 64), (1, 2, 3)).save(pic)
    ws.add_influence("that summer", str(pic))
    ws.add_influence("another summer", str(pic))
    mem = ws.influences()[0]
    a = scene(archetype="fern-witch", influence=mem)
    scene("mac", archetype="moth-clerk", influence=ws.influences()[1])  # stays on the Mac: nothing of it goes
    _, _, remote, _ = run([{"done": {}, "finished": True}])
    up = remote.uploaded
    assert json.loads(up["state/subconscious/queue.json"])[0]["id"] == a["id"] and len(json.loads(up["state/subconscious/queue.json"])) == 1
    assert list(json.loads(up["config/subconscious/archetypes.json"])) == ["fern-witch"]
    assert "config/subconscious/archetypes/fern-witch/01.jpg" in up and not any("moth" in k for k in up)
    assert [k for k in up if k.startswith("config/subconscious/influences/")] == [f"config/subconscious/influences/{mem['picture']}.jpg"]
    infl = json.loads(up["config/subconscious/influences.json"])
    assert infl == [{"text": "", "kind": "", "picture": mem["picture"]}]       # no text of the owner's goes along


def test_the_cap_ends_the_run_and_lets_no_new_scene_start():
    a = scene()
    scene(), scene()
    st, pod, remote, clock = run([{"done": {}, "current": a["id"]}], cap=0.9)
    assert st["reason"] == "cap" and ("delete", "p1") in pod.calls and not pod.pods
    assert st["spent"] <= 0.9 and ("no_more",) in remote.calls
    assert all(x["state"] == "waiting" for x in ws.queue())            # not made: they wait for the next run


def test_stop_and_errors_delete_the_pod():
    scene()
    calls = iter([False, True])
    clock, pod = Clock(), FakePod()
    st = wc.Run("ti2v-5b", 5, pod=pod, remote=FakeRemote([{"done": {}}]), clock=clock, sleep=clock.sleep).go(
        stop=lambda: next(calls))
    assert st["reason"] == "stopped" and not pod.pods
    st, pod, remote, _ = run([{}], fail_at="setup")
    assert st["reason"].startswith("error") and "uv sync failed" in st["reason"] and not pod.pods
    st, pod, _, _ = run([{}], pod=FakePod(starts_after=10_000))         # never starts: deleted after START_MIN
    assert "did not start" in st["reason"] and not pod.pods
    st, pod, _, _ = run([{}], pod=FakePod(there={"old": {}}))           # a clip pod is there already: no second one
    assert "there already" in st["reason"] and not any(c[0] == "create" for c in pod.calls)


def test_a_pod_that_will_not_go_is_said_loudly(capsys):
    scene()

    class Sticky(FakePod):
        def delete(self, pid):
            self.calls.append(("delete", pid))
    st, pod, _, _ = run([{"done": {}, "finished": True}], pod=Sticky())
    assert st["pod_left"] and [c[0] for c in pod.calls].count("delete") == 3
    wc.main(["status"])
    assert "RunPod console" in capsys.readouterr().out


def test_a_failed_scene_is_marked_and_the_pace_is_learned():
    a, b, c = scene(), scene(), scene()
    d = {a["id"]: {"clip": "c1", "secs": 4000.0}, b["id"]: {"clip": "c2", "secs": ws.estimate_s(b) / 20}}
    st, _, _, _ = run([{"done": d, "failed": {c["id"]: "SceneError: gone"}, "finished": True}])
    q = {x["id"]: x for x in ws.queue()}
    assert q[c["id"]]["state"] == "failed" and "RunPod" in q[c["id"]]["error"] and st["failed"] == 1
    assert wc.speed("ti2v-5b") == pytest.approx(10 * 0.6 + 20 * 0.4)    # the first scene (with the download) not


def test_the_batch_on_the_pod(monkeypatch):
    a, b, c = scene(), scene(), scene()

    def work(sid):
        os.makedirs(ws.scene_dir(sid), exist_ok=True)
        ok = sid != b["id"]
        ws._write(os.path.join(ws.scene_dir(sid), "progress.json"), {"clip": "clip-" + sid} if ok else {"error": "x"})
        if sid == b["id"]:
            open(ws._file("batch.stop"), "w").close()                   # the Mac's cap: no new scene after this one
        return 0 if ok else 2
    out = ws.batch(run=work)
    assert out["done"][a["id"]]["clip"] == "clip-" + a["id"] and out["failed"] == {b["id"]: "x"}
    assert c["id"] not in out["done"] and out["finished"]
    assert json.load(open(ws._file("batch.json")))["finished"]


def test_the_video_model_is_chosen_by_the_environment():
    import render
    assert render.motion_repo("a14b") == "Wan-AI/Wan2.2-I2V-A14B-Diffusers"
    assert render.motion_repo("") == render.motion_repo("ti2v-5b") == "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
    assert "transformer_2/*" in render.MOTION_FILES and "DREAM_MOTION_MODEL={" in open(wc.__file__).read()


def test_remote_offers_the_key_the_pod_got(tmp_path, monkeypatch):
    import cloud_runpod
    ssh = tmp_path / ".ssh"
    ssh.mkdir()
    (ssh / "id_rsa").write_text("x")
    (ssh / "id_rsa.pub").write_text("ssh-rsa AAA test")
    (ssh / "id_ed25519").write_text("x")
    (ssh / "id_ed25519.pub").write_text("ssh-ed25519 AAA test")
    monkeypatch.setenv("HOME", str(tmp_path))
    assert cloud_runpod.public_key() == "ssh-ed25519 AAA test"
    r = wc.Remote("p1", "203.0.113.5", 22022)
    i = r.opts.index("-i")
    assert r.opts[i + 1] == str(ssh / "id_ed25519")
    assert "IdentitiesOnly=yes" in r.opts


def test_the_community_cloud_is_asked_for_by_name(monkeypatch):
    scene()
    assert wc.offer(community=True)["gpu"] == "RTX-4090-community"
    clock, pod = Clock(), FakePod()
    wc.Run("ti2v-5b", 5, pod=pod, remote=FakeRemote([{"done": {}, "finished": True}]), clock=clock, sleep=clock.sleep,
           community=True).go()
    assert pod.calls[0] == ("create", "RTX-4090-community", 100)
    started = []
    monkeypatch.setattr(wc, "detach", lambda argv: started.append(argv) or 4242)
    assert wc.main(["run", "--cap", "1", "--ok", "--community"]) == 0 and "--community" in started[0]


def test_a_taken_gpu_type_hands_over_to_the_next_one():
    scene()

    class Busy(FakePod):
        def create(self, gpu, disk):
            if gpu in ("RTX-4090", "RTX-5090"):
                self.calls.append(("busy", gpu))
                raise wc.NoGPU("taken")
            return super().create(gpu, disk)

    st, pod, _, _ = run([{"done": {}, "finished": True}], pod=Busy())
    assert [c[:2] for c in pod.calls[:3]] == [("busy", "RTX-4090"), ("busy", "RTX-5090"), ("create", "L40S")]
    assert st["gpu"] == "L40S" and st["reason"] == "done"

    class Full(FakePod):
        def create(self, gpu, disk):
            raise wc.NoGPU("taken")

    st, pod, _, _ = run([], pod=Full())
    assert "free in Europe" in st["reason"] and not st["pod_left"] and not pod.pods


def test_the_fallback_cards_are_the_clip_pods_alone():
    import cloud_runpod
    assert not set(cloud_runpod.CLIP_GPUS) & set(cloud_runpod.GPUS)
    assert all(g in cloud_runpod.GPUS or g in cloud_runpod.CLIP_GPUS for m in wc.MODELS.values() for g in m["gpus"])
    assert all(g in wc.PRICE for m in wc.MODELS.values() for g in m["gpus"])


def test_the_pod_downloads_with_the_macs_hugging_face_sign_in(monkeypatch):
    sent = []
    r = wc.Remote("p1", "203.0.113.5", 22022, key="")
    monkeypatch.setattr(r, "_ssh", lambda script, timeout=None: sent.append(script) or "")
    monkeypatch.setattr(r, "_rsync", lambda *a: None)
    monkeypatch.setattr(wc, "hf_token", lambda: "hf_abcDEF123")
    r.setup("ti2v-5b", 3600)
    assert any("hf_abcDEF123" in s and "umask 077" in s for s in sent)
    sent.clear()
    monkeypatch.setattr(wc, "hf_token", lambda: "bad token; rm -rf /")
    r.setup("ti2v-5b", 3600)
    assert not any("rm -rf" in s or "huggingface/token" in s for s in sent)
    r.start("ti2v-5b")
    assert "HF_XET_HIGH_PERFORMANCE=1" in sent[-1]
