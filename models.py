"""The image models Dream paints with – names and repositories only, so the settings can name them without loading
PyTorch (render.py loads and runs them)."""

# model key -> (pipeline repo, tiny decoder repo, is SDXL)
MODELS = {
    "sd-turbo": ("stabilityai/sd-turbo", "madebyollin/taesd", False),
    "sdxl-turbo": ("stabilityai/sdxl-turbo", "madebyollin/taesdxl", True),
}

# ControlNets per kind: "pose" (the dancer's skeleton) and "edges" (#113: the outlines of the input picture keep the
# body and the room recognisable while the content is dreamed) and "depth" (#348: the depth of the input picture keeps
# posture and place, surface and background are free). Downloaded on first use.
CONTROLNETS = {
    "pose": {"sd-turbo": "thibaud/controlnet-sd21-openpose-diffusers",     # SD 2.1 family, ~0.7 GB
             "sdxl-turbo": "xinsir/controlnet-openpose-sdxl-1.0"},         # SDXL, ~2.5 GB (Apache 2.0), for the cloud
    "edges": {"sd-turbo": "thibaud/controlnet-sd21-canny-diffusers",       # ~0.7 GB
              "sdxl-turbo": "xinsir/controlnet-canny-sdxl-1.0"},           # ~2.5 GB (Apache 2.0)
    "depth": {"sd-turbo": "thibaud/controlnet-sd21-depth-diffusers",       # ~0.7 GB
              "sdxl-turbo": "xinsir/controlnet-depth-sdxl-1.0"},           # ~2.5 GB (Apache 2.0)
}

NEED_GB = {"sd-turbo": 4.0, "sdxl-turbo": 9.0}          # memory a model needs while loading (weights + working space)
DOWNLOAD_GB = {"sd-turbo": 2.6, "sdxl-turbo": 7.0}      # #238: what a model's first load downloads, roughly (for the progress)

# #339: the models a subconscious picture (a start picture, a cut's or a crossfade's new picture) can be painted with –
# SDXL 1.0 + refiner (render.make_still) or Z-Image-Turbo (Tongyi-MAI, Apache 2.0; render.make_zimage). Z-Image is a
# 6B single-stream DiT with a Qwen3 text encoder: 9 steps without guidance; on disk its transformer is float32 (about
# 25 GB) and its text encoder about 8 GB – loaded in bfloat16, one after the other, so a picture needs about 12 GB plus
# its working space (estimated, measured on the Mac with scripts/measure_still.py).
STILL_MODELS = ("sdxl", "zimage")
ZIMAGE = {"repo": "Tongyi-MAI/Z-Image-Turbo", "steps": 9, "guidance": 0.0, "need_gb": 16.0, "download_gb": 33.0}

# The music video's second painter beside SDXL (musicvideo.py; render.make_klein): FLUX.2 [klein] 4B (Black Forest Labs,
# Apache 2.0) – a 4B rectified-flow transformer distilled to 4 steps without guidance, with a Qwen3 text encoder
# (8 GB; the transformer 7.8 GB). Used on a rented GPU; on the Mac it would need the memory of both in bfloat16.
KLEIN = {"repo": "black-forest-labs/FLUX.2-klein-4B", "steps": 4, "guidance": 1.0, "size": (1536, 864), "download_gb": 16.0}
