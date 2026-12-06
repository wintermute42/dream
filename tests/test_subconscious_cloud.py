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


def scene(where="runpod", still=True, **kw):
    """A scene; one for RunPod has its start picture from this Mac already (#333) unless still=False."""
    kw.setdefault("way", "motion")                  # #335: the rule mixes the ways; the pod's numbers are for motion
    kw.setdefault("secs", 5)                        # without a length the rule picks a rhythm by chance
    s, _ = ws.new_scene(kw.pop("story", "a whale of glass swims through a library"), "smoke", where=where, **kw)
    ws.enqueue(s)
    if where == "runpod" and still:
        os.makedirs(ws.scene_dir(s["id"]), exist_ok=True)
        Image.new("RGB", (64, 36), (9, 9, 9)).save(os.path.join(ws.scene_dir(s["id"]), "start.png"))
        s = ws.change(s["id"], lambda x: x.update(still=True))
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

    def create(self, gpu, disk, volume=None):
        self.calls.append(("create", gpu, disk) + ((volume,) if volume else ()))
        pid = f"p{len([c for c in self.calls if c[0] == 'create'])}"
        self.pods[pid] = {}
        self.polls = 0
        return pid

    def delete(self, pid):
        self.calls.append(("delete", pid))
        self.pods.pop(pid, None)

    vols = ()

    def volumes(self):
        return list(self.vols)


class FakeRemote:
    """The pod's side: `steps` are what batch.json says at each poll; fetch writes the clip's files."""
    made = []

    def __init__(self, steps, fail_at=None, lines=(100.0,)):
        self.steps, self.fail_at, self.calls, self.uploaded = list(steps), fail_at, [], {}
        self.lines = list(lines)

    def __call__(self, pid, host, port):
        self.calls.append(("connect", pid, host, port))
        return self

    def reachable(self):
        return True

    def prepare(self, deadline_s):
        self.calls.append(("prepare", deadline_s))

    def line_mb_s(self):
        self.calls.append(("line",))
        return self.lines.pop(0) if len(self.lines) > 1 else self.lines[0]

    def setup(self, model, use_volume=False):
        self.calls.append(("setup", model, use_volume))
        if self.fail_at == "setup":
            raise RuntimeError("uv sync failed")

    def mark_ready(self, model):
        self.calls.append(("ready", model))

    def upload(self, root):
        for base, _, files in os.walk(root):
            for f in files:
                p = os.path.join(base, f)
                self.uploaded[os.path.relpath(p, root)] = open(p, "rb").read()

    def start(self, model, use_volume=False):
        self.calls.append(("start", model, use_volume))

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
    assert ws.main(["add", "a moth reads a map", "--world", "ink", "--where", "runpod", "--way", "motion"]) == 0
    new = ws.queue()[-1]
    assert new["where"] == "runpod" and not new.get("still")
    # #333: its start picture is made on this Mac first – only then does it wait for the pod
    assert ws.next_scene()["id"] == cloud["id"] and [s["id"] for s in wc.pending()] == [new["id"]]
    assert new["id"] not in [s["id"] for s in wc.scenes()]


