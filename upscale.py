"""#316: "Sharpen" – a clip of the library upscaled on this Mac with Real-ESRGAN x2plus (BSD-3-Clause, the network of
xinntao/Real-ESRGAN written out here: no extra package). Loaded on first use (67 MB, checked against its SHA-256),
kept only while the clip queue sharpens and released afterwards. Called by render.upscale only, under the GPU lock.
With render.py and styles.py the only code that loads PyTorch."""
import hashlib
import os
import urllib.request

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth"
SHA256 = "49fafd45f8fd7aa8d31ab2a22d14d91b536c34494a5cfe31eb5d89c2fa266abb"
LICENCE = "Real-ESRGAN x2plus (BSD-3-Clause)"


def cache_dir() -> str:
    return os.path.expanduser(os.environ.get("DREAM_MODEL_CACHE") or "~/.cache/dream")


class _Dense(nn.Module):
    def __init__(self, nf=64, gc=32):
        super().__init__()
        self.conv1 = nn.Conv2d(nf, gc, 3, 1, 1)
        self.conv2 = nn.Conv2d(nf + gc, gc, 3, 1, 1)
        self.conv3 = nn.Conv2d(nf + 2 * gc, gc, 3, 1, 1)
        self.conv4 = nn.Conv2d(nf + 3 * gc, gc, 3, 1, 1)
        self.conv5 = nn.Conv2d(nf + 4 * gc, nf, 3, 1, 1)
        self.lrelu = nn.LeakyReLU(0.2, inplace=True)

    def forward(self, x):
        x1 = self.lrelu(self.conv1(x))
        x2 = self.lrelu(self.conv2(torch.cat((x, x1), 1)))
        x3 = self.lrelu(self.conv3(torch.cat((x, x1, x2), 1)))
        x4 = self.lrelu(self.conv4(torch.cat((x, x1, x2, x3), 1)))
        return self.conv5(torch.cat((x, x1, x2, x3, x4), 1)) * 0.2 + x


class _RRDB(nn.Module):
    def __init__(self, nf=64, gc=32):
        super().__init__()
        self.rdb1, self.rdb2, self.rdb3 = _Dense(nf, gc), _Dense(nf, gc), _Dense(nf, gc)

    def forward(self, x):
        return self.rdb3(self.rdb2(self.rdb1(x))) * 0.2 + x


class RRDBNet(nn.Module):
    """Real-ESRGAN's generator for scale 2 (the input is folded into 4× the channels first)."""
    def __init__(self, nf=64, blocks=23, gc=32):
        super().__init__()
        self.conv_first = nn.Conv2d(3 * 4, nf, 3, 1, 1)
        self.body = nn.Sequential(*[_RRDB(nf, gc) for _ in range(blocks)])
        self.conv_body = nn.Conv2d(nf, nf, 3, 1, 1)
        self.conv_up1 = nn.Conv2d(nf, nf, 3, 1, 1)
        self.conv_up2 = nn.Conv2d(nf, nf, 3, 1, 1)
        self.conv_hr = nn.Conv2d(nf, nf, 3, 1, 1)
        self.conv_last = nn.Conv2d(nf, 3, 3, 1, 1)
        self.lrelu = nn.LeakyReLU(0.2, inplace=True)

    def forward(self, x):
        feat = self.conv_first(F.pixel_unshuffle(x, 2))
        feat = feat + self.conv_body(self.body(feat))
        feat = self.lrelu(self.conv_up1(F.interpolate(feat, scale_factor=2, mode="nearest")))
        feat = self.lrelu(self.conv_up2(F.interpolate(feat, scale_factor=2, mode="nearest")))
        return self.conv_last(self.lrelu(self.conv_hr(feat)))


def weights() -> str:
    """The checkpoint's file, downloaded once and checked (a file that does not match is never loaded)."""
    path = os.path.join(cache_dir(), "RealESRGAN_x2plus.pth")
    if not os.path.isfile(path):
        os.makedirs(cache_dir(), exist_ok=True)
        tmp = path + ".part"
        urllib.request.urlretrieve(URL, tmp)
        os.replace(tmp, path)
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA256:
            os.remove(path)
            raise ValueError("the upscaler's weights do not match their checksum")
    return path


def load(device, dtype):
    net = RRDBNet()
    net.load_state_dict(torch.load(weights(), map_location="cpu", weights_only=True)["params_ema"], strict=True)
    return net.eval().to(device=device, dtype=dtype)


def run(net, img: Image.Image, device, dtype) -> Image.Image:
    """One picture at twice its size (an odd side is padded by its edge and cut off again)."""
    a = torch.from_numpy(np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0).permute(2, 0, 1)[None]
    h, w = a.shape[2:]
    a = F.pad(a, (0, w % 2, 0, h % 2), mode="replicate")
    with torch.no_grad():
        out = net(a.to(device=device, dtype=dtype)).float().clamp(0, 1)[0, :, :h * 2, :w * 2]
    return Image.fromarray((out.permute(1, 2, 0).cpu().numpy() * 255.0).round().astype(np.uint8))
