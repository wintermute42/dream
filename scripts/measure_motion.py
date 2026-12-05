"""#318: measures "Real motion" on this Mac – how long a clip of the video model (Wan 2.2 TI2V-5B) takes and how much
memory it needs, with the very functions the clip queue uses (render.make_motion). Run it while Dream is not running
(it needs the whole GPU; it refuses while something listens on Dream's port).

  uv run python scripts/measure_motion.py --download       # only the download (34 GB, resumes), no GPU
  uv run python scripts/measure_motion.py --quick          # does it run at all: 2 steps, 17 frames (a few minutes)
  uv run python scripts/measure_motion.py                  # one clip as the queue makes it (61 frames, 30 steps, 960 × 544)
  uv run python scripts/measure_motion.py --steps 20 --area 640x352 --picture some.jpg

The start picture: --picture, else SD-Turbo paints one (as the queue does). Each run writes its clip (5 s, forth and
back) and a line of numbers to the state folder (measure/motion-<time>.mp4 and measure/motion.jsonl) and prints the
numbers: the video's size, seconds per part (text encoder, loading, per step, decoder, all), the highest memory of the
process and of the GPU, the least free memory of the Mac."""
import argparse
import json
import os
import socket
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
import paths   # noqa: E402


def dream_runs(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


class Peaks:
    """Samples the memory twice a second while the clip is made."""
    def __init__(self, render):
        import psutil
        self.render, self.proc, self.psutil = render, psutil.Process(), psutil
        self.rss = self.gpu = 0.0
        self.free = 1e9
        self.on = True
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        while self.on:
            self.rss = max(self.rss, self.proc.memory_info().rss / 1e9)
            self.free = min(self.free, self.psutil.virtual_memory().available / 1e9)
            self.gpu = max(self.gpu, self.render.gpu_memory_gb() or 0.0)
            time.sleep(0.5)

    def stop(self) -> dict:
        self.on = False
        return {"peak_process_gb": round(self.rss, 1), "peak_gpu_gb": round(self.gpu, 1), "least_free_gb": round(self.free, 1)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--download", action="store_true", help="only download the video model")
    ap.add_argument("--quick", action="store_true", help="2 steps, 17 frames: does it run at all")
    ap.add_argument("--steps", type=int, help="steps of the model (default as the queue: 30)")
    ap.add_argument("--frames", type=int, help="frames, 4n+1 (default as the queue: 61 = 2.5 s at 24 fps)")
    ap.add_argument("--area", help="the video's size, e.g. 960x544 (the picture's shape is kept at that many pixels)")
    ap.add_argument("--picture", help="a start picture (else SD-Turbo paints one)")
    ap.add_argument("--prompt", default="a woman made of smoke dancing slowly in a hall of mirrors, surreal")
    ap.add_argument("--force", action="store_true", help="also while something listens on Dream's port")
    a = ap.parse_args()

    import psutil
    print(f"Mac: {psutil.virtual_memory().total / 1e9:.0f} GB memory, {psutil.virtual_memory().available / 1e9:.0f} GB free",
          flush=True)
    import render
    if a.download:
        t0 = time.time()
        render.motion_download(report=lambda gb: print(f"\r  {gb:.1f} / {render.MOTION['download_gb']} GB", end="",
                                                       flush=True), wait=5)
        print(f"\nDownloaded in {(time.time() - t0) / 60:.0f} min.")
        return
    if dream_runs(config.PORT) and not a.force:
        sys.exit(f"Something listens on port {config.PORT} – stop Dream first (it needs the whole GPU), or --force.")
    if not render.motion_ready():
        sys.exit("The video model is not downloaded yet: uv run python scripts/measure_motion.py --download")
    from PIL import Image
    if a.picture:
        start = Image.open(a.picture).convert("RGB")
    else:
        print("SD-Turbo paints the start picture …", flush=True)
        start = render.make_picture("sd-turbo", a.prompt, 896, 512, 7, refine=True)
        render.release("sd-turbo")
    area = None
    if a.area:
        w, h = (int(x) for x in a.area.lower().split("x"))
        area = w * h
    frames, steps = (17, 2) if a.quick else (a.frames, a.steps)
    peaks, times = Peaks(render), {}
    t0 = time.time()

    def step(i, n):
        print(f"\r  step {i + 1}/{n}  {time.time() - t0:.0f} s", end="", flush=True)
    out = render.make_motion(start, a.prompt, 7, step, frames=frames, steps=steps, area=area, times=times)
    print()
    result = {"when": time.strftime("%Y-%m-%dT%H:%M:%S"), "device": render.device, **times, **peaks.stop(),
              "total_memory_gb": round(psutil.virtual_memory().total / 1e9)}
    folder = os.path.join(paths.state_dir(), "measure")
    os.makedirs(folder, exist_ok=True)
    clip = os.path.join(folder, f"motion-{time.strftime('%Y%m%d-%H%M%S')}.mp4")
    import io

    import media

    def jpeg(img):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=92)
        return buf.getvalue()
    media.encode_clip([jpeg(f) for f in out], render.MOTION["fps"], clip)
    result["clip"] = paths.shown(clip)
    with open(os.path.join(folder, "motion.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(result) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