def test_the_offer_names_count_hours_cost_and_cap(capsys):
    assert wc.offer()["scenes"] == 0 and wc.offer()["cap"] == 0.0
    a, b = scene(), scene(climax="it opens like a book")
    o = wc.offer()
    g = wc.ranked("ti2v-5b")[0]
    assert o["scenes"] == 2 and o["gpu"] == g and o["price_h"] == wc.PRICE[g]
    secs = wc.MODELS["ti2v-5b"]["setup_min"] * 60 + (wc.pod_estimate_s(a) + wc.pod_estimate_s(b)) / wc.MODELS["ti2v-5b"]["speed"] \
        / wc.GPU_SPEED[g]
    assert o["hours"] == pytest.approx(secs / 3600, abs=0.01) and o["cost"] == pytest.approx(secs / 3600 * wc.PRICE[g], abs=0.01)
    assert o["mac_hours"] == pytest.approx((wc.pod_estimate_s(a) + wc.pod_estimate_s(b)) / 3600, abs=0.1) and not o["volume"]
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
    g = wc.ranked("ti2v-5b")[0]
    assert pod.calls[0] == ("create", g, 100) and pod.calls[-1] == ("delete", "p1") and not pod.pods
    assert st["state"] == "done" and st["reason"] == "done" and st["made"] == 2 and not st["pod_left"]
    assert ("start", "ti2v-5b", False) in remote.calls and [c[0] for c in remote.calls[1:4]] == ["prepare", "line", "setup"]
    assert remote.calls[1][1] == pytest.approx(5.0 / pod.price * 3600, abs=60)       # the pod's own deadline: the cap
    assert st["line"] == 100.0 and wc.month_spent() == st["spent"] > 0
    for s in (a, b):
        q = next(x for x in ws.queue() if x["id"] == s["id"])
        assert q["state"] == "done" and q["clip"] == f"2026-{s['id']}"
        assert os.path.isfile(os.path.join(library.folder(), q["clip"] + ".mp4"))
    assert wc.POD_NAME == "dream-clips"                                # never the live dream's "dream-gpu"


def test_only_what_the_scenes_need_goes_to_the_pod(tmp_path):
    for i, name in enumerate(("Lantern keeper", "Moth clerk")):
        ws.add_archetype(name, "x", [Image.new("RGB", (64, 64), (i, 0, 0))])
    pic = tmp_path / "p.jpg"
    Image.new("RGB", (64, 64), (1, 2, 3)).save(pic)
    ws.add_influence("that summer", str(pic))
    ws.add_influence("another summer", str(pic))
    mem = ws.influences()[0]
    a = scene(archetype="lantern-keeper", influence=mem)
    scene("mac", archetype="moth-clerk", influence=ws.influences()[1])  # stays on the Mac: nothing of it goes
    _, _, remote, _ = run([{"done": {}, "finished": True}])
    up = remote.uploaded
    assert json.loads(up["state/subconscious/queue.json"])[0]["id"] == a["id"] and len(json.loads(up["state/subconscious/queue.json"])) == 1
    assert list(json.loads(up["config/subconscious/archetypes.json"])) == ["lantern-keeper"]
    assert "config/subconscious/archetypes/lantern-keeper/01.jpg" in up and not any("moth" in k for k in up)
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
    d = {a["id"]: {"clip": "c1", "secs": 4000.0}, b["id"]: {"clip": "c2", "secs": wc.pod_estimate_s(b) / 20}}
    st, _, _, _ = run([{"done": d, "failed": {c["id"]: "SceneError: gone"}, "finished": True}])
    q = {x["id"]: x for x in ws.queue()}
    assert q[c["id"]]["state"] == "failed" and "RunPod" in q[c["id"]]["error"] and st["failed"] == 1
    g = wc.ranked("ti2v-5b")[0]
    assert wc.speed("ti2v-5b") == pytest.approx(10 * 0.6 + 20 / wc.GPU_SPEED[g] * 0.4)   # the first scene (download) not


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
    g = wc.ranked("ti2v-5b")[0]
    assert wc.offer(community=True)["gpu"] == g + "-community"
    clock, pod = Clock(), FakePod()
    wc.Run("ti2v-5b", 5, pod=pod, remote=FakeRemote([{"done": {}, "finished": True}]), clock=clock, sleep=clock.sleep,
           community=True).go()
    assert pod.calls[0] == ("create", g + "-community", 100)
    started = []
    monkeypatch.setattr(wc, "detach", lambda argv: started.append(argv) or 4242)
    assert wc.main(["run", "--cap", "1", "--ok", "--community"]) == 0 and "--community" in started[0]


