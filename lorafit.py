"""#342 Training a style LoRA of one's own (runs on the training pod, started by loratrain.py; never on a page).

A small trainer on diffusers and peft (both Apache 2.0, already Dream's): SDXL 1.0's UNet gets LoRA layers on its
attention (rank `RANK`) and learns the pictures of a set with their captions (each caption begins with the set's
trigger words). The text encoders and the VAE are only used once, before the training, and let go: the captions'
embeddings and the pictures' latents (each also mirrored) are kept, the UNet alone is trained – in bfloat16 with
gradient checkpointing on a 24 GB card, the LoRA's own weights in float32, min-SNR weighting, AdamW.

  python lorafit.py SET_DIR OUT_DIR [--steps N] [--rank R] [--lr X] [--size PX] [--base MODEL]

SET_DIR holds `train.json` ({"pictures": [{"file", "caption"}]}) and the pictures; OUT_DIR gets `progress.json`
(step, steps, loss – read by the Mac), `lora.safetensors` at the end (kohya-free diffusers names, loaded by
`load_lora_weights` like every curated LoRA), and stops early with what it has when OUT_DIR/stop appears.
The sizes and steps are pure functions (tested without PyTorch); `train` needs a GPU or a very small model."""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time

BASE = "stabilityai/stable-diffusion-xl-base-1.0"
RANK = 16
LR = 1e-4
SIZE = 1024                     # the area pictures are trained at: SIZE × SIZE pixels, their own aspect kept
STEPS_PER_PICTURE = 80
STEPS = (1000, 2500)
WARMUP = 50
SNR_GAMMA = 5.0
TARGETS = ["to_q", "to_k", "to_v", "to_out.0"]


def steps_for(n: int) -> int:
    """How long a set of n pictures is trained: 80 steps a picture, 1000–2500."""
    return max(STEPS[0], min(STEPS[1], STEPS_PER_PICTURE * max(1, n)))


def train_size(w: int, h: int, size: int = SIZE) -> tuple:
    """The size a picture is trained at: about size × size pixels, its own aspect (between 1:2 and 2:1), both sides a
    multiple of 64 (8 for a tiny model)."""
    step = 64 if size >= 256 else 8
    aspect = max(0.5, min(2.0, w / max(1, h)))
    tw = size * math.sqrt(aspect)
    th = size / math.sqrt(aspect)
    return (max(step, round(tw / step) * step), max(step, round(th / step) * step))


def fit_picture(img, size: tuple):
    """The picture scaled to cover `size` and cut in the middle."""
    from PIL import Image
    tw, th = size
    w, h = img.size
    s = max(tw / w, th / h)
    im = img.convert("RGB").resize((max(tw, round(w * s)), max(th, round(h * s))), Image.LANCZOS)
    x, y = (im.size[0] - tw) // 2, (im.size[1] - th) // 2
    return im.crop((x, y, x + tw, y + th))


