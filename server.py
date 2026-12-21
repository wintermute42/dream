"""Dream – a live AI dream machine. The entry point (`uvicorn server:app`), two roles (environment variable DREAM_ROLE):

- "app" (default, on the Mac): serves the pages (static/), transcribes voice locally (Whisper on MLX), rewrites it into
  an English prompt (Claude first, a small local Ollama model after, #207), controls the cloud GPU through ./dream-cloud, and renders frames on
  the Apple GPU when the page chooses "local".
- "worker" (on the cloud GPU instance): only renders frames on CUDA; reached through an SSH tunnel.

The page prepares every input frame (prompt feedback loop, camera, image, video, music) and sends it over a
WebSocket; the server runs one SD-Turbo / SDXL-Turbo image-to-image step and sends the result back.
Both roles listen on 127.0.0.1 only (the app also in the home network when started with --lan).

This file only puts the parts together (#189):

  both roles   web.py          the application object every part hangs its routes on
               render.py       the image models and one picture (with styles.py the only part that loads PyTorch)
               render_api.py   /ws, /make, /health, /stats
  the app      rights.py       keys, roles and what each may do, the middleware in front of every request
               settings.py     the settings table: defaults, ranges, what a guest may change, MIDI targets
               hub.py          the shared state, who is connected, apply and broadcast
               ctl.py          the control line /ctl and the feeds a device lends (camera, motion)
               scenes.py       playlists and scenes
               inputs.py       MIDI controllers, motion sensors (OSC), movement rules
               dancemoves.py   the dance moves the dancer taught (#236), kept on this Mac
               dancefaders.py  the base movements the dancer taught (#267), kept on this Mac
               flowprofiles.py Flowtrack's performers (#253): what was learned of a person's way of moving
               movement.py     the movement modes and the register of movement sources (dance.py: their tables)
               output.py       Syphon, the output windows and previews (/out, /view)
               eyes.py         Dreamy Eyes: painted faces, portraits, trance
               windows.py      dream windows
               roomlight.py    the dream's colour for the room light (what the stage samples, smoothed; master)
               wled.py         the room light's LED chain: a WLED device in that colour (DDP)
               hue.py          Hue lamps in that colour as a mood (the bridge's local API)
               stars.py        star projectors (Smart Life / Tuya) in that colour as a mood (tuya.py: locally, tinytuya)
               mdns.py         devices that announce themselves in the home network (WLED, Hue Bridge)
               cloud.py        the cloud GPU through ./dream-cloud
               claude.py       Claude: the sign-in, the budget and its ledger, one request (#294)
               director.py     Claude as the director: the plan of the autopilot's next chapters (#368)
               wish.py         the Claude field: a wish, a new picture, a problem – one line in words (#296, #307)
               words.py        the language model: Claude first, the local model (Ollama, started if needed) after (#207)
               diagnose.py     Dream's own numbers for a problem, and the plain rules without Claude (#305)
               troubles.py     what went wrong lately (stage gone, no pictures, Claude, cloud), kept in memory (#307)
               measure.py      measurement runs
               media.py        uploads, the gallery, style reference pictures
               library.py      the clip library: the one list of the input Video (#316, #329)
               depthfeed.py    depth for the stage's light: live and ahead of time (depth.py: the model and the maps, #344)
               voice.py        voice to prompt, energy words
               mpfiles.py      the MediaPipe files of the movement detection
               net.py          this Mac's addresses and links, the https listener
               pages.py        the pages, /remote-info, the QR codes
               build.py        which code this Dream runs (#262: a page loaded before an update says so)
"""
import asyncio
import os

from fastapi.staticfiles import StaticFiles

import config
import render
import render_api
from web import app

print(f"Dream ({config.ROLE}) on {render.device}.", flush=True)


class Static(StaticFiles):
    """#232: the pages' scripts and styles are checked with Dream before a browser uses its copy (ETag, so mostly a
    short "not modified") – after an update an open page never runs an old script beside a new page."""

    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers["Cache-Control"] = "no-cache"
        return response

if config.ROLE == "app":
    app.mount("/static", Static(directory=os.path.join(config.HERE, "static")), name="static")
    # every part of the app (each hangs its routes on `app` when it is loaded), also the ones only other parts use:
    # `server.<part>` is where a test or a script finds it
    import build
    import claude
    import cloud
    import director
    import ctl
    import dance
    import dancelab
    import dancefaders
    import dancemoves
    import depthfeed
    import diagnose
    import eyes
    import flowprofiles
    import hub
    import hue
    import inputs
    import library
    import logtap
    import measure
    import media
    import movement
    import mpfiles
    import net
    import output
    import pages
    import receiver
    import recording
    import rights
    import roomlight
    import scenes
    import settings
    import troubles
    import stars
    import tuya
    import voice
    import wearables
    import windows
    import wish
    import wled
    import words

    app.middleware("http")(rights.guard)               # in front of every request: origin, role, what the role may ask
    render_api.guard = lambda sock: rights.ws_can(sock, "render")   # #148: rendering is for the stage, not for guests

    def _background(name: str, job):
        """A task that runs as long as Dream does, started with the server (kept in hub.live under its name)."""
        app.router.on_startup.append(lambda: hub.live.setdefault(name, asyncio.get_event_loop().create_task(job())))

    _background("cloud_watch", cloud.cloud_watch)      # #176
    app.router.on_shutdown.append(hub.save_now)        # #187: what save_soon put off
    if config.LAN:
        _background("https", lambda: net.https_serve(app))   # #145
        app.router.on_shutdown.append(net.https_stop)
    _background("windows", windows.windows_loop)       # #201
    _background("wled", wled.keep)                     # #212
    app.router.on_shutdown.append(wled.stop)           # #212: WLED back to its own program at once
    _background("hue", hue.keep)                       # #272
    _background("troubles", troubles.loop)             # #307: what went wrong lately, for "it stutters"
    app.router.on_shutdown.append(hue.stop)            # #272: the Hue lamps get their previous state back
    _background("stars", stars.keep)                   # #271
    app.router.on_shutdown.append(stars.stop)          # #271: the star projectors get their previous state back
    _background("depth", depthfeed.keep)               # #344: maps ahead of time, the live model let go when idle
    app.router.on_shutdown.append(depthfeed.shutdown)
    _background("recording", recording.keep)           # #276: the time left, the room left, a stage that went away
    app.router.on_shutdown.append(wearables.stop_advert)   # #277: the mDNS announcement of the sensor port ends
    app.router.on_shutdown.append(receiver.stop)          # #278: the USB receivers' ports are let go
    app.router.on_shutdown.append(words.stop)             # #207: an Ollama that Dream started ends with Dream