def test_a_taken_gpu_type_hands_over_to_the_next_one():
    scene()

    order = wc.ranked("ti2v-5b")
    assert order[:2] == ["RTX-5090", "RTX-4090"] and order[-1] == "L40S"    # cheapest per scene first

    class Busy(FakePod):
        def create(self, gpu, disk, volume=None):
            if gpu in order[:2]:
                self.calls.append(("busy", gpu))
                raise wc.NoGPU("taken")
            return super().create(gpu, disk)

    st, pod, _, _ = run([{"done": {}, "finished": True}], pod=Busy())
    assert [c[:2] for c in pod.calls[:3]] == [("busy", order[0]), ("busy", order[1]), ("create", order[2])]
    assert st["gpu"] == order[2] and st["reason"] == "done"

    class Full(FakePod):
        def create(self, gpu, disk, volume=None):
            raise wc.NoGPU("taken")

    st, pod, _, _ = run([], pod=Full())
    assert st["reason"].startswith("nogpu") and "free in Europe" in st["reason"] and not st["pod_left"] and not pod.pods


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
    r.prepare(3600)
    assert any("hf_abcDEF123" in s and "umask 077" in s for s in sent)
    sent.clear()
    monkeypatch.setattr(wc, "hf_token", lambda: "bad token; rm -rf /")
    r.prepare(3600)
    assert not any("rm -rf" in s or "huggingface/token" in s for s in sent)
    r.start("ti2v-5b")
    assert "HF_XET_HIGH_PERFORMANCE=1" in sent[-1] and "/workspace" not in sent[-1]


# ---------- #333 RunPod batch: volume, speed check, batch order, month cap ----------
VOL = {"id": "v1", "dataCenter": "EU-RO-1"}


def with_volume(ready=()):
    wc._set_volume({**VOL, "size": 80, "ready": list(ready)})
    pod = FakePod()
    pod.vols = [{"id": "v1", "name": wc.VOLUME_NAME, "dataCenter": "EU-RO-1", "size": 80}]
    return pod


def test_the_volume_is_filled_once_and_later_pods_start_without_a_download():
    a, b = scene(), scene()
    done = lambda *ids: {i: {"clip": "c" + i, "secs": 900.0} for i in ids}   # noqa: E731
    st, pod, remote, _ = run([{"done": done(a["id"])}, {"done": done(a["id"], b["id"]), "finished": True}],
                             pod=with_volume())
    assert pod.calls[0] == ("create", wc.ranked("ti2v-5b")[0], wc.DISK_WITH_VOLUME, VOL)
    assert ("line",) in remote.calls and ("setup", "ti2v-5b", True) in remote.calls and ("start", "ti2v-5b", True) in remote.calls
    assert ("ready", "ti2v-5b") in remote.calls and wc.volume_ready("ti2v-5b") and st["volume"] == "ready"
    c = scene()
    assert wc.offer()["volume_ready"] and wc.offer()["hours"] < wc.MODELS["ti2v-5b"]["setup_min"] / 60
    assert wc.offer()["volume_month"] == pytest.approx(80 * wc.VOLUME_PRICE)
    st, pod, remote, _ = run([{"done": done(c["id"]), "finished": True}], pod=with_volume(["ti2v-5b"]))
    assert ("line",) not in remote.calls and ("ready", "ti2v-5b") not in remote.calls and st["made"] == 1


def test_a_volume_deleted_in_the_console_is_forgotten_and_the_community_cloud_has_none():
    scene()
    wc._set_volume({**VOL, "size": 80, "ready": ["ti2v-5b"]})
    st, pod, remote, _ = run([{"done": {}, "finished": True}])          # RunPod knows no volume
    assert len(pod.calls[0]) == 3 and wc.volume() == {} and ("line",) in remote.calls
    clock, pod = Clock(), with_volume(["ti2v-5b"])
    wc.Run("ti2v-5b", 5, pod=pod, remote=FakeRemote([{"done": {}, "finished": True}]), clock=clock, sleep=clock.sleep,
           community=True).go()
    assert len(pod.calls[0]) == 3 and not wc.offer(community=True)["volume"]