def _write(path: str, data: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(tmp, path)


def train(set_dir: str, out: str, steps: int | None = None, rank: int = RANK, lr: float = LR, size: int = SIZE,
          base: str = BASE, seed: int = 342, clock=time.time) -> str:
    """The training; returns the LoRA's file. Progress in out/progress.json, stops early on out/stop."""
    import numpy as np
    import torch
    import torch.nn.functional as F
    from diffusers import (
        AutoencoderKL,
        DDPMScheduler,
        StableDiffusionXLPipeline,
        UNet2DConditionModel,
    )
    from diffusers.training_utils import cast_training_params, compute_snr
    from diffusers.utils import convert_state_dict_to_diffusers
    from peft import LoraConfig
    from peft.utils import get_peft_model_state_dict
    from PIL import Image, ImageOps
    from transformers import AutoTokenizer, CLIPTextModel, CLIPTextModelWithProjection

    os.makedirs(out, exist_ok=True)
    with open(os.path.join(set_dir, "train.json"), encoding="utf-8") as f:
        items = json.load(f)["pictures"]
    if not items:
        raise ValueError("no pictures")
    steps = int(steps or steps_for(len(items)))
    cuda = torch.cuda.is_available()
    dev = torch.device("cuda" if cuda else "cpu")
    dtype = torch.bfloat16 if cuda else torch.float32
    var = {"variant": "fp16"} if cuda and base == BASE else {}    # half the download; computed as dtype
    random.seed(seed)
    torch.manual_seed(seed)
    t0 = clock()
    _write(os.path.join(out, "progress.json"), {"state": "loading", "step": 0, "steps": steps, "pictures": len(items)})

    # the captions once through both text encoders, then they go
    tok1 = AutoTokenizer.from_pretrained(base, subfolder="tokenizer", use_fast=False)
    tok2 = AutoTokenizer.from_pretrained(base, subfolder="tokenizer_2", use_fast=False)
    te1 = CLIPTextModel.from_pretrained(base, subfolder="text_encoder", torch_dtype=dtype, **var).to(dev)
    te2 = CLIPTextModelWithProjection.from_pretrained(base, subfolder="text_encoder_2", torch_dtype=dtype, **var).to(dev)
    embeds = []
    with torch.no_grad():
        for it in items:
            parts, pooled = [], None
            for tok, te in ((tok1, te1), (tok2, te2)):
                ids = tok(it["caption"], padding="max_length", max_length=tok.model_max_length, truncation=True,
                          return_tensors="pt").input_ids.to(dev)
                o = te(ids, output_hidden_states=True)
                parts.append(o.hidden_states[-2])
                pooled = o[0]                     # the second encoder's projection
            embeds.append((torch.cat(parts, dim=-1).to("cpu"), pooled.to("cpu")))
    del te1, te2
    if cuda:
        torch.cuda.empty_cache()

    # the pictures once through the VAE (float32: SDXL's VAE overflows in half precision), each also mirrored
    vae = AutoencoderKL.from_pretrained(base, subfolder="vae", torch_dtype=torch.float32, **var).to(dev)
    scale = vae.config.scaling_factor
    latents = []
    with torch.no_grad():
        for it in items:
            with Image.open(os.path.join(set_dir, it["file"])) as im:
                im.load()
                sz = train_size(*im.size, size=size)
                pic = fit_picture(im, sz)
            pair = []
            for p in (pic, ImageOps.mirror(pic)):
                x = torch.from_numpy(np.asarray(p, dtype=np.float32) / 127.5 - 1.0).permute(2, 0, 1)[None].to(dev)
                pair.append((vae.encode(x).latent_dist.sample() * scale).to("cpu"))
            latents.append((pair, sz))
    del vae
    if cuda:
        torch.cuda.empty_cache()

    unet = UNet2DConditionModel.from_pretrained(base, subfolder="unet", torch_dtype=dtype, **var).to(dev)
    unet.requires_grad_(False)
    unet.add_adapter(LoraConfig(r=rank, lora_alpha=rank, init_lora_weights="gaussian", target_modules=TARGETS))
    if cuda:
        unet.enable_gradient_checkpointing()
        cast_training_params(unet, dtype=torch.float32)
    params = [p for p in unet.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=1e-2)
    sched = DDPMScheduler.from_pretrained(base, subfolder="scheduler")
    unet.train()
    loss_avg = None
    stop = os.path.join(out, "stop")
    step = 0
    for step in range(1, steps + 1):
        i = random.randrange(len(items))
        (pair, (w, h)), (emb, pooled) = latents[i], embeds[i]
        lat = pair[random.randrange(2)].to(dev, dtype)
        noise = torch.randn_like(lat)
        t = torch.randint(0, sched.config.num_train_timesteps, (1,), device=dev)
        noisy = sched.add_noise(lat, noise, t)
        ids = torch.tensor([[h, w, 0, 0, h, w]], device=dev, dtype=dtype)
        for g in opt.param_groups:
            g["lr"] = lr * min(1.0, step / WARMUP)
        with torch.autocast("cuda", dtype=dtype, enabled=cuda):
            pred = unet(noisy, t, encoder_hidden_states=emb.to(dev, dtype),
                        added_cond_kwargs={"text_embeds": pooled.to(dev, dtype), "time_ids": ids}).sample
        snr = compute_snr(sched, t)
        weight = torch.clamp(snr, max=SNR_GAMMA) / snr
        loss = (F.mse_loss(pred.float(), noise.float(), reduction="none").mean(dim=[1, 2, 3]) * weight).mean()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        opt.zero_grad(set_to_none=True)
        val = float(loss.detach())
        loss_avg = val if loss_avg is None else loss_avg * 0.95 + val * 0.05
        if step % 10 == 0 or step == steps:
            took = clock() - t0
            _write(os.path.join(out, "progress.json"), {"state": "training", "step": step, "steps": steps,
                                                        "loss": round(loss_avg, 4), "secs": round(took, 1)})
        if os.path.exists(stop):
            break
    unet.eval()
    weights = convert_state_dict_to_diffusers(get_peft_model_state_dict(unet))
    StableDiffusionXLPipeline.save_lora_weights(out, unet_lora_layers=weights, weight_name="lora.safetensors",
                                                safe_serialization=True)
    path = os.path.join(out, "lora.safetensors")
    _write(os.path.join(out, "progress.json"), {"state": "done", "step": step, "steps": steps,
                                                "loss": round(loss_avg or 0, 4), "secs": round(clock() - t0, 1),
                                                "stopped": step < steps})
    return path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="lorafit.py", description="Trains a style LoRA for SDXL (#342; on the pod).")
    ap.add_argument("set_dir")
    ap.add_argument("out")
    ap.add_argument("--steps", type=int, default=None)
    ap.add_argument("--rank", type=int, default=RANK)
    ap.add_argument("--lr", type=float, default=LR)
    ap.add_argument("--size", type=int, default=SIZE)
    ap.add_argument("--base", default=BASE)
    o = ap.parse_args(argv)
    try:
        train(o.set_dir, o.out, o.steps, o.rank, o.lr, o.size, o.base)
    except Exception as e:
        _write(os.path.join(o.out, "progress.json"), {"state": "failed", "error": f"{type(e).__name__}: {e}"[:300]})
        raise
    return 0


if __name__ == "__main__":
    sys.exit(main())
