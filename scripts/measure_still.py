"""#339: measures one start picture of the subconscious on this Mac – SDXL 1.0 + refiner (render.make_still) or
Z-Image-Turbo (render.make_zimage), with the very functions the subconscious uses: how long it takes and how much
memory it needs. Run it while Dream and the subconscious's worker are not running (it needs the whole GPU).

  uv run python scripts/measure_still.py --model zimage          # Z-Image-Turbo (the first run downloads ~33 GB)
  uv run python scripts/measure_still.py --model sdxl            # SDXL + refiner, to compare
  uv run python scripts/measure_still.py --model zimage --look woodcut --size 1344x768

Each run writes its picture and a line of numbers to the state folder (measure/still-<model>-<time>.png and
measure/still.jsonl) and prints the numbers: seconds in all and per step, the highest memory of the process and of the
GPU, the least free memory of the Mac. Z-Image refuses (and says why) when it cannot paint here – the subconscious then
paints with SDXL."""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
import paths   # noqa: E402
from measure_motion import Peaks, dream_runs  # noqa: E402


def main():
    import interpreter
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", choices=("zimage", "sdxl"), default="zimage")
    ap.add_argument("--look", default="ink", choices=list(interpreter.LOOKS), help="the look's words after the prompt")
    ap.add_argument("--size", default="1344x768", help="the picture's size (as the subconscious: 1344x768)")
    ap.add_argument("--prompt", default="a paper boat sails across a sea of clocks, surreal dream scene")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--force", action="store_true", help="also while something listens on Dream's port")
    a = ap.parse_args()

    import psutil
    print(f"Mac: {psutil.virtual_memory().total / 1e9:.0f} GB memory, {psutil.virtual_memory().available / 1e9:.0f} GB free",
          flush=True)
    if dream_runs(config.PORT) and not a.force:
        sys.exit(f"Something listens on port {config.PORT} – stop Dream first (it needs the whole GPU), or --force.")
    import render
    w, h = (int(x) for x in a.size.lower().split("x"))
    look = interpreter.still_words(a.look)
    peaks, t0, steps = Peaks(render), time.time(), {"first": None, "n": 0}

    def step(i, n):
        if steps["first"] is None:
            steps["first"] = time.time()              # loading (and a download) end with the first step
        steps["n"] = n
        print(f"\r  step {i + 1}/{n}  {time.time() - t0:.0f} s", end="", flush=True)
    try:
        if a.model == "zimage":
            img = render.make_zimage(a.prompt, a.seed, step=step, size=(w, h), look=look)
        else:
            img = render.make_still(a.prompt, a.seed, step=step, size=(w, h), look=look)
    except render.ZImageUnavailable as e:
        peaks.stop()
        sys.exit(f"Z-Image-Turbo cannot paint here: {e}")
    print()
    total = time.time() - t0
    result = {"when": time.strftime("%Y-%m-%dT%H:%M:%S"), "device": render.device, "model": a.model,
              "size": f"{w}x{h}", "total_s": round(total, 1),
              "before_first_step_s": round((steps["first"] or time.time()) - t0, 1),
              "steps": steps["n"], **peaks.stop(), "total_memory_gb": round(psutil.virtual_memory().total / 1e9)}
    folder = os.path.join(paths.state_dir(), "measure")
    os.makedirs(folder, exist_ok=True)
    pic = os.path.join(folder, f"still-{a.model}-{time.strftime('%Y%m%d-%H%M%S')}.png")
    img.save(pic)
    result["picture"] = paths.shown(pic)
    with open(os.path.join(folder, "still.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(result) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