def test_a_slow_line_deletes_the_pod_at_once_and_one_other_is_tried():
    scene()
    st, pod, remote, _ = run([{"done": {}, "finished": True}], lines=(3.0, 3.0))
    assert [c[0] for c in pod.calls] == ["create", "delete", "create", "delete"] and not pod.pods
    assert st["reason"].startswith("slow") and "3.0 MB/s" in st["reason"] and not any(c[0] == "setup" for c in remote.calls)
    assert 0 < st["spent"] < 0.2 and wc.month_spent() == st["spent"]
    assert all(x["state"] == "waiting" for x in ws.queue())
    st, pod, remote, _ = run([{"done": {}, "finished": True}], lines=(3.0, 80.0))
    assert [c[0] for c in pod.calls][:3] == ["create", "delete", "create"] and st["reason"] == "done" and st["line"] == 80.0


def test_the_batch_order_needs_the_owners_word_and_starts_only_when_enough_scenes_wait(monkeypatch, capsys):
    started = []
    monkeypatch.setattr(wc, "detach", lambda argv: started.append(argv) or 4242)
    monkeypatch.setattr(wc, "_alive", lambda pid: False)
    assert wc.main(["auto", "--min", "3", "--cap", "4", "--month", "20"]) == 2 and not wc.order()   # no --ok
    assert wc.main(["auto", "--min", "3", "--cap", "4", "--month", "2", "--ok"]) == 2              # month < cap
    assert not wc.tick() and wc.why_not() == "no order"
    assert wc.main(["auto", "--min", "3", "--cap", "4", "--month", "10", "--ok"]) == 0
    scene(), scene("mac"), scene()
    assert not wc.tick() and wc.why_not() == "2 of 3 scenes" and not started
    scene()
    assert wc.tick() and started[-1] == ["run", "--model", "ti2v-5b", "--cap", "4.0", "--ok", "--auto"]
    assert wc.status()["pid"] == 4242 and wc.status()["auto"]
    monkeypatch.setattr(wc, "_alive", lambda pid: True)
    assert not wc.tick() and wc.why_not() == "under way" and len(started) == 1
    wc.main(["status"])
    assert "Batch order" in capsys.readouterr().out
    assert wc.main(["auto", "off"]) == 0 and not wc.order() and wc.why_not() == "no order"


def test_the_batch_order_keeps_to_the_month_and_pauses_after_a_run_that_could_not_work(monkeypatch):
    monkeypatch.setattr(wc, "detach", lambda argv: 4242)
    monkeypatch.setattr(wc, "_alive", lambda pid: False)
    wc.set_order(1, 4, 10)
    scene()
    wc.book(7.0)
    assert wc.why_not() == "month cap"                       # 7 + 4 > 10
    wc.set_order(1, 3, 10)
    assert wc.why_not() == ""
    now = 2_000_000.0
    wc._status(state="done", reason="nogpu: none free", auto=True, ended=now, pod_left=False)
    assert wc.why_not(now + 60) == "pause after nogpu" and wc.why_not(now + 21 * 60) == ""
    wc._status(reason="slow: 2 MB/s")
    assert wc.why_not(now + 60 * 60) == "pause after slow" and wc.why_not(now + 181 * 60) == ""
    wc._status(state="working", reason=None, updated=now)    # a run that died without a word
    assert wc.why_not(now + 60).startswith("pause") and not wc.tick(now + 60)
    wc._status(state="done", reason="done", pod_left=True)
    assert wc.why_not() == "a pod was left"


def test_the_service_on_the_mac_looks_at_the_batch_order(monkeypatch):
    looked = []
    monkeypatch.setattr(wc, "tick", lambda now=None: looked.append(1) or False)

    class Probes(ws.Probes):
        def now(self):
            import datetime
            return datetime.datetime(2026, 12, 5, 3, 0)

        def on_mains(self):
            return True

        def dream_runs(self):
            return False

        def idle_s(self):
            return 0

        def free_gb(self):
            return 100.0
    ws.Service(probes=Probes(), spawn=lambda sid: None).tick()
    assert looked


def test_the_volume_is_made_and_deleted_only_with_the_owners_word(monkeypatch):
    class VolPod(FakePod):
        def create_volume(self, dc, size):
            self.calls.append(("create_volume", dc, size))
            self.vols = [{"id": "v9", "name": wc.VOLUME_NAME, "dataCenter": dc, "size": size}]
            return dict(self.vols[0])

        def delete_volume(self, vid):
            self.calls.append(("delete_volume", vid))
            self.vols = []
    pod = VolPod()
    monkeypatch.setattr(wc, "Pod", lambda: pod)
    monkeypatch.setattr(wc, "_alive", lambda pid: False)
    assert wc.main(["volume", "create"]) == 2 and not pod.calls
    assert wc.main(["volume", "create", "--dc", "EU-SE-1", "--ok"]) == 0
    assert pod.calls == [("create_volume", "EU-SE-1", wc.MODELS["ti2v-5b"]["volume_gb"])]
    assert wc.volume()["id"] == "v9" and wc.volume()["ready"] == []
    assert wc.main(["volume", "create", "--ok"]) == 2                     # one is enough
    assert wc.main(["volume"]) == 0
    assert wc.main(["volume", "delete"]) == 2 and wc.volume()
    assert wc.main(["volume", "delete", "--ok"]) == 0 and ("delete_volume", "v9") in pod.calls and wc.volume() == {}


def test_runpod_gets_the_volume_and_the_volumes_data_centre(monkeypatch, tmp_path):
    import cloud_runpod
    sent = []

    def call(method, path, body=None):
        sent.append((method, path, body))
        return {"pods": []} if method == "GET" else {"id": "x1", "dataCenter": "EU-RO-1"}
    monkeypatch.setattr(cloud_runpod, "call", call)
    monkeypatch.setattr(cloud_runpod, "public_key", lambda: "ssh-ed25519 AAA test")
    cloud_runpod.create("RTX-4090", "dream-clips", 30, None, VOL)
    body = sent[-1][2]
    assert body["dataCenterIds"] == ["EU-RO-1"] and body["mounts"] == {"network": [{"volumeId": "v1", "path": "/workspace"}]}
    cloud_runpod.create("RTX-4090", "dream-clips", 100)
    assert "mounts" not in sent[-1][2] and len(sent[-1][2]["dataCenterIds"]) > 1
    with pytest.raises(SystemExit):
        cloud_runpod.create("RTX-4090-community", "dream-clips", 30, None, VOL)
    assert cloud_runpod.create_volume("dream-models", "EU-RO-1", 80)["id"] == "x1"
    assert sent[-1] == ("POST", "/network-volumes", {"name": "dream-models", "size": 80, "dataCenter": "EU-RO-1"})
    with pytest.raises(SystemExit):
        cloud_runpod.create_volume("dream-models", "US-TX-3", 80)


def test_the_speed_check_and_the_volume_on_the_pod(monkeypatch):
    sent = []
    r = wc.Remote("p1", "203.0.113.5", 22022, key="")
    monkeypatch.setattr(r, "_ssh", lambda script, timeout=None: sent.append(script) or "45000000 15.0")
    monkeypatch.setattr(r, "_rsync", lambda *a: None)
    assert r.line_mb_s() == 3.0 and "--max-time 15" in sent[-1] and "Authorization" in sent[-1]
    assert "hf_" not in sent[-1]                                # the token is read on the pod, never sent here
    monkeypatch.setattr(r, "_ssh", lambda script, timeout=None: sent.append(script) or "")
    assert r.line_mb_s() == 0.0
    r.setup("ti2v-5b", True)
    assert "UV_PROJECT_ENVIRONMENT=/workspace/venv" in sent[-1] and "ln -sfn /workspace/venv" in sent[-1]
    r.start("ti2v-5b", True)
    assert "HF_HUB_CACHE=/workspace/hf-hub" in sent[-1] and "DREAM_STATE_DIR=/opt/dream-work" in sent[-1]


def test_the_speed_check_alone_measures_and_deletes_and_takes_nothing_of_the_owners(monkeypatch, capsys):
    scene()
    assert wc.main(["check"]) == 2                                      # not without the owner's word
    clock, pod, remote = Clock(), FakePod(), FakeRemote([{}], lines=(3.0, 40.0))
    st = wc.Run("ti2v-5b", 0.5, pod=pod, remote=remote, clock=clock, sleep=clock.sleep).check(2)
    assert [c[0] for c in pod.calls] == ["create", "delete", "create", "delete"] and not pod.pods
    assert [x["mb_s"] for x in st["lines"]] == [3.0, 40.0] and not st["fast"] and st["reason"] == "done"
    assert not any(c[0] in ("setup", "upload", "start") for c in remote.calls) and not remote.uploaded
    assert 0 < st["spent"] <= 0.5 and wc.month_spent() == st["spent"]
    assert all(x["state"] == "waiting" for x in ws.queue())
    monkeypatch.setattr(wc, "Pod", lambda: FakePod(starts_after=0))
    monkeypatch.setattr(wc, "Remote", FakeRemote([{}], lines=(60.0,)))
    assert wc.main(["check", "--ok"]) == 0 and "60.0 MB/s" in capsys.readouterr().out and wc.status()["fast"]


def test_the_start_picture_is_made_on_this_mac_and_only_the_video_on_the_pod():
    """#333 (owner 2026-12-05): the memory, the variants, Claude's pick and the faces stay on the Mac."""
    s = scene(still=False)
    assert ws.here(s) and ws.still_first(s) and wc.scenes() == [] and wc.pending()[0]["id"] == s["id"]
    assert {p for p, _, _ in ws.parts_of(s)} <= set(ws.STILL_PARTS)
    assert not {p for p, _, _ in ws.parts_of({**s, "still": True})} <= set(ws.STILL_PARTS)
    assert 0 < wc.pod_estimate_s(s) < ws.estimate_s({**s, "where": "mac"})

    class Painter:
        def still(self, prompt, seed, refs, weights, init, step):
            return Image.new("RGB", (64, 36), (1, 2, 3))

        def motion(self, *a, **kw):
            raise AssertionError("no video on the Mac for a RunPod scene")
    assert ws.run_scene({**s, "v": 1}, painter=Painter(), until="start") == ""
    assert os.path.isfile(os.path.join(ws.scene_dir(s["id"]), "start.png"))
    ws.change(s["id"], lambda x: x.update(still=True))
    assert not ws.here(next(x for x in ws.queue() if x["id"] == s["id"])) and wc.scenes()[0]["id"] == s["id"]
    _, _, remote, _ = run([{"done": {s["id"]: {"clip": "c9", "secs": 60.0}}, "finished": True}])
    assert f"state/subconscious/scenes/{s['id']}/start.png" in remote.uploaded
    assert not os.path.isdir(ws.scene_dir(s["id"]))              # fetched: the start picture is in the clip now


def test_the_worker_makes_only_the_start_picture_of_a_runpod_scene(monkeypatch):
    s = scene(still=False)
    seen = []
    monkeypatch.setattr(ws, "run_scene", lambda scene, report=None, until="": seen.append(until) or "")
    assert ws.work(s["id"]) == 0 and seen == ["start"]
    q = next(x for x in ws.queue() if x["id"] == s["id"])
    assert q["still"] and q["state"] == "waiting" and not ws.here(q)
