<p align="center"><img src="static/icons/logo.svg" alt="Dream – a dreaming, glowing mandala" width="128" height="128"></p>

<h1 align="center">Dream</h1>

<p align="center"><b>Live AI visuals for VJs, artists and installations</b><br>
<i>English · Deutsch: <a href="README.de.md">README.de.md</a></i></p>

<p align="center"><a href="#installation-in-three-commands">Install</a> · <a href="#at-a-glance">Quick start</a> · <a href="#starting">Start</a> · <a href="#using-dream">Use</a> · <a href="#phone-remote">Phones</a> · <a href="#dreamy-eyes--a-phone-as-dreaming-eyes-installation">Dreamy Eyes</a> · <a href="#movement">Movement</a> · <a href="#cloud-gpu">Cloud GPU</a> · <a href="#when-something-gets-stuck">Help</a> · <a href="#licences">Licences</a></p>

Dream is an endless, ever-changing stream of pictures: a fast image model (SD-Turbo or SDXL-Turbo) turns each picture
into the next. It runs on a Mac with Apple Silicon, in the browser, only on `127.0.0.1` (the phone remote and a
second output device join over the home Wi-Fi when you allow it). It computes either **locally** on the Mac's GPU or
on a **cloud GPU** you rent by the hour (RunPod, data centres in Europe). It reacts to music, to a camera, to
movement (hands, fire, LEDs), to MIDI controllers and body sensors, and can be driven by an autopilot.

The whole interface is available in English and German (switch **DE | EN** at the top right).

<p align="center"><img src="docs/images/dreams.webp" alt="Six pictures Dream painted with SD-Turbo: a jellyfish nebula, a lotus temple at dusk, a koi among galaxies, glowing mushrooms under an aurora, a whale over the clouds, a neon kaleidoscope" width="900"></p>

<p align="center"><b>New here? <a href="https://wintermute42.github.io/dream/">The short guide</a></b> shows Dream in pictures and films: your first dream in five minutes, then twelve recipes.</p>

<h3 align="center">There's lots of text down there. Honestly, just go and play. Have fun.</h3>

## Contents

**Get started**

- [Installation in three commands](#installation-in-three-commands)
- [At a glance](#at-a-glance)
- [Starting](#starting)
  - [Updating](#updating)
- [Folder and own settings](#folder-and-own-settings)

**Play**

- [Using Dream](#using-dream)
  - [Depth light (light in the room of the picture)](#depth-light-light-in-the-room-of-the-picture)
  - [Transform the motif (people before the camera, pictures, clips)](#transform-the-motif-people-before-the-camera-pictures-clips)
  - [The new panel (prototype)](#the-new-panel-prototype)
  - [Autopilot](#autopilot)
  - [Pictures and clips on request](#pictures-and-clips-on-request)
  - [Clip library](#clip-library)
  - [Subconscious (scenes in the background)](#subconscious-scenes-in-the-background)
- [Playlists and autostart](#playlists-and-autostart)
- [Output on a projector or second monitor (16:9)](#output-on-a-projector-or-second-monitor-169)
- [As a source in Resolume (Syphon)](#as-a-source-in-resolume-syphon)
- [Recording what the audience sees](#recording-what-the-audience-sees)
- [A music video from a song and your own pictures](#a-music-video-from-a-song-and-your-own-pictures)
- [Room light (WLED)](#room-light-wled)
- [Hue lamps dream along](#hue-lamps-dream-along)
- [Star projectors dream along](#star-projectors-dream-along)

**Phones and tablets**

- [Phone remote](#phone-remote)
  - [Dream Remote (guests) and Dream Control (you)](#dream-remote-guests-and-dream-control-you)
  - [Dream Control over https and as an app](#dream-control-over-https-and-as-an-app)
  - [On a tablet (Android)](#on-a-tablet-android)
  - [Live camera and motion of the Control device](#live-camera-and-motion-of-the-control-device)
  - [If the phone does not connect](#if-the-phone-does-not-connect)
- [Dreamy Eyes – a phone as dreaming eyes (installation)](#dreamy-eyes--a-phone-as-dreaming-eyes-installation)
- [Dream windows – old phones and tablets as windows to the dream](#dream-windows--old-phones-and-tablets-as-windows-to-the-dream)

**Movement and controllers**

- [Movement](#movement)
  - [Dreaming light trails (input “Light trails”)](#dreaming-light-trails-input-light-trails)
  - [Keep outlines (ControlNet)](#keep-outlines-controlnet)
  - [Pose shapes the figure (ControlNet)](#pose-shapes-the-figure-controlnet)
  - [Depth shapes the figure (ControlNet)](#depth-shapes-the-figure-controlnet)
- [Flowtrack](#flowtrack)
  - [Performers: a profile per person](#performers-a-profile-per-person)
  - [Glowing poi (LED poi)](#glowing-poi-led-poi)
- [Dance](#dance)
  - [Dream Dance: the page, the clutch, the sets](#dream-dance-the-page-the-clutch-the-sets)
  - [The sentences – what your dance does](#the-sentences--what-your-dance-does)
  - [Moves of your own – teaching a movement](#moves-of-your-own--teaching-a-movement)
  - [Base movements of your own – a fader by showing](#base-movements-of-your-own--a-fader-by-showing)
  - [Dance lab](#dance-lab)
- [MIDI controller](#midi-controller)
- [Knob box (8 knobs on the receiver)](#knob-box-8-knobs-on-the-receiver)
- [Sensor input (movement in the dark: phone on the arm, later a wristband)](#sensor-input-movement-in-the-dark-phone-on-the-arm-later-a-wristband)
- [Worn devices (StickS3 on the wrist)](#worn-devices-sticks3-on-the-wrist)

**Cloud GPU**

- [Cloud GPU](#cloud-gpu)
  - [RunPod: set up once](#runpod-set-up-once)
  - [Scaleway (currently unavailable)](#scaleway-currently-unavailable)

**Claude**

- [Claude](#claude)
  - [Sign in once](#sign-in-once)
  - [Budget and what it cost](#budget-and-what-it-cost)
  - [The Claude field](#the-claude-field)
  - [Words: Claude first, the local model after](#words-claude-first-the-local-model-after)
  - [Without Claude](#without-claude)

**Help and more**

- [When something gets stuck](#when-something-gets-stuck)
- [Disk space and removal](#disk-space-and-removal)
- [Acceptance](#acceptance)
- [Tests](#tests)
- [Adding a setting](#adding-a-setting)
- [Translations](#translations)
- [Licences](#licences)

---

## Installation in three commands

On a Mac with Apple Silicon (M1 or newer) and 16 GB memory or more, with [Homebrew](https://brew.sh) installed:

```bash
brew install uv
git clone https://github.com/wintermute42/dream && cd dream
./dream.sh --open
```

The first start installs the Python packages by itself; the first picture downloads the image model (about 2.6 GB,
once). Optional extras (Ollama, ffmpeg, a cloud GPU) are listed under [Starting](#starting).

<sub>[↑ Contents](#contents)</sub>

## At a glance

| What | Command / address |
|---|---|
| Start (this Mac only) | `./dream.sh` |
| Start with the phone remote | `./dream.sh --lan` |
| Panel and stage | http://127.0.0.1:7860 (open it yourself, or `./dream.sh --open`) |
| Picture output for a projector (does not compute) | http://127.0.0.1:7860/output, button “⧉ Open output” or `dream.sh --beamer` |
| Stage only, without controls | http://127.0.0.1:7860/?stage=1 (or `dream.sh --stage`), then **F** |
| Connect a phone | on the stage press **Q** → scan the QR code (see below) |
| All options | `./dream.sh --help` |
| Stop | Ctrl+C in the terminal |
| Check a cloud GPU | `./dream-cloud status` |

<sub>[↑ Contents](#contents)</sub>

## Starting

**What you need:**

| | Needed | What for |
|---|---|---|
| Mac with Apple Silicon (M1 or newer), 16 GB memory or more | yes | computing locally (SD-Turbo; SDXL-Turbo wants more memory or the cloud) |
| [uv](https://docs.astral.sh/uv/) (`brew install uv`) | yes | `dream.sh` installs the Python packages by itself |
| about 3 GB free disk (SDXL-Turbo: about 7 GB more) | yes | the models, downloaded on first use |
| Chrome (or another current browser) | yes | panel and stage; Chrome for `--beamer` and the installable apps |
| [Ollama](https://ollama.com) with `llama3.2:3b` | optional | spoken prompts, AI playlists, calm/wild words when Claude is not used (Dream starts it itself) |
| `ffmpeg` (`brew install ffmpeg`) | optional | saving clips as video |
| A [RunPod](https://www.runpod.io/) account | optional | a cloud GPU instead of the Mac's |

```bash
./dream.sh
```

Dream opens **no** browser window by itself; after about 15 seconds the terminal says “Dream is ready” with the
addresses. Then open http://127.0.0.1:7860 in the browser (or use `./dream.sh --open`). **Dream computes only while
the panel or the stage is open in a browser** – the output window alone does not compute. Stop with Ctrl+C. The first
local picture downloads SD-Turbo (about 2.6 GB, once) – the stage says so with a badge, the terminal shows the progress;
the first picture after each start takes a few seconds.

If Dream runs in the background (without a terminal), stop it with `pkill -f "uvicorn server:app"`.

<sub>[↑ Contents](#contents)</sub>

### Updating

After new features (or when something described here is missing):

```bash
cd <Dream folder> && git switch main && git pull
```

Then stop Dream with Ctrl+C and start it again – a running Dream keeps the old version otherwise. New Python packages
are installed by `dream.sh` on start.

**Pages that are still open** (#262) notice the update by themselves – they ask Dream every 20 seconds which code it
runs. A page someone operates (the stage with the panel, Dream Control, the phone remote, the pages of Dream Dance and
Flowtrack) shows a small note in its lower left corner: **“Dream was updated – reload this page so that everything
fits.”** with **Reload page** (on the stage the picture pauses for a moment) and **Later** (asks again in half an hour).
The stage is never reloaded by itself, and the note never shows while the stage is in full screen. The pages nobody
operates – the output window, Dreamy Eyes, dream windows – reload by themselves in a quiet moment: once Dream answers
with the new code twice (the restart is over), after a wait of their own of 5–45 seconds (so several devices do not go
dark at once), and only after a minute without a hand on them. Set `DREAM_RELOAD=manual` in `dream.env` (or add
`&reload=manual` to the address of one device) and they show the note instead. A page of Dream Dance or Flowtrack
opened from a stage window that is older than the page asks for the stage to be reloaded. Only code counts: a restart
without an update, a changed setting or a new picture never brings the note.

To try a ticket before it is accepted: `git switch <branch>` (named in the ticket), back with `git switch main`.

Package updates come from Dependabot (`.github/dependabot.yml`): a fix for a known security hole as soon as it is
published, everything else once a month as one pull request for the Python packages and one for the GitHub Actions.
The packages the image and voice models depend on (torch, diffusers, transformers, accelerate, peft, mlx-whisper,
huggingface-hub, safetensors, tokenizers) get only security fixes this way: a new version can change the look or the
speed of the dream, so they are raised by hand and measured with the real model (see [Tests](#tests)). Every such
pull request runs the tests like any other and is merged by hand.

## Folder and own settings

All commands here run in the **Dream folder** (where this repository lies): `cd <Dream folder>`, then `./dream.sh`.
Movement detection is built into Dream; the separate program flowtrack is not needed any more.

**Settings of this Mac** (paths, ports, camera) belong in `~/.config/dream/dream.env` – not in the repository.
`dream.sh` reads the file on every start, one line per setting:

```bash
DREAM_PORT=7860
```

**Other folders** (a second installation on the same Mac, a test run): three settings move Dream's own folders – in
`dream.env` or in the environment; without them everything stays where it is:

| Setting | Default | Holds |
|---|---|---|
| `DREAM_STATE_DIR` | `~/.local/state/dream` | settings (`state.json`), the remote keys, the certificates, uploads, style pictures |
| `DREAM_CONFIG_DIR` | `~/.config/dream` | `dream.env` itself, own playlists, MIDI, sensor and movement mappings |
| `DREAM_SAVE_DIR` | `~/Pictures/Dream` | pictures and clips kept with 💾 |

`dream.sh`, `dream-cloud` and `install-autostart.sh` use the same folders; the autostart also takes `DREAM_PORT` from
`dream.env`.

**A test copy** (to try something new without touching your real Dream): `./dream.sh --test-copy` starts Dream with
its own folders under `~/dream-test-copy` (`state`, `config`, `pictures`; another place: `--test-copy=<folder>`) on
port **7870** (https 7470, sensors 7170) – whatever a `dream.env` says. The real settings, keys, tables and pictures
stay as they are. To start it with your own settings, copy your `dream.env` into it once:

```bash
mkdir -p ~/dream-test-copy/config && cp ~/.config/dream/dream.env ~/dream-test-copy/config/
./dream.sh --test-copy --open        # panel: http://127.0.0.1:7870/
```

Don't run the real Dream and the copy on the cloud GPU at the same time: both would use the cloud tunnel's port 7861.
Remove the copy with `rm -rf ~/dream-test-copy`.

<sub>[↑ Contents](#contents)</sub>

---

## Using Dream

<p align="center"><img src="docs/images/panel-en.webp" alt="The panel on the Mac: the cards with the controls on the left, the stage with the dream on the right" width="900"></p>

The panel is a wide column on the left, the preview sits next to it on the right (key H hides the panel, then the
preview fills the screen). Drag the edge to change the width; it is remembered. The areas (Input & prompt · Dream ·
Scenes & playlists · Movement · Music · Output · Computing) are open cards in columns side by
side. The layout fits the screen so that everything is visible without scrolling: the cards are spread over the
columns as evenly as possible in their order, the panel's type gets a little smaller if needed (down to 12 px), and
if that is not enough, the panel gets a little wider and the preview smaller (only on very small screens does the
panel scroll).

**Fixed layout:** the cards are placed only when the shape of the panel changes – at start, when the window size
changes, when you drag the edge and when the picture format changes. Otherwise every card stays in its column:
folding a card, new texts, the diagnostics or key H move nothing to another column (only the cards below it in the
same column move up), and the type no longer changes by itself. If a card gets longer later, the card area scrolls
instead of rearranging.
- **🔓/🔒 Lock the layout** (top right in the panel, remembered per device) – for the show: a folded card keeps its
  place as a dashed outline, so nothing moves up in its column either, and window size or picture format only adjust
  the preview, the cards stay. Only dragging the edge places them anew while locked. Unlocking catches up on what
  changed meanwhile.
- **DE | EN – language:** top right in the panel and on the phone. The whole interface (stage, phone, output, the
  messages of Dream and of the cloud GPU) is available in English and German; remembered per device, the first time
  by the browser's language. Switching translates the page where it stands (#359): nothing reloads – a music file
  plays on, the music reaction, the camera and the dream go on Terminal messages
  (`dream.sh`, `dream-cloud`, autostart) follow the system language or `DREAM_LANG=de`.

**The panel is the main control (#241):** everything Dream Control can set or trigger, the panel on the Mac can too –
labelled and in the card where it belongs. Dream Control never does more; only what the phone itself contributes
(lending its own camera, its motion and its glowing screen in the card “This device”) and how that page looks on the
phone (type size, night colours, its live preview) are Dream Control's alone. A test (`tests/test_panel_parity.py`)
keeps it that way. Since #241 the panel also has:
- **Master brightness and ■ Blackout** together at the top of the card **“Output”**, like a master fader on a desk:
  they act only on what the audience, the projector and Syphon see. Blackout takes the master to black and, pressed
  again, back to the brightness it had before (pressed while black, the button is lit; the status row shows ■ in amber).
  The same button is in Dream Control's card “Output” and in its show bar, and a MIDI button can do it too; “↺ Reset”
  brings the master back to 100 %.
- **■ End** below the camera choice (card “Input & prompt”) while another device lends its live camera (Dream Control,
  Dreamy Eyes): it says who it is and ends it.
- **● Record** for the dance lab in the Movement card's part “Dream Dance”, while the lab is open on
  its page.

**Below the preview** there are always **Pause, New, Fullscreen, Save**, the **status row** and the **load**, updated every second: AI pictures per
second, GPU time per picture, how much of the time the AI is busy, display fps, picture size and model, CPU of Dream
and of the whole Mac, memory of Dream, GPU memory and total memory (and movement values per second while movement is
on). Red means: at the limit. If there is room below the preview (mostly with 16:9), cards like Computing and Output
move there. The values are also available as JSON at http://127.0.0.1:7860/stats.

**The status row** (#358) shows every state as one symbol at a fixed place, so nothing has to be read during a show and
nothing is cut off: ⏸ pause · 💻/☁ who computes (Mac or cloud GPU) · ⏳ image model (loading, error, memory short) ·
🤖 autopilot · ▶ playlist · ♪ music (it blinks on the beat) · 🕺 movement and, in Dream Dance, the clutch · 🐢 relieved ·
● recording · ■ blackout or master brightness · ⧉ outputs and Syphon · 🎛 MIDI, knob box, sensor, wristband ·
📱 a phone that lends its camera or motion. **Dimmed** = off, **coloured** = on, **amber** = look at it (pause,
blackout, the cloud GPU costs money), **red** = error (no camera for movement, wristband gone, model not loaded). The words
are in the tooltip (mouse) and come as a short note over the row on a tap (or Enter); screen readers read them. The row
never changes its height or width, however many states are on. A short event (“Reset”, “The dream starts anew”) lies
over the row for a few seconds and moves nothing. The new panel and Dream Control show the same symbols at the same
places, those they know (pause, computing, autopilot, playlist, music, movement, recording, master). #359: ♪ shows
music only where music sounds – with **Music file** chosen but no file picked (yet, or again after a reload: a browser
cannot keep the file) it is amber and says “♪ Music file: none chosen – File …”.

**📏 Measure** (below the load, #180) runs for 60 s with fixed settings (a fixed prompt and seed, 512 px, 2 steps, no
effects, outlines, pose or style; afterwards everything is as before) and shows where the time of a picture goes: waiting,
decoding the incoming picture, waiting for the GPU, prompt encoding, UNet, decoder, encoding, the flow field (#205: it
is estimated beside the next picture, so its time is not part of the picture's) and sending – mean, median
and the slowest 5 % in milliseconds – plus how smoothly every open page drew meanwhile (the stage, Dream Remote, Dreamy
Eyes: frames per second, frame time, share of slow frames; for the stage also what draws the picture, #204: the graphics
card with WebGL 2, or Canvas 2D without it, and #205: for how many of the AI's pictures a flow field came and what one
cost – that line also tells it for the cloud GPU, whose own parts the table does not show). The table also goes to the terminal and into
`~/.local/state/dream/measure/` as JSON, to compare a change before and after. While measuring, the parts are timed
together with the GPU, which makes the run itself a little slower than usual. Only Dream Control and the Mac can start it.

- **Compute on:** “Local (Mac)” or “Cloud GPU”. Switching works at any time, without a restart. The **badge** at the
  top of the card says who computes right now – “Computing now: Mac”, “Computing now: Cloud ✓”, “The Mac bridges – cloud:
  …” – see “[Who computes right now](#who-computes-right-now)”.
- **Model:** SD-Turbo (fast) or SDXL-Turbo (nicer; very slow locally, good in the cloud). You can switch in the middle
  of a show: the new model loads in the background (SD-Turbo seconds, SDXL-Turbo locally about 20–60 s, much longer
  the very first time with the download), the old one dreams on meanwhile, a chip says “⏳ … is loading”. The first
  picture of the new model grows out of the last one of the old, stage and projector blend over softly in 2.5 s.
  Then Dream frees the old model. If memory is not enough for both at once, Dream frees the old one first and holds
  the last picture meanwhile (the chip says so). If the new model does not load (not downloaded, no network), the old
  one runs on and the chip reports it. “Keep outlines” and “Pose shapes the figure” dream on meanwhile too; only
  switching one of them on for the first time while a model loads waits for that load.
- **Input & prompt** (one card, two levels): at the top **“Input – what does the AI paint from?”** as tabs: **Dream
  only** (no input picture, the AI dreams on from its last picture), **Camera**, **Picture**, **Video**, **Light trails**
  (from the movement detection). Each tab shows what belongs to it: in Picture you choose your own file or let the AI
  make a picture (the gallery is there too; “✕” takes the picture out again, then it dreams on from the current
  picture); in Video the **clip deck** plays clips of the [clip library](#clip-library) (“☾” goes back into the
  dream). **Camera:** which of the Mac's cameras Dream takes (e.g. a 60 fps webcam or a
  phone via Continuity, Iriun or DroidCam), also selectable on the phone. Below it **“Prompt – what does the AI paint
  from it?”**: the one text field for the dream (at transformation 0: “AI off”, the prompt rests).
- **A new motif shows (#355):** with the input **Dream only** the picture loop keeps the shapes it has, and after a
  while a new prompt would only change the colours. So when the motif changes – a scene of the playlist, typing (once
  you pause), voice or Dream Control – Dream asks the AI once for a fresh key picture painted from the new prompt alone
  (the live model at full transformation, like “✨ Picture” without its finishing pass) and lays it into the next
  inputs for as long as the prompt's fade runs (1.5–8 s), rising and falling again: the new motif is there within a
  few seconds and the dream paints on from it – no cut; with “Snap changes to the beat” it starts on the beat. Nothing
  to set. Not with Camera, Picture, Video or the light trails, not while the AI rests, and not for the inspirations
  woven in. The key picture costs one picture's time of the graphics card and is never shown itself. **The same motif
  is refreshed too:** about every 17 s Dream lays in another key picture of it, gentler (at most half) and over 4 s, so
  the dream does not drift off into abstract shapes – it still paints freely in between, unlike the input Picture.
- **Soft switches (#211):** a new input and a new prompt blend in over about 3 s instead of jumping, with nothing to
  set. **Input** (by hand, autopilot, scene, MIDI or Dream Control; also another picture or video): the last picture
  the AI got from the old input lies over the new one and leaves within 3 s, counted from the new source's first
  picture. **Prompt** (typing, voice, Dream Control): the AI gets the old and the new prompt mixed, shifting to the
  new one; while you type, the old one stays until you pause. Playlist scenes keep their own fade time, the
  autopilot's jump back into the dream on a drop stays a hard cut. A switch during a running blend goes on from where
  it stands: for the input exactly, for the prompt the stronger of the two keeps its share and the weaker one makes
  room for the new prompt (the AI blends two prompts, not three). It costs the AI no time: the pictures are mixed in
  the browser, the prompts as for a scene change.
- **The AI gets:** right below the prompt it says what the AI really gets: your text, and after it every addition as
  a coloured chip – purple **Vary the prompt gently** (the two variants and how far it is from one to the other),
  green **Content reacts to energy** (calm ⇄ wild, how wild right now), blue **Autopilot: words for the music**, grey
  a running **prompt change** (a scene, or a change by hand). A ✕ in the chip switches that addition off at once (the same as the checkbox at its
  place; for the music words: “Add words for the music to the prompt” in the Autopilot card). When it says “exactly
  the prompt above, nothing added”, nobody mixes anything in. Style model and reference picture never change the
  prompt; “rephrase in English” only acts on speaking – its result already stands in the text field. If the small local model
  that rephrases declines or asks back instead of writing a prompt, your words stay the prompt as spoken (the line
  under “Speak” says so); a refusal never becomes the prompt. The picture models themselves filter nothing.
- **Now running:** below the preview it always says what the AI paints from and with – e.g. “Input: Picture from the
  gallery “lighthouse …” · AI paints: “raining cats and dogs” · transformation 0.40”, with “(Autopilot)” when the
  autopilot chose the input – next to a small picture of what goes into the AI. The same line is on the phone below
  the connection status.
- **Speak:** hold the button or key V. Whisper transcribes locally; Claude – or, without it or with “Words only on
  this Mac”, a small local model (Ollama, `llama3.2:3b`) – turns the text into an English image prompt. The audio stays
  on the Mac; the text goes to Anthropic unless “Words only on this Mac” is on ([Words](#words-claude-first-the-local-model-after)).
- **Music:** microphone or music file. The bass pulls the zoom, the mids shift the colours, the highs scatter sparks
  and turn the picture. Beats give short impulses – which ones depends on the **pattern**: Pulse (flash and stronger
  transformation), Jolt (spin jolt), Jump (new seed every second beat), Flow (soft, lots of colour). The **Pattern**
  selection in the Music card (also on the phone, or as MIDI button “next pattern”) sets it: **Automatic** (with
  “change pattern” every 16–32 bars and another one on drops; playlist scenes and the autopilot may set it too) or a
  fixed pattern that then stays – nothing else changes it. Quiet passages react calmly and softly, loud ones wildly
  and fast. After a **break** (the drums drop out) the **drop** turns the dream over: new seed, flash, new pattern and
  – with “Drop → next scene” – the playlist's next prompt. Below the level meter: pattern, bar, approximate tempo and
  loudness. With the microphone Dream switches off the browser's speech filters (noise suppression, echo
  cancellation, auto gain – they dampen the kick drum) and checks that the browser really does: it then says
  “Microphone unfiltered”, or warns if the browser still filters (then better use Chrome).
- **Beat detection (made for music from the room):** Dream listens for the beat itself, also through a microphone in
  a loud room with echo and talking. It looks for the moments where the sound gets louder (above all the kick drum),
  finds the tempo in the last 8 seconds (60–180 BPM; double, half or triplet time is folded into 80–160 BPM, so a
  half-time section keeps the tempo), and then **predicts** the beats: they come on time instead of a moment late, and
  keep ticking through a short break (“beat held”, the picture rests meanwhile) until the drums are back. It also
  guesses **the one** (first beat of the bar: kick, new bass notes, snare on 2 and 4 against it) and the **phrases**
  (4, 8 or 16 bars, from changes in the sound and a crash on the one); a **drop** after a break is the one and starts a
  phrase. Below the level meter the four dots show the beat in the bar (the big one is the one; pale: beat held
  through a break), and next to them how sure Dream is: “Beat 90 % sure · the one 60 % · phrase 8 bars (80 %)”.
  The beat counter and the autopilot's phrases follow the bars it found.
- **Breaks and drops in electronic music** (#377, measured on real tracks): what a usual beat sounds like is learned
  from the music before a break, never from the beats that fade into it – so a lone soft kick in the break is no drop,
  only a kick as strong as before with the bass back. A drop that comes in quieter than the music before the break
  (the bass back, a kick with it) is told one beat later, still naming the one it came on. A bass line that comes in
  under a dry kick is no endless break: after 8 bars of full bass the break ends. In a break, the beat holds its place
  (hi-hats on the off-beat do not move it), and Dream expects the drop on the next phrase line, 8 bars after the break
  began (then every 8 bars): the line under the level meter says “drop expected in 3 bars”. Limits: a break where only
  the melody stops and the bass goes on is no break here; a single heavy boom in the middle of a break can still count
  as a drop. Without a beat (calm music, speech) nothing changes: no beat, no break, no drop.
- **Snap changes to the beat** (Music card, also for Dream Control on the phone): **Bar** (the default) lets a scene
  change (“Next scene”, the autopilot's scenes), “roll effects anew” and the like wait for the next one; **Beat** for
  the next beat, **Phrase** for the start of the next phrase, **Off** acts at once. A press just after the one (up to
  a quarter second) still counts for that one; without a beat it acts at once, and nothing ever waits longer than one
  bar or phrase. A drop flashes at once and changes the scene at the latest on the next beat.
- **Tap tempo – fallback and correction:** when the beat detection struggles or picks the wrong tempo (drum & bass
  often reads as half time, 87 instead of 174 BPM), press **“👆 Tap”** in the Music card (or key **T**, on the phone
  under Music, or learn it as a MIDI button) on the beat, **starting on the one**. From 2 taps tempo and beat stand
  (the median of the last up to 8 intervals) and the first tap of the series is the one. The beat then stays in that
  tempo – also without music – and everything follows it: music reaction, autopilot, effects, the snapping. The music
  only pulls the beat's phase gently; missed beats do not disturb. To adjust: just tap again (a pause of 2 s starts a
  new series). **✕** ends tap tempo, then only the music's beats count again.
- **Limits of the beat detection:** it needs a beat – music without drums gives a low confidence (then tap). The one
  and the phrases are guesses: with four-on-the-floor kicks and no bass line the one stays uncertain (the confidence
  says so), and phrases need a few clear changes in the music before they are known (before that they count from the
  one). Drum & bass and very fast or slow music may land on half or double time. Changes of the playlist's own timer,
  phone or MIDI “next” are not snapped (only those from the stage Mac's panel and its autopilot).
- **What the sliders show (#216):** the fill of a slider tells how much it shapes the picture right now – cool violet
  at its default, through orange to red the further it is from it (weighted: transformation, zoom pull and rotation
  count most), and it gets thicker with it. The three strongest shimmer softly, and every card carries a narrow strip
  on its left edge in the same colours, wider the stronger – also while the card is folded – so one look tells where
  a rotation or a restless picture comes from. A slider whose switch is off (effect strength without an effect,
  music reaction without music) stays cool. Screen readers hear “strongly changed”.
  **Zero in the middle:** zoom pull and rotation have their zero inside the range: a mark stands there, the fill
  starts from it, a dragged thumb snaps to it lightly, and a small **0** button beside the slider (shown while it is
  not at 0) sets it to zero. **Double click or double tap** on a slider: zero for these two, the default for every
  other slider. The same in Dream Control on the phone.
- **Moving signs and the picture's character (#217):** beside the name of the most important sliders a small sign moves
  in the real tempo of what the slider does – no words to read. **Rotation:** a mark runs around its circle as fast as
  the picture turns (backwards when it turns the other way). **Zoom pull:** rings grow as fast as the picture is pulled
  in (they shrink when it is pushed away). **Colour drift:** a colour wheel circles with the colours. **Smoothing:** a
  dot draws a trail, as long as the afterglow. **Transformation:** a form grows into its frame as fast as the picture
  becomes a new one. **Music reaction:** bars bounce on the beat, as high as the reaction. The tempo follows the AI
  pictures per second of the stage and the beat of the music (until they are known: 4 pictures a second, 120 BPM). At 0
  – and while the switch is off, e.g. music reaction without music – a sign stands still and pale; the stronger the
  setting, the brighter the sign.
  **The shape** – below the preview beside “Now running”, in Dream Control beside the live preview (on a phone at the
  head of the sliders' card) – shows the character of the picture on four axes: **change** at the top (transformation,
  drift), **motion** on the right (zoom pull, rotation), **colour** at the bottom (colour drift), **music** on the left
  (music reaction, only with music on). Each axis is as long as its strongest slider and is marked with that sign, not
  with a word; the shape follows the sliders at once. Its corners take the colour of their slider (the same cool →
  orange → red), everything else is neutral. Signs that are not on screen pause (panel hidden with H, card folded,
  scrolled away); with “Reduce motion” in the system every sign stands still and shows only the strength. The signs
  cost the AI nothing. Screen readers skip the signs and hear the shape as “Character of the picture: change … %”.
- **↺ Reset** (title bar of the panel and of Dream Control, not for guests): back to a calm, beautiful dream without a
  break. Everything that shapes the picture glides to its default in about 4 seconds – transformation 0.45, dream
  share 35 %, zoom pull 0.008, rotation 0.2°, colour drift 2°, drift 50 %, smoothing 30 %, motion between the pictures
  100 %, music and movement reaction 1×, directness, outline and pose strength, effect strength –, the effects fade
  out and the autopilot goes off. The **style** goes too – no style model, no style reference picture, both strengths
  at their defaults – in one step at the start, not gliding, so the model is rebuilt only once; and the music
  **pattern** goes back to “Automatic”. The **master brightness** is back at 100 % at once (a dimmed or blacked-out
  stage is lit again). **What stays:** prompt, model, quality, resolution, format, input and cameras,
  MIDI and sensor assignments, playlist, outputs, cloud, the keys, and every other switch (touch
  options, pulse on the beat, snap to the beat, outlines and pose on or off …). For 10 seconds the button reads
  **“Reset · ↶ Undo”** (a bar runs out underneath): one tap and everything glides back to exactly what it was (style
  and pattern come back in one step as well). No question is asked. A slider you move yourself during the glide is
  yours at once.
- **An empty input is said:** with the input **Picture** and no picture loaded, or **Video** and no video running, the
  line below the input buttons says so in red – the AI then dreams on without one.
- **Zoom pull and rotation count per second (#356):** the dream moves as fast on a quick cloud GPU as on the Mac. A
  slider's value is what one picture does at the Mac's usual pace (about 2.7 pictures a second); a faster renderer takes
  smaller steps per picture, a slower one larger ones. Much transformation still paints part of the motion away.
- **The zoom pull's end is a tunnel (#363):** up to 0.040 the slider is as fine as before; above it the pull grows
  steeply, and at its end (0.060) it pulls about two and a half times as fast – with “Dream only” a rush into a tunnel.
- **Zoom pull and rotation work with “Dream only” and “Picture”:** over a camera, a video or the light trails they are
  greyed (“not with Camera”) – the input is laid down anew for every picture, so only the dream's share would move.
- **The picture always fills its frame (#356):** however the rotation slider, the music (patterns Jolt and Flow, the
  autopilot), movement or a hand turn or zoom the dream, no black wedge or picture edge shows – on the stage, in the
  output window, in the new panel's preview, in a recording and over Syphon. Between two AI pictures each picture is
  shown just large enough for the furthest it turns in its time (a pivot right at the frame's edge is bounded at twice
  the size). When the music or the drift turn one picture more than the next, the scale does not follow each picture:
  a new picture starts at the scale the stage has and settles over a few seconds, so the picture does not pulse. In “Dream only” the corners the turn leaves free in the next input
  are filled with the last picture itself instead of black, so the AI never paints a black wedge into the dream.
- **Camera travel through a picture (#351):** with the input **Picture** the zoom pull moves a camera through the
  picture instead: it goes in towards an interesting place – a face first, then **what catches the eye in the picture
  itself** (a thing whose colour or brightness is unlike the rest and unlike what lies around it: an animal, a lamp, a
  tower – not fine texture such as waves or twigs; `travel.js` `salient()`, known the moment the picture is there),
  then what is near in the picture's depth map; the thirds of the picture only when nothing stands out, and rarely
  beside a single thing –, rests there a moment, glides on to the next place and now and then pulls
  out to the whole picture before it goes in anew. **Zoom pull** says how fast and how close (more pull, closer; a face
  is never cut, it fills at most about half the height); **negative** goes out from a place to the whole picture and
  dissolves over to the next place; **0** lets the picture stand where it is. **Rotation** sways the camera to and fro
  (up to 18°) instead of turning the picture over. With the picture's depth (worked out ahead for pictures of the
  gallery and the media folder, else once by the live depth model) near things come closer faster than the background;
  without a depth map the travel is flat. The picture never shows its edge (a turned camera goes a little closer; while the camera
  moves away the stage shows each picture a little larger, so no frame appears between two AI pictures),
  and the dream's share flows with the picture. While the camera has moved, the depth light, the patterns and “Depth
  shapes the figure” take the depth of the picture as it is shown, not the picture's own map. With the AI resting
  (transformation 0) the camera stays where it is. The camera is `static/travel.js` (`tests/js/travel.test.mjs`).
  Limits: between two AI pictures the stage continues only the zoom and the turn – a sideways glide moves with each new
  picture (smoothing hides it); the depth parallax is worked out on the Mac's processor, about 15–40 ms per picture.
- **Sliders:** transformation, dream share, zoom pull, rotation, colour drift, quality (1 to 3 steps), resolution,
  seed. Over a camera or a video the dream's share does not turn at all – not by drift or a jolt of the music either,
  it would stand askew to the input. **“acts …” below transformation:** shows what the transformation is made of right now, e.g. “acts 0.52 =
  slider 0.03 · music +0.21 · movement +0.13 · minimum 0.15” – so you see at once who turns it up (the AI needs at
  least 0.15, below that it does not make a whole step). Empty while the slider acts alone.
  **Resolution:** 384, 512, 768 or 1024 px – the picture's height; 16:9 widens it (704×384, 896×512, 1344×768,
  1792×1024). Dream has exactly these sizes: a number in between that reaches it another way (a script on `/ctl`, a
  scene, a settings file edited by hand) becomes the nearest of them – 640 is 512 –, and every page shows that size.

  **Real styles (Dream card, SDXL-Turbo only):** both change the AI's look, **never the prompt**.
  - **Style model:** Watercolour, Crayon, Pixel art, Paper cut, Sticker or Illustration, with strength up to 200 %
    (above 100 % the style is pushed harder than it was trained – Pixel art needs about 200 %). They are small add-on
    models (LoRAs, 10–320 MB each, free licences: Apache 2.0, MIT, CreativeML OpenRAIL-M), downloaded on first choice
    and then built into the model: a style switch takes 1–3 s (the picture holds meanwhile), changing the strength
    about 1 s, pictures per second stay the same.
  - **Style reference picture:** “🖼️ Picture …” or drag a picture onto the row – the AI takes over its colours,
    strokes and textures, not its content (IP-Adapter in “style only” mode). Strength next to it, ✕ removes it. The
    technique for it (about 3 GB) comes in the background with the first reference picture – in the cloud as on the
    Mac.
  - The higher the transformation, the clearer the style (well visible from about 0.7). With SD-Turbo both rows are
    greyed out: there are hardly any such style models for SD-Turbo and no reference adapter.
  - In scenes: `| style=crayon style_amt=1.5 style_ref=6dade65bd6cc style_ref_amt=0.8` (`off` for none; style names:
    watercolour, crayon, pixel, papercut, sticker, illustration). The picture id shows when you point at the small
    preview; the pictures lie in `~/.local/state/dream/refs`.

  **Transformation 0 = AI off:** the input picture (camera, picture, video, light trails) goes through unchanged and
  sharp, without delay, at about 30 pictures per second; the GPU rests. **Camera pure:** then none of Dream's own
  picture effects acts either – no dream share, no swirl from movement or music, no colour drift or rotation, no
  painting, touching or light circle, no smoothing, no music pulse. Only the effects you chose in the **Effects** card
  stay on top. It goes to the projector, Wi-Fi output and Syphon as usual. From about 0.15 the AI paints again (below
  that it does not even make a whole computing step). **What has no effect meanwhile is greyed**, with the reason beside
  it (“AI rests”); the same while the AI only paints the material of a motif (“no effect”). You can still move
  these controls – they act as soon as the AI paints again.
- **Motion between the pictures** (Dream card, #194): the AI makes a few pictures a second; in between, each picture
  goes on moving the way the dream moves – zoomed and turned around the same point, as the next input will be – at the
  full frame rate, and the next picture takes over exactly where the motion has got to. It is one continuous motion
  (#215): Dream knows for every picture how far the dream had moved when its input was built, and shows it moved by
  what has happened since – so a picture that comes late, or one of several on their way at once (camera, video,
  light trails), joins the motion instead of starting it anew, and the smoothed picture and the picture before keep
  their place while the new one blends in. Nothing on the stage moves back, at any number of pictures per second,
  locally and with the cloud GPU alike; if the pictures stop, the motion eases out instead of running away. 100 %
  (default) = the full motion, 0 = off (the picture stands until the next one). With an input (camera, picture, video)
  only the dream's share moves on; at transformation 0 nothing moves. The output window moves along; Syphon gets the
  pictures themselves (without this motion).
- **Shapes travel between the pictures** (Dream card, #205): what the AI itself changes from one picture to the next
  – a tentacle that has grown, a face that has turned – used to fade: for a moment the shape was there twice. Now the
  renderer estimates with every new picture where the shapes of the one before have gone (a coarse flow field: optical
  flow on a grey picture 128 pixels wide, in a process of its own beside the next picture, on the Mac or on the cloud
  GPU; it travels with the picture as 48 × 27 small vectors, under 3 kB). The stage pulls the old picture forward along
  that way and the new one back, and blends the two, so the shapes travel – within the one continuous motion above
  (the field counts from where the camera shows the two pictures, so it adds what the AI changed and nothing moves
  back), at the full frame rate. Where the field explains nothing (the old picture, moved, does not agree with the new one there),
  its vectors shrink to nothing and that part simply cross-fades; a picture that has too little to do with the one
  before (a new seed, a new scene, a drop, another model, a fresh start) gets no field at all and cross-fades as a
  whole. 100 % (default) = the shapes go the whole way, less = part of it, 0 = off (nothing is estimated, the pictures
  cross-fade). The output window and the Wi-Fi output morph the same way; the Syphon source morphs along the same
  field at 30 pictures per second (without the stage's motion and effects, as before). It needs the graphics card's
  drawing (WebGL 2); the Canvas 2D drawing cross-fades. The cross-fade itself is now a true blend of the two pictures
  – it no longer gets darker in the middle. **📏 Measure** shows what a field costs and for how many pictures there
  was one. Limits: the morph starts when the next picture is there (the delay of one picture stays); the field is
  coarse, so fine detail still fades rather than travels; shapes that travel further than a quarter of the picture
  between two pictures are not followed.
- **Sharpness when enlarging** (Dream card, #282): the stage sharpens the AI picture as it enlarges it to the screen –
  a contrast-limited unsharp mask on the graphics card, never brighter or darker than a pixel's neighbours, so edges
  get crisp without halos and flat areas stay as they are. It pays off most with a small picture (384 px, “⚡ Fast”):
  the AI paints more pictures per second and the projector still shows a crisp picture. Off by default (0); 40 % is a good value to try. The
  output window sharpens alike; it needs WebGL 2 (Canvas 2D and the Syphon source show the picture unsharpened).
- **Smoothing – against flicker** (Dream card, also on the phone and as a MIDI target): the AI paints every picture
  anew, so fine details jump a little from picture to picture – that looks like flicker. Smoothing blends each new AI
  picture softly into what is shown at the full frame rate (a moving average): small jumps vanish, big changes still
  come, only softer. 0 = off, 30 % (default) takes about half the flicker, 60 % a good four fifths, 100 % almost all
  (then it gets sluggish). Projector window and Wi-Fi output smooth the same way, the effects sit on the smoothed
  picture; the AI itself still gets the real pictures, Syphon the unsmoothed picture. With the graphics card's drawing
  the smoothed picture is kept as floating-point numbers (#205), so even the strongest smoothing arrives at the new
  picture – before, a faint shadow of the old one could stay for good (up to 48 of 255 brightness levels at 100 %).
  The Canvas 2D drawing mixes in larger, rarer steps instead (at most 4 levels are left).
- **Drift – the dream stays alive:** without new input (prompt only) the picture-to-picture loop would freeze after a
  while. Drift lets the noise wander softly from seed to seed, moves the picture a little by itself (breathing,
  swaying, wandering) and gives a push when the picture hardly changes for a few seconds. “Vary the prompt gently”
  blends the prompt slowly between variants (light, colour, material). Slider 0 = off, default 50 %. Also on the phone.
- **Keys:** H panel off/on, F fullscreen, Space pause, hold V = speak, S save picture, T tap tempo, Q phone QR,
  D movement diagnostics, E Dreamy Eyes' trance.

Speed locally (M2 Max, 512 px): about 4 to 5 pictures per second with 1 step, about 2 with 2 steps.

**Tips:**
- The dream freezes or gets static → turn drift up (30–60 %) or lower the transformation to 0.5–0.65.
- Too restless → lower the transformation, raise the dream share, lower drift.
- 🎲 gives a new seed: the dream jumps somewhere else.
- If a second Dream or another GPU program runs at the same time, everything gets much slower.

<sub>[↑ Contents](#contents)</sub>

### Depth light (light in the room of the picture)

Dream estimates how near every place of the picture is (#344, #347) and puts two soft lights into that room. They wander
slowly around the motif and behind it: in front they light what faces them, behind it the figure stands dark before the
glow, nearer things throw a soft shadow, and now and then a wave of light runs from far to near. Only brightness and
colour change – **nothing in the picture moves or bends, so a face stays the face it is**.

- **Switch it on:** card **Depth light**, slider **Light around and behind the motif** (0 = off, the default; 60 % is a
  good value to try). Above that the slider gets bolder: towards 100 % the room darkens, the lamps and their glow get
  about twice as strong – a dramatic light. It is a MIDI and sensor target (`depth_light`). The small picture below shows the depth Dream sees (near is
  bright) with the two lights on their way; the line beside it says where the depth comes from or why there is none.
- **Patterns of light along the contours** (the second slider, `depth_lines`, 0 = off): lines of light lie on the forms of
  the picture, follow a body and run around it, and wander slowly. They are drawn with the light of the two lights and on
  the picture's own brightness, so they come and go with the lights instead of lying on it like paint. They
  belong to the motif: clear on it and close around its outline, next to nothing on the wall or sky behind it. Both sliders
  work alone or together.
- **Every style world has its own motif:** classic – calm lines; deep sea – jellyfish that swim along the outline,
  their threads streaming behind, among glimmering plankton;
  ink – brush strokes as a shadow with a bright edge; engraving – fine lines, crossed in the shadow; aurora – curtains with
  rays; smoke – wisps that rise and dissolve; fractal – branches that grow out of
  the outline, every fork a smaller copy of the whole, and withdraw again; yantra – rings of lotus
  leaves around the motif; geometry – straight lines with clear corners; mushrooms – small mushrooms that stand on
  the outline and give off spores as fine dust;
  organic – tendrils with leaves. When the world changes, the old motif fades out before the new one comes.
- **… and its own colours:** the patterns are not one colour. Every style world has three that run into each other
  from near to far and wander on with the pattern – warm gold, rose and sky blue in classic, sea green to violet in
  the deep sea, white with a seal red in ink, green, turquoise and violet in the aurora, magenta, cyan and yellow in
  the fractal world, gold and vermilion in yantra. Where the dream's own picture has a strong colour, the pattern takes
  some of it (most in classic, smoke and organic), and a little of the two lights.
- **Tempo of the light** (`depth_tempo`, 0.5 × to 4 ×, 1 × as before; also a MIDI and knob target): how fast the lights
  go round, the patterns flow, the rings and sheets run, water, grid and waves flow. With music the rings and the breath keep to the beat:
  below 0.75 × every second beat, from 1.5 × twice a beat, from 3 × the rings four times a beat (the breath stays at
  twice: the whole light swells with it, and faster it would flicker). Without music their own time gets shorter or longer.
- **Movement of the light** (#350, the choice below the sliders, `depth_move`; no slider of its own – the two above set
  how strong):
  - **◯ Circling** (the default, as before): the two lights go round the motif, now and then a wave runs from far to near.
  - **◎ Concentric, on the beat:** rings of light run from the motif outwards through the depth of the room – one at
    every beat; without music in a calm time of their own (one every 1.8 s), at most four at once.
  - **◉ Breathing:** the two lights stay where they are and swell and ebb with the beat (one breath every two beats;
    without music one every 4.5 s).
  - **≋ Through the depth:** a sheet of light goes slanted through the room and lights what stands just there: it
    crosses the wall behind as a band and bends around the motif, which is nearer. One at every beat, in turn from
    near to far and from far to near, from either side.
  - **≈ Water light:** a net of bright lines as on the ground of a pool plays over everything and never stands still.
    It lies on the motif and breaks at its edge, because what is nearer shifts it. A beat lets it flare and flow faster.
  - **⬡ Shapes of light over the motif:** a pattern of geometric figures lies over the room and flows on, its lines in
    the world's three colours: a honeycomb, triangles, nested diamonds or rings in cells. Where something is nearer the
    pattern is pushed aside, so it bends over the motif and shows its shape. At every beat it turns and fades into the
    next of eight figures; a beat makes the lines broader.
  - **◌ Crossing waves:** rings run out from three places at once – the motif and the two lights – through the depth of
    the room. Where they meet they shine, between they cancel out, and the pattern wanders as the lights go round. A
    beat pushes the rings on.
  - **Colours:** all of them but circling and breathing take the three colours of the style world (those of the patterns); at a drop of the music
    they turn on by one. **Shadow:** their light comes from in front of the motif , so
    the motif throws a soft shadow behind it – it flashes up when the light runs through; never a
    hard edge. **Patterns:** with them the patterns along the contours light up only where the light passes.
  - Another choice fades out first, then the new one fades in; the lights glide, they never jump. Only brightness and
    colour change here too – a face stays as it is, and the output windows show the same.
  - **MIDI and knob box:** buttons “Button: light – circling / concentric / breathing / through the depth / water light / grid / crossing waves”, “next movement of the
    light” and “… before” (actions `light_circle`, `light_rings`, `light_breathe`, `light_scan`, `light_water`, `light_grid`, `light_waves`, `light_next`,
    `light_prev`); the knob box's switch can take any of them, and a **knob** can take “next movement of the light”: turned
    right the next way, left the one before (one step at a time), pressed: circling; its light is brighter the further on
    the way is.
  - **Autopilot** (with “Include the depth effects”): each chapter has its way of the light, or none, and a variation
    may change it (#366). A way you choose by hand stays until the chapter's next change.
- **Shadow patterns** (#354, the slider `depth_gobo` with the choice **Pattern of the shadows** `depth_gobo_look` below
  it; off by default; also a MIDI, sensor and knob target): the depth light falls through a stencil, as before a
  spotlight. **▤ Stripes** (slats), **▦ Window** (panes and bars), **❦ Leaves** (light through a canopy), **✺ Rays**
  (a crown of rays from above), **⁘ Dots** or **≈ Water** (light through moving water) throw their shadows over the
  motif; where the stencil lets light through, the picture gets a little brighter in the lamps' colour. **As the style
  world** (the default) takes the world's own: stripes in classic, water in the deep sea and the aurora, leaves in ink,
  smoke and organic, a window in engraving and geometry, rays in fractal and yantra, dots in mushrooms.
  - **It lies in the room:** the stencil hangs in front of the motif and above it. What is nearer catches the pattern
    smaller and shifted, so it bends over a body and breaks at its edge instead of lying flat on the picture; far from
    the stencil its edges get softer. A surface that turns away catches a little less.
  - **On the beat** it wanders a quarter of its cell or turns a little (wander, turn, wander, turn back – it stays where
    it was) and glides there in about a third of a second; at most one step a beat, every second beat below 0.75 × of
    **Tempo of the light**, and never more than about two a second. A **drop** makes it larger, the next drop smaller
    again. Without music it drifts on slowly and steps every 4 s (shorter or longer with the tempo).
  - **No flicker:** only the pattern moves – the brightness of the whole picture stays the same on every beat.
  - **A face stays clear:** on a face found by Vision the shadows keep only a quarter of their strength.
  - **Greyed** while the depth light (the first slider) is at 0 or the stage draws without the graphics card: the
    pattern is the depth light's. It goes with all movements of the light and with the patterns along the contours
    (those lie over the shadows). Another pattern fades out first, then the new one comes.
  - **Autopilot** (with “Include the depth effects”): in chapters with the calm ways of the light – circling, breathing,
    water light – it raises the shadow patterns a little (25–60 %), in the world's pattern you chose.
- **Faces stay nearly free:** Dream looks for faces with Apple's Vision, on this Mac only, and takes the patterns back to a
  fifth there. It keeps nothing but their place in the picture (up to four). Where the picture has fine detail, such as
  eyes and hair, the patterns step back as well.
- **The colours** follow the style world; a beat makes the lights a little brighter.
- **The patterns go with the music** (#349): every beat pushes them on along the contours, bass makes them broader,
  and loud passages let them flow faster (up to about twice as fast). It follows the music's **Reaction** slider and a
  tapped beat; a calm autopilot damps it. Without music they wander as before.
- **Clips and pictures get their depth right away:** as soon as a clip is in the library (made by the subconscious, on
  RunPod, or put there by you) or a picture in the media folder, its depth is worked out in the background – by Dream
  while it runs, by the subconscious service otherwise (on mains power). The first time Dream goes through all that is
  there. The switch **Work out the depth of clips and pictures right away** turns that off. A 20 s clip takes about 9 s and
  3.4 MB (MacBook Pro M2 Max). Clips longer than 10 minutes are left out; they are lit live.
- **While the dream plays:** as long as the dream keeps the shapes of its clip or picture (transformation up to 60 %, dream share up to 50 %),
  the depth worked out beforehand is used. Otherwise Dream estimates the depth of every AI picture it has just painted,
  on the Neural Engine, beside the dream: about 26 ms per picture. Measured with SD-Turbo at 896×512: 2.80 pictures/s
  without the light, 2.72 with it; in later runs 3.20 without and 3.10 with light and patterns. The stage stays at 60 frames/s.
- **What it needs:** a Mac with Apple chip and, once, the internet (the model Depth Anything V2 Small, about 50 MB). With
  the light off nothing of it is in memory; it is let go a minute after the last picture.

**Limits:** the light needs WebGL 2; Canvas 2D, dream windows and the Syphon source show the picture without it. Under
mirror, kaleidoscope, mandala and tunnel it steps back, because they fold the picture away from its depth. Depth is an
estimate: in flat, graphic pictures there is little of it, and fine hair or mist can be judged wrongly. A face
that is turned far away, half hidden or strongly painted over may not be recognised; then faint patterns can run over it.

**If no light comes:** read the line in the card. “Not on this computer” – no Apple chip, or `DREAM_DEPTH=off` is set. “No
depth right now” – usually the model could not be fetched; Dream tries again by itself after half a minute. The maps lie in
`~/.local/state/dream/depth/`; you may delete that folder at any time, they are made anew.

### Transform the motif (people before the camera, pictures, clips)

The people before the camera stand on the stage themselves, changed live: rings follow the form of the body, a
material lies on it, light wanders around it and the room behind gets darker (#343). Every camera picture gets its own
depth and is shown together with it, so nothing trails behind a movement.

- **On everything the dream shows:** card **Transform the motif**; the slider works with every input: picture, clip, light trails
  and the dream itself. Material lies on whatever is nearer than its background: people, animals, things. In flat,
  graphic pictures there is little to hold on to.
- **Motifs, live:** button **Transform motifs live**. The input you chose stays (camera, picture or clip) and is shown as it
  is, the AI rests, and the slider starts at 70 %. Press the button again: the transformation is off and the AI works as
  strongly as before. Both ways it changes over softly in about three seconds: the AI's picture leaves over the live one while
  the pattern and the material grow out of the contours; switched off they go back there and the AI comes in gently. In “Dream only” the AI goes on painting. For people before the camera choose **Input & prompt →
  Camera** first (also a phone's).
- **At 100 %** the whole body changes: it takes on the colour of the look, and the pattern is clear on dark clothes, too. A
  face still stays as it is. Small values stay gentle.
- **More or less transformation of the motif** is the one slider (`body_amt`, a MIDI and sensor target): light, rings and
  material together. At 0 the picture stays as it is.
- **Look** (picture cards, `body_look`): one choice for material, pattern and light together. **Rings of light**, **Deep sea**
  (jellyfish along the contours), **Aurora** (curtains of light), **Gold lotus**, **Henna leaves**, **Ink brush**, **Dream, painted** and
  **Dream as light**. On black cloth henna and ink are drawn pale so that they can be seen. **As the style world** lets the
  world decide: its own pattern (see “Depth light”), in ink for ink and engraving, gold for yantra, henna for organic, glass
  for fractal and geometry, light for all others. The first six looks bring their own light, the two dream looks take light
  and pattern of the style world (jellyfish, for example, only in the deep sea).
- **The dream as material** (#345): the cards **Dream, painted** and **Dream as light**. The camera, picture or clip goes on
  the stage as it is, and beside it the AI paints the dream of your prompt; its pictures lie on the motif, painted over it or
  thrown on it like light, shaded by its folds and forms. Change the prompt, the scene or the style and the material changes
  with it; it wanders on slowly by itself. **Transformation** has no effect meanwhile, and the dream needs an input to lie on:
  in “Dream only” and with light trails the material of the style world takes its place. Rich patterns and clear colours
  work best; a very dark dream gives a dark material.
- **How far the material has grown** (`body_grow`, a MIDI and sensor target): material and patterns begin at the contours and
  grow over the motif; far left nothing yet, far right all of it. **Grows and recedes by itself** (`body_grow_auto`): it comes
  within 9 seconds, stays, and goes again, every half minute, as far as the slider says. Both work with every material.
- **Faces stay as they are:** nothing is moved or bent, the rings and the material step back on a face almost
  completely. Close to the camera, where a face fills the picture, you therefore see little more than the light.
- **With the AI:** raise **Transformation** and the AI paints from the camera again; rings and material then lie on the
  figure it painted.
- **Pictures and clips without the AI** (transformation 0) are shown together with their own depth, too, so material sits
  exactly on a moving clip. Over pictures the AI paints it uses the depth described under “Depth light”.
- **The floor stays free:** material lies only on what is nearer than the rest of the same height in the picture.
- **Privacy:** the pictures stay on this Mac; for the depth none is kept.
- **Measured** (MacBook Pro M2 Max, 896×512): 23 camera pictures/s with their depth while the AI rests, the stage at
  60 frames/s. With the AI painting (SD-Turbo): from the camera 3.17 and 3.08 pictures/s without, 3.16 and 3.08 with the
  transformation; in “Dream only” about 3.0 without and 2.8 with it.
  With the dream as material: 23 pictures/s of the input, 2.4–2.5 dream pictures/s beside it, the stage at 60 frames/s.

**Limits:** it needs WebGL 2 and a Mac with Apple chip. Only human faces are recognised: on an animal's face patterns and
material can lie. The first time the camera runs without rings until the depth model
is loaded. People far back among others who stand nearer get little material. Several people work; more than four
faces are not protected one by one.

### The new panel (prototype)

A second panel beside the old one, built after the control concept “Dream as an instrument” (#291, part 1). The old
panel stays as it is; both steer the same dream and show the same stand – what you change in one, the other shows at
once. **Open it:** “🎛 New panel” at the top of the old panel opens it in a window of its own (put it on a second
screen). Opened that way it also shows what the music and the body add to each slider right now; at
`http://127.0.0.1:7860/console` it works too, only without those bars. It is a page of this Mac only (not over Wi-Fi).

<p align="center"><img src="docs/images/console-en.webp" alt="The new panel: the picture on top, the looks on pads, music, body and autopilot, then the chain source → dream → effects → output" width="900"></p>

What it has, from top to bottom – one window, nothing shows or hides by itself:
- **The picture** as the audience sees it (the output window's picture). 👁 switches it off here to spare the graphics
  card (projector and Syphon go on; the frame says so, and a tap on it or 👁 brings it back), ⧉ opens an output window. Three lamps show the players (yellow music, magenta
  body, cyan autopilot); the frame turns magenta while the clutch is engaged. Below it one line: input, motif, held,
  recording, the AI's pictures per second, whether the stage is connected.
- **Looks:** tap a pad = play it with the chosen transition (cut, 2, 4, 8 or 16 s; the numbers glide, input and motif
  come at once; a hand on a slider takes it out of the glide). Hold a free pad (or one of your own) = keep the stand of
  now there: input, motif with its inspirations, the dream's sliders and fine settings, effects, style and seed – never
  the brightness. With the input picture or clip the look also keeps the picture or clip fed in (a copy, so it stays
  when the gallery is cleared) and feeds it in again when played; a file picked on the stage itself cannot be kept – such
  a look leaves the input as it is. Two of your looks never share a name (“ 2”, “ 3”). ✕ deletes your own look (tap twice). A dot on the pad: changed since it was played. Four looks are
  fixed and cannot be changed or deleted – **Mirror, Aura, Me in the dream, Costume**: they set only the sliders
  “Transform the room”, “Transform me” and “Aura” and switch the camera on; motif, inspirations and effects stay. Your
  looks live in `~/.config/dream/looks.json`. The fine settings of the looks hold the playlist (choose, next, interval,
  random).
- **Players:** 🎵 Music, 🕺 Body and 🤖 Autopilot, each a switch with a strength. The body's switch is the clutch while
  Dream Dance reads the body; “reads it” chooses who reads the body (Mood, Flowtrack, Dream Dance – the movement mode).
  Released, the dance's values glide back to the hand in about 1.5 s.
- **The chain** from left to right: **1 Source** (inputs Dream only, Camera, Picture, Video; the motif – the one prompt,
  also for “Make a picture” and “Make a clip”; **inspirations**: a word the dream shows clearly – six pads (at first
  leaves, flowers, rainbow, butterflies, stars, crystals; hold a pad to give it another word or to empty it, kept in
  `looks.json`), or a word typed in the field (English works best). At most two at once, a third
  pushes the oldest out. Tapped, a word leads the prompt strongly for about 8 s and then stays woven in; tapped again it
  fades out softly. The old panel and Dream Remote/Dream Control have a field “✦ Inspiration” under the prompt (a word,
  ✦ Inspire; ✕ on a word fades it out) – guests may set them too. “Make a picture”, “Make a
  clip” and the gallery), **2 Dream** (the main sliders Transform the room, Transform me, Aura, Liveliness, Dream share,
  Rotation, Zoom, Colour; 📌 Hold, 🎲 Variant – a new seed – and ↩ back to the version before), **3 Effects** (the slider Effects, five
  groups – symmetry, space, afterglow, glitch, colour – of which at most three act at once, the oldest goes; triggers),
  **4 Output** (Brightness, ■ Blackout, ● Record). Every stage folds out its **Fine settings** by hand (the panel
  remembers which are open). What stands away from its default in a fold shows on its line, also folded
  (e.g. “Playlist: City ✕”, “Style model: Pixel art ✕”; ✕ sets it back). A running playlist also shows under the
  input buttons – it changes motif and source by itself (“✕ Stop” ends it).
- **Who moves a slider:** the dots beside each main slider – white the hand (this panel, the old one, Dream Control,
  MIDI, a look), yellow the music, magenta the body, cyan the autopilot; the bars on the track show what music and body
  add on top of the hand's value. A hand on one of Transform the room, Zoom or Colour wins: the music's and the body's
  part of that slider step back while you hold it and come back within a second after.

**What it cannot do yet** (part 1 of a prototype):
- “Transform me” and “Aura” have no setting yet (they need person detection); they are shown greyed and striped. A
  look keeps their values all the same. Triggers “Shockwave” and “Colour change” are greyed too (not there yet); the
  ones that act today are Swirl, Light pulse and New.
- No dance bar, no set “Natural”, no “What Dream sees” on the stage, no persons and elements (part 2).
- **⚙ Setup** is still the old panel: computing and cloud, cameras and detection, devices, room light, MIDI and sensors,
  editing playlists, your own picture or video file, the style reference picture, Dreamy Eyes and dream windows. The
  input “Light trails” is not offered here any more (it lives on in the old panel).
- Dream Control on the phone is unchanged; the looks are this Mac's (Dream Control hears of them but has no pads yet).
- The picture at the top is a second output window: it counts as one and costs the graphics card a little (👁 off).

<sub>[↑ Contents](#contents)</sub>

### Autopilot

The autopilot runs Dream by itself: it directs the show in chapters (see below), led by the music. Switch it on with **“🤖 Autopilot”** below the preview
(or on the phone in the Autopilot card). In the Autopilot card: **Liveliness** (calm … wild) – it has priority: it
sets how dynamic the picture is (slider swings, pace of changes, effects, speed before quality); the music detection
only comes on top. **Calm** means calm and flowing: no flicker, no flashes, no jolts or jumps (only the soft pattern
“Flow”), long blends, sliders glide slowly, changes only every 16 bars, at most gentle effects (waves, afterglow,
mirror, mandala). **Wild** means power: full slider swings, all effects at full strength, strong pulse and flash on
the beat, the hard patterns (Pulse, Jolt, Jump) changing faster, changes every 4 bars. **Work in clips & pictures
that are there**, **Include the camera**, **Include light trails** (only when movement is on): camera and light
trails are only used when ticked.

- **It directs in chapters (#366):** the autopilot does not roll dice. It plays one **chapter** after the other, each
  about two to four minutes (calm: longer). A chapter is one idea: a **motif** (a scene of your playlists), a **style
  world**, a **movement of the camera** (it stands, drifts, pulls inwards, pushes outwards, turns, travels inwards,
  flies through the tunnel), at most **one thing that takes the motif apart** (one effect, or the transformed motif –
  never both), a **way of the depth light** and how the **colours** behave. It plays that as a theme with two to four
  **variations**, and each variation changes exactly one thing: the same motif in another world, through an effect,
  with another movement, a related motif of the same playlist … A chapter has an arc: it builds up, rises and falls,
  or calms down. The next chapter is a **contrast**, and whatever was used longest ago comes first – every world,
  every effect, every movement, every look has its turn before one repeats, also across a restart (the stage
  remembers what was played). One chapter in three leaves the motif clear, so the picture does not grow ever more
  abstract; in “Dream only” every new motif is laid in as a fresh key picture (#355).
  **Liveliness decides the means:** calm has the standing and drifting camera, waves and afterglow, resting colours;
  from medium on the kaleidoscope, feedback and the turning picture come; the tunnel, pixels, the grid and glitch
  only when it is wild. Turn liveliness far and a chapter that no longer fits ends at once.
  The line below the preview says it: the chapter, where it stands (2/4), what it does now and what comes then.
  **Next scene** (the button, Dream Control, a MIDI button) goes to the next chapter. A motif you type holds for two
  minutes, then the next chapter plays that motif with variations. Your own picture style and inspirations stay until
  a chapter brings its own. While it directs your playlist rests (the list shows “off”); switch the autopilot off and
  the playlist runs again.

- **It shows what it does (#370):** what the autopilot leads breathes softly in its colour, what it has just set
  flashes once, what your hand holds carries ✋ until it takes it back (sliders 1 minute; input, prompt, worlds 2). The
  autopilot card shows the chapter as a title (✦: planned by Claude; its idea under the pointer), its parts as a row of
  lights, and two short lines, **now** and **next**. The 🤖 of the status row tells all of it under
  the pointer. The word calm/medium/wild is the slider's. The band of worlds says “the autopilot leads the
  worlds” while it does. **A wish:** type what the next chapter should show into the field of the card and press
  Enter – the language model plans a chapter from it and it begins at once (about 20 s with Claude); without a model
  the wish is the next motif. Other panels get all of it over `/ctl` as the command `autostate` (`on`, `level`, `mood`,
  `leads`, `held`, `touch`, `title`, `part`, `parts`, `by`, `now`, `next`, `why`, `music`, `text`) and send a wish as
  `{"cmd": "wish", "arg": {"text": "…"}}` (this Mac and Dream Control, never a guest).

- **Direction – a second VJ (#371):** 🎬 beside the wish field opens a window of its own (this Mac only). It shows the
  chapter, its parts as lights, now and next, and nine signs for what the autopilot leads (they breathe), what your
  hand holds (✋ with the seconds left) and what it has just set (a flash). Four buttons: 👍 more of this (the chapter
  goes on, at most twice), 👎 not this (it ends now; a language model is told to go somewhere else entirely), ⏭ next
  chapter, 🎓 **how do you do this?** – the autopilot shows the look in up to four steps: each step lights its signs
  and lets the controls flash on the panel, with one short sentence (Claude's stronger model, about 8 s and a cent or
  two per lesson; without Claude the plain rule names what each led control does). A wish is typed or spoken (🎙:
  tap, speak, tap; understood on this Mac). The wish field of the panel has 🎙 too. The window steers nothing by
  itself: it sends the commands `wish`, `next`, `apmore`, `apless` and `apshow` over `/ctl`, as any panel may.

- **A painted still under the dream (#364):** with the input “Dream only” the autopilot has every scene painted
  properly first (several steps and a pass for detail, about a second) and lays that still under the dream as its
  ground, with a slow camera of its own; the dream only breathes on top (the transformation stays low), and every 9 to
  22 seconds – sooner the wilder – a new take of the same scene comes and the dream morphs into it. So a scene stays a
  scene, and photographs and film stills hold as well as prints. What takes a scene apart (kaleidoscope, tunnel …)
  comes as a variation, not at its start. Now and then (about one chapter in six) a scene turns dark or drastic, as dreams do; most do not. The livelier the autopilot, the more often a scene moves by itself (dancers, faces,
  animals, corals, weather, iridescent forms), and the camera sways over the painted still; picture languages reach
  beyond painting (high speed, macro and underwater photography, film stills, glass, chrome, textile) and run through styles from anime to surrealism. Most
  scenes and picture languages are improvised from building blocks (who, doing what, where, which turn, which light;
  a manner, a medium, a finish); fixed scenes come only now and then.

- **Scenes, not one look (#364):** the autopilot's own chapters are scenes one can retell – concrete and strange, as
  dreams are –, each painted in another picture language (woodcut, clay stop motion, tapestry, stained glass, comic
  panel …); Claude as the director is asked for the same and told to stay away from the look image models fall into.
  A clear scene is held: its fresh picture comes about every 8 s and stronger, an ornament (kaleidoscope, mandala) may
  wander. Limit: the endless loop of the fast model flattens every picture into areas and outlines within seconds –
  graphic picture languages survive that, photographic ones do not, and camera movement and depth light dissolve a
  scene faster. For a scene to read, keep the liveliness low to medium.

- **The music inspires the pictures (#369):** with music on, the autopilot describes what kind of music plays – tempo,
  energy and where it is heading, heavy bass or bright highs, how steady the rhythm is, breaks and drops – and settles
  on one character of a dozen (ambient, flowing, groovy, driving, pounding, frantic, dark, glittering, broken, swelling,
  sparse; the line below the preview names it). Each character has motifs, colours, camera moves, effects and lights of
  its own: the rules take them for the next chapters more often than not, two of its colours go into the prompt (with
  “Autopilot: new words for the prompt”), a new section of the music brings the next variation, and the language model
  gets the description in words. The liveliness still decides how far it goes. Limit: it hears numbers, not genres or
  instruments; the thresholds are set on test sounds and want checking with your music.

- **A language model as the director (#368):** with **A language model plans the chapters** ticked (it is by
  default), the stage asks Dream for the next two chapters while the running one plays: **Claude** first (the small,
  fast model, structured answers – a few cents an evening), then the **local model** (Ollama), and without an answer
  the autopilot's own rules, so the show never waits. The plan gets the liveliness, what was played, what the look at
  the picture says, the music's character and – only in “Dream only” – a small picture of the dream itself (never of a
  camera or your own pictures). Whatever comes back passes two gates (Dream's and the stage's): only values Dream has,
  one thing that takes the motif apart at a time, fitted to the liveliness. A chapter planned by Claude is marked ✦ in
  the line below the preview, and its idea shows for a few seconds when it begins. “Words only on this Mac” sends
  nothing to Claude. Limit: the local model does not always hit the format; then the rules plan.

- **It sees its picture (#367):** once a second the autopilot looks at what the audience sees – small, on this Mac
  only, nothing of the picture leaves the stage – and notices when it has gone dark, washed out or flat, dissolves
  into noise, only shimmers in place or keeps coming back. In “Dream only” it then countersteers, one step at a time
  and for the rest of the chapter: a fresh picture of the motif, without what takes the motif apart, more or less
  transformation, more movement – and a new chapter when nothing helped. The line below the preview says what it saw
  and what it does (“sees: the picture stands still – more movement”). Hover over the line to read all of it. A look
  costs about half a millisecond. Limit: it measures brightness, colour, structure and change, not what the picture
  shows.

- **The music leads:** switch music on under “Music” (microphone or file). Phrases of 8 bars are its moments for
  changes; the loudness (measured against the music itself) sets the mood from calm to wild; a break calms, a drop
  turns things over (the chapter's next variation, or back into the dream). Without music it has its own calm beat (every 12–26 s). It
  does not need calm phases: if the music stays equally loud, a slow wave of its own keeps the mood moving, and
  the chapters go on at their own pace. The beat detection also handles very loud,
  dense music reliably.
- **Depth effects (#349):** with **Include the depth effects** ticked (it is by default) the chapter says whether the
  **light around and behind the motif** shows, **how it moves**, and whether the **motif is transformed** (in the look
  of the style world or as rings of light); their strength follows the chapter's arc. The depth of every picture is
  worked out for this, which costs some computing time on the Mac; untick it to leave the depth effects to your hand.
  The dream as material it never chooses.
- **Dream:** transformation, dream share, zoom, rotation, colour drift and drift glide softly to what the chapter
  asks – never jumps. Under an effect or a transformed motif the transformation stays lower, so the motif remains.
- **Music character:** from tempo, beat regularity, dynamics and the balance of bass to highs it roughly recognises
  how the music feels: **calm/flat** (no beat or slow), **driving** (steady beat from ~112 BPM), **broken** (the beat
  often falls out of the grid), **dark/bassy**, **bright/glittering**. The character changes only after it has lasted
  6 s and shows in the chip. It colours the sliders, adds fitting words to the prompt the AI gets (the visible prompt
  stays, e.g. “psychedelic tunnel, kaleidoscope, fractal patterns, neon” when driving).
- **Effects:** the chapter names its effect – one at a time, and many chapters have none –, with tunnel pulse and
  light flash on the music's beats, without a beat on a pulse of its own (the wilder, the faster). The palette:
  kaleidoscope, mandala, mirror, endless tunnel, waves, feedback, afterglow, pixel, grid (dots or lines), RGB shift,
  glitch stripes, colour rotation and – rarely and briefly, only on drops – invert. An effect blends in and out in
  ~1.5 s. Its strength follows the chapter's arc and the liveliness; a beat and driving (or broken) music add a
  little, calm music takes a little away. No strobe, no hard black frames. The
  effects run at the full frame rate (60 fps) however fast the AI computes (measured on a Mac with graphics chip: 60
  fps with three effects) and appear in the output window too (projector, Wi-Fi output), not in Syphon.
- **Drawn on the graphics card (#204, #210):** the stage and the output window draw the picture as one chain in
  WebGL 2 – the last two AI pictures with their motion, morphed into each other (#205) or cross-faded, the smoothing, the effects, the touch layers
  (light strokes, stirring, light circle), colour rotation, brightness and master. On a Mac this chain shares the
  graphics card with the AI, so it draws sparingly: at the resolution the picture really has (an AI picture of 512 px,
  or the effects' buffer – not every pixel of a Retina screen; the browser scales it up like any picture), only when
  something moves (a still picture is not drawn again, the smoothing rests once it has caught up with the newest
  picture), and the preview beside the panel at 30 instead of 60 frames per second while an output window is open. The page
  does not ask the browser for sizes and styles in every frame, and the movement detection's look at the shown picture
  (for “subtract the projection”) does not make the graphics card wait (#205).
  Measured on a Mac with an M2 Max (sd-turbo, 512 px, 1 step, transformation 0.5; the stage alone and the panel with
  an output window, each also at Retina resolution), the AI makes as many pictures with it as with Canvas 2D: the
  difference stays within the spread of the measurement (about 2 %); how to repeat it is under “Tests”. Nothing to
  set: without WebGL 2, or if the graphics card's drawing stops while Dream runs, the same pages draw with Canvas 2D
  by themselves (a badge below the preview says so; when it comes back, WebGL 2 takes over again). **📏 Measure**
  shows for the stage what draws: “graphics card (WebGL 2)” or “Canvas 2D (no WebGL 2)”. To compare the two, or if a
  graphics driver makes trouble, add `?render=canvas` to the address of the stage or the output window
  (http://127.0.0.1:7860/?render=canvas). Syphon, the preview of Dream Control and the dream windows get the AI
  pictures themselves; Dreamy Eyes and the dream windows draw on their own.
- **Effects by hand:** the same effects without the autopilot in the **Effects** card (below Dream): twelve tiles to
  switch on and off (one of each family at a time – kaleidoscope/mandala/mirror, pixel/grid, feedback/afterglow),
  **Effect strength** for all, **Pulse on the beat** (only on real beats of music or tap; off = the effects stand
  still), **🎲 Roll** (a fitting mix of 2–3 effects) and **All off**. While the autopilot runs, the card shows dashed
  what it chose; when you tap something yourself (also strength or pulse), you take over exactly that and it leaves
  the effects alone for 1 minute. The choice stays after a restart.
- **Liveliness wild** (from about two thirds): changes every 4 instead of 8 bars, sliders follow faster, short blends
  and **speed before quality**: 1 step and 384 px (about twice the AI pictures per second, coarser). Below wild it sets
  quality and resolution back. If you changed them yourself, it leaves them alone.
- **Driving music** (steady beat from ~100 BPM) colours further: more tunnel pull, faster rotation and colour drift,
  psychedelic words in the prompt. A break does not switch the character to calm at once.
- **Motifs & playlists:** the motifs are the scenes of all your playlists (the built-in ones, your own, the AI's);
  the autopilot takes one playlist after the other, so the themes change. While it directs, the playlist itself rests
  (“Playlist: off”) – its scenes would change the motif in the middle of a chapter. A drop is staged (see below).
  Choose a playlist yourself and it runs as you chose it for its two minutes; then the next
  three chapters take their motifs from it.
- **Drops are staged** (#374): in a **break** the chapter stands still (no variation is used up before the drop) and
  the picture thins out – fewer effects, less depth light, a quieter camera, less transformation – while a slow pull
  inwards tightens towards the expected drop. Meanwhile Dream paints the still the drop will bring in the background:
  the chapter's next variation, or the next chapter when this one is past its middle or in its last part. On a **big
  drop** (after a break of six bars or more) that still is cut in on the beat, with one push of the camera and the
  drop's one flash of the room light, and the chapter's arc peaks for a few seconds; the dream goes on from that still.
  A **short drop** is only an accent (the effects turn, the transformation jumps briefly) and changes nothing else.
  Liveliness leads: calm thins out hardly at all and fades the still in over about a second and a half instead of
  cutting; wild cuts hard. The still is painted only in “Dream only” – with the camera, a picture or a video the drop
  works through light, effects and the camera (and, as before, may bring the dream back). If the drop never comes,
  the picture fills up again softly and the still waits for the next break. A hand on a control wins as always: with
  the motif held, the still is a new take of the motif that shows. A new section of the music turns to the next
  variation only outside a break and not right after a drop. Without music nothing of this happens.
- **Input:** it stays in the dream. At most once per chapter, in a calm part, something that is there comes for half
  a minute – a clip of the style world shown or of the library, a picture of the gallery, the camera or the light
  trails if ticked – and then the dream goes on seamlessly out of that picture, without a restart. It makes no
  pictures or clips of its own for this (that is what “✨ Automatic” at the inputs Picture and Video is for).
- **Your hand has priority:** what you change on the Mac, on the phone or by MIDI it leaves alone for 1 minute; an
  input, playlist or typed prompt you chose yourself for 2 minutes. A world, effect, look or way of the light you
  chose stays until the chapter's next change of that control. With “Wander through the worlds by itself” off, the
  autopilot leaves the style world alone; with it on, the autopilot leads the worlds and Dream's own wandering waits.
- **What it steers is tinted:** while the autopilot runs, everything it may change has a subtle blue tone behind it,
  and the card shows 🤖 in its title. Tinted are the dream sliders (transformation, dream share, zoom pull, rotation,
  colour drift, drift), input, prompt, playlist, the effects and, when wild, quality and
  resolution. What you hold yourself right now is neutral, dashed and marked with ✋ while it is yours. Liveliness,
  directness, master, MIDI and output it never touches.
- **Direct interaction with the autopilot:** it uses only the interactions switched on in the movement table and doses
  them by liveliness: calm only painting and light, from medium also touching and content-reacts, wild also impulses.
  Directness stays your own slider.
- **What it is doing** shows in the green chip below the preview, in the card and on the phone (e.g. “🤖 wild ·
  ♪ follows the beat · next scene”).
- The switch survives a restart (for installations). Pause stops the autopilot too.

### Pictures and clips on request

Instead of preparing your own pictures, let Dream make a picture or a short clip (card **“Input & prompt”**, tab
**Picture** or **Video**; on the phone the card “Make picture & clip”):

- It is made from the **dream's prompt**. To show something else, open “a text other than the prompt …” and type it
  there (leave empty = the dream's prompt).
- **✨ Picture:** the same model as the dream computes a single picture from the text: 4 steps, then a finishing pass
  at 1.5× size (square 768×768, 16:9 1344×768 at 512 px). That takes about 3–15 s locally (longer the very first time
  while the model loads). The picture becomes the input “Picture” at once, the dream paints on it.
- **✨ Clip from the dream** (in the clip deck, tab **Video**): first the picture, from it Dream computes 48 pictures in
  which the camera slowly zooms in and turns a little while the dream paints on (each picture stays close to the
  starting picture so nothing blurs). Played forward and backward that gives a seamless loop of about 8 s that runs as
  input “Video”. Measured on the Mac (#361, SD-Turbo, 512 px): about 10 s when nothing else computes, about 15–20 s
  while the dream runs – the clip and the dream take the graphics card in turns, so the dream runs at about half its
  pictures per second for that time. With SDXL-Turbo or 768 px it takes longer. The progress shows how far it is and
  about how long it still takes. The button 🎞 below a picture in the gallery makes a clip from exactly that
  picture. Such a clip is **temporary**: it stands on top of the clip library with ⌛ and is gone after Dream restarts,
  unless you keep it with **💾 Keep** (then it moves into the library folder for good).
- **Gallery:** the last 5 pictures (clips are in the library). Tapping feeds them in again; what is running is marked
  (“running”).
  **💾** saves for good to `~/Pictures/Dream/` (file name with date and prompt), ✓ means: already saved. The gallery
  itself is temporary: it is empty after Dream restarts.
- **🗑 Delete** (on the stage, phone and tablet) takes a picture out of the gallery at once – also those the
  autopilot made; **“↶ Undo”** brings it back within a few seconds, then the file is gone. **🗑 Delete all** below the
  gallery asks once. If the deleted one is the input right now, Dream dreams on from the current picture. Copies saved
  with 💾 in `~/Pictures/Dream/` stay.

### Pictures and clips by themselves (#352)

Dream can also make a new picture or clip on its own, again and again – an endless journey from picture to picture
without a tap:

- **✨ Automatic: new pictures and clips by themselves** – one switch (`auto_make`), below the input, shown with the
  inputs **Picture** and **Video**; Dream Control has it in the card “Make picture & clip”. With the input Picture
  Dream makes new pictures, with Video new clips. No interval to choose: Dream makes them **as fast as it can
  without slowing the dream noticeably** (below). A line under the switch says what it does right now. With another input the switch is greyed and says why
  (“not with Camera”).
- The text is the one **✨ Picture** takes: the dream's prompt as it is painted right now (with the inspirations and the
  autopilot's words, so a playlist or the autopilot changing the scene changes the next picture too), or “a text
  other than the prompt …”. Every picture gets a new seed.
- It is made **in the background**: after each pass the renderer waits three times as long as the pass took, so it
  takes at most a quarter of the graphics card and the dream keeps painting in between (one pass still holds the card
  for its own length, about half a second on the Mac). **After each picture or clip it rests**, at first as long
  as making took. Dream compares the dream's pictures per second while it made one with those before: fell
  they below 90 %, the next rest gets longer (up to twelve times), otherwise shorter (down to half; a picture never
  sooner than 4 s after the last, a clip 30 s). A new one is only made when the last one has been shown. The first
  one is made as soon as you switch it on.
- The new picture or clip **takes over softly** (crossfade), never with a cut. A clip loops until the next one comes.
- **With the zoom pull** and the camera travelling through the picture (#351) **the camera goes from picture to
  picture**: it travels into an interesting spot; when it has arrived there, the next picture comes out of that spot
  and the camera picks its next spot in it. The **zoom pull sets how fast** the pictures change. The next picture is
  a **new one** whenever one is ready; otherwise the camera goes through the pictures of the stack – those not shown
  yet first (the newest first), then the one not shown for the longest time. A new picture the camera does not reach
  within a minute comes anyway. **Without the zoom pull** a new picture takes over softly once the last one was there
  for 15 s (a clip 30 s), and the stack's older pictures are not gone through.
- **The stack:** what Dream makes by itself goes onto a stack of its own, not into the gallery (that keeps what you
  made by hand). The stack holds the **last 5 pictures** and the **last 5 clips**; a new one replaces the oldest, whose
  files are deleted – so nothing fills the disk. The five places below the switch show it (pictures with the input
  Picture, clips with Video), the one on the stage is marked “running”. Tap one to show it; **💾** saves a picture for
  good (~/Pictures/Dream), a clip is kept with 💾 in the library as before. The stack is gone when Dream restarts. Dream
  Control does not show the stack.
- **Large under the mouse:** rest the mouse on a small preview in the panel – a picture of the gallery or of the stack,
  a clip of the stack or of the library – and it is shown large beside it (a clip plays muted, in a loop). It floats
  above the panel, nothing moves, and it goes when the mouse leaves. Only with a mouse, not on a touch screen.
- **Hand and autopilot:** a picture, clip or file you choose by hand is shown like any other: without the zoom pull it
  stays its 15 s (a clip 30 s), with the zoom pull until the camera has arrived in its spot. While the input makes its own pictures the autopilot keeps
  the input – no “back to the dream”, no camera, no pictures of its own – and only changes the scene and the playlist.
  That holds for an input you chose yourself: an input the autopilot went to (its clip, its picture, the camera)
  it always leaves again, and nothing is made by itself for that visit (#365). “Video” without a clip or “Picture”
  without a picture – left over from before a restart or a reload, or after a clip was deleted – never stays with the
  autopilot on: within two seconds it plays a clip of the library (of the shown style world first; only with “Make
  pictures & clips” ticked) or goes back to the dream. An input you chose by hand it leaves alone for its two minutes;
  that you chose it is remembered on this device, so a reload keeps an input with its pictures made by themselves.
  A ✨ Picture by hand meanwhile waits until the one being made is done (“Already computing”).
- “Now running” says “(made by itself)”.

Good to know:
- It is computed where the dream computes (Mac or cloud GPU). The dream stutters a little meanwhile because both
  share the GPU (pictures and clips made by themselves take at most a quarter of it, see above).
- The stage or panel must be open, also when you tap “Make” on the phone.
- Clips need **ffmpeg** on the Mac (`brew install ffmpeg`); if it is missing, Dream says so in the card.
- It is not a real video model: the movement is a camera ride through the dream.

### Clip library

The **clip library** is the one list of the input **Video**: the scenes of the
[subconscious](#subconscious-scenes-in-the-background) (made in the background while you do not need the Mac,
`dream-subconscious`), **every video you put into the library folder** and the clips made from the dream (✨, temporary until
kept). Clips are never computed from the panel.

**The clip deck** – in the card **“Input & prompt”**, tab **Video** (Dream Control has the same, without 📂): a small
player with the picture, title, list and progress of the clip that runs, **⏮ ⏯ ⏭**, the order (**🔂** one clip in a
loop – the default –, **🔁** all of the list in turn, **🔀** by chance – tap to change), the **speed** (🐢, see below),
**🎞 Library …**, **✨ Clip from the dream** and **☾** back into the dream.
Everything works straight from this small player, without the window: with nothing running **▶** plays from the
library (the list played last, its first clip, with 🔀 one by chance), the **list below it** holds every clip by its
lists (all, ⭐ favourites, your collections) and a pick plays it, **✨ Clip from the dream** shows right here how far
the clip is (no second one meanwhile), and **💾** keeps the clip just made for good (greyed while none runs).

**🎞 Library …** opens the library as a window over the panel (a tap outside it or **Esc** closes it):

- **Search** (title and the scene's text) and a **list** with a small picture per clip; the picture moves only while
  the pointer is on its row. The running clip is marked ▶. **Tap a row** and the clip plays into the dream.
- **Collections** on the left: **All clips**, **⭐ Favourites** and your own (name + **＋** makes one, **×** deletes it –
  the clips stay). **＋** on a row puts the clip into collections (a clip can be in several), shows it in the Finder
  (this Mac only) or deletes it (asks once). **⭐** marks a favourite. A clip plays **in the list it was started from**.
- **Many clips at once into a collection:** every row has a **box** to tick, the box **All** over the list ticks every
  clip shown (with a search: its result; also **⌘A**); **⌘-click** and **⇧-click** (a range) work too, and on a tablet a
  **long press** starts the selection. With clips ticked the bar over the list offers **＋ Into a collection …**; or
  **drag** one clip or the ticked ones onto a collection on the left (it lights up). An **empty collection** offers
  **＋ Choose clips**: all clips with their boxes, a tap ticks, **＋ Add** puts them in. **Esc** clears the selection;
  a plain click still plays. The ＋ menu of a row closes with a click beside it, with Esc and after a choice.
- In a collection of your own the bar also offers **− Out of the collection**: the ticked clips leave only that
  collection (they stay in the library), with **↶ Undo** for a few seconds.
- **▶ Play** in the window's head (and ▶ beside a collection on the left, on hover) plays the whole list in turn: the
  first clip – by chance with 🔀 – and 🔂 becomes 🔁; a single clip tapped still plays in a loop (🔂 is the default).
  A long collection name shows in full on hover.
- Clips made from the dream stand on top with **⌛**; **💾 Keep** moves them into the library for good.
- **The transport** at the bottom: **⏮ / ⏭** previous / next clip of the list, **±2 s**, **⏯**, the **position**
  (fine with the mouse; while you hold it the video stands still), the order, the **speed** and **Crossfade** (0–6 s,
  default 3 s).
- **The speed** (🐢, also in the small player, for every video of the input) is one slider without steps, made for
  slow motion: far left the picture stands still, towards it the slider gets finer and finer (0.05–0.2× are easy to
  hit), **1×** sits at the mark at four fifths (it snaps there; a double click goes back to it), the last fifth runs up
  to 2×. Below about 0.06× – slower than a browser plays a video – Dream moves the video on picture by picture
  itself.
- **No hard cut:** a clip, the change from clip to clip (also at its end) and **☾** back into the dream are
  crossfaded live over the crossfade time – the last picture lies over the new source and fades out, the AI dreams on
  over it. Scenes of the subconscious therefore begin and end calmly; they no longer form out of the element nor dissolve into it.
- **📂 Folder** (this Mac) opens the library folder in the Finder: **every video put there** (`.mp4`, `.m4v`, `.mov`,
  `.webm`) is in the list – the title is the file name (rename it in the Finder), the picture and the length Dream
  makes itself (ffmpeg; kept in `~/.local/state/dream/library-thumbs/`). A video plays in the browser only in a format
  Chrome plays (H.264 or VP9; HEVC `.mov` may not).
- **Autopilot:** at most once per chapter it plays a clip of the style world shown for about half a minute (the
  subconscious's clips know theirs), favourites three times as often; without one, any clip of the library. While two
  worlds crossfade, it takes the world the picture is nearer to.
- **Files:** `~/Pictures/Dream/Library/` (the save folder, `DREAM_SAVE_DIR`). A clip may have two files of the same
  name beside it: `.jpg` (its picture) and `.json` (title, prompt, world, the acts of a scene, model, licence, date).
  Favourites and collections are kept by file name in `~/.config/dream/library.json`. No DXV: Resolume's Alley
  converts when needed.
- **Clips of earlier tests, once:** `uv run python library.py gather FOLDER …` lists every video under the folders
  that the library does not hold yet (by content, so nothing comes twice); with `--move` it moves them in (with a
  `.jpg`/`.json` of the same name). Run it again: nothing more to move.
- **Guests** (Dream Remote) see nothing of the library and never hear what the deck plays.
- **Settings** (they survive a restart): `clip_fade` (crossfade, s), `clip_speed` (0 = still … 2; a MIDI target, so a knob of the knob box or a MIDI controller can turn it, and pressing the knob brings it back to 1×),
  `clip_order` (`one` – the default –, `all`, `shuffle`).

`uv run python scripts/measure_motion.py` measures the video model of the subconscious (Wan 2.2 TI2V-5B) on your Mac
(Dream not running; `--quick` first; `--download` only downloads it, 34 GB); its numbers and clip go to
`~/.local/state/dream/measure/`. Needs **ffmpeg** (`brew install ffmpeg`). `uv run python scripts/measure_still.py
--model zimage` (or `--model sdxl`) measures one start picture the same way (see [Tests](#tests)).

### Subconscious (scenes in the background)

While you do not need the Mac, it dreams **scenes of 1–20 s** (the dream interpreter chooses, below) for the clip library – not loops but little stories:
a start picture in a style world (its element – smoke, northern lights, ink, plankton … – in the air) and **one dream
action** that **begins and ends calmly** (#329: Dream crossfades into a clip and out of it live, so a scene no longer
forms out of the element nor dissolves into it). It is made by a background service with a queue of its own, outside
Dream, steered with the command `dream-subconscious` (also by Claude in a project thread, e.g. over Remote Control) and from a
a star ✺ in the **menu bar**. Quality before speed: one scene takes about **1–1.5 hours** on a 32 GB Mac.

The name is the idea: these are the dreams of Dream's **subconscious** – what it dreams by itself, from your archetypes,
influences and memories, meant to be read the way a dream interpreter reads dreams. It was called “dream workshop”
before; `dream-dreams` still works and passes everything on to `dream-subconscious`. The first start after the update
moves the queue and your archetypes and influences from the folders `dreams/` to `subconscious/` (state and config
folder), and `dream-subconscious install` replaces the old background service and menu bar (`local.dream.dreams…`) by
the new ones (`local.dream.subconscious…`) – while a scene is being made, nothing is moved: stop it first
(`dream-dreams uninstall` with the old version).

**A scene, step by step** (each kept the moment it is done):

1. **Photo** (only with a photo, see below): the start picture **re-creates the photo** (`plan --memory close`, the
   default): Claude describes the photo in detail (composition, objects, clothing, colours, light, expressions – never
   a name), and SDXL paints that description anew in the dream's look along the photo's outlines (canny ControlNet at
   0.8). No pixel of the photo is painted over, so the photo itself never shows – only its faithful re-creation. A
   photographic look (film, smoke) would leave it almost unchanged, so such a scene is painted in
   the look *painted* instead. `plan --memory dream` brings back the earlier way: the video model takes the photo as its first frame and lets
   it become a dream (25 frames, about 10 minutes); a late, already changed frame is what the start picture grows from.
2. **Start picture:** SDXL 1.0 + refiner, film look, 35 steps (about 75 s). With an archetype: its reference pictures
   through the IP-Adapter, mixed with new weights in every scene and weaker than a copy – the figure is recognisable,
   but never the same picture twice. From a memory: painted over the memory's frame (img2img at 0.75), so the photo
   never appears in the clip as it was.
3. **Action:** 5 s in one go (Wan 2.2 TI2V-5B, 121 frames, about 65 minutes – the most a 32 GB Mac makes at once).
4. **Climax** (optional): 2.5 s more from the action's last frame.
5. **Calm at both ends:** the action is told to open quietly, almost still, and the last act to slow down and come
   to rest at the end; every act names the style world's colours, so a climax keeps the palette.

   A figure with a face moves calmly in action and climax (slow gestures, no fast turns: the video model warps a face
   in fast motion into a mask), and the place and main motif of a scene stand in the start picture already – the video
   model hardly adds them later.
6. **Joined forward only** (action + climax) into a clip of the library: `.mp4` (24 fps, plays once, no loop), `.jpg`
   (the start picture), `.json` (the acts' prompts, world, element, archetype, licences). It is played, put into
   collections, shown in the Finder and deleted like every clip (rolled anew only in the subconscious). Scenes queued
   before #329 keep their prompts for dissolving and forming, but these acts are no longer made.

**Never lost:** the video model keeps its state **after every step** (about 2 minutes). A stop, a crash or a restart of
the Mac costs at most the step under way; a finished act is never made again.

**When it works:** only on **mains power** (on battery nothing runs), only while **Dream does not run**, and only while
you are **idle** (5 minutes without keyboard or mouse) **or the night window** is open. You come back to the Mac → the
job is **frozen at once** (it keeps its memory and goes on the moment you leave again). Frozen longer than 10 minutes,
too little free memory, **Dream starts** (`dream.sh` asks the subconscious to give way first – before Dream loads a model),
or the battery → it **stops** (the memory is free at once, every finished step is kept). It starts only with 18 GB of
free memory. While a scene is made the Mac does not fall asleep (the display may).

**Set up once** (in Dream's folder):

```bash
./dream-subconscious install                 # the service and the menu bar, started with every login
./dream-subconscious plan --night 01:00-07:00 --idle 5
```

The first scene downloads SDXL 1.0 and its refiner (about 13 GB), the IP-Adapter (3 GB, with an archetype) and – if
not there yet – Wan 2.2 (34 GB). `./dream-subconscious uninstall` removes the service and the menu bar;
the queue and the scenes under way stay. Log: `~/Library/Logs/dream-subconscious.log`.

**Filling the queue:**

```bash
./dream-subconscious add "a diver without a face walks through a flooded office" --world deepsea
./dream-subconscious add "a lighthouse breathes slowly" --world aurora --climax "its light turns into moths"
./dream-subconscious add --world ink --archetype lantern-keeper --influence 2 --write     # Claude interprets (below)
./dream-subconscious worlds                  # the style worlds and their elements
./dream-subconscious list | status | plan    # --json for scripts and Claude
./dream-subconscious move <id> 1 | remove <id> | retry <id>
./dream-subconscious start | pause | stop | resume
```

Without `--write` the acts are written by a simple rule from the story, the world's element and the archetype; with
`--write` Claude (section [Claude](#claude): your sign-in, budget and ledger) writes the start picture, the action, an
optional climax and the dissolving – surreal, never kitsch. `--start`, `--action`, `--climax`, `--dissolve` and
`--emerge` set a prompt as given. `plan` lists the waiting scenes with their estimated time and how many fit into one
night window (the estimate learns your Mac's pace).

**Archetypes and influences** (your own, kept in `~/.config/dream/subconscious/`, never in the repository):

```bash
./dream-subconscious archetype add "Lantern keeper" --about "an old keeper whose coat is sewn from maps" --picture a.jpg --picture b.jpg
./dream-subconscious archetype picture "Lantern keeper" --picture c.jpg     # one more reference picture (at most 12)
./dream-subconscious archetype list | clear "Lantern keeper" | remove "Lantern keeper"
./dream-subconscious influence add "the night train I took as a child" --kind scene     # read as a dream would
./dream-subconscious influence add "that summer" --picture beach.jpg --kind feeling     # a photo as a memory
./dream-subconscious influence list | remove 2
./dream-subconscious add --world deepsea --influence 3 --write          # Claude dreams from the memory
```

An archetype without a picture gets one: its first scene paints a portrait first and keeps it as the reference for
every later scene. Give several pictures of the same figure: every scene mixes them anew (each with a weight of its
own, the IP-Adapter at 0.2 – stronger, the figure paints over the scene), so the figure is recognisable but looks a
little different every time. **Crop the pictures to the figure** (little background): what is around it would come into
every scene too. A long start prompt is read whole (SDXL gets it in pieces of 77 tokens, nothing is cut off).

An **influence** is a text – a **feeling** (it sets mood and light), a **scene** (place and symbols) or a **dynamic**
(how things move) – and may bring a **photo**. A photo works like a memory, not like a picture to copy: with `--write`
Claude looks at it (sent small, 768 px, through your sign-in) and writes the acts from its mood, symbols, colours and
motion together with your text – never describing it as it is, never naming a person or a place; without Claude the
rule writes from your text. The scene then begins with the **memory** step above. Photos are copied into
`~/.config/dream/subconscious/influences/` (at most 1536 px, re-encoded without EXIF – no place, time or camera; only you can
read them); `influence remove` deletes the copy. They never go into the repository, a log or the clip's description.
**From a project thread:** upload the photos in your pinned thread and ask Claude to give them to the subconscious – Claude
puts them on the Mac through the thread's access to it and calls `dream-subconscious influence add … --picture` there, then
deletes the file it put there (the subconscious keeps its own copy). The upload itself stays in the thread.

**Menu bar:** a star ✺ whose title tells the state at a glance: **✺ 42 %** in colour while it computes, **✺ ❄** frozen, **✺ ⏳** with a short reason while it waits (memory, Dream, battery, user active), **✺ ⏸** paused, **✺ ■** stopped, a grey **✺** alone when there is nothing to do (not a moon: macOS shows one for Focus). At the Mac you mostly see it frozen, so the menu's first line tells what was done **since you last looked** (e.g. *Since 11:40: 18 min computed, +2 steps · last 12:21*; it counts from when you close the menu), and every finished clip is a **macOS notification** with its title. The menu shows the status, the scene under way, its
part and step, the progress and the time left, and **▶ Start now** (works even while you are at the Mac, until the
queue is empty), **⏸ Pause** (frozen, the memory stays taken), **■ Stop** (the memory is free, every step is kept),
**↺ Automatic** and *Open the library*. What you chose shows at once (✺ ■ stopped, ✺ ⏸ paused, ▶ started), also while the service still finishes a step.

**Limits:** about 3 scenes per night on a 32 GB Mac. The Mac must not go to sleep before you have been idle for the
set minutes (System Settings → Displays/Energy: let the display sleep, not the Mac, on the power adapter) – once a scene
runs it keeps the Mac awake itself. Scenes are made on this Mac unless you send them to RunPod (below). With `plan --memory dream` the memory step needs Wan 2.2 like the acts and adds about 10 minutes to a scene.

#### The dream interpreter (looks, figures, finish)

Since #331 a new scene is planned by the **dream interpreter** (`interpreter.py`) before it is queued: what it
**means** (one idea per clip, never a list of things), its **look**, its **length** and its **acts**, which archetypes
appear and how openly their **signs** show. With `--write` Claude plans it (the dream-work: condense, shift, turn
into symbols); without, a simple rule does. `list` and `add` show the length, the look and the estimated computing time.

```bash
./dream-subconscious add "the keeper folds the night into a paper boat" --world ink --archetype lantern-keeper --write
./dream-subconscious add "two travellers meet at a burning gate" --archetype lantern-keeper --archetype paper-diver \
    --look woodcut --secs 10 --variants 4 --write
./dream-subconscious style add golden --picture golden-geometry.png     # a style picture: the look, never the content
./dream-subconscious add "a temple breathes" --style golden --write
```

- **Looks:** `ink`, `charcoal`, `woodcut`, `etching`, `goldline`, `gouache`, `screenprint`, `smoke`, `painted`, `film`.
  The interpreter chooses one per clip (never fully photographic); `--look` sets it. A look may change at an act's
  boundary (the next act starts from the last frame redrawn in the new look, edges kept by a ControlNet).
- **Style LoRAs (#338):** words alone give SDXL only so many image languages, so a dream may also paint with one small
  style model (a LoRA) – at most one per dream, chosen by the interpreter together with its strength (0.3–1.2), never
  one of the last four dreams' (the rule takes one in about a third of its dreams). `./dream-subconscious loras` lists
  them; `add … --lora woodblock` sets one, `--lora none` forbids it. The curated set (`styleloras.STYLE_LORAS`):
  `pointillist` (pointillist dots), `haunted` (eerie clean line work), `blockprint` (inked block print with a few
  colours), `woodblock` (old Japanese wood block print), `melt` (soft surrealist illustration, melting forms),
  `lightwash` (luminous impressionist watercolour), `paranormal` (richly coloured uncanny illustration), `embroidery`
  (stitched in thread) and `chineseink` (Chinese ink and wash). Each is downloaded once into the Hugging Face cache on
  first use (12–460 MB each; nothing of it in this repository). The LoRA paints the start picture and every new picture
  of an act (a cut's or crossfade's picture, a look change, a journey's goal) on the SDXL base model (not the refiner);
  its trigger words are added to the prompt. The realistic first picture of a dream with faces is painted without it;
  each face's own pass with only a third of its strength (`styleloras.FACE_SHARE`), so the person stays recognisable.
  An archetype's own LoRA (`lora.safetensors` in its folder) works beside it as before. **Your own:** put
  `.safetensors` LoRAs for SDXL 1.0 into `~/.config/dream/subconscious/loras/` (private, never in this repository);
  they are offered as `own-<name>`, and a `<name>.json` beside one may give `{"trigger": "…", "strength": 0.8,
  "looks": "a few words for the interpreter"}`. On RunPod a pod downloads the curated ones itself; your own go along
  with the scenes that use them. Without network (or with an own LoRA removed) a picture is painted without the LoRA,
  and so is one whose LoRA cannot be loaded (logged as `style LoRA … cannot be loaded – painted without`; its trigger
  words are left out too) – a style never costs a scene. LoRAs saved with mixed key names (kohya's prefix with the old
  `_lora.down.weight` suffix, such as `melt`) are renamed before loading (`styleloras.kohya_names`).
  How strongly each one shows with the dream's looks has not been measured on the Mac yet (`add … --lora <key>` to
  try one; the default strengths are first guesses).
- **A style LoRA of your own (#342):** from 10–40 pictures – your own, or drawn from a film – a LoRA of your own is
  trained on RunPod and from then on chosen like the curated ones (`own-<name>`). The steps:
  1. `./dream-subconscious lora new NAME --film film.mp4 [--from 0:12:00 --to 0:18:30] [--count 30]` reads the film (or
     one scene of it) with ffmpeg: a picture every few seconds and the first after every cut. Black pictures, fades,
     blurred ones (far less sharp than the film's middle), pictures with subtitles burnt in and too small ones (below
     about one megapixel) are left out, doubles of a shot too; the black bars and a channel's logo in a corner are cut
     off; of the rest the most different `--count` (20–40) are chosen, and 15 more as spares. `lora add NAME p1.jpg …`
     adds pictures of your own instead (copied without EXIF).
  2. `lora review NAME` opens the pictures on a page of this Mac (127.0.0.1, a key of its own): click a picture to take
     it out or a spare in, correct a caption, give a few words on the image language; "Done" saves.
  3. `lora caption NAME` has Claude write what each picture shows (small pictures only; never the style, a film or a
     person's name). Where Claude gives none – no Claude, a refusal, an empty line – a picture model in Ollama on this
     Mac describes that picture (`qwen3-vl:8b`, another with `DREAM_CAPTION_MODEL`; `ollama pull qwen3-vl:8b` once,
     about 6 GB, slower: seconds a picture); `--local` asks only it, and no picture leaves the Mac. Every caption begins with the set's trigger words (`NAME_style`, or `--trigger` at `new`).
  4. `lora plan NAME` names pictures, steps (80 a picture, 1000–2500), minutes and dollars and the cap to name (an
     estimate: about 30 min and 0.5 $ on an RTX 4090/5090, not measured yet). `lora train NAME --cap USD --ok` starts it
     only after your yes: a pod of its own ("dream-lora", Europe), its line checked, Dream's code and only the chosen
     pictures with their captions sent, SDXL downloaded there, trained (`lorafit.py`: LoRA rank 16 on the UNet's
     attention, bfloat16), the LoRA fetched, the pod deleted – also at the cap (the training then stops and keeps what
     it learnt), on `lora stop` and on any error. `lora status` shows the step and the dollars.
  5. The LoRA lands in `~/.config/dream/subconscious/loras/NAME.safetensors` with its `.json` (trigger, strength 0.8,
     the words on its image language) – the interpreter may choose it from the next dream on. `lora try NAME [--looks
     ink,woodcut]` paints sample pictures on this Mac (one per look, the first also without the LoRA) into the set's
     `try/`. `lora list`, `lora remove NAME` (the set; a trained LoRA stays).
  Sets live in `~/.config/dream/subconscious/lora-sets/` – private, never in this repository; the film itself is never
  kept. A style taken from someone else's film is for private use only.
- **Length and rhythm:** acts of 0.5, 1, 1.5, 2.5, 3.5, 5 or 8 s (a video-model act at most 5 s; 8 s only for a held
  camera move or a journey), at most 4 acts and 20 s (`--secs`). The interpreter gives each dream a rhythm of its own –
  never all acts the same length. An act after the first begins in one of three ways: **flow** (on from the last frame),
  **hard cut** or **crossfade** (0.75 s) to a new picture of its own (painted like a start picture; part `shot-actN`).
  About 13 minutes of computing per second of video on a 32 GB Mac.
- **Figures:** up to two archetypes per scene (`--archetype` twice). Two figures stand left and right; each one's
  reference pictures act only on its own half (masked IP-Adapters), so **faces never mix**.
- **Signs:** `archetype add … --signs "a lantern that burns blue"` – the interpreter shows them openly,
  as a hint or not at all; their colours follow the world.
- **Faces:** `archetype face <name> --picture p.jpg [--box x0,y0,x1,y1]` keeps a face crop (512 px, no EXIF);
  `archetype faces <name>` lets Claude find the faces in the reference pictures. A scene with faces is painted
  **realistic first, then restyled** into its look, and every face gets a pass of its own with **only that person's
  crops** (IP-Adapter Plus Face, strength 0.55 – `DREAM_FACE_STRENGTH`). Now and then (about one dream of the day in
  four) the interpreter brings a known archetype with face crops even when no impression names it; then its face is
  large, turned to the viewer and clearly lit, and with several acts a short first act is a calm camera move, so the
  face is seen once before the video model moves it.
- **Your own rules:** `./dream-subconscious rules set --file my-rules.md` (or from stdin) keeps rules of your own for
  the interpreter in the config folder (`subconscious/rules.md`, 0600, never in this repository); Claude reads them
  after its general rules whenever it plans a dream, reads the impressions or picks a start picture.
  `rules show`, `rules clear`.
- **Impressions weigh most:** a dream of the day is told the impressions as given, their motifs are its main symbols
  (large in the start picture, at least one in every act); the dream memory only adds a little.
- **Start pictures to choose from:** `--variants` (default 4, `plan --variants 1–8`) start pictures are painted;
  Claude picks the one that tells the idea best and rejects mixed faces (the features of one figure on another's face …) – if none
  fits, one more round. Without Claude the first is taken.
- **The symbols stay recognisable:** the world's element and colours are only the air of a picture – the dream's main
  symbols (a key, a clock, a river …) are always clearly what they are, also in an abstract world (fractal, geometry,
  yantra: their pattern only faintly in the background) or a strongly stylised look. Claude rejects a start picture in
  which a main symbol is missing or lost in a pattern or a swirl of colour – with symbols it looks at a single
  variant too, and paints one more round if needed.
- **Fresh images:** when the service picks the world itself, it takes one the last four dreams (made or waiting) did not
  have, so the worlds take turns. The world's element is never one of the dream's symbols, and Claude is told the last
  dreams' symbols: they come back only when the impressions or a playing archetype's signs ask for them.
- **Many looks, own colours, a varied finish (#337):** the interpreter chooses among about 30 looks (ink, woodcut,
  risograph, watercolour, cyanotype, stained glass, woodblock print, art nouveau, expressionist and surrealist painting,
  pastel, collage, scratchboard, fresco, pointillism, fauvism, lithograph, illuminated manuscript, chalk, shadow play,
  tapestry, infrared film …) and a palette of its own (`interpreter.PALETTES`: ember, ice, acid, dawn, crimson, noir,
  sea glass, ultraviolet, desert …) or the world's colours – never the look or palette of the last four dreams. The
  finish (`finish.py`) colours a clip with the dream's palette, its strength, grain and vignette varied per clip
  (`interpreter.vary_grade`); about one clip in four keeps its own colours with no tint at all.
- **Clear, absurd, not always the same figures:** the interpreter keeps the symbolism clear and the imagery absurd –
  sometimes direct (the thing itself in an impossible situation) instead of veiled. Archetypes play only when an
  impression names them or your note says they mattered, never by default; other people, animals and events come
  without one. Every act's prompt names its main symbol and what happens to it, and the dream's symbols are added to
  each act the video model makes, so the meaning stays readable in the pictures.
- **Two painters (#339):** a dream's new pictures – its start picture variants, the picture a hard cut or a crossfade
  begins on, a journey's goal – are painted by **SDXL 1.0 + refiner** (painterly, soft, 35 steps, about 75 s) or by
  **Z-Image-Turbo** (Tongyi-MAI, 6B, Apache 2.0: crisp, detailed and literal, 9 steps without guidance; about 60 s
  estimated – not measured on the Mac yet, see [Tests](#tests)). The interpreter chooses per dream (`model` in the plan,
  `add --model sdxl|zimage` sets it) and alternates: Claude is told which model the last two dreams had; the rule takes
  Z-Image about every second dream, seldom twice in a row. **Faces stay SDXL's:** a dream with archetypes, or with a
  style picture, is always painted by SDXL – an archetype's face crops and a style picture reach a picture only through
  SDXL's IP-Adapters (Z-Image has none), and painting a stranger with Z-Image and only then putting the face in with the
  face pass would hang on Claude finding every face, and on 0.55 strength turning a stranger into the person. A photo
  re-created closely, a memory's frame, a dream going on from an earlier one and a look change at an act's boundary
  stay SDXL too (they paint along outlines or over a picture – canny ControlNet or img2img, both SDXL here).
  Z-Image is loaded only for its picture and let go at once – its text encoder (about 8 GB) reads the prompt and goes
  before its transformer (about 12 GB in bfloat16) paints, so a 32 GB Mac never holds it beside SDXL or Wan 2.2.
  **SDXL steps in** whenever Z-Image cannot paint: diffusers without `ZImagePipeline`, less free memory than 16 GB, a
  failed download or load – the worker's log says so (“Z-Image-Turbo cannot paint (…) – SDXL paints instead”), the
  rest of the scene is painted by SDXL and the dream never fails because of it. `plan --zimage off` switches Z-Image
  off (only SDXL paints, also for dreams planned before), `plan --zimage on` back on (the default). The first Z-Image
  picture downloads it, about 33 GB (`hf download Tongyi-MAI/Z-Image-Turbo` beforehand, if you like). The clip's
  `.json` names `model` and the licence of what painted it.
- **Finish:** every clip gets the world's colour grade (a 3D LUT), grain and a vignette, and in-between frames for a
  slow motion (`plan --tween 1–4`, default 2: 48 fps). The in-between frames come from **RIFE** – install it once
  with `./dream-subconscious rife` (rife-ncnn-vulkan, about 440 MB, into the state folder); without it ffmpeg's
  `minterpolate` makes them. All of it in the subconscious, never live.

- **Ways (#335):** each act is made in one of three ways, chosen per act by the interpreter – mixed in one dream:
  - **Motion** (video model, Wan 2.2): action, figures that act, things that grow – about 13 min per second of video.
  - **Camera move** (no model): a calm move over the picture – `in`, `out` (only the first act, it begins inside the
    start picture), `left`, `right`, `up`, `down`, `drift` (in, a little aside, slowly turning) – easing in and out.
    For wide, quiet pictures; a few seconds of computing. Into the start picture (1344 × 768) it goes up to 1.35×,
    into an act's last frame only 1.18× (that is smaller).
    A dream is mostly moving pictures: camera moves take at most a third of it and never a whole dream
    (`interpreter.lively` turns the longest into video), a flash of 0.5–1.5 s is a camera move, and a video act is at
    least 2.5 s – shorter it hardly moves; a short act is told to move clearly from its first frame, only an act of
    3.5 s or more begins or ends calmly.
  - **Dream journey** (SDXL-Turbo, Dream's own morph, without hurry): the picture dreams itself on into the act's
    motif – a key picture every 3 frames while the prompt and the start noise wander there, the camera a little
    closer each time; the frames between are blended. About 2–3 s per key picture (estimated, 40 for a 5 s act) plus
    its goal. It changes into a new look by itself. Its **goal** – the act's motif with the dream's symbols – is
    painted once by SDXL like a start picture, clear and recognisable; every key picture is painted from the start and
    the goal blended as far as the journey has come – never from the key before (a picture painted on itself key after
    key collapses into the same pattern of cells) – and the last key is the goal itself. A journey is **only a
    passage between two acts**: never a dream's end (it ends in motion coming to rest or a held camera picture) and
    never in a dream with archetypes (it changes faces).

  Without Claude the rule mixes them (with figures: motion; a journey only between acts). `--way
  motion|camera|journey` sets every act's way (where it is allowed). `add` shows them, e.g. *Acts: 5 s camera move
  outwards · 2.5 s video motion · 2.5 s dream journey*. Every act has the video model's size (960 × 544) and begins on the
  last frame of the one before, so they join without a jump; a journey keeps every key picture (a stop loses at most
  one). The clip's `.json` names its `ways`; its licence names Wan 2.2 only when it moved, SDXL-Turbo when it
  journeyed. A journey downloads SDXL-Turbo (about 7 GB) once; a dream without motion needs no Wan 2.2. A scene
  `--where runpod` without a motion act is made on this Mac whole – only the video model is worth a pod; on a pod a
  journey downloads SDXL-Turbo there too.

Calm at both ends stays: the first act opens almost still, the last one comes to rest (Dream crossfades into the
clip). Scenes queued before #331 are made as before. A LoRA per archetype (`lora.safetensors` in its folder) is
loaded when a scene has exactly one figure; training one is not part of Dream.

#### Impressions and the dream memory

Since #332 the subconscious works like one: over the day you give **impressions** – ideas, scenes, feelings, photos –
usually to Claude in a project thread you keep for it (pinned), which puts them on this Mac with `dream-subconscious
impression add`. Each one is **kept at once, as given**. Before the next dream is planned, all impressions since the
last one are **read together** with the means of the dream-work – condensation (two things become one), displacement
(what matters hides in a side detail), symbolisation (a thought becomes a picture), dramatisation (a feeling becomes
an action); no impression appears literally, but **every impression stays recognisable**: each carries at least one
concrete, visible motif into the dream (the thing itself; for a photo its main subject), and these motifs become the
dream's symbols – checked in every start picture. The reading is kept **beside** the impressions, never instead.

```bash
./dream-subconscious impression add "a heron stood on the tram rails" --kind scene
./dream-subconscious impression add "that light" --picture photo.jpg      # copied without EXIF, as a memory
./dream-subconscious impression list [--all] | remove <id>
./dream-subconscious interpret                 # read the waiting impressions now (else: at the next add --write)
./dream-subconscious add --write               # no story: the day's impressions and the dream memory
./dream-subconscious dream                     # the same (the service calls `dream --auto` by itself, #334)
```

- **Archetypes** play when an impression names or describes them, or when the memory says they mattered lately –
  never out of duty; many dreams have no figure at all. New archetypes as before (`archetype add … --signs …`).
- **Going on:** sometimes a dream continues an earlier one – it starts at that dream's **last picture** (kept for every
  dream), painted anew in its own look, and tells the story on (itself at most 20 s). The interpreter decides; the
  memory notes which dream goes on from which.
- **The dream memory:** every finished dream leaves an entry – story, figures, symbols, feeling, look, and where it
  came from (impressions, archetypes, earlier dreams). **What mattered** you tell Claude in the thread in your own words;
  Claude keeps it as a note (what a motif means and why – no score): `diary note <id> "…" [--motif …] [--fades]`.
  What mattered may **return** in later dreams, transformed, never copied; what nobody spoke of **fades** (half as
  present every 10 days, out of the interpreter's sight below a fifth – it stays in the diary).
- **It plans by itself (#334):** once the oldest waiting impression is **6 hours** old, the queue on this Mac is
  empty and the subconscious would be allowed to compute (mains power, Dream not running, idle or night window, not
  paused or stopped), it plans a dream from all waiting impressions and the memory – exactly as `add --write` – and
  queues it. What comes in during those hours goes into the same dream. While it plans, the menu bar says so (✺ ⏳
  planning). If planning fails (Claude unreachable, budget used up), it tries again an hour later; without Claude the
  rule plans. `plan --gather <hours>` sets the gathering time (0 = at once), `plan --auto-dream off` switches it off.
  Claude costs go to Dream's budget and ledger (purpose "subconscious"; up to three questions per dream: reading, plan,
  choice of the start picture – estimated a few cents per dream, not measured yet).
- **The diary:**

  ```bash
  ./dream-subconscious diary list | show <id> | why <id>     # why: what the dream grew from
  ./dream-subconscious diary significant                     # what counts as meaningful now
  ./dream-subconscious diary news [--json] | told [<id>]     # dreams not yet shown in the thread
  ./dream-subconscious diary forget <id> | clear --yes       # the impressions stay: remove them one by one
  ```

Everything of it is yours and private: `~/.config/dream/subconscious/diary/` (0600), never in the repository, a log or a
clip's description; a photo is never in the diary (only the mark that an impression had one). A scene made on RunPod is
remembered on the Mac when it comes back (its last picture is not kept, so no dream goes on from it).

#### On RunPod (scenes in the cloud)

Scenes can be made on a rented GPU instead – steered only from the command line (and by Claude in a project thread),
never from Dream's pages. A scene added with `--where runpod` (or moved with `place <id> runpod`) is left alone by the
Mac's service and waits for a RunPod run:

```bash
./dream-subconscious add "a lighthouse breathes slowly" --world aurora --where runpod
./dream-subconscious place <id> runpod | mac
./dream-subconscious cloud plan [--model ti2v-5b|a14b] [--cap 5]     # count, hours, dollars, cap – nothing starts
./dream-subconscious cloud run --model ti2v-5b --cap 5 --ok          # starts the pod, works in the background
./dream-subconscious cloud status | stop
./dream-subconscious cloud check --ok [--pods 3] [--cap 0.5]                              # only the speed check (#333)
./dream-subconscious cloud volume [create --dc EU-RO-1 --ok | delete --ok]                # the models' volume (#333)
./dream-subconscious cloud auto --min 5 --cap 3 --month 15 --ok | auto off | auto           # the batch order (#333)
```

- **Your OK first:** `cloud run` starts nothing without `--cap` and `--ok`. Claude shows the plan (scenes, hours,
  dollars, cap) and passes `--ok` only after you said yes in words.
- **A pod of its own:** “dream-clips”, in a European data centre (RunPod Secure Cloud, the key from the keychain as for
  `dream-cloud`; `--community` takes RunPod's Community Cloud instead: machines of private providers, more often free
  when the Secure Cloud has no GPU), never the live dream's pod. Without the models' volume (below), Dream's code, Python
  and the models are loaded on every start (about 40 minutes with TI2V-5B, 60 with A14B, counted in the plan – the model
  download is most of it; the pod downloads with your Hugging Face sign-in on the Mac, `hf auth login` or `HF_TOKEN`, if
  there is one: anonymous downloads are throttled) – nothing costs once the pod is gone.
- **Start picture on the Mac, video on the pod** (#333): a scene for RunPod first gets its start picture on this Mac,
  made by the subconscious's service like any scene (only while you do not need the Mac): the memory, the variants,
  Claude's pick and the faces – they need your Claude sign-in, which never leaves the Mac, and they are cheap here. Only
  then does it wait for RunPod (`cloud plan` counts the scenes still waiting for their start picture). The pod gets the
  start picture and makes the rest with the same scene generator (`subconscious.py batch`: the acts, a change of look,
  the finish – in-between frames by ffmpeg, RIFE is the Mac's). Every finished clip is fetched into the Mac's library at
  once and its scene is marked done. A dream painted by Z-Image (#339) also gets the pictures its hard cuts and
  crossfades begin on here; the pod never loads Z-Image (no 33 GB download on paid time – should one picture be
  missing there, SDXL paints it).
- **Your pictures:** only the reference pictures and memories the sent scenes need go to the pod (never your texts of
  influences, nothing else of the config folder) and they vanish with it.
- **Gone at the end:** the pod is deleted when the batch is done, three minutes before the cap, on `cloud stop` and on
  any error; the run checks that it is gone (if not, `cloud status` says so: delete it in the RunPod console). When
  the next scene would no longer fit under the cap, none starts after the current one. Should the Mac be gone (asleep,
  offline), the pod removes itself at the cap's time (`runpodctl` with the pod's own key); the Mac keeps itself awake
  while a run is under way.
- **Models:** `ti2v-5b` (Wan 2.2 TI2V-5B, as on the Mac) on a 24–48 GB card, `a14b` (Wan 2.2 A14B picture → video, the
  larger model) on an H100 80 GB. Which one is the default is decided by one comparison run, made only with your OK.
- **The cheapest card per scene first** (#333): `ti2v-5b` tries RTX 5090, RTX 4090, A40, RTX A6000, L40S in the order of
  price an hour divided by how fast the card is (rough estimates until real runs; only the clip pod, never the live
  dream). When none is free the run ends without costs; a batch order (below) tries again 20 minutes later. The cap
  holds whatever the card costs, `cloud status` names the card.
- **The speed check** (#333): before a pod downloads anything it fetches a large model file for 15 seconds. Below
  25 MB/s the pod is deleted at once (a few cents) and one other pod is tried; is that one slow too, the run ends
  (“slow”). The first real runs (December 2026) got about 1 MB/s and spent their caps on the download. With a volume
  that holds the model already there is nothing to download and no check. `cloud check --ok` makes only the check:
  a pod on the cheapest free card, its line measured, deleted at once – nothing of yours goes there, a few cents a pod
  (`--pods 3`: three machines one after the other; `--cap`, default 0.5 $, holds all of it).

**The models' volume** (#333, optional, costs every month): a RunPod network volume “dream-models” in one European data
centre keeps Python and the models between runs – filled by the first run (its setup time as without a volume), every
later pod starts in about 8 minutes instead of 40. It costs about 0.07 $ per GB and month even when nothing runs (80 GB
for `ti2v-5b`: about 5.60 $ a month; 200 GB for `a14b`). The pods must then run in the volume's data centre (choose one
with many cards, e.g. `EU-RO-1`; RunPod's Secure Cloud only – `--community` runs without the volume). Your Hugging Face
sign-in, your pictures and the scenes never go onto the volume; they vanish with the pod.

```bash
./dream-subconscious cloud volume                                  # what there is, what it costs, which model it holds
./dream-subconscious cloud volume create --dc EU-RO-1 --ok         # [--size 80] [--model a14b]
./dream-subconscious cloud volume delete --ok                      # nothing costs any more
```

**The batch order** (#333, “RunPod batch”): instead of an OK for every run you give a standing one. Scenes added with
`--where runpod` collect; once at least `--min` of them wait, the subconscious's service on the Mac starts a batch by
itself (the Mac must be on: it fetches the clips; should it go to sleep, the pod deletes itself at the cap's time):

```bash
./dream-subconscious cloud auto --min 5 --cap 3 --month 15 --ok    # from 5 scenes, at most 3 $ a batch, 15 $ a month
./dream-subconscious cloud auto                                    # the order, this month's spending, why it waits
./dream-subconscious cloud auto off                                # RunPod starts only with cloud run again
```

- Nothing starts without the order (`--ok` is your yes in words, Claude passes it only after you said yes).
- **Per batch:** the cap as with `cloud run`. **Per month:** a batch starts only while this month's pods plus the batch's
  cap stay within `--month` (the volume's monthly price comes on top and is shown by `cloud plan`).
- After a run that could not work it waits: no card free 20 minutes, a slow line or an error 3 hours; never while a
  pod could not be deleted (`cloud status` says so).
- `cloud plan` shows the cost per scene and in all, the cap, the volume, and how long the same scenes would take on
  the Mac – the comparison for deciding where they go.

**What a scene costs** (estimates until the first real run – every finished scene teaches the real pace; prices of
RunPod's Secure Cloud as of December 2026: RTX 4090 0.89 $/h, H100 2.89 $/h):

| Model | GPU | per scene (5–7.5 s; measured with the earlier forming and dissolving – an upper bound) | start of a run | start with a filled volume | 10 scenes |
|---|---|---|---|---|---|
| Wan 2.2 TI2V-5B | RTX 4090 | about 9–12 min, 0.13–0.17 $ | about 0.60 $ | about 0.12 $ | about 1.90–2.30 $ |
| Wan 2.2 A14B | H100 80 GB | about 15–19 min, 0.70–0.92 $ | about 2.90 $ | about 0.40 $ | about 10–12 $ |

## Playlists and autostart

- **Playlists:** choose a playlist in the panel or on the phone – the scenes change automatically (interval,
  optionally random), “Next” jumps at once. Every scene change blends the prompt softly from the old to the new one.
  Built in: Psychedelic, Fire, Water, Cosmos, Calm, Nature, City, Myths, Deep sea, Crystal, Retro, Organic, Figures and
  Abstract (8 scenes each), **Mix** (28 scenes across all moods) and three **dream journeys** (see below). A drop in
  the music jumps on too with “Drop → next scene”. A scene may bring its own values along (transformation, drift, zoom,
  colour drift …; the journeys do). **What you set yourself meanwhile stays:** the scenes leave that slider alone until you
  choose another playlist or press “Reset”; the line below the playlist names the sliders you hold.
- **✨ Surprise:** a playlist choice of its own – takes a random scene from all playlists on every change and adds one
  or two random styles (e.g. watercolour, ink, stained glass, neon, Bauhaus).
- **Dream journeys** (“Journey: Ocean”, “Journey: Fire”, “Journey: Cosmos”): a fixed order as an arc – calm start,
  peak, calm end – with long transitions (8–10 s). Each scene brings its own settings (transformation, drift, colour
  drift, music pattern, duration); random does not apply to journeys.
- **Editing:** “✎ Edit” (chosen playlist) or “＋ New” in the panel or on the phone. One scene per line, in English;
  optionally settings after “|”, e.g.
  `glowing glass forest at night | strength=0.6 drift=0.4 hue=6 pattern=Flow secs=40`
  (allowed: strength, drift, hue, zoom, rot, mix, fx = effects like `tunnel+waves` or `off`, fx_amt = effect strength
  0–1, style, style_amt, style_ref, style_ref_amt, pattern = Pulse/Jolt/Jump/Flow, secs = the scene's duration).
  Effect names: kaleido, mandala, mirror, tunnel, waves, feedback, trails, pixel, raster, rgb, glitch, hue. First line
  `# Journey` (optionally `# Journey fade=10`) makes it a dream journey. Saved in `~/.config/dream/playlists.json`
  (never in the repository); a built-in playlist gets your own version this way, “Delete” removes only that again.
  The German keywords of earlier versions (`aus`, `Fluss`, `# Reise`, German playlist names) keep working.
- **✨ AI playlist:** type a keyword (or speak it with 🎙 on the Mac, with the keyboard's microphone on the phone),
  “Make” – the language model (Claude, else the local one: [Words](#words-claude-first-the-local-model-after)) writes 8 scenes, the playlist “AI: …” starts at once. AI
  playlists are **temporary**: they live only in memory, vanish when Dream restarts, and there are at most 5 at a time
  (the oldest goes). **“📌 Keep”** (or “Save” in the editor) makes the chosen one your own, lasting playlist. If neither
  Claude nor the local model answers, Dream says so (Ollama: get the model once with `ollama pull llama3.2:3b`).
- **Autostart:** `./install-autostart.sh --lan --x 1920` starts Dream after every login, keeps the display awake and
  opens the stage fullscreen in a Chrome window of its own on the projector (`--x` = the projector display's left edge
  in macOS). Remove: `install-autostart.sh --remove`.
- All settings survive a restart (`~/.local/state/dream/state.json`). Dream writes the file about a second after the
  last change (while a slider is dragged for long, every 5 seconds) and when it is stopped.

<sub>[↑ Contents](#contents)</sub>

## Output on a projector or second monitor (16:9)

- **Format:** in the panel or on the phone “Format” → **16:9 (projector)** or square. 16:9 computes e.g. 896×512 (at
  512 px) or 1344×768 (at 768 px, cloud). All inputs, zoom, drift, movement and Syphon use the format. 16:9 has about
  1.75× as many pixels: locally somewhat fewer pictures per second, the output blends over softly.
- **Output window:** button **“⧉ Open output”** in the panel (or http://127.0.0.1:7860/output) – shows only the
  picture, without controls and mouse pointer, and does **not** compute itself: it shows exactly what the stage on the
  Mac shows. Drag the window to the projector, **F** (or a click) for fullscreen, a double click ends it. The panel on
  the Mac must stay open for it.
  - **One stage only (#306):** every open panel or stage window would send its pictures. The output shows one: the
    window you clicked into last. If a second one is open (an old tab, a second `--open`), the panel shows
    “⚠ 2 stage windows open – the output shows this one”; the other window says “⚠ The output shows another stage
    window – click here” – a click there takes the output over. Close the window you don't need: each one also
    computes pictures and halves the AI's pace. `dream.sh --open` and `--stage` open no browser window when a stage
    is already open (an old tab connects again by itself after a restart: reload it).
  - **Format:** the output shows the whole picture, letterboxed: a square picture gets black bars left and right in a
    16:9 window, a 16:9 picture fills it. Nothing is cut off; the stage shows the same picture.
- **Output over Wi-Fi (optional):** instead of an HDMI cable from the Mac, a **second device at the projector** can
  show the picture (old notebook, mini PC, Raspberry Pi, Android TV box or Fire TV stick with a browser – Apple TV
  does not work, it has no browser). Start Dream with `./dream.sh --lan`, tap **“📶 Output over Wi-Fi”** in the panel
  under “Output”: its QR code opens large with the link below it – scan it or type the link on the device (the link
  contains the access key, like the phone's QR code; “⧉ Copy link” puts it on the clipboard). Tap the picture once on the device or press F for fullscreen. Next
  to the button it says how many outputs are connected.
  - Data and delay are uncritical (about 1–2 MB/s, a fraction of a second; the blend smooths it).
  - On Wi-Fi drop-outs the picture holds briefly, the page says “Connection to Dream lost – reconnecting …” and goes
    on by itself. Safer for shows: a LAN cable or a router of your own at the projector.
  - “No access” means: the key no longer fits (e.g. a new guest code) – scan the QR code again.
  - The stage (panel) on the Mac must stay open, the Mac must not be locked or asleep.
  - Switch off screen saver and power saving on the receiving device, otherwise the projector goes black at some point.
- **Automatically at start:** `dream.sh --lan --beamer` opens the output window fullscreen (Chrome kiosk) on the
  second display. If the projector is not to the right of a 1920 px wide main display: `--beamer=X` with X = the
  projector's left edge in macOS (System Settings → Displays → Arrange). Without Google Chrome the window opens
  normally; then drag it over by hand. End the kiosk: Cmd+Q.
- **Alternative** without the panel on the Mac: `dream.sh --stage` (or `?stage=1`) on the projector and control it
  from the phone. Do not open both as a stage at the same time – every open stage computes itself, the GPU would run
  twice.

<sub>[↑ Contents](#contents)</sub>

## As a source in Resolume (Syphon)

Switch “Syphon output “Dream” for Resolume” (stage or phone). Then the source **“Python – Dream”** appears in Resolume
under **Sources → Syphon**. Dream sends it at 30 pictures per second and blends softly between the AI pictures – with
“Shapes travel between the pictures” on (#205) it morphs them along the flow field, like the stage –, so it
looks fluid even at 2–5 AI pictures per second. “Movement at once in the picture” and the sharpening (#282) and the depth light (#344) are the
stage's and the output windows' only: Syphon gets the AI pictures unbent. The stage must be open for it (it delivers the pictures). Without
Resolume just leave it off.

<sub>[↑ Contents](#contents)</sub>

## Recording what the audience sees

Panel → card **Output** → **● Record** (or the same button in Dream Control's card “Output”, or a MIDI button – target
“Button: record the output on/off”) records exactly the picture the audience sees: the AI pictures with their morph,
the smoothing, the effects, the touch layers, the zoom pulse, the **master brightness and the blackout**. Nothing of
the panel, and no sign of the recording, is ever in the picture. Press the button again to stop.

- **While it records** the button is red and shows how long the recording runs: **● 02:14**. A recording is at most
  **15 minutes** long; in the last minute the button **blinks** (with “reduce motion” switched on in macOS it turns
  yellow instead), then the recording **stops by itself**. A longer show is recorded in several takes.
- **Afterwards** the card says “Saved: dream-rec-20261126-221530.mp4 (412 MB, 08:03)” – or “Stopped by itself after
  15 minutes – saved: …” – with **Show in Finder** (only on the Mac). The file is in Dream's save folder
  (`DREAM_SAVE_DIR`, default `~/Pictures/Dream`), named with date and time.
- **Picture:** MP4 with H.264 where the browser can (Chrome on the Mac: yes, encoded by the Mac's media engine),
  otherwise WebM (VP9/VP8). 30 frames per second, the picture's shape as large as fits **1920 × 1080** (square:
  1080 × 1080; WebM, which the processor encodes, at most 1280 × 720), about **8 Mbit/s** at 1080p. The recording is as
  sharp as the picture on the stage – a 512 px AI picture is laid out at that size, not made finer.
- **Sound:** when Dream listens to music (microphone or music file, card “Music”) its sound comes along – no second
  permission prompt; otherwise the video is silent. There is nothing to set.
- **Safe against crashes:** the stage hands the video to Dream about once a second and Dream writes it to the file at
  once. A closed tab, a crashed browser or a lost connection loses at most the last second or two; what is there plays
  (after 15 s without news Dream closes the file and the card says “The stage went away …”). A cleanly stopped file is
  tidied once by ffmpeg (no new encoding: duration and index for every player).
- **Disk:** Dream does not start with less than about 1.3 GB free and stops by itself before the disk is full; the
  card says so only when it happens.
- **Who:** the panel on this Mac and Dream Control start and stop; guests cannot (nor see it). The stage on the Mac
  does the recording – it must be open, and its window should stay visible (a hidden or minimised browser window
  draws less often).
- **Load:** the copy of the picture and the encoder (the Mac's media engine) cost the AI little – with the 📏
  measurement (sd-turbo, 512 px, square, Retina, M-series Mac; four pairs of 40 s, alternating) the AI made 2.72
  pictures/s with a 1080p recording and 2.80 without: about 3 % fewer, the size of the spread between runs. The
  stage kept drawing every frame, and the files had exactly 30 frames per second.

<sub>[↑ Contents](#contents)</sub>

## A music video from a song and your own pictures

`musicvideo.py` makes a video for one song – offline, never live. The live autopilot hears the music as it comes; a
video knows the whole song before its first picture: the song is read ahead (tempo, bars, breaks, drops, drum hits), a
director writes a storyboard bar by bar, the pictures and clips are made without hurry, and the cut puts them on the
song's own track, frame-accurate (24 frames per second, 1920 × 1080, H.264 with the song as AAC). It is a
command-line tool beside Dream, not a page.

**The folder.** One folder per video, anywhere outside Dream's code: `music/` (the song), `pictures/` (your own
pictures); Dream adds `work/` and `out/`. A `video.json` in it may hold the brief (`"brief"`: what the video is
about, in your words), moments to react to (`"marks": "2:04, 2:56-3:04"`), the tempo (`"bpm"`) and other names for
the four folders. Nothing of a video – song, pictures, storyboard, prompts – ever belongs into the repository.

**The steps**, each `uv run python musicvideo.py <step> --dir FOLDER`:

1. `analyse` – the song's map: tempo, the bars, every part (intro, groove, gap, break, outro), the drops (a groove
   after a break; big after six bars without the kick, as the autopilot counts), the drum hits and your moments. It
   reads the signal – it does not hear: check the printed map against the song once.
2. `pictures` – lists your pictures: size and where faces are (Apple's Vision on this Mac; nothing is sent anywhere).
   `--told file.json` adds what each shows (`[{"file", "what", "mood", "crop"}]`) for the director to read; Dream
   itself never describes a picture.
3. `plan` – the storyboard. Claude directs (one request of the tier “plan”, a few cents, booked like every request –
   see [Claude](#claude); it reads the brief, the song's map and the descriptions, never a picture); without Claude, or
   with `--rule`, a plain rule plans. Whatever was planned goes through one gate that only lets through what the cut
   can make. `work/story.txt` is the storyboard to read, `work/story.json` the one to edit by hand – `check` sends it
   through the gate again.
4. `draft`, then `cut --preview` – a quick picture (SD-Turbo) for every new picture, and a small video with time, bar
   and shot written into the picture: the whole cut on the music, before anything costs time or money. A picture or
   clip that is not made yet shows as its draft or as a card with its prompt, a dream not painted yet as a soft blur.
5. `wings` and `dream` – on this Mac with SDXL-Turbo: the sides of upright pictures, and the key pictures of every
   dream (one per beat; what is painted is kept, a second run only paints what is missing).
6. `musicvideo_cloud.py plan|run|status|stop --dir FOLDER` – the new pictures (FLUX.2 klein and SDXL, each in two or
   three variants) and the clips (Wan 2.2) on a rented GPU. `plan` names the estimate; `run` starts a pod of its own
   (“dream-video”) only with `--cap USD` and `--ok`, and the pod is deleted when the batch is done, at the cap, on
   `stop` and on any error. **Only `work/jobs.json` travels: prompts, seeds and sizes – never one of your pictures,
   never the song.** While the pod paints, a sheet of the clips' start pictures appears in `work/sheets/`; a
   `work/picks.json` (`{"shot": variant}`) put there before the pictures are done says which variant each clip starts
   from (without it the pod waits up to ten minutes, then takes the first).
7. `choose` (the picked variants become the cut's pictures; `sheet` shows all of them), `smooth` (in-between frames
   for the clips, with RIFE if installed) and `cut` – the video in `out/`. `cut --from 180 --to 200` cuts a part.

**What a shot can be:** one of your pictures, shown as it is with a slow camera move (an upright one whole between
dreamed sides, or with the camera travelling along it); a dream that grows out of the picture before it – painted
over further and further, or arriving on the next shot's picture; a new painted picture; a clip, slowed down to fill
its shot. Shots come with a cut, a crossfade, through black, or – once, on the biggest drop – with a flash; accents
are a short pulse or another picture shining through for half a second. Nothing else: the cut, the camera and the
pictures carry the video.

**Faces.** A face in one of your pictures is never painted while the picture is shown. In the dream after it the
faces stay the photo's own for the first half (at least four seconds), then the dream may change them. Faces are only
kept where Vision found them (`work/pictures.json`, `"faces"` as shares of the picture) – look at the preview.

**Limits.** At most 70 new pictures and 12 clips per video. The dream's key pictures are 1024 × 576, the new
pictures 1536 × 864 (klein) and 1344 × 768 (SDXL), the clips about 960 × 544: all are enlarged to 1920 × 1080. The
pod's times and prices are estimated, not measured – the cap holds whatever it really costs. The tests
(`tests/test_musicvideo.py`) use an invented song and invented pictures, a fake pod and no model.

### The stage itself, in slow motion (a trial)

`scripts/slow_stage.cjs` films Dream's real stage with the autopilot for one song, frame by frame: the look of a live
show, with more AI pictures per second than any machine paints live, and with the song known ahead. It opens the stage
(`/?stage=1`) in a headless Chrome, holds the page's clock (time, animation frames, timers) and moves it on by one
video frame at a time; in place of the microphone the stage hears the song's spectrum at the clock's time. Every frame
is a JPEG; ffmpeg joins them and lays the original track under them.

```
PORT=7860 node scripts/slow_stage.cjs <path to playwright> --song song.mp3 --out frames \
    [--from 0] [--to S] [--fps 30] [--wait 900] [--lead 8] [--size 1920x1080] \
    [--reset name=value,…] [--set id=value,…] [--pin id=value,…] [--plan plan.json] [--log status.tsv] [--watch id,…] \
    [--paint ws://127.0.0.1:7861]
```

- `--wait` are the real milliseconds after every frame: the longer, the more pictures the AI paints per second of
  video (measured on an M2 Max with SDXL-Turbo at 1792 × 1024: 900 gives about 5.6 pictures and takes 28 s per second
  of video). `--lead`: seconds the stage hears before the first frame.
- `--set` sets controls of the stage once at the start, as a hand does (their ids in `static/index.html`; a checkbox
  is 0 or 1) – the autopilot leaves a control a hand touched alone for a minute or two. `--reset` changes settings (by
  their names, e.g. `style=,body_amt=0`) over the control line as Dream itself does: what the sandbox remembers of an
  earlier run goes, and the control stays the autopilot's. `--pin` holds a control before every frame, whatever the
  autopilot sets: `id=value`, `id<=value` (a cap) or `id==value` (what the music and the body add to that slider by
  themselves stays away too). A pin is no hand: the moment it goes, the control is the autopilot's again.
- `--plan` is the song known ahead, a JSON file: `breaks` (`[{"from": s, "to": s}]` – the beat tracker tells the break
  at its first second and the drop at its last, its own guesses are left out), `chapters` (the director's chapter
  format, each with `at` in seconds: wished at that second, and the stage's question for planned chapters is answered
  from this list instead of by a language model; the chapter at a break's end goes along with the one before it, so the
  drop cuts it in) and `cues` (`[{"at": s, …}]`: `picture` – a file as the input "Picture" –, `input`, `set`, `pin`,
  `cmd` – a command as a panel sends it, e.g. `{"flash": 0.1}` –, `write` – a small JSON file beside the plan –,
  `click`, `eval`). A run that begins in the middle (`--from`) starts in the state the plan has left there: its last
  picture and input, and what is pinned, set and written by then.
- `--log` writes the stage's status once a second of the song (music, beat, the autopilot's line, the input, the
  stills it asked for, where the camera of the input "Picture" stands), `--watch` adds the values of controls.

Run it against a Dream of its own (own folders, own port) with no language model in reach, and switch off what the
server does by its own clock (`world_auto`): only the page's clock is held. The stage's functions cannot be called
from outside – everything goes through its controls, the wish field and the control line. A run whose commands
cannot reach the stage stops with exit code 3: when `--reset` or a cue's command finds no control line, or when the
stage's own control line stays down for five seconds of the song (`tests/js/slowstage.test.mjs`, with a stand-in for
the stage; it needs Playwright and is skipped without).

Two switches of the renderer belong to the trial. `DREAM_KEEP_FACES=<file>` (`facekeep.py`, this Mac only): before
every picture the renderer reads `{"amt": 0…1}` from the file and lays the faces of the picture the stage sent – found
by Apple's Vision, their place only – softly over the painted one, so a person in an input photo stays that person
while everything around is dreamed; with `"people": 0…1` in that file the whole persons stay as the photo shows them
(Vision's person segmentation: their outline, a little wider, softly) and only what lies around them is dreamed; nothing
is stored. `DREAM_KLEIN=noise|ref` lets a worker paint every picture of
the stage with FLUX.2 klein instead of the model the stage names (`noise`: from the picture before, noised to the
transformation's share; `ref`: the picture before as the model's reference) – slow, for a look at how the dream would
be with it, and not yet tried with the real model. Such a worker loads klein before it says it is ready and paints the
stage's stills with it too; `DREAM_KLEIN_GAIN` multiplies the transformation's share (a flow model changes a picture
less at the same share). For a cloud GPU, set both in front of `dream-cloud start`: they go along to the worker. With
`--paint ws://127.0.0.1:7861` the slow stage asks its pictures and stills from that renderer (the cloud worker behind
`dream-cloud`'s tunnel) instead of from the Dream that serves the page, which then needs no model of its own.

One more trial switch belongs to the script: a file given with `--eval` may set
`window.dreamTrial = { turn: { in: 3000, out: 1500 } }` (milliseconds). In "Dream only" the still that grounds a new
motif then fades in over `in` while the still of the motif before lets go within `out`, so for a moment the dream
itself turns the old picture into the new motif instead of two stills fading through each other. Without the switch
the stage behaves as always; too long an `in` leaves the dream without a ground and the picture falls apart.

### A whole video from the stage: plan, film, join

The trial above became a way of its own: the storyboard of the song is turned into a plan for the stage, the stage is
filmed piece by piece with the autopilot, and the pieces are joined onto the song. One song, one brief, a handful of
commands – nothing of a song is in the code (`stageplan.py` plans, pure; `stagefilm.py` films and joins).

```
python musicvideo.py analyse  --dir FOLDER            # the song, read ahead (as above)
python musicvideo.py pictures --dir FOLDER            # your pictures: sizes, faces
python musicvideo.py plan     --dir FOLDER            # the storyboard: chapters, motifs, photos on the bar grid
python musicvideo.py stage-plan  --dir FOLDER         # the stage's plan, through its gate; your photos prepared
python musicvideo.py stage-sides --dir FOLDER         # upright photos: their sides painted once (this Mac, SDXL-Turbo)
python musicvideo.py stage-probe --dir FOLDER         # 2 × 30 s filmed first: a photo with people, the biggest drop
python musicvideo.py stage-film  --dir FOLDER         # the whole song, piece by piece (hours; it can be stopped)
python musicvideo.py stage-join  --dir FOLDER         # the video, a copy for the phone, a sheet to look through
```

**The brief** is `stage.json` in the video's folder – everything that belongs to this one song. Every key is
optional; without the file the rules alone plan.

```json
{
  "look": "ink and gold leaf",
  "media": [["Hand-tinted woodcut", "bold carved lines"], ["Gouache on black paper", "chalky strokes"]],
  "only_photo_people": true,
  "motifs": {"26": {"words": "A whale of folded maps breaching", "medium": ["Etching", "fine lines"]}},
  "photos": {
    "tower": {"sides": "cliffs and sea birds, nobody there", "bold_sides": true},
    "crew":  {"around": "sails and gulls behind a table on deck"},
    "quay":  {"more": "the ropes uncoil into sea snakes of ink"}
  },
  "chapters": {"Sails": {"moves": ["travel", "turn"], "colour": "vivid", "body": "gold"}},
  "title": {"lines": ["PAPER", "HARBOUR"], "from": 0.3, "to": 8}
}
```

- `look`: the video's look in a few words, at the end of a motif. `media`: the hand-made media the motifs take in turn
  (a name for the front of the motif, its marks for the end) – one list for all, or one per chapter title; `[]`
  switches them off. Without the key a turn of proven media on dark grounds is used.
- `only_photo_people` (default on): the only persons of the video are those of your photos. The gate then refuses a
  motif that names a person ("dancers", "a crowd", "faces"); shapes of light, silhouettes and things are fine, and
  "without faces" or "nobody there" say the opposite.
- `motifs`: a motif of the storyboard written anew, by its bar, optionally with a medium of its own.
- `photos`: what one photo needs, named by a part of its file name – `sides` (what stands beside an upright photo;
  never a figure), `bold_sides` (painted more freely: for a side that begins as plain sky or sand), `around` (what the
  dream makes of the surroundings of a photo with people), `more` (other words than what the photo shows, and its
  outlines lead less), `far` (people in it that are too small to be found: treat it as a photo with people), `gentle`
  (it stays nearly as it is: a figure that is no person, or people the keeper does not all find), `material` (the photo stands as it is and the dream lies on
  its figure as material, #345), `steps` (`[[seconds, "file"]]`: pictures in `work/stage/photos/` that take the photo's
  place while it stands).
- `chapters`: per chapter title the camera `moves` in turn, the `colour` behaviour, the model `style` for its photos
  and the `body` look of its accents (`""`: none). `layers`: `[{"chapter", "motif", "layer"}]` – an effect layer for
  the second half of one motif. `shadows`: `[{"at", "look", "secs"}]` – the depth light through a stencil for a few
  seconds. `breaks`: `[{"from", "to"}]` in bars, if the analysis is to be overruled. `level`: the autopilot's
  liveliness (0.85). `section_s`: about how long a filmed piece is (36).
- `title`: up to three lines set to one width; inside the letters other pictures of the video run (`inside`: their
  seconds; by default four motifs far apart), the picture around is dimmed, and the title is gone at `to`. `font`
  names a font file; without it a bold system font is used.

**What the plan knows by itself** – each of these was measured on the stage and is a rule in `stageplan.py`, tested
one by one in `tests/test_stageplan.py`:

- Motifs and photos take turns on the bar grid; a drop and the beginning bring a motif, never a photo.
- A photo is chosen three seconds ahead and stays the input until its part ends. The words of the motif after it are
  wished while the photo still holds the picture – the dream alone, fed its own output, flattens a scene within seconds.
- A photo with people: its persons are kept from the photo itself (`facekeep.py`), the AI takes 0.68 to 0.76 of what
  lies around them, and at its end it is painted over in one stroke (strength 1 for 3.2 s) – handed over softly, its
  people dissolved into strangers' faces. The persons are kept from the moment the photo is chosen, and until it stands
  the AI takes only 0.15 – kept later, or at 0.3, strangers' faces showed for half a second while the photo came. At
  the hand-over the kept persons fade within a second instead of going at once. Where the keeper does not find all of
  them (blurred, cut by the frame's edge), `gentle` holds the AI at 0.34: who was not found stays themselves. A photo
  without people is taken at 0.6 to 0.72.
- The camera only moves in, slowly. An upright photo stands whole in a wide picture between painted sides.
- A motif names its medium first and its marks last, and no style of the model lies on it. A motif that stands eight
  seconds or longer is seen anew at its middle: another view, another move.
- Only a break of six bars or more is told to the stage (its drop cuts the next chapter in); after a short break the
  drop's chapter is wished ahead.
- The dream's own share of what the AI gets is capped, lower in a break; after a hand-over inside a break the camera
  all but stands for five seconds.
- The forms along the contours are an accent of a few seconds: at least 20 s apart, never on a photo with faces, not
  right after a drop, not in the last ten seconds. Calls you marked get forms, light through the depth, a small turn
  or a glow in turn; a drop glows; the drum hits in a break glow softly.

**The gate** (`stage-plan` ends with 1 and writes nothing): a person named in a motif under `only_photo_people`, a
chapter without a motif, a dream taking a photo over while another picture comes, a key of the brief that is not
known or names no photo or chapter, a missing picture, a piece that ends while a photo is in the picture. Each line
names its place.

**Which photos show people** comes from the list of pictures (`pictures`). Where that list names no face – it was
written on another machine –, the stage commands ask Apple's Vision themselves on this Mac, so the plan counts on
exactly what is kept while filming. A plan that keeps people is filmed only where Vision is there; elsewhere
`stage-film` and `stage-probe` end with 1. People too far away to be found are named in the brief (`far`).

**Filming.** `stage-film` starts a Dream of its own (port 7895, its folders in `work/stage/sandbox/` – never your
Dream's settings), films one piece after the other through `scripts/slow_stage.cjs` and stops that Dream again. It
needs Node, Playwright with its Chrome (`--playwright`, or `DREAM_PLAYWRIGHT`) and ffmpeg. A piece is filmed a
little past its end, so the next one fades in over it; a piece ends where a motif begins, never in a photo. A
finished piece (`work/stage/takes/<piece>/take.json`) is skipped, so a run that was stopped goes on where it was;
`--only s03,s05` films single pieces, `--again` films them anew and keeps the earlier takes as a round
(`work/stage/rounds/r1/…`). While another Dream listens on port 7860 (`--busy`) nothing is filmed – one graphics
card –, and a file `work/stage/STOP` pauses between two pieces. On an M2 Max with SDXL-Turbo a second of video takes
about 35 s (`--wait 900`): a six-minute song about four hours. The run stops with a message when a command cannot
reach the stage.

**Joining.** `stage-join` lays the takes onto the song with one second of fading at each seam, writes the video
(1920 × 1080), a copy for the phone under 30 MB (`--phone-mb`) and a sheet with a picture every four seconds into
`out/`. To mix rounds, name the takes in a file (`--takes`), one line each – a folder and, optionally, the second it is
shown from:

```
takes/s02_084_116
rounds/r1/s03_116_148
takes/s03_116_148 131.5      # the newer take from here
```

Where a seam lies in a photo (only when you set it so), the two takes are laid onto each other while they fade: each
take frames the photo a little differently, and faded plainly its persons would stand there twice.

**Limits.** The look is that of the live stage with the model named in `stagefilm.SET` (SDXL-Turbo, 1024); whether it
carries a look you have in mind is what `stage-probe` is for. Persons are only kept on a Mac (Apple's Vision). The
times are measured on one machine. The brief, the plan, your photos and the result stay in the video's folder and are
never part of this repository; the tests (`tests/test_stageplan.py`, `tests/test_stagefilm.py`,
`tests/js/slowstage.test.mjs`) use an invented song and invented pictures, no model and a stand-in for the stage.

<sub>[↑ Contents](#contents)</sub>

## Room light (WLED)

The room dreams along: an LED chain glows in the colour of the dream – the smoothed average of what the audience
sees, effects included –, pulses on the beat, flashes briefly on a drop and when Dreamy Eyes go into trance, and
follows the master fader and its **Blackout**. The light comes from a **WLED** device (an ESP32 LED controller with
the free WLED firmware) in your Wi-Fi; Dream sends to it live over **DDP** (UDP, port 4048) at 40 frames per second.
Today the whole chain shows one colour; several zones come later.

How it works: the stage looks at its own picture tiny (16×16 points, about 12 times a second, read back without making
the graphics card wait – the AI does not notice it) and tells Dream the average colour; Dream makes it a little more
colourful, glides softly from colour to colour and sends it on. A device that does not answer slows nothing down: Dream
never waits for it. When you switch the light off, close the stage or Dream stops, Dream asks WLED to go back to its
own program at once; if that word gets lost, WLED does it by itself after its realtime timeout (2.5 s).

### What to buy (the tested combination)

- **Controller:** Gledopto **GL-C-017WL-D** – ESP32 with WLED preinstalled, 4 outputs, power input 5–24 V.
- **LEDs:** a **WS2811 light chain, 12 V** (e.g. from BTF-Lighting) – each “pixel” is one chip with its bulb or a
  group of 3 LEDs, so the LED count in WLED is the number of pixels, not of single LEDs.
- **Power supply:** **12 V, 60 W** (IP67 for outdoors or damp rooms).
- Current draw: a 12 V WS2811 pixel takes up to about 0.25–0.3 W at full white, so 50 pixels about 15 W, 100 pixels
  about 30 W. The 60 W supply (5 A) is enough for about 150–200 pixels at full white; set WLED's current limit to
  about 4500 mA (below). Dream's light is rarely full white – a dream colour takes far less.
- Alternative (small, 5 V): an **M5Stack Atom Lite** with an **SK6812** strip and a 5 V power supply (about 60 mA per
  LED at full white: 30 LEDs ≈ 1.8 A). WLED goes onto the Atom from Chrome at https://install.wled.me (USB cable, “Install”);
  the data line is G26 or G32 (Grove port). An RGBW strip (SK6812 RGBW) works too – WLED makes the white channel
  itself (LED Preferences → “Auto-calculate white channel”).

### Wiring (power off while you connect)

1. Power supply **12 V+ and GND** to the controller's power input (V+ / GND, or the DC socket).
2. The chain's **input end** (the arrow on the chain points away from it) to **output 1** of the controller:
   12 V (usually red) to V+, GND (usually white or black) to GND, **data** (usually green) to DATA of that output.
3. A longer chain (more than about 100 pixels) also gets 12 V and GND from the power supply at its far end
   (“power injection”), otherwise the far end turns yellowish. GND always stays connected to the controller.

### WLED first setup

1. Switch on. The controller opens its own Wi-Fi **`WLED-AP`**, password **`wled1234`**. Join it with a phone or the
   Mac; the WLED page opens by itself (or open http://4.3.2.1).
2. **WiFi Setup:** your home Wi-Fi's name and password → Save. The controller restarts in your Wi-Fi.
3. Find its address: in the router's list of devices (name like `wled-…`), in the WLED app, or let Dream find it
   (“🔍 Find”, below).
4. **Give it a fixed IP in the router**, so Dream finds it the same way every time – e.g. in a FRITZ!Box: Home Network →
   Network → the WLED device → edit → “Always assign this network device the same IPv4 address”.
5. In WLED, **Config → LED Preferences:**
   - LED type **WS281x**, **colour order** as your chain needs (WS2811 chains are mostly **GRB** or **RGB**; check it,
     see below), **Length** = the number of pixels, the GPIO of the output you used (Gledopto: as preset for output 1).
   - **Automatic Brightness Limiter:** maximum current about **4500 mA** for the 60 W supply.
6. **Config → Sync Interfaces → Realtime:** “Receive UDP realtime” on (it is by default), timeout 2500 ms. Tick
   **“Force max brightness”** – then Dream's strength and master decide how bright it is (otherwise WLED's own
   brightness dims Dream's light too).
7. Check the colour order: in WLED choose pure red in the colour wheel – the chain must glow red, then green, then
   blue. If it shows another colour, change the colour order in LED Preferences until all three are right.

### In Dream

Panel → card **Output** → **“Room light (WLED) dreams along”**:

- the switch **on**;
- the device: type its **IP address** (or a name such as `wled-room.local`) and press Enter – or tap **“🔍 Find”**:
  Dream asks the Wi-Fi for WLED devices (mDNS `_wled._tcp`, about two seconds) and shows them as buttons; a tap
  takes it. Dream sends only to addresses in the home network.
- **Light strength:** how bright the chain glows (the master fader and Blackout act on top). A MIDI controller can
  learn it (“Room light: strength”).
- **Pulse on the beat:** with music the light sinks a little between the beats and is full on each beat (beat detection
  of the card Music). Off: a steady light.
- The lamp beside the switch glows in the colour the chain gets and swells on the beat. Below it Dream says what it
  does: “Live: wled-… · 50 LEDs” (the device's name and LED count from its JSON API), “Waiting for the picture of the
  stage …” (the stage is not drawing – it must be open and visible), “… the device does not answer” (Dream sends,
  but WLED does not answer its address), “not found in the network”, “not in the home network”.
- Guests (Dream Remote) cannot change any of it; the setting stays as it was after a restart.

**With the autopilot** (#274) the light follows its liveliness, as the picture does: towards **calm** a drop brings no
flash, the pulse on the beat is only a soft breath and the colour changes slowly; towards **wild** the pulse is strong,
a drop flashes brighter and the colour follows the picture quickly; in the middle (and with the autopilot off)
everything is as described above. The Hue lamps and the star projectors (below) stay a calm mood – only the pace of their colour changes follows
it; at the calm end a drop does not turn the projectors' colour either. The autopilot never changes the room light's own settings (on/off, strength, pulse, lamps), and the flash of a
trance of Dreamy Eyes is no drop: it stays.

### The LEDs dance along (Dream Dance)

While the room light is on and a device is entered, Dream Dance offers a group of effects of its own, **Room light**,
beside the picture's effects (see [the sentences](#the-sentences--what-your-dance-does)):

- **Flash up** (an accent): the gesture flashes the whole chain in the dream's colour at its fullest, fading softly –
  at the gesture's peak, as strong as the sentence says; while the gesture goes on (throwing again and again) one more
  about every 0.7 s, never a stroboscope (at most four a second whatever arrives).
- **Running light** (an accent): the gesture sends a pulse of light along the chain. It runs the way your hands went
  just before – as the camera sees it: towards the chain's last LED when they went to the right of the picture,
  towards the first when they went left. A circle drawn again and again sends one light after the other. If it runs the wrong way for your room, mount the chain the other way round.
- **Brightness** (a base movement, e.g. “When I move a lot”): calm dims the chain, wild lights it as bright as its base
  colour. Nobody seen: full base colour.

Strength **mild · medium · strong** as with every sentence: how high the flash and the pulse go, how far calm dims the
chain. The three lie over the room light's colour (with the beat's pulse); they light the room, not the picture, so
they count to none of the picture's groups and not to its budget of three. **Light strength**, the **master** and
**Blackout** act on them too; with the **clutch released** the chain shows only its colour. Hue lamps (below) do not
take part – they stay a calm mood. With the room light off (or no device entered) the three are greyed out, and the card
says why; sentences that use them stay and wait (their effect half is drawn dashed).

### If something does not work

- **No light at all:** is WLED switched on (power button in the WLED app) and in the same Wi-Fi as the Mac? Does the
  status say “Live”? Is “Receive UDP realtime” on? On macOS 15 and later the program that started Dream (Terminal,
  iTerm) needs **System Settings → Privacy & Security → Local Network** – without it nothing reaches devices in the
  Wi-Fi. Check the wiring: data on the chain's input end, GND shared.
- **Wrong colours** (red shows green, …): colour order in WLED's LED Preferences (see above).
- **Only part of the chain lights:** Length in LED Preferences; with “the device does not answer” Dream sends 480
  pixels, a longer chain needs the JSON API to answer.
- **Flicker or stutter:** turn off **WiFi sleep** in WLED (Config → WiFi Setup → “Disable WiFi sleep”), put the
  controller closer to the router, check that GND is shared and the power supply is strong enough (a dim, yellowish
  far end: power injection). Dream glides from colour to colour, so short Wi-Fi drop-outs only hold the colour.
- **Too dark compared to the dream:** “Force max brightness” in WLED's Sync settings, Light strength and master up.
- **WLED stays on Dream's colour after Dream stopped:** it goes back to its own program after its realtime timeout
  (Sync Interfaces, 2500 ms by default); a much longer timeout there keeps the last colour that long.

<sub>[↑ Contents](#contents)</sub>

---

## Hue lamps dream along

Philips Hue lamps (a Hue Signe, a Play bar, ordinary colour bulbs) take the dream's colour as a **mood**: the lamps and
rooms you choose glide softly into the smoothed colour of what the audience sees – the same colour the WLED chain gets,
without its beat and flash –, as bright as the picture, the **Lamp strength** and the master fader say; **Blackout**
switches them off at once. A drop or a new scene is a soft change of colour, never a jump.

Everything stays at home: Dream talks to the **Hue Bridge** in your network over its own local API (Hue API v2, https
in the home network) – no Hue account, no cloud, nothing leaves the house.

**The limit: mood, not beat.** The bridge takes about ten commands a second for all lamps together and one for rooms,
so every lamp changes at most once a second and glides there. Light that follows every beat needs the Hue
Entertainment API (a stream to an entertainment area) – that is another story; for the beat there is the WLED chain.

### Set up once

1. The bridge (square, with the round button on top) is connected to your router by its cable and is in the **same
   network as the Mac**. The lamps are set up in the Hue app as usual (rooms and zones included).
2. **Give the bridge a fixed IP in the router**, so Dream finds it the same way every time – e.g. in a FRITZ!Box:
   Home Network → Network → the bridge (name like `Philips-hue`) → edit → “Always assign this network device the same
   IPv4 address”.
3. Panel → card **Output** → **“Hue lamps dream along”**: type the bridge's **IP address** and press Enter – or tap
   **“🔍 Find”**: Dream asks the network for Hue Bridges (mDNS `_hue._tcp`, about two seconds) and shows them as
   buttons; a tap takes it. Dream talks only to addresses in the home network.
4. **Pair:** tap **“🔗 Pair”**, then press the **round button on the bridge** within 30 seconds. The status says
   “Now press the round button on the bridge … 27 s” while Dream waits, and then “Paired with …”. Dream keeps the
   bridge's app key only on this Mac, in `~/.config/dream/hue.json` (readable only by you, mode 0600) – never in the
   repository, a log or any page; the pages only learn “paired” or not. The key goes only to the bridge it belongs to
   (its certificate must carry that bridge's id).

### In Dream

- The **rooms, zones and lamps** of the bridge stand as a list, each with its switch: what is ticked dreams along
  (a room means all its lamps). Lamps that can show only white follow the brightness.
- The switch **“Hue lamps dream along”** on – the lamps take the dream's colour as soon as the stage draws (it must be
  open and visible). The small lamp beside the switch glows in the colour the lamps get.
- **Lamp strength:** how bright the lamps are at most (the master fader and Blackout act on top). A MIDI controller can
  learn it (“Hue lamps: strength”).
- **Afterwards the lamps get their own light back:** when a lamp joins, Dream notes what it showed (on or off,
  brightness, colour or white) and gives exactly that back when it leaves – you untick it, switch the lamps off, the
  stage closes, or Dream stops. Blackout only darkens; the lamps stay Dream's.
- Up to ten lamps are told one by one (each in the colours it can show); more lamps in chosen rooms are told as the
  room, one command a second.
- **Unpair** makes Dream forget the key (the lamps get their own light back first).
- Guests (Dream Remote) cannot change any of it; Dream Control can.

### If something does not work

- **“Not found in the network” / “does not answer like a Hue Bridge”:** check the address (the Hue app shows it:
  Settings → My Hue system → the bridge). On macOS 15 and later the program that started Dream (Terminal, iTerm) needs
  **System Settings → Privacy & Security → Local Network** – without it nothing reaches devices in the network.
- **“The button on the bridge was not pressed in time”:** tap “Pair” again and press the button within 30 seconds.
- **“The bridge no longer knows Dream”:** the app key was removed (in the Hue app under the bridge's apps, or the bridge
  was reset) – pair again.
- **“The device at … is not the paired bridge”:** another device answers at that address (the bridge got a new IP –
  give it a fixed one) or it is a new bridge: enter the right address, or pair again.
- **“… does not answer – Dream tries again by itself”:** the bridge is off or the network is gone. Nothing else in Dream
  slows down; Dream asks again, more and more rarely, and goes on as soon as it answers.
- **The lamps react late or not at all:** another app or the Hue app's “sync” (an entertainment area) also steers
  them – stop that. A lamp that is unreachable in the Hue app (switched off at the wall) cannot dream along.
- **The lamps stayed in Dream's colour:** if Dream was killed hard (not stopped), it could not give the lamps their
  light back – set them in the Hue app.

<sub>[↑ Contents](#contents)</sub>

---

## Star projectors dream along

Aurora and star projectors of the **Smart Life** app (Tuya devices, e.g. SK20-like galaxy projectors) let their
**nebula** take the dream's colour – the same smoothed colour of what the audience sees as the Hue lamps get –, as bright
as the picture, the **Projector strength** and the master fader say; **Blackout** switches them off at once. Their
**laser** (the stars) is on or off by the switch “Laser (stars) on”, and a playlist scene can switch it (`laser=on`,
`laser=off`). A **drop**, a trance of Dreamy Eyes or a **new scene** turns the nebula's colour by a third of the
colour wheel at once; within about eight seconds it glides back to the dream's colour.

Everything stays at home while Dream runs: Dream talks to the projectors directly in the Wi-Fi with
[tinytuya](https://github.com/jasonacox/tinytuya) (Tuya's local protocol) – no cloud. Only the one-time setup asks the
Tuya cloud once for the projectors' **Local Keys** (each device's own key for the local protocol).

**The limit: mood, not beat.** The projectors react about half a second to a second late, so the colour changes at most
once a second; the laser and a drop or a new scene come after half a second at the latest, a blackout at once. For the
beat there is the WLED chain.

### Set up once (about 30 minutes)

1. Set the projectors up in the **Smart Life** app as usual, in your home Wi-Fi – **2.4 GHz**, not the guest network (the
   Mac must reach them).
2. **Give each projector a fixed IP** in the router – e.g. in a FRITZ!Box: Home Network → Network → the projector →
   edit → “Always assign this network device the same IPv4 address”.
3. **Tuya developer account:** register for free at [iot.tuya.com](https://iot.tuya.com).
4. **Create a cloud project:** Cloud → Development → **Create Cloud Project**; development method **“Smart Home”**, data
   centre **Central Europe**. Note its **Access ID** and **Access Secret** (Overview tab) – never share them.
5. **API services:** the project needs **“IoT Core”** and **“Authorization Token Management”** (Service API → Go to
   authorize; the free trial is enough – the keys are needed only this once).
6. **Link the app:** in the project → Devices → **Link App Account** → Add App Account → scan the QR code with the Smart
   Life app (Me → the scan symbol at the top). The projectors now appear in the project's device list.
7. **Fetch the keys:** in the Dream folder run

   ```bash
   uv run python tuya.py
   ```

   It asks for the Access ID, the Access Secret (not shown while you type) and the data centre (`eu`; it takes only
   Tuya's data centres: `eu`, `eu-w`, `us`, `us-e`, `in`, `sg`, `cn`), fetches the
   devices of your Smart Life account with their Local Keys and listens about seven seconds for their addresses in the
   Wi-Fi. Dream keeps the result only on this Mac, in `~/.config/dream/tuya.json` (readable only by you, mode 0600) –
   never in the repository, a log or any page. The Access Secret is kept nowhere; you can delete the cloud project
   afterwards (Dream does not need it while it runs). If the cloud knows no device (the app account is not linked yet),
   the file stays as it was.
8. **In Dream:** panel → card **Output** → **“Star projectors dream along”**: the projectors stand in the list – tick the
   ones that dream along (“dreams along”), then switch the card on.
9. **A projector set up anew in the app** (reset, new Wi-Fi) gets a **new Local Key** – run step 7 again. Dream reads the
   file again by itself.

### In Dream

- The **list** shows every device of your Smart Life account (colour bulbs of the app can dream along too; a plug or
  another device without a colour says “model unknown” when ticked) with how it answers: its address, “✨ dreams along”, “connecting …”,
  “no address”, “does not answer”, “model unknown”. A tick makes it dream along.
- **🔍 Find** listens about seven seconds for the projectors' broadcasts in the Wi-Fi and keeps their new addresses (when a
  projector got another IP). Dream only listens; it talks only to addresses in the home network.
- **Laser (stars) on:** the stars shine or are off. A scene of a playlist switches it with `laser=on` or `laser=off`
  after the “|”, e.g. `deep space nebula | laser=off`. The stars are never glaring: at full strength and master they
  shine at 60 % of what the projector can, and they **breathe with the dream** – a bright picture lets them shine fully,
  a dark one dims them to 40 % (the same calm, smoothed brightness as the nebula's, at most one change a second).
- **Projector strength:** how bright the nebula and the stars are at most (the master fader and Blackout act on top). A
  MIDI controller can learn it (“Star projectors: strength”). Strength × master follows a perceptual curve (gamma 2.2):
  30 % really looks dim (the nebula at about 7 % of the device's brightness, not 30 %). Below about 20 % the stars go off
  rather than staying at the projector's lowest laser value, which is still bright; the nebula keeps glowing softly.
- **Afterwards the projectors get their own state back:** when a projector joins, Dream notes what it showed (on or off,
  its colour, laser, mode) and gives exactly that back when it leaves – you untick it, switch the card off, the stage
  closes, or Dream stops. Blackout only darkens.
- Guests (Dream Remote) cannot change any of it; Dream Control can.

### The DP mapping (may need adjusting per model)

Tuya devices are steered by numbered **data points (DPs)**, and they differ per model. Dream knows three families and
picks the one whose DPs a projector reports when it joins:

| Family | Power | Nebula on | Mode | Nebula colour | Laser | Laser brightness |
|---|---|---|---|---|---|---|
| `galaxy` (SK17/SK20-like galaxy projectors) | 20 | 52 | – | 24 | 53 | 54 |
| `moes` (Moes-like star projectors) | 20 | 103 | 21 = `colour` | 24 | 102 | 22 |
| `light` (fallback: a Tuya colour light, no laser) | 20 | – | 21 = `colour` | 24 | – | – |

The colour is Tuya's `hhhhssssvvvv` (hue 0–360, saturation and value 0–1000, four hex digits each); the nebula's
brightness is its value. A DP the projector does not report is left out. **If your model does something else** (the
list says “model unknown”, the laser does not switch, the colour lands elsewhere), find its DPs – in the Tuya project:
Devices → the projector → **Debug Device** lists them with their numbers and names (the community's device lists, e.g.
of tuya-local, often know a model too) – and add your own mapping to the device in `~/.config/dream/tuya.json` (keep the file's mode 0600), e.g.

```json
{"id": "…", "name": "Ceiling", "key": "…", "ip": "192.0.2.10", "version": "3.3",
 "profile": "moes", "dps": {"laser": "106", "laser_bri": "107"}}
```

`profile` names a family, `dps` overrides single roles (`power`, `colour_on`, `mode` as `["21", "colour"]`, `colour`,
`laser`, `laser_bri`). Dream reads the file again when it changes.

### If something does not work

- **“None of the chosen projectors answers”:** the list says why for each one (no address, does not answer, model
  unknown) – see the points below.
- **“No star projectors known yet”:** step 7 has not run (or found no devices with a Local Key – is the app account linked,
  step 6?).
- **“no address” / “No projector answered”:** the projector is off, in another Wi-Fi (guest network, 5 GHz only) or
  the Mac may not reach the network: on macOS 15 and later the program that started Dream needs **System Settings →
  Privacy & Security → Local Network**. With a fixed IP you can also write it into the file (`"ip"`).
- **“does not answer – Dream tries again”:** the projector is off or got another address (🔍 Find), or its Local Key
  changed (set up anew in the app: step 7). Nothing else in Dream slows down; Dream asks again, more and more rarely.
- **The Smart Life app and Dream at once:** many projectors take only one local connection at a time – close the app
  while Dream steers them.
- **The projectors stayed in Dream's colour:** if Dream was killed hard (not stopped), it could not give them their state
  back – set them in the Smart Life app.

<sub>[↑ Contents](#contents)</sub>

---

## Phone remote

<p align="center"><img src="docs/images/control-en.webp" alt="Dream Control on a phone" width="260"></p>

```bash
./dream.sh --lan
```

Then Dream is also reachable in the home Wi-Fi – but only with a secret link. Press **Q** on the stage (or
“📱 Phone”): a QR code appears in a corner of the stage, scan it with the phone, done. Without `--lan`, **Q** only
says how to start Dream for the home network (#362). The phone remembers the access. Everything you
change on the phone happens at once on the stage. To speak on the phone: the keyboard's dictation. Several phones at
once work too.

**The other QR codes open in a lightbox:** large on white – easy to scan from a distance and with old phones – with
their explanation below. This goes for Dream Control, the output over Wi-Fi, the certificate, Dreamy Eyes and the dream
windows, in the panel and in Dream Control alike. Close it with **Esc**, a click beside it or “Close”; the keys of the
stage rest meanwhile. A code is only loaded while its lightbox is open, so its key is never on the screen longer than
needed. The guests' code stays small in the corner of the stage (Q, “📱 Phone” or “QR on the stage” in Dream Control
show and hide it): the dream goes on behind it and the keys keep working.

<sub>[↑ Contents](#contents)</sub>

### Dream Remote (guests) and Dream Control (you)

There are two keys, so the audience may play along without being able to cost you money or switch anything off:
- **Dream Remote – the QR code on the stage – is for guests.** A guest steers the dream: prompt, inspirations (✦, at most two
  words – a third pushes the oldest out), next scene, new seed, sliders (transformation, zoom, drift …), styles, effects, music reaction, pattern and tap, making
  pictures and clips, using pictures from the gallery. A guest cannot: pause, “New”, the QR code on the stage, blackout
  or master brightness, the autopilot, the Mac's camera (inputs “Camera” and “Light trails”), removing the picture or
  video you set, the playlist (choice, interval, random), the whole movement card (the movement mode, the mood's
  strength, the sources, directness, mirror, the table of what a movement does, the pose), the music's automatic pattern change and
  “Drop → next scene”, uploading, MIDI, Syphon, model, quality, size, the cloud GPU, editing or keeping playlists,
  saving or deleting in the gallery. The remote shows a guest only what a
  guest may use, and the server refuses the rest anyway (“Only Dream Control may do this.”).
- **Dream Control is your own remote with every setting.** In the panel under “Output”: **🎛 Dream Control** shows its
  QR code – scan it with your own phone or tablet, never in front of the audience (the code is gone again when you
  close its lightbox). Only one device is Dream Control at a time: a second one starts as a guest with the button
  **“Take over Dream Control”**; the first then steers as a guest and may take it back the same way.
- **On a phone the head is one line (#360):** “Dream” and **☰**. Relieve, Reset, Show, A−/A+, 🌙, DE | EN and
  fullscreen open below it as a menu; a tap beside it or Escape closes it. On a tablet or a wide screen they stay in the
  head as before.
- **↻ New guest code** (panel, under “Output”) asks once, then makes a new guests' key: every guest phone and every
  output window opened with the old one loses access at once, the stage shows the new QR code. Dream Control keeps its
  access. Handy after an event, or when a link went round further than it should.

The keys lie in `~/.local/state/dream/remote-token` (guests) and `control-token` (Dream Control). Deleting one and
restarting Dream creates a new one. The output on a second device over Wi-Fi uses the guests' key.

**Safety nets (#175):** every number a device sends is checked (finite, inside the slider's range – nothing can break
the saved state, and a broken `state.json` heals at the start). Only Dream's own pages count: a web page of another
site open in a browser on the Mac can neither start the cloud GPU nor steer Dream (the Host must be this Mac, an
Origin must match it). A guest may only ask for what Dream Remote and the output window need – everything else needs
Dream Control – and not faster than about 20 messages a second. The key leaves the address bar right after the page
has opened (it stays in the cookie), and the log never shows it (nor the polling of `/stats`, `/cloud`, `/health`).

### Dream Control over https and as an app

With `--lan`, Dream also listens with **https** on port 7443 (`DREAM_HTTPS_PORT`; not 7861, that is the cloud GPU's tunnel). Guests keep
using plain http – their QR code needs no setup. Dream Control uses https: then Chrome can install it as an app of its
own (“Dream Control”, cloud mandala icon, fullscreen), the screen stays on through the browser's official Wake Lock,
and it works on phones with strict security settings (“Always use secure connections”).

https needs a certificate the device trusts. Dream makes its own small certificate authority on the Mac the first time
it starts with `--lan` (in `~/.local/state/dream/tls/`, nothing to install on the Mac, no admin password). It may only
vouch for addresses inside a home network (private IP ranges and `*.local`) – even if its key ever got out, it could
not stand in for any website. The key never leaves the Mac. The server certificate is renewed by itself when the Mac's
address changes (on the next start) and before it runs out.

**Once per device** (Android):
1. Panel → “Output” → **🎛 Dream Control**. Code **1** downloads the certificate `dream-ca.crt` – scan it.
2. Install it **in the settings** – since Android 11, tapping the download only says “CA certificates can't be
   installed” (or similar). Settings → search for **“CA certificate”**, or:
   - most devices: Settings → Security (and privacy) → More settings → **Encryption & credentials** → **Install a
     certificate** → **CA certificate**
   - Samsung: Settings → Security and privacy → More security settings → **Install from device storage** → **CA
     certificate**

   Then “Install anyway”, unlock (a screen lock is required) and choose **Downloads → `dream-ca.crt`**. Check:
   settings search “Trusted credentials” → tab **User** shows “Dream home network CA”.
3. Tap **“Certificate is installed → next”** – the lightbox shows the codes one after the other and remembers this step
   (next time it starts with code 2; “← Certificate” goes back). Scan code **2** (Dream Control). In Chrome: menu ⋮ →
   **Install app** (or the remote's own “⤓ Install as app” button). From then on it starts from the home screen like an
   app. A tablet with device management (work or school) may forbid own certificates altogether.

Firefox on Android uses its own certificates: Settings → About Firefox → tap the logo five times → back → Secret
settings → “Use third party CA certificates” on. iPhone/iPad: open the code in Safari → install the profile in
Settings → General → VPN & Device Management, then Settings → General → About → Certificate Trust Settings → turn on
“Dream home network CA”.

**Pairing inside the app (#170):** a device without a valid key – an installed app too – no longer gets a white “No
access” page but **“Pair with Dream”**: it first looks once more by itself (that also heals a key from before 17 Nov
2026, whose cookie was too strict for an app started from the home screen; a key that works is renewed on every page),
then offers **📷 Scan the QR code** right in the page (Chrome on Android reads QR codes itself; elsewhere it says to use
the camera app) or pasting the code's link, and says where each code is shown. A device that only holds the eyes'
key and opens Dream Control gets this page too (no bare “Only Dream Control may do this.”). Only the key is taken from
the code; the page stays on this Dream.

To start over (new authority): delete `~/.local/state/dream/tls/` and restart Dream; every device then needs the new
certificate. Without `--lan` there is no https and no certificate.

### On a tablet (Android)

The remote is made for a tablet as well, upright and lying, best in **Chrome** (Firefox as a fallback, see below):
- **Upright:** the cards in two columns, a **show bar** at the top that stays while scrolling: a small **live
  preview**, **Pause**, **Next**, **Autopilot**, **Blackout** and large sliders for **Transformation** and
  **Master brightness**. **Lying:** three columns, the bar as a column on the left. The cards keep their order and
  are only placed anew when you turn the tablet – folding a card moves nothing to another column.
- **Live preview:** what the stage shows, about 4 pictures per second, as a small picture (320 px, a fraction of the
  Wi-Fi the Wi-Fi output needs). Tap it to switch it off and on (remembered), hold it to see it large – while it is
  large, the remote gets the stage's full picture.
- **⛶ Fullscreen:** a tap fills the whole screen without address and status bar (on a phone the button is in the
  header). Coming back from another app, a button asks “⛶ Fullscreen again?” – browsers allow fullscreen only after
  a tap. A home screen shortcut (Chrome menu → “Add to home screen”) opens it with one tap, with Dream's icon (the
  cloud mandala) and the name “Dream”. Installing it is optional – the remote stays a normal web page.
- **The screen stays on** while the remote is open (Wake Lock where the browser offers it, otherwise a tiny silent
  video loop).
- **Blackout** in the bar (and in the card “Output”, beside the master brightness) sets the master to 0 and back to the
  brightness before – the same as the panel's button and the MIDI button.

### Live camera and motion of the Control device

Dream Control (over https, see above) has a card **“This device”**:
- **📷 Live camera** sends what the phone's or tablet's camera sees to the stage (back or front camera), about 12
  pictures a second at 640 px – smooth in the home Wi-Fi, about 0.5 MB/s. The stage switches to the input
  “Camera” with “📱 Live camera of a phone” and shows the chip “📱 Live camera: Dream Control” (orange when no
  picture came for 2 s). Nothing is stored; the pictures go from the device to the stage only. Switching it off, closing
  the page or losing the connection ends it, and the stage goes back to the dream – never by itself to the Mac's
  camera.
- **🧭 Motion** sends the device's sensors (acceleration, rotation, tilt) like a sensor on the arm (see “Sensor input”):
  choose what it steers, tap **📡 Learn** and move the device for 2 seconds; **a strike** (swinging the device
  sharply) becomes an impulse (flash, spin jolt, new motif, next scene, blackout); the 🧭 button gives a little jolt
  when the Mac took a strike. The flash is a light pulse on the stage, with or without music. The stage shows
  “📱 Motion: Dream Control”; the learned assignments appear in the panel under “Control (MIDI, sensors)” like
  those of OSC.
- **💡 Glow as a light marker** (appears while 🧭 Motion is on): the phone that lends its motion is also the LED marker
  of the hand that holds it. Choose the colour – **cyan, green, blue or magenta** (no red, orange or yellow: those are
  fire) – and tap the switch: the whole screen glows in that colour, the motion keeps flowing, and the Mac's camera
  follows the glow as that hand, in the dark too (see “LED markers” under “Dance”). Dream knows which
  colour belongs to which phone: a colour that is the left or the right hand's marker colour makes the phone that
  hand; any other colour becomes the marker colour of the phone's hand. The kind of detection and the camera stay as
  you set them – the phone says “once Flowtrack or Dream Dance look for LED markers” while they do not (choose
  “LED markers”, or “LED markers beside the hand AI”, in the Movement card). The phone's motion and the spot of light
  check each other: both move or both rest – the marker counts as surer; a light of that colour that wanders while
  the phone lies still is not taken for the hand; a phone that swings fast makes its marker lead at once. In Dream
  Dance the glowing screen has the **clutch** as one large button; **hold** “Hold to end the glow” to stop (a short
  touch in a swinging hand does nothing; Esc works too). The stage shows “📱 Motion: Dream Control · glows cyan
  (left hand)”.
  - **Brightness and battery:** turn the screen brightness all the way up yourself (a web page cannot) and switch off
    automatic brightness – the camera follows the brightest spot of the colour. The screen stays on while the page is
    open (Wake Lock; without it set the phone's auto-lock to “never”). A full-bright screen plus sensors empties a
    battery in a few hours: start charged, or use a power bank for a long night.
  - **iPhone:** Safari asks for “Motion & Orientation” access at the first tap on 🧭 Motion, and again after every
    reload of the page – tap 🧭 Motion again then; a refusal sticks until the website data of the page is cleared
    (Settings → Safari → Advanced → Website Data) or the tab is closed and opened anew.
- **Two phones, two hands:** camera and motion come from the device that is Dream Control. A **second phone** opened
  with Dream Control's QR code stands by as a guest (“Dream Control is in use on another device”) and gets the card
  “This device” with 🧭 Motion and 💡 Glow only: it lends its motion and glows in another colour – two phones are two
  colours are two hands (a colour the first phone has is exchanged for a free one). Its channels are called
  `/device2/…`, the stage shows “📱 Motion: second phone”. It can change nothing else that a guest cannot. Taking
  over Dream Control ends what both phones lend (switch it on again). Guests with the guests' code can send neither
  camera nor motion and cannot glow, and no phone learns of another's colour.
- Over plain http the card explains that the browser releases camera and motion only over https.
- The stage's camera source is called “📱 Live camera of a phone” – it is the Control device's or the Dreamy Eyes'.

### If the phone does not connect

1. Started Dream with `--lan`? (Without `--lan` Dream is only reachable on the Mac.)
2. The phone in the **same Wi-Fi** as the Mac – not the guest Wi-Fi, not mobile data. The phone's IP address (Wi-Fi
   details) must start with the same first three numbers as the Mac's (`ipconfig getifaddr en0`).
3. **Android:** in a test, Chrome reached no devices in the home network (not even the router), **Firefox worked at
   once**. So open the link in Firefox. In Chrome, these may help: Settings → Privacy and security → “Always use
   secure connections” off, “Secure DNS” off; no work profile (briefcase).
4. **iPhone:** open it in Safari; Chrome needs Settings → Privacy & Security → Local Network → on.
5. VPN or ad blocker on the phone off.
6. Test without the link: `http://<Mac's IP>:7860/health` on the phone – if anything answers (also “forbidden”), the
   connection stands. The Mac's IP: `ipconfig getifaddr en0`.

**A phone with a weak connection** (at the edge of the Wi-Fi) does not slow down anyone else: every device has its
own small queue, the stage, the projector and the other remotes go on. Of the pictures it only gets the latest; if its
line does not move for 10 seconds, Dream disconnects it, and its page connects again by itself (“Connection lost –
trying again …”) and gets all settings anew.

Photos and short clips also work via “Upload a picture or video” → camera. The live camera of the phone or tablet:
see the next section.

## Dreamy Eyes – a phone as dreaming eyes (installation)

<p align="center"><img src="docs/images/eyes-en.webp" alt="Dreamy Eyes" width="420"> <img src="docs/images/trance-en.webp" alt="Dreamy Eyes in trance: the third eye opens" width="420"></p>

A phone of its own stands at eye height, its **front camera** feeds the dream, and its screen shows **two dreaming
eyes** that invite people to step up and play:
- **In the iris lies the dream** as the stage shows it right now, curved like in an eyeball, with a soft highlight –
  and very faintly whoever stands in front of the camera.
- **The eyes react to the dream:** the pupils widen in dark, calm scenes and narrow in bright ones; much movement in the
  dream opens them wide and makes them lively, calm passages leave them dreamily half closed. Now and then they blink
  (sometimes twice), glance around, and a tap on the screen wakes them up a little.
- **They look at you:** the phone finds the face in front of its camera (MediaPipe Face Landmarker, on the phone itself –
  nothing of it is sent or kept) and the eyes follow the person; when someone steps up they open, very close they go
  wide with surprise, and interest widens the pupils. Without anyone in front they dream around by themselves.
- **Mostly only the eyes (#220):** how much of a face shows follows one rule, for everything face-like that is drawn in Dreamy
  Eyes and in the dream windows (the faces painted by the AI and “you in the dream” are pictures and stay whole). Most of the time there are only the eyes. Every one to two minutes **hints** come for
  about ten seconds: the brows, the sign on the forehead of a face drawn in light and – moderately, at about half
  strength – **the outline of that face**. Every five to ten minutes or so,
  inside such a moment and only while the eyes are calm, **mouth, nose and hair** join them and the outline grows fuller – clearly to be seen
  for those few seconds (at about four fifths of full strength, never as solid as the eyes) – and leave again before the
  hints do. There is no grin. **One face at a time:** where one face takes another's place while it is to be seen (a
  held level changing its face, a style world changing, the person's silhouette behind the eyes), the one there fades
  out completely (about a second) and only then the next fades in – never a hard cut, never two faces over each
  other; a painted face that has to make way while it is still coming goes from as far as it had come. To look at a
  level, add `?face=0`, `?face=1` or `?face=2` to the address of Dreamy Eyes or of a dream window: it is held (0: only
  the eyes, 1: with hints and the outline, 2: with mouth, nose and hair as well; the face changes every 20 seconds).
- **Style worlds (#221):** how all of this is drawn is a *style world*. Dreamy Eyes and the dream windows decide the
  scene – what appears, when and where; a world decides the material: the eye, everything that lives around the eyes
  and drifts through the windows, the faces of light, the large motifs of the windows. The first world, **Classic**,
  is the look Dream has had so far (glowing lines, soft light), unchanged. Choose the world in the panel (under “Trance: …”: the
  band of worlds, **Style world**) or in Dream Control (card “👀 Dreamy Eyes”) – tap its small picture, see “The band of worlds” below; a MIDI button can step to the next one
  (“Button: next style world”). Dream tells every Dreamy Eyes page and every dream window at once – they only hear
  it, their codes cannot set it. Fire, trance and “you in the dream” run in every world: besides the eye, the
  living things, the faces and the motifs, a world also draws the night behind the eyes, a window's sky, the flames,
  the trance and what surrounds “you in the dream” (#222: its frames, fireflies and the sparks it leaves, the colours
  of its glow; the person's picture itself and how it is dreamed – wavering, mist at the edge with its colour fringe,
  clear at the peak, coming apart – are the same in every world). In every
  world besides Classic the face rule above holds for everything drawn, and none of today's signs appear (hearts,
  stars, “z”): each world has a form of its own for them. A world is one file (see “Tests” for how it is built in).
  The worlds:
  - **Classic** – today's look, unchanged.
  - **Bioluminescence** (#222) – the deep sea: no outlines anywhere, only filaments of light, thin membranes and
    beads of light pulsing along them; marine snow drifts through everything. The eye is a dark chamber lit from its
    rim, with an anemone's crown around the iris and cilia for lashes; the brow is a row of small lights. Around the
    eyes: plankton, an anemone opening, a comb jelly, a sea fan growing, small medusae, a siphonophore's chain of
    lights. The faces of light are a medusa, an anglerfish and an anemone (a warm lure or a small crown on the
    forehead and, fainter, the jaw's lights – the face's outline – with the hints; bell, arms, a closed mouth and the nose – two fine rows of lights and a glow on its tip – only in the rare moment). In a window the dream glows in
    the water around a medusa seen from above – with the eye or the folded dream in her bell – and the impossible
    shapes are panes of the dream edged with filaments. A fire is a vent glowing in the deep (warm plumes rising);
    where Classic shows a heart there is a warm lure or a tiny warm medusa, where it shows stars plankton flashes,
    and sleep is slow bubbles. Measured in a headless browser without a graphics card, the processor slowed four
    times: Dreamy Eyes about 19 frames a second (Classic: 30), a dream window 6 (Classic: 8) at full resolution – both
    pages lower their resolution by themselves when a device does not keep up, as before.
  - **Ink & watercolour** (#223) – light pigment on black paper. Surfaces are washes with wet edges and grain, lines are
    brush strokes that swell, thin out and run dry; the line work “boils” a little, as hand animation does. The eye is a
    bone-coloured wash with a brushed iris ring, bare paper for its highlight and one loaded lid stroke flicked into a
    wing; the brow is a brush stroke. Around the eyes: petal washes, a bloom of pigment spreading, an enso, an ink twig
    growing leaf by leaf, a bird of two strokes, drops in wet paper, a sweep of a broad brush. The faces of light are
    *sumi*, *willow* and *plum* (a small sign on the forehead and, fainter, a thin jaw line – the face's outline – with the hints; hair strokes and washes,
    closed lips and the nose – one loaded stroke down its side, a dry flick under its tip – only in the rare moment). In a window the dream shows through wash blots, around a brushed enso with
    the eye or the folded dream in it; the impossible shapes are washed panes with brushed edges. Fire is vermilion and
    ochre washes with flame strokes rising; where Classic shows a heart a drop of red pigment blooms, where it shows
    stars there is a flick of splatter, and sleep is slow rings of wash. Measured as above (processor slowed four
    times): Dreamy Eyes about 20 frames a second, a dream window 4 (Classic: 36 and 8 in the same run).
  - **Engraving** (#225) – an old engraved plate that comes alive, with the long lines of Art Nouveau. There is only
    line – strokes that swell and thin, hatching, stipple – in bone-coloured ink with verdigris, old rose and a little
    gold light that now and then runs along a line. The eye: the white is fine lines following the ball, the lid one
    swelling line that ends in a tendril, single lashes; the dream itself is engraved in the iris, strokes as thick as
    it is bright there. Around the eyes and through the windows: a fern whose crozier unrolls, a vine that draws itself
    with leaves opening behind its tip, a seed head whose seeds leave on the air, a lily opening, a naturalist's moth
    with hatched wings, hatched drops of dew, winged seeds circling an eye, a cloud of stipple. The faces of light are
    *lily* (a gem on a fine chain on the brow; rarely hair in bundles ending in curls, lilies at the temples, an open
    ticked halo), *fern* (a young crozier on the brow; rarely vines for hair, a wreath of leaves) and
    *moth* (a moth at rest on the brow; rarely a veil of fine lines, a halo of stipple) – with the hints also, fainter, the line of the jaw (the face's outline; stippled for the fern); closed, hatched lips and the nose (one side cut
    with a swelling line and hatched in its shade, the other only stippled) only in the rare moment. In a window the dream is a rosette engraved in a ticked
    medallion with vines growing round its frame, the third eye sits in the middle of a seed head, the impossible shapes
    are hatched face by face and a seed climbs the stairs; the sky is stipple in the dream's colours. Fire is engraved
    flames with gold inside. Instead of a heart there is a bud, instead of stars a seed head and drifting seeds, and
    sleep is a poppy's head nodding and letting a few seeds go. No line is finer than about 1.2 px, so the plate holds
    on coarse outputs. Measured as above (processor slowed four times): Dreamy Eyes about 25 frames a second, a dream
    window 6 (Classic: 39 and 8 in the same run).
  - **Aurora** (#226) – curtains of northern light over a field of stars: slow, luminous, cold greens and violets with a
    warm lower edge; the calmest world. A curtain is a line with rays standing on it, their height and brightness
    wandering along it. The eye is a piece of night sky with light standing on its lower lid, rays rising from the upper
    lid for lashes, a thin corona around the iris; the brow is a small arc of rays. Around the eyes: a small drifting
    curtain, a halo with its mock moons, a small corona, light pillars over ice dust, a shooting star, diamond dust, a
    quiet arc. The faces of light are *veil*, *crown* and *pillars* (a brighter light on the forehead and, fainter, a low band along the jaw – the face's outline – with the hints;
    veils where hair would fall, a warm light for the mouth and the nose – a slim pillar
    of light with a star on its tip – only in the rare moment). In a window the dream is seen in great curtains,
    around an auroral corona – rays streaming out of a dark disc with the eye or the folded dream in it; the impossible
    shapes have edges of light. Fire is a red aurora rising from the horizon; where Classic shows a heart there is a
    small warm sun dog, where it shows stars ice dust glitters, and in sleep pillars dim one after the other while snow
    sinks. Measured as above (processor slowed four times): Dreamy Eyes about 25 frames a second, a dream window 3 at
    full resolution (Classic: 35 and 8 in the same run) – this world's windows are the most costly so far and rely on
    the page lowering its resolution on a weak device. **On a weak device Aurora also draws lighter** – only there; a
    device that keeps up sees exactly the picture described here: once a page has lowered its detail because the
    device does not keep up, the rays stand wider apart, lines of light lose their wide faint pass, a window's corona is painted
    small a few times a second and laid on in one piece, and on the weakest step the stars stand still. Measured the
    same way with a window held at half its pixels (the weakest detail): the third eye 23 → 32 frames a second and
    the mandala 23 → 39 with the processor slowed four times, 15 → 23 and 15 → 25 slowed six times (the pair of eyes
    33 → 40 and 21 → 25, an impossible shape 36 → 45 and 23 → 28); Dreamy Eyes stay where they were (29 → 29 and
    21 → 23) – there the page itself, not the world, is what costs.
  - **Smoke & growth** (#228) – smoke and lichen: forms come and go. Smoke rises, curls, thins out and is gone; lichen
    grows – a crust of fine branches spreading from a point, little glowing cups at its tips – and fades again. Muted
    blue-greys, lichen greens, ochre and a warm ember light. Smoke is made of soft puffs streaming along a line and
    swelling as they go; growth is a branching crust that draws itself as it grows. The eye is a hollow in the smoke:
    smoke lies along both lids, fine branches grow from the upper lid for lashes, a ring of growth stands around the
    iris; the brow is a short drift of smoke with a branch over it. Around the eyes: a small bank of smoke, a lichen
    rosette growing out, a smoke ring with a rosette inside, a growth rising from a crust, a smoke ring flying past,
    spores rising, a long ribbon of smoke. The faces of light are *mist*, *lichen* and *incense* (a sign on the forehead
    – a small smoke ring, a rosette with a warm cup, a thread of incense – and, fainter, smoke or growth along the jaw –
    the face's outline – with the hints; smoke, growth or threads where hair would fall, a warm smoke for the mouth and
    the nose – a fine thread of smoke down its ridge with a small cup on its tip – only in the rare moment). In a
    window the dream is seen in drifting banks of smoke, the third eye and the mandala sit in a wreath of growth, the
    impossible shapes have edges of light overgrown at their corners, smoke rising from some of them, and a warm cup
    climbs the stairs. Fire smoulders: a warm glow along the ground, smoke rising thick where the flame is. Where
    Classic shows a heart there is a small warm lichen cup, where it shows stars spores glitter, and sleep is thin
    threads of incense curling up. Everything is stamped puffs and stroked lines – no blur, no filter, nothing computed
    per pixel while drawing; on a weak device the puffs stand wider apart and lines lose their faint wide pass. Measured
    as a frame of the scenes alone (headless Chromium without a graphics card, processor slowed four times): the pair
    of eyes with their living things about 29 ms a frame (Aurora 33), a window's motif 30–41 ms (Aurora 40–74); slowed
    six times 43 ms and 51–56 ms (Aurora 53 and 60–110). The real pages add their own cost on top; nothing was measured
    on a real old phone.
  - **Fractal** (#234) – self-similar forms that seem to zoom on for ever: the edges of Julia and Mandelbrot sets,
    ferns and trees that branch and branch again, spirals made of spirals; the colours come from the dream. The iris is
    a Julia set that slowly changes its form over the dream; in the white of the eye the Mandelbrot set zooms slowly
    into itself and a ring of small spirals turns round the iris; lashes are lines that branch twice, the brow a row of
    spirals growing from small to large. Around the eyes: the Mandelbrot set drifting, a Julia set opening, spirals
    turning, a tree growing level by level, two Julia wings beating, Cantor dust rising, a Koch line wavering across,
    a drop of light that blooms into a Julia set where it lands. The faces of light are *julia*, *fern* and *spiral* (a
    sign on the forehead – a small Julia set, a fern's frond, a spiral – and, fainter, Koch lines, small trees or
    spirals along the jaw with the hints; Julia sets, ferns or spirals where hair would fall, and the nose – a line down
    its ridge with a small spiral on its tip – and the mouth only in the rare moment). In a window the dream is seen in
    an endless zoom of the Mandelbrot set, the third eye opens deep in such a zoom, the mandala turns in spirals made of
    spirals, the impossible shapes have edges of Koch lines with small trees growing from their corners, and the
    Mandelbrot set's warm body climbs the stairs. Fire is trees of flame rising, tallest where the flame is. Where
    Classic shows a heart there is the Mandelbrot set's heart-shaped body (a cardioid), where it shows stars Cantor
    dust glitters, and sleep is spirals sinking into the depth. Nothing is computed per pixel while drawing: the sets
    are made once as small pictures (the Julia set at 24 steps of its change, one new step per frame at most) and only
    laid on, tinted, turned and scaled; a zoom is the same picture at growing sizes, each copy fading as it grows. On a
    weak device the zooms have fewer copies, the trees fewer levels and lines lose their faint wide pass. Measured as a
    frame of the scenes alone, the same way as Smoke & growth (processor slowed four times): the pair of eyes about
    6 ms, a window's motif 4–12 ms – clearly below Aurora (36 ms and 42–83 ms in the same run). Nothing was measured on
    a real phone.
    the page lowering its resolution on a weak device.
  - **Yantra** (#227) – rangoli and kolam: the colours of powder laid out on a floor (saffron, vermilion, magenta,
    turquoise, leaf green) with lines of gold and rows of white rice-flour dots; no deity is drawn, only patterns (to be
    checked by someone who knows the tradition before public use). The eye has a thin gold lid with a kohl wing, a ring
    of petals around the iris, gold rings in it and fine gold lashes with a coloured dot at each tip; the brow is a gold
    arc with rice-flour dots. Around the eyes: a lotus opening, a small rangoli turning, a vine with paisley leaves, a
    paisley swimming, marigolds rising, a garland swinging. The faces of light are *lotus*, *kolam* and *paisley* (a
    small lotus, a kolam of dots or two paisleys on the forehead and, fainter, the jaw as a gold line with dots with the
    hints; an arch of petals, rows of dots or paisleys where hair would fall, a closed mouth and the nose – two fine gold
    lines and a dot – only in the rare moment). In a window the third eye sits in the middle of a yantra (a square with
    four gates, rings of petals, triangles up and down), the mandala is the dream folded in a circle inside rings of
    petals, the impossible shapes have gold edges and a lamp flame walks the stairs; the yantra and the mandala breathe
    with the music. The night behind the eyes is drifting lotus flowers, a great rangoli or a kolam; fire is a row of
    lamps; the trance is rings of petals flowing into an upright eye. Where Classic shows a heart there is a lotus bud,
    where it shows stars small flowers open, in sleep rings of rice-flour dots rise.
  - **Impossible geometry** (#300) – a print in three inks (cyan, magenta, yellow) and white on black, every form
    hard-edged and ruled: impossible figures (the tribar, the endless stairs, the cube whose corner flips in and out)
    and the illusions of op-art (fine rings laid over each other until they shimmer – moiré –, rows of tiles that seem
    to tilt – the café wall –, tunnels of squares). The eye is drawn with a ruler, its iris framed by a cube seen on its
    corner, moiré rings over the dream in it, lashes in the three inks; the brow is a bent bar of three lines. Around
    the eyes: squares unfolding, a Pythagoras tree growing, a tesseract tumbling, a band twisting through itself,
    hexagons rising, a drift of small cubes. The faces of light are *tribar*, *necker* and *cafe* (a small tribar, a
    flipping wire cube or a café-wall diamond on the forehead and, fainter, the jaw as ruled pieces with squares at the
    joints with the hints; stairs, ruled lines or rows of tiles where hair would fall, a flat closed mouth and the nose –
    two ruled lines and a small diamond – only in the rare moment). In a window the impossible shapes are the dream in
    three inks with ruled edges (a small cube walks the endless stairs), the third eye sits in a cube seen on its
    corner inside moiré rings, the mandala is the dream folded in a hexagon between turning triangles. The night behind
    the eyes is drifting cubes, moiré or a café wall; fire is columns of triangles flickering; the trance a tunnel of
    squares with an upright diamond eye. Where Classic shows a heart there is a tribar, where it shows stars squares
    flash, in sleep squares rise.
  - **Magic mushrooms** (#301) – a glowing forest floor seen in a trance: caps with spots and gills, threads of
    mycelium, clouds of spores; outlines breathe and waver, rings ripple outwards, colours run through the rainbow in
    neon (magenta, violet, green, orange). Only the pictures, nothing of taking anything. The eye has a wavering rainbow
    lid, the gills of a cap seen from below around the iris, ripples over the dream in it and lashes of mycelium with a
    spore at each tip; the brow is a wavering rainbow line. Around the eyes: mushrooms pushing up, a fairy ring, mycelium
    spreading, a cap floating like a jellyfish, spores rising, a rainbow wave. The faces of light are *amanita*,
    *mycel* and *ripple* (a spotted cap, a knot of threads or rainbow ripples on the forehead and, fainter, the jaw as a
    wavering rainbow line with spores with the hints; mushrooms, mycelium or rainbow bands where hair would fall, a
    closed mouth and the nose – two wavering lines and a spore – only in the rare moment). In a window the third eye
    looks out of the gills of a great cap, the mandala is the dream folded in a breathing circle inside rainbow ripples
    and a fairy ring, the impossible shapes run through the rainbow and a small mushroom walks the stairs. The night
    behind the eyes is great mushrooms rising, ripples or the spots of a cap; fire is tongues of colour; the trance is
    ripples flowing into an upright eye with a rainbow rim. Where Classic shows a heart there is a small spotted cap,
    where it shows stars spores burst, in sleep small caps rise. Around "you in the dream" no pure green is drawn (a
    phone may take it for the room behind the person).
  - **Organic** (#322) – growing things in neon on black, seen as in a trance: ferns unrolling and growing, blossoms
    opening, cells dividing, trees, leaves and their veins breathing, Turing patterns (the stripes reaction and
    diffusion leave) growing and flowing, corals branching, seed capsules opening. The eye sits in a blossom whose
    petals open and close a little with its breath, the iris has the double ring of a cell's nucleus over the dream,
    the pupil is a bud that breathes; the lashes are small fern tips still rolled at their ends, the brow a fern frond.
    Around the eyes: a blossom opening beside a cell dividing, a fern seen from above unrolling all round, a tree with
    leaves or a coral with opening polyps, a seed capsule opening as it floats, pollen rising, a frond unrolling, leaves
    circling an eye, a drop from which a sprout comes up. The faces of light are *bloom*, *fern* and *leaf* (a
    blossom, a fern tip or a leaf with its veins on the forehead and, fainter, the jaw as a stem with buds with the
    hints; blossoms, fronds or veins and leaves where hair would fall, a closed mouth and the nose – two lines and a
    bud – only in the rare moment). In a window the third eye looks out of a great blossom with ferns round it, the
    mandala is the dream in a breathing cell inside a wreath of leaves, fern tips and blossoms, the impossible shapes
    have buds at their corners and a cell creeps up the stairs. The night behind the eyes is great cells dividing, a
    Turing pattern growing or the veins of a great leaf; a window's sky is a Turing pattern with leaves; fire is
    tongues of living matter with pollen; the trance is cell walls flowing into an upright eye with fern tips round it.
    Where Classic shows a heart a cell divides, where it shows stars small blossoms open, in sleep buds rise. Around
    "you in the dream" no pure green is drawn. On a weak device it draws fewer points along every curve, fewer petals,
    leaflets and veins and a coarser Turing pattern, and all of it again once the device keeps up
    (`tests/js/worlds.test.mjs`).
- **Crossfading the worlds (#224):** two style worlds can show at once, one fading into the other – the same scene
  drawn in both and added up, like a double exposure: the eyes, the faces of light and a window's motif sit exactly on
  each other. The crossfade has a first world, a second one and how far the picture is on its way between them (0 % all
  of the first, 100 % all of the second; anywhere between, both stay mixed for as long as it is left there). The
  **worlds drift** moves it by itself, a MIDI knob can turn it by hand (slider target “Style worlds: crossfade”); the button “next style
  world” goes to the world after the one that shows most, all of it. Choosing another world never cuts: it comes in a
  short fade (about a second and a half). **A face of light is never mixed:** while two worlds are drawn, one of them
  draws the face – the one that shows most; when the other takes over, the face fades out completely and only then
  the other world's face fades in (see “Mostly only the eyes”).
  - **The band of worlds – how you steer all this:** in the panel (under “Trance: …”) and in Dream Control (card
    “👀 Dreamy Eyes”) the same small card, **Style world**:
    - **A row of small pictures, one per world** – each drawn by the world itself (its eye), its name under it. The
      world that shows has a ring, the one it is being blended with a dashed ring. **Tap a picture** to fade over to
      that world (the short fade above); the wandering then waits three minutes. With the keyboard: Tab into the row,
      the arrow keys move from picture to picture, Space or Enter chooses.
    - **A bar under it, labelled “first world → second world”:** how far the crossfade is – and a slider: **drag
      it** (finger or mouse; a tap on the bar puts the mix there) to mix the two worlds by hand, live. The mix stays
      where you leave it: the wandering waits three minutes, as after a tap on a picture (switched off, the mix stays
      for good). With the keyboard: Tab onto the bar, the arrow keys move it by 2 %, Page Up and Page Down by 10 %,
      Home and End go to either world; a screen reader hears it as “30 % Aurora”. The drift and the MIDI knob move
      the bar too.
    - **The switch “Wander through the worlds by itself”** turns the drift on and off, and three buttons set its
      pace: **slow**, **calm**, **lively**. Off, the three are greyed; on again, the drift has the pace it last had.
    - **One line that says what is going on:** “now: Classic → Bioluminescence · 32 %” while one world fades into the
      next; “now: Classic · next world in 0:40” while a world stays alone (it counts down); “Bioluminescence chosen ·
      wandering paused for another 2:40” after a tap or a MIDI button, “Mix by hand · wandering paused for another
      2:40” after dragging the bar or turning a MIDI knob to a mix of two worlds; “Classic · wandering off”; and “wandering
      rests while no Dreamy Eyes and no dream window are on” – the drift only runs while somebody can see it.
    - A world Dream gets later appears in the row by itself. Limits: the pictures are drawn once when the page opens
      (they do not move, and show an invented dream in the iris); while you drag, Dream hears the mix about 15 times a
      second, and old phones – which show one world at a time – change over when the bar passes its middle.
  - **Worlds drift – on in a new Dream:** Dream wanders from world to world by itself, through all of them in the
    order of the list and round again. Each world stays alone for a while, then the next one comes slowly: *slow* (a
    world every five minutes), *calm* (every two minutes – the default), *lively* (every 45 seconds) or *off*. You see
    the bar of the crossfade move with it. A hand on the worlds – a tap on a world in the panel or in Dream Control
    (also on the one that is showing), dragging the bar of the crossfade, a MIDI knob or button – makes the drift wait three minutes; then it goes on from where the
    mix was left. To keep a world or a mix for good, switch the wandering off. The drift rests while no Dreamy Eyes and
    no dream window is connected. “Reset” leaves all of this alone (it is for what shapes the AI picture).
  - **Old phones:** drawing two worlds in every frame costs about twice the time. A device that does not keep up
    therefore never shows a lasting mix: it shows the nearer of the two worlds and changes over in a short fade once
    the crossfade is clearly past the middle; the weakest devices (those that already draw with the least detail) go
    through black instead, so they never draw two pictures for one frame. Each page decides this for itself from its
    own frame rate (two worlds below about 33 frames a second for three seconds: one world from then on; it tries
    mixing again after a minute and a half, and waits longer each time that fails). So the same crossfade can look
    different on a new and an old device: a slow dissolve here, a change of worlds there. To look at one way on any
    device, add `?blend=mix`, `?blend=fade` or `?blend=dip` to the address of Dreamy Eyes or of a dream window.
  - **Measured** (the real pages in a headless Chromium, processor slowed four times, as for the worlds above):
    with one world Dreamy Eyes draw 34 frames a second in Classic and 23 in Engraving or Aurora, with a lasting mix
    of two worlds 10–11; a dream window at full resolution draws 8, 6 and 3 with one world and 2–3.5 with two. A mix
    costs a little more than both worlds together. Left to decide for themselves (processor slowed six times), the
    eyes and the windows went over to one world within a few seconds. Nothing was measured on a real old phone.
  - The eyes and the windows only hear of the worlds (the world, the second one, how far the crossfade is); their
    codes cannot set any of it, and neither can a guest.
- **Feminine eyes:** an almond shape with the outer corner a little lifted, a soft rose-violet eyeshadow with a little
  shimmer, a winged liner, full lashes that grow longer and curl towards the outer corner (a few fine ones below). **The brows
  come only with the hints** (see above) and show a feeling then: surprise (someone very close, waking up, a dream turning
  wild), joy (someone smiles at them), sadness (with the tear of light), doubt (one up, one flat, when they cross their eyes),
  a frown (rarely, in a dark wild dream) or curiosity – then they fade again. **Their look changes softly** every two minutes or so: rose, smoky (grey
  with a long wing), golden (with glitter), nymph (turquoise, long lashes) or doll (no wing, very long lashes, round
  brows).
- **Behind the eyes the dream shines through the night** – through drifting clouds, a huge breathing spiral of soft
  lights or a kaleidoscopic flower of rings; the masks change every minute or two
  or so (upright a little calmer), the dream behind them slowly
  zooms and wanders, a little brighter than on the stage. Every two to four minutes a **dream window** opens for 6–10
  seconds: the night opens wide and the dream shows clearly behind the eyes, then it softly withdraws behind the masks. Right behind the eyes it stays darker, so they stay clear.
- **Faces drawn in light, only hinted:** with the hints a face of light appears around the eyes, another one each
  time, and the eyes become its eyes – first its sign and, more faintly, its outline: the goddess's diadem of rays, the cat's ears, the snakes
  above Medusa's brow, the mermaid's crown of shells, the forest spirit's crown of leaves with the leaf on the brow and
  glowing spores, the moon priestess's crescent. In the rare moments hair and a closed mouth join them and the outline grows fuller,
  clearly (flowing hair, twitching whiskers, writhing snakes, hair like seaweed, vines, a veil and long earrings) – and
  the goddess's line of a nose, the cat's little nose. The dream fills the lines. **A face is never squashed:** it has
  one size, that of the eyes, upright or across; on a wide, low screen its chin and the ends of its hair run off the
  edge instead of being pressed into the picture.
- **You in the dream:** whoever stands in front is mirrored in the iris – faintly all the time, and every two or three minutes
  for a few seconds very clearly, as in real eyes: then it is the person alone, cut out from the room (on the
  phone) and running out softly at their edge, the face as the camera sees it, and behind them the iris keeps dreaming. Now and then (every four to eight
  minutes, only while someone is there) the person appears as a **moment**: first in the two pupils, as if seen through
  them, then the windows open and for 3–4 seconds they stand in a soft cloud in the middle of the screen, a little
  smaller and lighter than a painted face – **seen as in a dream, not as a photograph** (#229): the whole picture
  wavers gently as through water or the shimmer over a fire (the face less than what is around it), the person has no
  outline but **runs out into mist**, with a delicate fringe in the dream's colours, and they come soft and blurred.
  **In the middle of the moment the face is clear for a second or so – the real camera picture, so people recognise
  themselves** – then it blurs again. Around them is the dream: the dream's picture instead of the room, a soft glow,
  fireflies, and sometimes a wreath of blossoms, a mandala behind the head or veils of mist. Then the picture does not
  simply fade: within two or three seconds it **comes apart into the dream** from the outside in – its pieces are
  drawn out into drifting streaks and leave sparks, the face last, the fireflies fly away, and at the end the mist
  that is left blows away – while the eyes return (about 9 seconds in all). On a weak phone the picture is drawn
  smaller and wavers in coarser strips; it stays smooth. **Someone who just comes** (after a while with nobody) is greeted
  at once – very clearly in the iris or with this moment, in turn.
  **What happens with the camera picture:** all of this is drawn on the phone itself, from the live camera and a mask
  of the person found there (selfie segmentation, about 250 KB); no picture and no word about who stands there is sent
  for it, and nothing is kept. The dream look is drawn too, not computed: plain canvas drawing on the phone (strips
  moved a little aside, a small copy scaled up for softness), no model and no AI. The AI does **not** repaint people: the dream portrait the Mac used to paint from the
  eyes' camera picture is gone (and `DREAM_YOU_EVERY` with it) – the Mac paints only the fantasy faces below, from
  words. The one thing that leaves the phone is what Dreamy Eyes are for: the front camera you lend to the dream
  (below, “One camera at a time”), passed on to the stage as it is and kept nowhere; tests guard both.
- **Now and then they mirror you:** for a few seconds, every two or three minutes while someone stands in front, the eyes
  copy their expression – a blink or wink (the matching eye), a squint, eyes opened wide, raised or lowered brows – then
  they go their own way again.
- **Your silhouette as a mask:** now and then, only while someone is there, the dream shines through the outline of
  the person in front (selfie segmentation on the phone, about 250 KB, nothing is sent or kept).
- **Dreamy loves fire ❤️‍🔥 (#162, #218, #233):** when the camera sees flames, the eyes are enchanted. What counts as a flame is
  strict, so that a warm room is no fire: very bright, saturated orange-to-yellow light (close to the rule of #162) with
  a core as bright as the camera can show, that **flickers the way a flame does** – its size and its shape both keep
  changing, irregularly, and in a larger flame its outline too (taller, wider, leaning) – for most of a second (about
  0.85 s) before the eyes believe it. Found on the phone, about 15
  times a second. No fire are: a still orange lamp, a lamp while the phone is touched or carried, a lamp being dimmed,
  warm walls and a dim warm room in a noisy camera, the camera hunting for its exposure, warm LEDs beating with the
  camera's shutter (they go up and down evenly and keep their shape), a screen with warm moving pictures, a face or a
  hand in warm light, even when it moves or waves (its light goes up and down evenly), a warm light pulsing with music
  and a lamp that flickers a little in a phone held in the hand (both keep their outline), and a wall in warm room light
  with a person moving in front of it (the head tears its light apart and joins it again, and a wall is larger than any
  flame: warm light over more than a quarter of the picture is a wall). A candle held in front of such a wall is found. A small flame counts only when it is swung (poi); a small flame standing far away, or a flame that
  does not flicker at all, is no more than a lamp.
  **To see what the eyes take for fire in your room:** open Dreamy Eyes with `?debug` at the end of its address (after
  an existing `?…`: `&debug`). A corner then shows the camera sample in grey, warm light in yellow (its bright core
  white) and what counts as fire in red, with the numbers beside it: how sure they are (fire from 0.70), the strength,
  and for the liveliest patch its size, the share of its core and its jumps (fire above 4.1).
  - **They follow the fire at once.** Their gaze goes where the flame is in the picture (within about a tenth of a
    second) and stays on it while it moves. Everything follows its **strength** without steps: how wide they open, how
    high the flames stand at the bottom of the screen (highest on the flame's side), how many embers rise, how deep the
    blush is. When it **flares up** (or catches) the pupils widen, a shower of sparks flies in from where the flame is
    and the night glows for a moment. When it **dies down** they grow calm: the lids sink, flames and embers thin out;
    once it is gone (1.5 s without) a moment of longing – then they go on as before.
  - **Their mood changes every 10–20 s** with much fire or a flame that dances – a lone candle is taken more gently (up to
    20–40 s a mood, a few sparks only) –, never the same twice in a row: **spellbound** (wide open, a hypnotic pupil –
    see below), **playful** (star pupils, a wink now with one eye, now with the other, sparks flying from it),
    **dreamy** (half closed, embers drifting in the iris, the gaze drifting after the flame), **in love** (glowing heart
    pupils that beat, little burning hearts, the deepest blush) and now and then the **fire spirit**: while the fire
    lasts the Mac paints her anew (at most once a minute, as before) and she comes burning through the pupils; every
    other painted face is surrounded by flames and embers meanwhile.
  - **They get used to it.** A fire that only burns on becomes the background after about 30 s (fading over the last
    8 s): low flames, a few embers, embers in the iris – and the eyes look around, at people, have their moods and
    visitors again. Flaring up or a flame that wanders (poi) makes it all new at once, with the next mood, for 6 s
    before it fades again; a fire that keeps moving never becomes the background. Nobody falls asleep beside a fire.
  - Nothing of this asks the Mac for more: the phone finds the fire itself in a 96 × 72 sample of its camera (about a
    millisecond per look with the processor slowed down four times), and all it draws are a few more dots.
- **Rarely a trance – the third eye 👁 (#172):** when much is intense at once – the dream much livelier than usual
  and someone looking at the eyes for a while or seen lately (or fire, mirroring, the dream window, petting) – or the
  dream simply stays that lively for about 8 s (in a dark room the camera may see nobody) – and at most about every 12
  minutes (now and then without a reason): the two eyes calm down and close, a glowing third eye opens above them with
  an iris of the dream, mandala rings turn against each other around it, a tunnel of rings flies towards it, then
  everything is pulled spiralling into its pupil and the dream shows large and clear through it; it closes into a
  glowing dot that fades, and the two open again (about 18 s, drawn on the phone only). In Dream Control on the card
  “👀 Dreamy Eyes”: **👁 Trance now**, and how often it may come by itself (only by hand, rarely ≈ 25 min, now and
  then ≈ 12 min, often ≈ 5 min; kept in `~/.local/state/dream/eyes.json`); on the Mac the same in the panel under
  “Output” (button, choice, key **E**). Before it opens, the third eye can be sensed: while petting deepens (from about
  4.5 s on) it shows faintly and opens a crack, more and more – and now and then it shimmers through for a moment by itself.
- **Touch the screen:** they look at your finger and follow it; a soft light glows under it, a ring of light opens where
  it lands and a trail of sparkles follows it; poke an eye and it
  flinches shut (three quick pokes and they frown and cross their eyes); stroke over the screen (anywhere) and they half close
  contentedly, with heart pupils – keep petting and it grows: they blush, little hearts rise, a rosy glow and a purr,
  by the time of petting – blushing after about 2 s, hearts
  about 3 s, a glow about 5 s, a purr about 6 s – and after about 10 s of petting the third eye opens (the trance, see below); it ebbs away when you
  stop; tap the night and a bloom of light opens there, a double tap makes them sparkle; a
  long press turns the iris into another world; two fingers apart or together widen or narrow the pupils.
- **An organic rhythm:** a temperament that drifts slowly over minutes – sometimes calm and dreamy, sometimes playful –
  sets how often moods, feelings, masks and apparitions come; nothing follows a fixed beat.
- **Now and then a face painted by the AI takes the eyes' place:** while Dreamy Eyes look on and the Mac computes
  locally, it paints a face about every 50 seconds – 24 dream faces in a shuffled round, about a third of them men:
  goddess, cat, Medusa, moon goddess, dryad, siren, fire spirit, ice queen, star woman, blossom fairy, oracle, clockwork
  lady, owl woman, masked lady, aurora, raven witch, nebula, and sun god, green man, sea king, star sage, faun, dream
  pharaoh and moon knight – in the mood of the dream's
  current prompt (a single quick AI step, about 0.4 s, the first one a few seconds; the stage barely notices). Every
  four to eight minutes one of them comes through the pupils: it appears inside them as if seen through mist – soft, pale, veiled, with no edge –,
  the two windows grow with glowing rims, turn a little and open into a **dream cloud** – the face inside soft puffs that
  drift and change shape, a glow of the dream around it, the dream still visible beyond – where it stays a few seconds,
  breathing, swaying and drifting a little; then it shrinks back into the pupils, and the eyes are there again.
  **The face is alive** (as in the dream windows, see "Living faces" below): it blinks, now and then winks, glances
  clearly to the side (the lids go along), lifts or knits its brows, smiles broadly with mouth and cheeks and turns and
  nods its head – a new expression every few seconds – and smiles along while the eyes are petted. For that the stage on the Mac (Dream or Dream Control open there) finds once per painted face where its
  eyes, brows, mouth and outline are, and Dream hands these points to Dreamy Eyes; the phone only moves them – it
  loads no model for it and the Mac paints nothing extra. With the points, the painted face's own eyes lie exactly on
  the pupils as it comes (in the pupils it looks straight out of them), and it stays five to seven seconds instead of
  three to five. Without points – no stage open on the Mac, or a picture in which no face is found (a cat, a mask) –
  the face is the still picture it used to be. A phone that runs short moves a smaller picture of the face less often,
  and the weakest ones leave the head still.
  The pictures stay in memory only and never go into the gallery; only the eyes (and Dream Control) may fetch them.
  `DREAM_AIMASK_EVERY=…` in `~/.config/dream/dream.env` changes how often one is painted (seconds); `DREAM_AIMASK=0`
  switches the painted faces off altogether (no fire spirit either: Dreamy Eyes never make the Mac load a model). With the cloud GPU
  there are no painted faces.
- **The pupils change shape:** a cat's slit while the cat's face of light shows, hearts when someone keeps smiling, stars when they
  are surprised, a turning spiral when they hypnotise (or are spellbound by a fire). About one time in four (#218) it is
  a soft shimmer instead of the spiral, never the same one twice in a row: lights turning like a mandala, lights sinking
  like snow, rings sinking into the depth, or a slow swirl – half transparent, in the dream's colours (like embers by a
  fire), breathing with the music's beat (without music: with the dream).
- **The iris is a world that changes** every minute or two: the dream itself, the dream folded into a kaleidoscope,
  a vortex of the dream with rings turning against each other, or a spiral galaxy in the dream's colours.
- **Moods now and then:** they wink, cross their eyes, roll them, hypnotise, shed a tear of light that bursts into
  stars, or sparkle. Nobody there for a long while and a calm dream: they slowly fall asleep and little z's drift up –
  whoever comes wakes them with a start (star pupils, sparkles). Livelier dream: more often.
- **Around the eyes** appear clouds, blooming light spirals, mandalas, growing fractal trees of light, fluttering light
  moths, iridescent bubbles, ribbons of northern light and little moons circling an eye – all in the dream's colours,
  more often when the dream is lively. If the phone runs short, these go first (never the camera); if it is still short,
  the eyes are drawn with fewer pixels (a little softer) until it keeps up again – easier on battery and warmth.
- The face model (about 4 MB) is fetched once by the Mac with the other movement files and cached in
  `~/.cache/dream/mediapipe`.
- **Setting up:** Dream Control → card **“👀 Dreamy Eyes”** → “Show the code for the eyes phone” (or on the Mac: panel →
  “Output” → **👀 Dreamy Eyes**) → scan it with the eyes phone. Once on that phone: install Dream's certificate (see “Dream Control over https and as an app”) – the browser
  gives the camera out only over https. Tap **“Open the eyes”** (fullscreen, the screen stays on; with `?debug` in the address the page stays a window). To keep it there:
  Android “App pinning” (Settings → Security → App pinning, then pin the browser via the app overview), the phone on
  power, in a holder at eye height.
- **Its code may only lend the front camera** and see the dream – no settings, no commands, nothing that costs money; it
  does not even learn the prompt. Beside the small picture of the dream it is told two numbers: the master brightness
  and (#218) the music's beat, a pulse between 0 and 1 – never what the stage tells its output windows (effects, fades,
  prompts); a guest's preview hears no beat. Of the painted faces it gets the pictures and (#230) where each has its
  eyes, brows, mouth and outline – nothing else. Its key is its own (`~/.local/state/dream/eyes-token`) and a cookie of its own, so
  trying the eyes on your own phone never replaces Dream Control.
- **One camera at a time:** the stage shows “👀 Live camera: Dreamy Eyes”. In Dream Control the card “This device” says
  who lends the camera, **■ End** stops it (the eyes say so and wait for a tap; the panel has the same **■ End** below
  the camera choice), and starting your own live camera
  takes over. The stage then goes back to the dream, never to the Mac's camera by itself.

<sub>[↑ Contents](#contents)</sub>

---

## Dream windows – old phones and tablets as windows to the dream

<p align="center"><img src="docs/images/windows.webp" alt="Six dream windows, the dream drifting through each as clouds: a large eye, a painted face, a Penrose triangle, the endless staircase, the third eye in its triangle and a mandala" width="840"></p>

Any number of old phones and tablets around the room become windows to the dream. Nothing to assign, no roles: every
window shows **one large, living motif**, the dream drifts around it as clouds, and now and then a motif wanders from
one device to another.

- **One large motif per window:**
  - a **large eye** – the very eye of Dreamy Eyes: iris fibres, lids, lashes, and a brow only with the hints (#220:
    every minute or two, by Dream's clock – both eyes of a pair raise theirs together). It looks
    around, blinks, its pupil widens in a dark dream and with the beat, and its iris is the dream – plain, folded into
    a kaleidoscope, a tunnel or a galaxy; rarely (about one time in ten, every 47 s) its pupil hypnotises for a few seconds (#218: the
    spiral or one of the soft shimmers in turn, breathing with the beat – the same in both windows of a pair);
  - a **pair of eyes across two devices**: one eye each, looking and blinking together;
  - a **dream face**: a face painted by the AI, alive (see below);
  - **impossible shapes**: the Penrose triangle, the endless staircase (a light climbs it and never arrives), the
    devil's fork and the impossible cube – slowly turning, every face filled with another part of the dream;
  - the **third eye** in its triangle of light, and a **mandala**: the dream folded twelvefold under turning petals.
- **The dream as clouds:** the dream is no picture in a frame. It shines through soft fields of cloud that drift, turn
  and tear open, with darkness between – no rectangle, no hard edge. The clouds swell with a breath all windows share
  and glow on the beat. Small beings of light (moths, bubbles, northern lights, little clouds) drift through and on
  into the next window.
- **Wandering:** every one to three minutes a motif dissolves into clouds and forms again on another device a few
  seconds later; the device it left gets a new one. Dream hands the motifs out by itself, and no two windows show the
  same one at a time – except the pair of eyes, which now and then opens in two windows next to each other (in the
  order they connected) and later moves on or closes. Only with more windows than motifs (nine or more) one is shown
  twice. A single window changes its motif the same way. `DREAM_WANDER_EVERY=…` in `~/.config/dream/dream.env` sets
  the shortest pause in seconds (default 60; the longest is three times that) – e.g. 10 to watch it while setting up.
- **Living faces:** where a painted face has its eyes, brows, mouth and outline is found **once per painted face, on
  the Mac** – by the stage, in a background worker, with the face model Dream has anyway (well under a second per
  face; the stage's own drawing never waits for it) – never by a window and not again for another window. The 82
  points travel with the face (under 1 kB). Every window moves them itself over a net of triangles: it blinks, lets
  its gaze wander, smiles, lifts or knits its brows, breathes and tilts and turns its head – clearly to see, but
  natural, like a painting that is alive (the same expressions as in Dreamy Eyes, #230). A picture in which no face is found (a cat, a mask), or one painted while no stage is open, is shown
  still.
- **One organism:** all windows breathe together and pulse to the beat, and now and then a wave of light runs
  through them in turn. When Dreamy Eyes go into trance, the third eye opens in every window too (and the painted
  faces close their eyes); when someone pets the eyes, a rosy shimmer runs through the windows and the faces smile.
  They dim with the stage's master fader.
- **Light on the Mac:** Dream only says which motif a window shows (its kind and a random number, about a hundred
  bytes per change); every window draws by itself. The Mac's work does not grow with the number of windows: the
  points of a face are found once, whoever looks.
- **Old devices:** a window that can't keep up draws with fewer pixels (in four steps, down to about a third), with
  coarser clouds (a smaller field, no fine wisps, every other frame), moves a face less often and folds the mandala
  eightfold – and goes back up when it can. Everything is drawn with the plain 2D canvas; it needs no WebGL and no
  certificate (plain http in the home Wi-Fi), and it keeps the screen on.
- **Setting up:** panel → “Output” → **🪟 Dream windows** (or Dream Control → card **“🪟 Dream windows”**) → scan the
  code with each device and tap its screen for fullscreen. The output line in the panel counts the connected windows.
- **They only look:** a window's key (`~/.local/state/dream/window-token`, a cookie of its own) opens the window page,
  the dream's pictures and the painted faces – no settings, no commands, no camera, nothing that costs money. Where
  a face has its eyes only the stage on the Mac may say, never a window.

<sub>[↑ Contents](#contents)</sub>

---

## Movement

Movement detection is **built into Dream**: the stage detects movement itself on the camera picture, without a second
program, a picture stream or OSC. That saves a lot: the earlier flowtrack program alone needed more than one CPU core
(measured 115–135 %), the built-in detection in the browser about 7–10 % extra, the graphics chip does the rest.

**One engine, one mode at a time.** Everything that moves the dream runs through one movement engine: every
source feeds one stream of features (energy, tempo, opening … – see [Dance](#dance)), and one table says what a
movement does. A **mode** is nothing but a preset of that table – which sources it listens to, which targets it
moves, at which thresholds. Choose it in the Movement card (also in Dream Control); the modes exclude each other:

**The Movement card** – one card for all of it (it replaces the earlier cards “Movement”, “Dance” and “Direct
interaction”):
- **Off · Mood · Flowtrack · Dream Dance** – four buttons, one mode at a time (arrow keys walk through them). The
  part of the card below changes with the mode and keeps its height:
  - **Mood:** the slider **Strength** (0 = nothing … 3×), the **Energy** bar of the room (it follows at once; a small
    mark holds the last peak for a moment; beside it a word: still, calm, moving, lively, wild – or “no source”) and
    “**also use the Mac's camera**”. Switching the mood on and off is one click on **Mood** or **Off**.
  - **Flowtrack:** what Dream detects right now – the kind, values a second, whether someone is there –,
    **Automatic: ON/OFF** and what the automatic chose and why (see [Flowtrack](#flowtrack)).
  - **Dream Dance:** the recognised gesture with how sure Dream is and your tempo, the **traffic light** (what blocks
    the dance), the **clutch**, the **movement set**, **whose measures** the dance reads with (see
    [Your measures](#your-measures--calm-and-wild)) and the slider **Strength** – all effects of the dance together
    (see [Dream Dance](#dream-dance-the-page-the-clutch-the-sets)).
- **Page ↗** opens the page of the mode in a window of its own, for a second screen: Flowtrack and Dream Dance have
  one, the mood needs none.
- **Sources** – one chip per kind, see below.
- Folded away below: **Camera and detection** (the kind of detection, the camera, light and marker colours, fingers,
  ⚡ Fast, calibrating, subtracting the projection, diagnostics, the pose) and **What a movement does** (what Dream
  sees, the table of the mood or of Flowtrack – Dream Dance says it in sentences on its page –, the directness of the
  hands and “Mirror”).
- **Dream Control** has only the four mode buttons and the strength of the mood and the dance (“Movement – strength”). The kind of
  detection, the camera for movement, ⚡ Fast, the directness, “Mirror” and the pose are set in the panel on the Mac
  (the main control), and the pages are the Mac's. Whatever Dream Control offers of movement, the panel offers too
  (a test checks it).


| Mode | What it is for | Listens to | Mac camera |
|---|---|---|---|
| **Off** | movement does nothing, no camera, no work | – | off |
| **Mood** | the energy in the room moves the dream – no gestures | Dreamy Eyes, a phone or wristband that sends its motion; the Mac's camera only with “Mood: the Mac's camera too” | only when ticked |
| **Flowtrack** | one performer with fire, LEDs or hands: the effects sit at the person | the Mac's camera, a wristband or phone on the arm | on |
| **Dream Dance** | your dance steers the dream: features and gestures | the Mac's camera, a wristband or phone on the arm | on |

A change of mode fades: the old mode's effect goes out while the new one's comes in (a good half second), never a
jolt. The Mac's camera is opened only for a mode that needs it and closed when none does. Dream remembers the mode
across a restart, like the autopilot.

**Sources.** The card shows what can send movement as chips, one per kind: its light is on while values come (with
how many a second; how sure they are is in the tooltip), a tap switches that kind off or on again, and a kind the
mode in use does not listen to stands pale:
- **Mac camera** – hands, pose and fingers, fire and LEDs, LED markers (the kind is chosen under “Camera and
  detection”).
- **Dreamy Eyes** – each phone works out on itself how much moves in front of its front camera and sends only that
  number (about five times a second); no picture is sent or kept for it. Several eyes count as several sources.
- **Phone (Dream Control)** – the phone that lends its motion ([Live camera and motion](#live-camera-and-motion-of-the-control-device)).
- **Wristband/glove (OSC)** – whatever sends sensor values to port 7020 ([Sensor input](#sensor-input-movement-in-the-dark-phone-on-the-arm-later-a-wristband)).

Dream windows are no source. The **energy of the room** is the mean of all sources the mode listens to, weighted by
how sure each one is – one lively phone does not rule a quiet room.

**Mood** in short: energy acts at once on the push of the picture, the afterglow and the tempo of the effects, gently
(over a second or two) on the transformation and on the prompt between its calm and its wild words; a still room
calms the dream. **Strength** in the card sets how much of all that (0 = nothing … 3×; a MIDI controller can turn
it: target “Mood: strength”). It needs no camera on the Mac: Dreamy Eyes or a phone are enough.

**Nobody there, someone comes** – that is Dreamy Eyes' alone, and only in the mood (the mode that listens to them):
when nothing has moved in front of any pair of eyes for about 12 seconds the dream calms down (slower, softer), and
when someone comes it wakes with a light impulse. Dream reads it from the energy the eyes send anyway – a number,
nothing else of the person. The Mac's camera never does this: a performer who steps out of its picture does not calm
the dream, and stepping in gives no impulse. Without Dreamy Eyes (or with the eyes switched off as a source) there
is neither.

**Settings of earlier versions** are carried over on the first start: the switch “Movement: ON” becomes the mode
(fire/LED → Flowtrack; hands or markers → Dream Dance, or Flowtrack if “Dance steers the effects” was off), and what
was ticked in “Direct interaction” and “react to movement” stays on as rows of the table.

Beside the mode the kind of detection for the Mac's camera:
- **Hands (AI):** a body model (MediaPipe Pose, runs on the graphics chip) finds both hands, also in half-light. The
  very first time Dream downloads the model once (about 15 MB, to `~/.cache/dream/mediapipe`), then everything works
  offline. The point follows one hand: when the model loses it for a moment it does not jump to the other hand, and a
  point that turns up far away for a single frame is ignored. The model needs the upper body in the picture; if the hands still jump, look with
  **D** (diagnostics) at what the camera sees – a screen or the projection in the picture can show figures it takes for
  a person.
- **Fire/LED/light trails:** bright points in the picture, up to four. The threshold follows the room's brightness: in
  the dark a torch is enough, in a bright hall only really bright lights count.
- **LED markers (2 colours):** a glowing marker on each hand, followed by its colour without any AI model – see
  [Dance](#dance).

**Calibrate (camera ↔ projector):** if the camera stands at an angle or to the side, effects, painting and light land
a little beside the person without matching. **📐 Calibrate** in the Movement card under “Camera and detection” (movement must be on, camera and
projector fixed): stage and output window turn black and show four white points one after another; Dream finds each
point itself in the camera picture (it compares the picture with and without the point) and measures the delay
projector → camera on the way. If the camera does not see the projector (infrared camera), hold a lamp at the point or
click it in the camera picture of the diagnostics (it opens by itself for this). Afterwards all movement values –
points, hands, skeleton, light trails – lie in the projector picture. The calibration is saved, **Reset** deletes it,
**✕ Cancel** ends the run. Calibrate again after moving the camera or the projector.

**Subtract the projection** (checkbox below Calibrate, needs the calibration): a normal camera also sees the
projector's picture – the light detection would take bright parts of the projection for fire, changing pictures for
movement. With the checkbox Dream subtracts its own picture: it knows exactly what it shows, maps it into the camera
picture with the calibration, takes the picture from before the measured delay (±40 ms leeway), matches the brightness
itself and subtracts it from the light detection and the movement tracking. The hands AI gets the unchanged picture
(the projection hardly disturbs it). The diagnostics (D) show how much is subtracted. In a test with a simulated
projection the false detection fell from over 80 % of the pictures to 0 %, a light point was still always found. An
infrared camera does not need it (it does not see the projector at all).

**Camera for movement** (next to the switch, in the panel): “as picture” or its own, e.g. an infrared camera
with an IR lamp that sees in the dark and does not notice the projection, while the normal camera gives the picture.
Dream remembers the cameras by name, also across a restart. If a chosen camera is not connected, it stands in the list
with “(not connected)”, Dream takes the default camera meanwhile and says so; when it is plugged in, Dream switches by
itself. The names appear once the browser was allowed to use a camera.

**More reliable light:** in the fire/LED mode Dream searches at 320×180 (small, distant LEDs are found). **Light
colour:** “anything bright” (fire, any LED) or an **LED token** in green, magenta, blue or red – then only that colour
counts, lamps, windows and white walls no longer disturb (in a test with a bright room and a window: “anything bright”
stuck to the window 86 % of the time, the green token was found in 100 % of the pictures). Best a colour that rarely
occurs in the visuals. **Short exposure:** where the camera lets the browser do it, Dream sets a short, fixed exposure
in the light mode – the room turns almost black, only lights remain, hardly any motion blur; for hands it goes back to
automatic. The diagnostics say “short exposure” or “the camera allows no fixed exposure” (some cameras, e.g. the
iPhone, do not allow it).

**Fast movements:** the camera runs at up to 60 pictures per second, every picture is analysed. The AI model computes
at most about 30 times per second (less on slower graphics); in between, and when a fast hand is only a blurred
streak, Dream follows the moving pixels (picture difference) near the hand – speed and direction are kept. A prediction
makes up for the delay: without calibration 80 ms, with calibration exactly the measured delay projector → camera plus
the computing time (at most 150 ms, so a jolt does not overshoot).

**Delay (latency) – where it comes from and what helps:** the last line of the diagnostics (D) shows how old the
camera picture is, how long the detection computes, the measured delay projector → camera (after calibrating) and the
prediction.
- **⚡ Fast (dance/flow)** in the Movement card under “Camera and detection” (in the panel only): the movement values follow at once instead of
  calmly smoothed, smoothing off, 1 step and 384 px (more AI pictures per second), little dream share. Pressing again
  restores the previous values; the switch survives a restart.
- **Visible at once** are the effects, touching and light (60 pictures/s, to the output window 60 times a second).
  Everything the AI paints anew (painting, content, pose) always has the delay of one AI picture.
- **Movement at once in the picture** (#282, Movement card, right under the state line): between two AI pictures the
  shown picture itself bends where you move – what lies around a hand, an elbow or a knee is pushed the way it goes
  (a little ahead, so it makes up for the camera's delay) and settles back within about half a second when you stop;
  the AI follows with its next picture. With “Hands (AI)” the skeleton's joints push (nose, shoulders, elbows, wrists,
  hips, knees, ankles), with lights and markers the points the detection sees. The slider sets how far (off by default – it is the
  groundwork for the datamosh, #245; pull it up to try it); when it acts is a row of the mode's table, “Someone is there → Picture moves with you at once”
  (Flowtrack, and every set of Dream Dance – there only while the clutch is in). A still body moves nothing (the
  detection's jitter is ignored), no shift is longer than 8 % of the picture, and a point that jumps (a light lost and
  found elsewhere) is taken for a new one, not for a fast movement. The output windows bend alike (the field travels
  to them, about 1.5 kB, at most 30 times a second while something moves). It needs WebGL 2; the Canvas 2D drawing and
  the Syphon source show the picture unbent. Together with **⚡ Fast** (384 px, more AI pictures per second) and
  **Sharpness when enlarging** the picture reacts at once and stays crisp. The field (`static/motionfield.js`) also
  keeps the velocity per cell – the base a datamosh effect can smear the picture along.
- **Smoothing** drags the picture behind (at 45 % about half a second) – for dance set it to 0. **Transformation 0**
  shows the camera picture without AI at the full frame rate; even 0.02 sends every picture through the AI.
- **A USB camera** instead of iPhone/Continuity (often saves over 100 ms), best with 60–120 fps. **Projector** in game
  mode if it has one; the stage directly on the projector saves the transfer to the output window.

**Poor light:** for the detection Dream brightens the camera picture automatically (up to ×4) and raises the
contrast; the thresholds for hands are low, a smoothing (One Euro filter) prevents jitter. The picture on the
projector does not change.

**Off really means off:** camera closed, no detection; movement, diagnostics, pose and direct interaction have no
effect and cost nothing. If there is no camera or no model, the stage shows a red warning at the top. **Key D** shows
below the preview what the detection sees: the camera picture faintly in the background, the points with their trail,
speed, values per second, light (how much brightened), “fast (blurred)” when the picture-difference tracking helps,
and the model's computing time.

**Direct interaction** (modes Flowtrack and Dream Dance): the hands act exactly where they are – at once and fitting
the content. Each of the following is a **target of the table** (“What a movement does” in the Movement card: rows
“Someone is there → Paint …”, with a switch and a strength each), so a mode's preset decides what the hands do;
“Directness of the hands” and “Mirror” stand below the table.
- **Paint:** the hands draw glowing trails in the colours of the picture under the hand (faster = wider and brighter).
  The trails appear at once and go into the next AI picture – the AI dreams them on to fit the prompt: with fire into
  tongues of flame, with an ocean into waves, with cosmos into star trails. They fade after about a second.
- **Touch:** the hands push and swirl the picture like a liquid, at the full frame rate; the AI paints the swirl on.
  When you let go, it glides back.
- **Content reacts to energy:** for each prompt the language model (Claude, else the local one) writes a calm and a wild addition fitting
  the scene (ocean: “moonlit waves, soft mist” ↔ “raging tempest, crashing waves, foam”; visible in the panel). The
  faster the hands, the more the content turns wild – not just “more effect”. Without a language model general additions apply.
- **Impulses:** a fast hit or an abrupt stop sets off a wave with a bright core exactly at the hand, in the picture's
  colours; the AI dreams it along.
- **Light in the dark** (off by default): the dream is bright and alive only around the hands, the rest lies in the
  dark – the faster, the larger the light circle. Fits fire and poi.
- **Directness** controls it all (0 = off), **Mirror** flips left/right if the camera sees mirrored.
- **Movement shapes the effects** (the more direct, the more; 0 = as without movement): tunnel, kaleidoscope, mandala,
  waves and feedback have their centre at the hand and move with it, fast hands make the effects stronger and faster,
  calm ones let them fade. The swipe direction sets the turning direction of kaleidoscope and mandala and the
  direction of the RGB shift. A hit or abrupt stop is a beat from the movement (effect push and a short flash). If no
  effect is chosen, movement brings a light effect of its own from about half directness (RGB shift and afterglow)
  that vanishes when still. Projector and Wi-Fi output show it too. Clearest with “On: hands by AI” and a little less
  drift.

**Diagnostics:** key **D** (or “Diagnostics below the preview” in the panel) shows below the preview what the
detection sees: a small map (the camera picture faintly behind) in the picture format with the tracked point and its
trail, all points and the cross the dream turns around, next to it speed, spread, values per second, light and whether
someone is there. The picture itself stays free; the display does not go to the output, Syphon or the AI. Switched
off, it draws nothing and frees its memory. #282: the last lines show the AI's pictures per second and the display's
frames per second, how long a movement takes into the picture – at once (camera + detection + about two screen
frames, while “Movement at once in the picture” acts) and through the AI (plus the time from one AI picture to the next,
a rough guess) – and how strongly the picture is bent right now; the map shows the motion field as cyan arrows (four
times as long as the shift). With the panel hidden (H) the diagnostics are not visible either.

While the Mac's camera runs, the rules below apply (who is there – “nobody there calms the dream, someone coming
gives an impulse” – is not the Mac camera's business but Dreamy Eyes', see [Movement](#movement)). The **effects**
follow movement at once through the table (see [Dance](#dance)). The slow AI
sliders follow only with the row “**Someone is there → Movement pushes the AI sliders**” switched on (off by default;
the row's own slider sets how strongly): then the
movement makes a pull of its own around the tracked point – also in camera and video mode and when zoom and rotation
are at 0; while moving, more of the previous dream picture flows along. The values are smoothed, a calm hand gives a
calm dream:
- **x/y** of the tracked point becomes the centre of zoom pull and rotation – the dream swirls around fire, poi or hand.
- **speed** → stronger transformation, faster rotation and colour drift.
- **spread** (distance of props/hands) → more zoom.
- **Rules** trigger scene changes if you want: “Fire on” (someone/something there, 0.3 s), “Fire off” (2 s nothing),
  “Fast” (speed above 1 for 0.5 s, at most every 4 s), in `~/.config/dream/motion.json`:

```json
{"rules": {"Fast": "next", "Fire on": {"playlist": "Fire"}, "Fire off": {"playlist": "Calm"}}}
```

<sub>[↑ Contents](#contents)</sub>

### Dreaming light trails (input “Light trails”)

Switch movement on (best fire/LED) and choose the input **“Light trails”**: Dream draws the light trails itself
(orange, glowing, fading after about a second), and the AI dreams on the real fire, poi or body trails – dragons, mist,
tendrils, depending on the prompt. Tips: transformation 0.65–0.8 (the trails are bright on black, the AI needs some
freedom), dream share 0.3–0.5 for flowing transitions.

### Keep outlines (ControlNet)

In the card “Input & prompt” (with camera, picture, video, light trails): **Keep outlines (the body stays
recognisable)**. Dream takes the outlines (thin edge lines) from the input picture and gives them to the AI as
guidance: body, arms, furniture, stage stay recognisable even with a strong transformation, only surface and content
are dreamed – the most direct link between your movement and the picture. **Outline strength** 0.6–1.0 is a good range
(more = closer to the camera picture, less freedom for the dream; from about 1.2 even a face stays line for line). **For a
lot of dream in clear shapes: Transformation 0.8–1.00, outline strength 0.6–0.8.** The transformation acts evenly over its
whole range: the AI starts from exactly as much of the input picture as the slider says, also with a single step per
picture (before, everything from 0.5 to 0.99 looked the same). Combines with “Pose shapes the figure”.

Drawbacks: the first time Dream loads an extra model (SD-Turbo ~0.7 GB, SDXL-Turbo in the cloud ~2.5 GB); every picture
needs a little more computing time (measured on the Mac 275 → 296–318 ms) and memory; the outlines come from the whole
picture, so also from room and furniture, not only from the body; in the dark (noisy camera) they get more restless.
Best with a cloud GPU.

### Pose shapes the figure (ControlNet)

With the movement kind “Hands (AI)” Dream knows the person's whole skeleton and draws it in OpenPose style. Switch on
“Pose shapes the figure”: a ControlNet makes a figure appear in the dream in exactly this posture – it dances along.
The prompt decides *what* kind of figure (e.g. “dancer made of glowing fire ribbons”). “Pose strength” sets how
strictly the posture is kept (0.8–1.2 good).

- Locally with SD-Turbo: ControlNet `thibaud/controlnet-sd21-openpose-diffusers` (~0.7 GB, downloaded once), about
  0.5 s per picture on the M2 Max – jerky, but clearly visible.
- In the cloud with SDXL-Turbo: `xinsir/controlnet-openpose-sdxl-1.0` (~2.5 GB, Apache 2.0) – more fluid and nicer.
- Pose does not raise the transformation: the figure comes only from the pose strength. With a strong transformation
  the stage pulls the starting picture a little towards grey so that the figure stands out against the colourful
  dream; with a gentle one the picture stays as it is. **The figure shows from a transformation of about
  0.7** (measured with SD-Turbo), fully from 0.9; pose strength 0.8–1.2. The line below the slider says so.

### Depth shapes the figure (ControlNet)

In the card “Input & prompt” (with camera, picture, video): **Depth shapes the figure (posture and place stay)**. Dream
works out how near every place of the input is and gives that to the AI as guidance: people, animals and things keep
their place, posture and size, while surface, clothes and background are dreamed anew – freer than with the outlines,
which also keep every fold and every pattern of the room. It needs no skeleton and works with any motif.

- **Put “Transformation” at 0.8 or more.** The depth shapes the picture from about 0.7; at 1.00 the AI takes nothing of the
  input picture but its depth. Below, the AI keeps to the input picture and the line below the switch says so.
  (Music and movement lift the transformation to 0.95 at most – the last step is only made by hand.)
- **Depth strength** 0.35–0.8 is a good range, 0.5 the start. Low: a wolf may become a dragon with wings; high: it keeps
  the wolf's shape.
- Combines with “Keep outlines” and “Pose shapes the figure”; the outlines then hold the details too.
- **The depth** is the one of the [depth light](#depth-light-light-in-the-room-of-the-picture): clips and pictures bring
  theirs along, the camera's is worked out live on the Neural Engine, not on the graphics card. So it needs a Mac with
  Apple chip, also when the cloud paints – the small map (about 10 KB) then travels there with the picture. Nothing of
  it is stored. Without depth the dream goes on as before, and the line below the switch says why.
- **The model** comes in the background at the first use, and the dream goes on meanwhile: SD-Turbo
  `thibaud/controlnet-sd21-depth-diffusers` (~0.7 GB), SDXL-Turbo `xinsir/controlnet-depth-sdxl-1.0` (~2.5 GB, Apache 2.0).
- **What it costs** (M2 Max, SD-Turbo, 16:9 at 512, one step): 290–300 → about 385–395 ms on the graphics card per
  picture; with the camera 3.0 → 2.3 pictures per second, a still picture 2.7 → 2.1; with the outlines on top about 490 ms.
- **With SDXL-Turbo** it looks finer and follows just as well; 0.35–0.6 is the good range there, from 0.8 the colours get
  hard. Tried on the Mac: about 490 → 690–720 ms per picture, with the camera 2.0 → 1.4 pictures per second, about 10 GB
  of graphics memory. How fast it is on a cloud GPU is not measured yet.

## Flowtrack

**Flowtrack** is the movement mode for the performance of **one person** – flow, fire, poi, dance: the effects sit at
the performer (the centre of the effects, painting, touching, impulses, light in the dark), and an **automatic** sets
everything for following exactly that one person.

**The automatic** (on by default; **Automatic: ON/OFF** in the Movement card and on the page) looks at a small sample
of the camera picture twice a second – kept nowhere – and makes four choices. Each is shown with its reason, and each
can be taken over by hand:

| Choice | What the automatic does | By hand |
|---|---|---|
| **Detection** | two LED markers in two colours in the picture → **LED markers**; a dark room with bright light → **Fire/LED** (it says whether it takes it for fire or for LEDs); a room bright enough → **Hands (AI)**. A new proposal must hold three seconds before the kind changes – a torch passing by or a lamp going out for a moment switches nothing. | choose the kind on the page or under “Camera and detection” |
| **Exposure** | short and fixed for lights (the room turns black, the lights stay sharp and keep their colour), normal for the hand AI; after 20 seconds without any light it looks at the room again with a normal exposure. A kind chosen by hand gets the exposure it needs. | short / normal on the page, or “short exposure” in the card |
| **Person** | only what belongs to the performer counts: the automatic takes whoever is nearest the middle, follows them – also to the edge –, and **ignores what is at the edge or far away** (spectators, a phone held up, a lamp). When the performer is lost for a moment nobody else steps in; someone alone at the edge counts after three seconds. | “everyone counts” on the page |
| **Calibration** | with every calibration Dream keeps a signature of what the camera saw around its own picture (a grid of brightness, 144 digits – no picture). In quiet moments the automatic compares: when the view no longer matches three times in a row, it says **calibrate again**. It never calibrates by itself, and in a room too dark or too plain to tell it says so instead of guessing. | **📐 Calibrate** on the page or in the card |

A choice made by hand is marked “by hand” and stays yours until **↺ Auto** gives it back; switching the automatic off
makes every choice yours. With the hand AI the model follows one skeleton – whom it picks is the model's; the automatic
then leaves a person at the edge out, but it cannot make the model look at someone else.

**The page.** In the mode Flowtrack, **Page ↗** in the Movement card (or key **L**) opens the page of Flowtrack in a
window of its own – this Mac only, for a second screen, and an extra view like the page of Dream Dance (it reads the
stage that opened it; no control line and no camera of its own – and like it, it asks you to reload a stage window
that was loaded before an update of Dream). On it:
- **Automatic** – the switch and the four choices with their reasons.
- **Effect** – one row per target of the flowtrack table with its switch, its strength and a light while it acts:
  paint, touch, impulses, light in the dark, movement shapes the effects, content by energy, movement pushes the AI
  sliders – and the three rows of a wristband (below).
- **Movement patterns** – the camera picture with the tracks of the hands or props (fading trails, multiple exposure),
  the **dashed frame** where Dream's picture lies in the camera picture (the calibration; the page also says how much
  of the projection is taken out while “Subtract the projection” is on) and the **green circle** around the one
  person; the output beside it; and the curves of energy, tempo, opening (the distance of the props or hands),
  hands circling, height and stillness.
- **Sessions** – **● Record** keeps a session in the dance lab's format (numbers only, never a camera picture; see
  [Dance lab](#dance-lab)) to play back, loop and export – and to learn a performer's profile from (below).
- **Performers** – learn what one person's movement is like, and fit Flowtrack to them: see
  [Performers: a profile per person](#performers-a-profile-per-person).
- **Poi** – what Dream reads of glowing poi: their colours on a ring that turns as they turn, how fast and from what,
  and the last accent: see [Glowing poi (LED poi)](#glowing-poi-led-poi).

In the panel: **Automatic: ON/OFF**, the line below it that says what was detected and why, and **Performer: …** –
the profile Flowtrack is fitted to.

**The rules** of the Movement section (“Fire on”, “Fire off”, “Fast” → scene changes) apply in this mode as before.

**A wristband as a further source.** A wristband or a phone on the arm (see
[Sensor input](#sensor-input-movement-in-the-dark-phone-on-the-arm-later-a-wristband)) adds what the arm itself does –
without any gesture triggers, and together with the fire or LED detection of the camera:
- its **energy** quickens the picture's own motion,
- its **rotation** turns the effects, either way,
- the **pull on a swung arm** (centrifugal force; it needs a sender that reports acceleration) turns the colours.

These are three rows of the flowtrack table (“Arm rotation (sensor) → Turning of the effects” …); they rest while no
sensor sends. A flowtrack table you changed before this version keeps its rows – “Built-in table” brings the new ones.

**Safety with fire.** Fasten a wristband or phone so that it cannot slip or fly off when the arm swings – a strap
that closes firmly, no loose ends, nothing that can catch in a chain or a staff. Nothing that melts or burns belongs
near the flame: wear it on the upper arm or under a sleeve of natural fibre rather than at the wrist next to a wick.
Keep fuel well away from everything electrical – the Mac, the projector, cables, chargers – and from where the
audience stands; a phone that got fuel on it is cleaned and aired before it is used again. Dream only watches: it
does not replace a spotter, a fire blanket or the rules of the venue.

### Performers: a profile per person

Two people do not move alike: one spins poi fast and wide, another moves small and slowly. Without a profile Flowtrack
measures everyone on the same fixed scales – the fast one has the effects at full strength all the time, the gentle
one hardly reaches them. A **profile** is what Dream learned of **one** person's way of moving; with it chosen,
Flowtrack answers that person: their calm is calm, their wild is wild.

**Learn one** (page of Flowtrack, card **Performers**): give it a name – for example “Anna – Poi”; letters, digits,
spaces and . + - –, at most 32 characters, as for a movement set –, choose what to learn from and press **Learn**.
- **live** – Dream takes what the camera sees from now on. Let the performer play as in a show, calm and wild, for a
  minute or two (at least 15 seconds of movement; it stops by itself after three minutes), then press the button
  again. The take stays in the page's memory and is gone after learning – it is not kept as a session.
- **a session** – one that **● Record** of the page kept before (at least 15 seconds long).

What is learned, and shown in the list as a line of words with the energy curve of the session beside it:

| Learned | Used for |
|---|---|
| **speed** – how fast the hands or props go, up to this person's top speed | the energy: it is full at **their** top speed, not at a fixed one |
| **size** – how wide the hands are apart and how high, in their own range | “Opening” and “Height” run from their smallest to their widest |
| **turning** – how fast, which way, how much of the time | “Turning” is full at their fastest turn |
| **tempo** – the tempo range of their repetition | “Tempo” covers their range; the smoothing of the effects follows it (a quick person gets a quicker answer, between 0.6 and 1.25 times the table's smoothing) |
| **planes** – circles seen face-on (wall plane), upright or lying lines (a plane seen edge-on) | shown in the list; live, the new source **Roundness of the path** says how round the prop's path is right now |
| **figures** – up to three repeated figures the person comes back to (found and recognised with the code of the [moves of your own](#moves-of-your-own--teaching-a-movement)) | the new source **A figure of the performer**: as large as the figure is made, while it is made |
| **the view** – how far they reach in the camera picture, how long they drop out of sight, the kind of detection they were learned with | the automatic (below) |
| **the prop** – poi, staff, hoop, fans, hands or something else: Dream proposes one, you say what it is | a staff's turning is read from the line between its two ends; with poi and a hoop (often behind the body) the automatic waits half as long again |

**Choose it** in the Movement card of the panel (**Performer: …**, below the automatic) or on the page (“Flowtrack is
fitted to”, or **Use** in the list). Below the choice the page says in sentences what the profile changes. “Performer:
no profile” is Flowtrack as before. The choice is a setting of Dream: it survives a restart, and it only acts in the
mode Flowtrack – Dream Dance and the mood never read it.

**The effect** stays a row of the flowtrack table like everything a movement does. Two rows are new: “A figure of the
performer → Mandala” (on) and “Roundness of the path → Tunnel” (off until you switch it on); they rest while no
profile is chosen, and a flowtrack table you changed before this version gets the two rows once.

**The automatic with a profile** follows the person more steadily: it takes what is within **their** reach for the
performer, waits as long as **they** are typically out of sight (at least 2.5, at most 8 seconds) before someone else
can become the performer, and treats the kind of detection they were learned with as expected – it switches to it
after one second instead of three and leaves it only after eight (the reason then ends with “As learned for …”).
Every choice stays yours to take over, and with the automatic off a profile changes nothing of the detection.

**Rename, change the prop, delete** in the list (🗑 asks once more). Deleting the profile in use leaves Flowtrack
without one.

**Privacy.** A profile is personal data: the name you typed and numbers measured from one person's movement – no
camera picture, no skeleton, no recording (the figures are 24 points each of the hands' way through one repetition).
It is kept in `~/.local/state/dream/dance/profiles/` on this Mac; only this Mac and Dream Control can list or change
profiles, a guest, Dreamy Eyes and a dream window never see them, and nothing is sent anywhere. The name reaches only
this Mac and Dream Control: the choice (the setting `flow_profile`), which every phone with Dream Remote hears, is the
profile's number, never its name. **⬇** writes a copy to
`~/.local/state/dream/dance/exports/flow-profile-<id>.json` and nowhere else – to carry a profile to another Mac,
take that file in there with **Take in a profile file …**. **Real profiles never go into Dream's code folder or a
public repository** (this one holds invented test performers only); keep an export in a private place.

**Limits.** A profile fits the setup it was learned in best: with fire and LEDs Dream has no body to measure against
and takes the reach of the lights as the size, so “how far they reach” assumes about the same distance to the camera.
Learn again when the person changes the prop. A minute of calm **and** wild movement gives better ranges than fifteen
seconds; a profile learned from calm movement only makes everything look wild. Up to 48 profiles are kept.

### Glowing poi (LED poi)

LED poi (for example pixel poi with programmable patterns) draw their pictures only in the eye: the camera sees one
strip of their LEDs per frame. Dream reads what the camera can tell of them – **their paths and their colours** – and
lets the dream answer: light trails and swirls follow the paths, the dream takes on their colour mix, a change of
direction, plane or colour is an accent, and the optional **light painting** piles the strips up until the picture
builds up as the audience sees it. A wristband on the poi arm (a [StickS3](#worn-devices-sticks3-on-the-wrist)) keeps
the turning going when the camera loses the poi. Poi have no open interface for this – the camera is the input;
nothing is sent to the poi, and Dream does not know which picture runs on them.

**Set up**
1. **A dark room.** The darker, the better: the poi heads are then the only bright points. In the dark Dream takes a
   light with its own strength, so deep blue and red LEDs are found as well as white ones (in a lit room only what is
   bright in grey counts, as before).
2. **Movement mode Flowtrack**, detection **Fire/LED** – the automatic chooses it by itself in a dark room; with
   “Light colour: anything bright” (a token colour would leave out every other colour of the poi). Short exposure
   helps: the poi stay sharp and keep their colour.
3. **Camera framing:** the whole reach of the poi in the picture – both arms stretched out plus the tethers, above the
   head and down to the knees – with a little room around it; the camera still, at about chest height, facing the
   performer. Calibrate (📐) when the projection should sit exactly on the poi's paths.
4. **Optional: the StickS3 on the poi arm** (the wrist or forearm of the hand that spins; with two poi, the hand you
   lead with). Nothing to set up beyond [Worn devices](#worn-devices-sticks3-on-the-wrist): its rotation comes in as
   always.

**What each effect does** – they are rows of Flowtrack's table (page of Flowtrack → **Effect**, or “What a movement
does” in the panel), each with its switch and strength; they rest while no poi are seen:

| Row | What it does |
|---|---|
| **Paint, Touch, Impulses, Light in the dark** (as before) | the poi are the “hands”: their paths draw short light trails – **in the poi's own colour** with Fire/LED – and push and swirl the picture. A poi's fast circle is no whip: while poi are read they set off no impulse waves and no jolts of the effects, they push the picture no harder than a quick hand, and the effects settle on the middle of their circles instead of swinging round with every turn |
| **Poi turning → Turning of the effects** | the way and the speed the poi circle turn kaleidoscope, mandala and the other turning effects (both ways) – calmly: at most half as fast as the effects can turn, gliding over about half a second (a turn round of the poi takes the effects a second or two to follow, never a jerk). Read from how round their paths are: a circle seen edge-on (a line) does not tell its way round |
| **Poi change direction or plane → Flash of the picture** | a soft glow when the poi turn round after circling one way for a while, or when their plane turns (a circle seen face-on becomes a line or back): the picture brightens a little (about a third of a full flash), swelling in a tenth of a second and ebbing over one or two; at most one every one and a half seconds, and turning round and straight back is one glow, never a flicker. A figure of eight or a flower is no stream of accents |
| **Poi colour → The dream takes on the poi colour** | the dream's picture takes on the colour mix of the poi – their colours added up as the eye adds them (red and blue make violet), gently smoothed (about a second); white poi leave the picture as it is |
| **Poi change colour → Push on the beat** | a clear change of colour (not a pattern that runs through all colours quickly) gives the effects a gentle push (at most one every one and a half seconds), and the colour follows quickly for a moment |
| **Light painting: the poi strips pile up** (off) | switch it on: painting with light – the poi's paths become long, soft lines that stay and fade slowly (to about a third in five seconds), so the circles, flowers and the poi's colours build up into a picture of light over the dream – on the stage and in the output windows. The lines run along a smooth curve a frame behind the poi (the detection's jitter is taken out; a spot far off its path starts a new line instead of a line across the picture). While it paints, the hands' short trails and impulses give way to it. The row's strength is its brightness; when the poi are out of sight for a moment, what was painted stays and fades by itself; “Directness” 0 switches it off with the other effects of the hands |

The **Poi** card on the page of Flowtrack shows what Dream reads: the colour mix in the middle, the two poi's colours on
a ring that turns as fast and the same way as the poi, the turning in turns a second and what it was read from
(camera, “sharpened by the wristband”, or “wristband – the camera lost the poi”), and the last accent.

**With the wristband:** while the camera sees the poi, it says which way and how fast they turn; Dream learns how the
band lies on the arm and how fast it turns for the camera's turning. When the poi are behind the body or out of the
picture, the band keeps the turning going (way and speed); when the band turns faster than the camera's path has caught
up with (a quick start), it sharpens the turning. **It never takes anything away:** a resting arm leaves the camera's
turning as it is, and without a band everything works with the camera alone. Without the band, the turning is kept for
about a second while the poi are out of sight, then it fades.

**Limits**
- **No poi pictures:** which picture or pattern runs on the poi is not recognised (a later story) – only paths and
  colours. A pattern that runs through many colours quickly reads as their mix.
- Up to **four lights** paint and give their colour; the turning and the accents read the two largest (as Flowtrack's
  two “hands”). Fire poi work the same way (their colour is the fire's).
- The **automatic** counts what lies within reach of the performer between the poi; poi swung far out to the sides can
  drop out at the edge of that reach – choose “everyone counts” on the page, or learn a
  [performer's profile](#performers-a-profile-per-person) with the prop “poi” (it learns how far they reach).
- The wristband's rotation counts up to about 1.3 turns a second; faster, the band keeps the speed the camera saw last.
- Poi are read only in Flowtrack with Fire/LED (not with LED markers or the hand AI), and not in “camera pure” (input
  camera at transformation 0: nothing of Dream's own over the picture).

**Recordings for tests:** **● Record** on the page of Flowtrack keeps the poi's spots with their colour (numbers, never
a picture); playing a session back in Flowtrack plays the poi back too. A recording of a real performer is personal
data: export it with **⬇** and keep it privately (see [Tests](#tests)) – never in this repository.

**If something does not work**
- *The Poi card says no poi are seen:* the room is not dark enough (a lamp or the projection is brighter), or the
  detection is not Fire/LED – look with **D** (diagnostics) at what the camera sees.
- *Only one poi's colour shows:* the other is out of the picture or out of the performer's reach (above).
- *The turning jumps or stands still:* the camera sees the poi edge-on (a line) – turn the camera or the performer
  towards each other; with a wristband on the poi arm the turning holds.
- *The dream turns grey or one colour:* the poi are white or run through all colours – lower the row “The dream takes
  on the poi colour”, or switch it off.
- *The light painting smears the picture:* lower its strength, or switch it off for a calm part.
- *The effects still feel too restless:* lower the rows “Poi turning” and “Poi change direction or plane” in Flowtrack's
  table, or raise their smoothing. A table kept before the calmer rows got them by itself, unless a row had been
  changed by hand.
- *The camera takes the projected trails for poi* (the projection falls on the performer or the wall behind):
  calibrate (📐) and tick **Subtract the projection** – Dream then takes its own picture, light painting included, out
  of what the camera sees.

<sub>[↑ Contents](#contents)</sub>

## Dance

**Dance steers the effects** – at once, at the full frame rate, without waiting for the AI. With movement detection on
(or a motion sensor on the arm) Dream turns what it sees into a **stream of features**, about as often as the camera
delivers pictures, measured on the dancer's own body – where you stand in the picture and how near does not matter:

| Feature | What it says |
|---|---|
| Energy | how much and how hard you move |
| Tempo, phase, own beat | the tempo of your own repetition and where in it you are – a **movement clock** beside the music's beat clock |
| Opening | how far apart the hands are |
| Hands circling | a hand running in circles, and which way (not a rotation of the body) |
| Height | hands down … up |
| Stillness | you stand still |

On top of them Dream recognises **gestures** – repeated, rhythmic movements: **throwing up** (both hands, or one),
**accordion** (hands apart and together), **pushing** (both hands to the side and back), **circling** and an **arm
wave** (one hand up while the other goes down). A gesture counts after two or three clean repetitions and ends with a
little delay when you stop (hysteresis) – walking, waving to someone, talking with your hands, reaching for something
once or swaying set nothing off. Its size becomes the effect's strength, its tempo the beat that pushes the effects.

**Single accents (#279): once is enough.** Three of the gestures also fire **at once on a single clear stroke** – and
again with every stroke: **throwing up** (both hands fast from below up above the shoulders), **pushing** (both hands
fast to the same side, keeping their distance) and **flinging open** (both hands together in front, then fast wide
apart – the accordion's half). A stroke is measured on your body in shoulder widths: it needs a way (for the throw the
hands' mean rise, normal tolerance 0.9 shoulder widths) and a speed (the slower hand's best tenth of a second, normal
2.4 shoulder widths a second), both hands together, and it must end in its place (a throw above the shoulders, an
opening wide). The accent's tolerance moves both: *tight* wants 25 % more, *loose* 25 % less. Walking, talking,
scratching your head, a shrug, clapping, a slow stretch and one arm alone fire nothing. A hit acts fully for a quarter
of a second and fades within a second; the next stroke of the same movement counts from where the last one ended, so a
throw needs the arms to come down again. **Circling and the arm wave stay rhythmic** – half a circle or one stroke of a
wave is no clear gesture. Single accents need the skeleton (its shoulders are their measure): with LED markers alone
only the rhythmic gestures count.

**“What a movement does”** in the Movement card:
- It shows and changes **the table of the mode in use** (Mood, Flowtrack or Dream Dance; with movement off: the
  table of Dream Dance). The mode is the switch for all of it.
- **What Dream sees:** the features as bars (paler = less sure, with the source each came from: camera, marker,
  light, sensor, hand AI), the recognised gesture with how sure Dream is, your tempo per minute and a dot that beats
  with it.
- **What a movement does** – the table: each row is “a movement → what it steers”, with a switch and a strength; the
  green light shows a row at work. **+ Row** adds one, **✕** removes one, **Built-in table** brings the original back.
  Built in: energy → afterglow and opening → kaleidoscope (both always on, each can be switched off), throwing up →
  feedback, accordion → tunnel, pushing → RGB shift, circling → mandala, arm wave → waves, your own beat → the push on
  the beat, turning → the turning of the effects. A target can be any effect, all effects together, the push on the
  beat, the turning – or one of the slow **AI sliders** (transformation, dream share, zoom pull, rotation, colour
  drift; they follow within half a second at the earliest and are added on top of the slider).
  More targets: the tempo of the picture's own motion, calming the dream, the direct interaction (paint, touch,
  impulses, light in the dark, movement shapes the effects), the content by energy, the push on the AI sliders, and
  the prompt piece of a move of your own (see [Moves of your own](#moves-of-your-own--teaching-a-movement)).
  The tables – one per mode – are saved in `~/.config/dream/dance.json`; only this Mac and Dream Control can change
  them.

**The slow AI sliders keep still:** movement used to push transformation, zoom, rotation and colour drift – the AI
needs a picture or two to show that, too late for dancing. That is off now; the row “**Movement pushes the AI
sliders**” of the table brings it back (its slider sets how strongly).

**Dream Dance has its own detection:** what the Mac's camera detects is chosen per mode. Dream Dance detects with
“Dance: Hands (AI)” (the default) or “Dance: LED markers (2 colours)”; Flowtrack and the mood keep their own choice
(hands, fire/LED or markers). Choosing fire/LED for Flowtrack and then switching to Dream Dance gives the dance its
hands again – the dance never runs on plain light, where a lamp or a bright window would stand in for the hands. The
Movement card shows the choice of the mode in use.

**Sources – camera, markers, sensor, alone or together:**
- **Hands (AI):** the wrists of the body model; the body gives the measure. One visible hand is enough for throwing
  up and circling.
- **LED markers (2 colours)** – a kind of movement detection of its own, without any AI model: a glowing marker on
  each hand (an LED wristband, or the phone itself: Dream Control → “This device” → “💡 Glow as a light marker”, see
  “Live camera and motion of the Control device”) in two fixed colours – **cyan, magenta, green or blue**, by default
  left cyan and right magenta; never red, orange or yellow, those are fire. Dream follows the brightest spot of each
  colour in every camera picture, also in the dark; lamps, windows and fire are ignored. A fast hand smears its
  marker into a streak: its length counts as tempo. Camera tips: 60 pictures a second and a short, fixed exposure
  (the checkbox “short exposure”, where the camera allows it); colours that do not occur in the projection if the
  camera sees it. Without the skeleton Dream judges size by how far the hands reached in the last seconds, and a
  whole body swaying sideways looks like pushing.
- **LED markers beside the hand AI** (checkbox, with “Hands (AI)”): both at once – where they agree they confirm
  each other; in the dark and on fast moves the marker leads.
- **Fire/LED:** the two largest lights count as two hands (energy, tempo, throwing up, circling – e.g. poi).
- **Motion sensor** (a StickS3 on the wrist, the Dream Control phone in your hand with “🧭 Motion”, any phone app
  sending OSC – see “Sensor input” and “Worn devices”): fast and independent of light. Alone it gives energy,
  stillness, tempo and beat, the **arm's rotation** (“Arm rotation (sensor)”, a base movement of the sentences) and
  its **jolt** – a short, hard jerk read from its raw acceleration, the accent “Jolt of the arm (sensor)” and the
  source “Strike (sensor)”; position, opening and the camera's gestures need the camera. Together: a sensor swinging
  in the tempo the camera sees confirms a gesture (a small movement then counts sooner); a jolt eases the camera's
  single accents for a quarter of a second (their threshold ×0.7 – the sensor feels the stroke before the camera has
  seen all of it, so it fires sooner); and when one source fails the other carries on. A sensor at rest (on the
  table, or on the other arm) changes nothing – without a sensor everything is as with the camera alone.
- **Fingers (hand AI, 21 points per hand)** (a second model, downloaded once, about 8 MB, it costs some of the
  graphics chip; it runs by itself while Dream Dance detects with “Hands (AI)”, never in Flowtrack – the checkbox only
  shows it): per hand **fist ↔ open hand**, **fingers spread**, **pinch** (thumb on
  index finger, held until they are clearly apart) and **snap** (the hand flying open). They join the feature stream
  (the dance lab shows them). Expect limits at a distance, in the dark and on fast moves – the display shows when a
  hand is lost.

Nothing of the camera is stored or sent anywhere for this: the features are numbers computed in the stage.

### Dream Dance: the page, the clutch, the sets

**The page.** In the mode Dream Dance, **Page ↗** in the Movement card (or key **L** on the stage) opens the page of
Dream Dance in a window of its own – put it on a second screen. It is this Mac's only (no phone or tablet reaches
it), and it is an extra view: everything that steers the show is in the panel too. The page reads the stage in the
window that opened it; it has no control line and no camera of its own (only the lab's sessions are read from and
written to Dream directly), so open it from the panel, not by its address.
If the stage is reloaded, the page finds it again by itself. If the browser blocks the window, allow pop-ups for
Dream. On the page: the clutch, the detection, the beat, below them the sentences with the sets
(see [The sentences](#the-sentences--what-your-dance-does)), your own moves
(see [Moves of your own](#moves-of-your-own--teaching-a-movement)), your measures
(see [Your measures](#your-measures--calm-and-wild)) and the dance lab.

**The clutch** decides whether your dance acts. What the sliders, the panel and a MIDI controller set is the **base**;
the dance acts **on top of it** – an effect at 30 % by hand and 40 % by the dance shows at 70 %, and a fader moved
while you dance shifts the base while the dance stays on top. **Released**, only the base is left. Engaging and
engaging brings the dance's part in within about a third of a second; releasing lets the values glide back to what the
hand set in about 1.5 s (#291), never a jolt – so you can change between dancing and working the controls without a
break. Four ways to it, all the same switch:
- the big button on the page and **Clutch: engaged / released** in the Movement card,
- key **K** on the stage or on the page (in the mode Dream Dance),
- a MIDI button: learn “**Button: clutch in/out**” (see [MIDI controller](#midi-controller)),
- the button in Dream Control (card “Dream Dance”) – the phone in your pocket.
- the big button of a StickS3 on the wrist, once you allowed it in the panel (see [Worn devices](#worn-devices-sticks3-on-the-wrist)).

The bar under the button on the page shows how far the dance is in. **After every start the clutch is released**:
your dance does nothing until you engage it on purpose – Dream does not remember an engaged clutch across a restart
(the mode and the movement set it does remember). Released shows plainly: the button is empty with a dashed red
edge and reads “Clutch: released”, and the line below it says that your dance does nothing yet – in the Movement
card, on the page and in Dream Control alike. A wristband's button over OSC stays the lab's “good/bad”; so does the
StickS3's side button.

**Movement sets** say what your movements do – one per piece or mood of a show, each a few sentences (see
[The sentences](#the-sentences--what-your-dance-does)). Built in: **Standard**, **Flowing** and **Wild**. Choose one
- in the Movement card (mode Dream Dance) or in the bar of sets on the page,
- with a MIDI button: “**Button: next movement set**” walks through them,
- in Dream Control,
- in a playlist scene: `"settings": {"dance_set": "waves"}` in a scene of a playlist file (the keys of the built-in
  sets are `standard`, `waves` for Flowing and `fire` for Wild; a set of your own by its name).

**Detection.** The card “Detection” on the page chooses what Dream Dance detects with – **Dance: Hands (AI)** or
**Dance: LED markers (2 colours)** – and, independently of it, the **camera** (the cameras the stage knows; the one in use is chosen), and says what
runs right now. It is the dance's own choice (the
same one as in the Movement card); what Flowtrack detects with stays Flowtrack's. Only you change the detection: not
the autopilot, not “Relieve”, not a change of mode. When nothing runs, the card says why and what to do: another
movement mode or movement off (switch to Dream Dance), the camera still opening, the AI model for the hands loading
or not loadable, no camera or no permission, the Mac's camera switched off under “Sources” in the Movement card. As
long as the browser has not named a camera (it does once the camera was allowed), the list holds only “Camera: as
picture” and a line below says so.

**After an update of Dream, reload the stage.** The page reads the stage window that opened it. A stage window that
was loaded before Dream was updated still runs the old script and cannot tell the page everything it shows; the page
then shows a note with the button **Reload the stage** instead of half-working controls (the picture pauses for a
moment, the page comes back by itself).

**Beat.** The page shows your beat (the tempo of your repetition) and the music beat side by
side, each with a dot that beats, and says who gives the beat: your dance, the music, both together (also at half
or double time) or two different beats. Effects on the beat are pushed by both – the row “Own beat → Push on the
beat” for your movement (Dream adds it to every set), the music's beat as always.

### The sentences – what your dance does

The middle of the page of Dream Dance says in a few sentences you can read aloud what your dance does – they are the
only controls of it: **“When I [throw my arms up] → [a tunnel tears open]”**. Dream turns them into the rules its
engine applies every frame (curve, range and smoothing are Dream's choice), and it keeps every effect visible.

**The way of the signal.** A narrow band at the top of the middle part shows the chain your movement goes through:
**Detection → Movements → Clutch → Effects → Strength**. Each link glows while it lets your movement through – so you
see at a glance where it stops (nobody detected, standing still, clutch released, nothing acting, strength 0). Beside
it the **traffic light**: the lamp is green when nothing blocks; three symbols light up red for what does – 🔓 the
clutch is released (click it to engage), 👤 nobody is detected, ◉ LED markers are chosen but none is seen. The words
are on hover (and for screen readers).

**Sentences in three lanes.** Every sentence says one thing, e.g. **“When I [throw my arms up] → [trails follow]”**:
- **Base movement** (warm yellow, *as long as you move*) – 2 sentences. A continuous movement (moving a lot, opening
  the arms, circling the hands, raising the arms, #279: turning the arm with a motion sensor on it) or a base movement of your own (see
  [Base movements of your own](#base-movements-of-your-own--a-fader-by-showing)) sets one effect: “When I move a lot →
  the waves grow stronger”.
- **Accents** (cold blue, *a short moment*) – 4 sentences. A gesture (throwing the arms up, flinging them open,
  pushing both hands to the side, drawing circles, making waves, #279: a jolt of the arm with the stick) or a move of
  your own sets off one effect: “When I draw circles → a mandala blooms”. Throwing up, flinging open, pushing and the
  jolt fire **at once, every time** (see [single accents](#dance)); circles and waves after two or three in a row.
- **Hands in the picture** (green, *where your hands are*) – one sentence of switches: “My hands [paint trails of
  light] [stir the picture] [send impulses] [light up the dark]”, at most two at once.

With the room light on, the effect choice also has the group **Room light** (#270): **Flash up** and **Running light**
for an accent, **Brightness** for a base movement – the LED chain dances along, see
[Room light (WLED)](#the-leds-dance-along-dream-dance).

The magenta half of a sentence is your movement, the other half (edged in the colour of its effect group) is what
happens in the picture. **Click a half to change it:** the movement opens a choice of movements of that lane; the
effect opens a choice of effects by group – effects (and movements) that would not fit are greyed out, and the
card says why (already in “When I …” – which sentence has it, the same group as the other base movement, the same group as a base
movement). Esc closes without a change. **✕** removes a sentence (with “Undo”), **＋ Sentence** adds one while the lane
has room.

**A stick figure for every movement (#279).** Every sentence starts with a small animated stick figure of its
movement, and the movement choice shows it larger, with a line on how the movement is meant – so you know without
trying what Dream detects. The figure does exactly what the detection expects: the **throw** goes from the hips up
over the head in a sixth of a second, pauses and comes down slowly (once is enough); the **push** takes both hands
from in front of the belly to one side together; **flinging open** throws the hands from together to wide apart;
**circles** run on in front of the shoulder about once a second and the **wave** see-saws a hundred times a minute
(rhythmic: two or three before they count); the base movements go slowly back and forth; the arm's **rotation** and
**jolt** show the stick on the wrist; a move or base movement of your own shows a generic figure. The choice says it
in words too: “Once is enough: …”, “Rhythmic: … – half a circle is not enough”, “Needs a motion sensor on the arm
(StickS3)” – and while no motion sensor sends, the arm's two movements say so on their card. With reduced motion (system setting) the figure stands still in the movement's pose and arrows say the
movement. The same figure shows the steps of [your measures](#your-measures--calm-and-wild).

**Strength: three steps.** Each sentence has **mild · medium · strong** – each clearly different, and even “mild” is
clearly seen (a sentence is there or not, never “almost nothing”). Dream picks the curve, the range and the smoothing
for each movement itself. To tune everything together, use **Strength** in the panel's Movement card (it is the
mood's strength too, a MIDI controller can move it as “Movement: strength”, and the band shows it as its last link):
it scales all effects of the dance (0 = nothing, 1 = as the steps say, up to 3).

**Tolerance of an accent.** Under each accent: **detect tight · normal · loose** and a bar of how sure Dream is of
that movement right now, with a mark where it counts. Tight takes only a clear movement (fewer false alarms), loose
takes a hint of it (it comes more easily, now and then by mistake). The mark moves with the tolerance. For a single
accent the bar is the stroke: how far and how fast it went against what counts (a throw passes the mark at normal
with 0.9 shoulder widths at 2.4 a second; the jolt with about 30 m/s²). The teaching wizard (below) sets it for you.

**See it act.** A sentence glows in its lane's colour while it acts, with a level bar (a sentence held back by its
group or the budget glows less); an accent flashes when its gesture is recognised – and with every single accent
that fires. On the left the live figure: the
skeleton or the markers, each hand glowing in the colour of the effect that acts most.

**A new sentence by showing it.** **＋ New sentence: show it** – 1. tap the effect that should happen, 2. move: Dream
watches for four seconds and takes the clearest movement (a gesture for an accent, else the value that changed most
for a base movement), 3. **“That was: Throwing up → Waves?”** with what it will replace – **Yes, like that** · **Again**
· **Another** (choose the movement yourself). If nothing was clear, Dream offers to **teach it (3×)**: show the new
movement three times and it becomes a move of your own on an accent with that effect. An effect that was in another
sentence moves to the new one.

**Dream keeps every effect visible – in the engine, not only on the page.** The effects are in five groups:
symmetry (kaleidoscope, mandala, mirror), space (tunnel, waves), afterglow (afterglow, feedback), disturbance (RGB
shift, glitch, pixel, grid) and colour (colour rotation). Of a group only one effect acts strongly at a time; at most
three groups act strongly at once – when an accent comes in, the weakest of the others steps back for as long as the
accent lasts and comes back softly. (The tables of the mood and of Flowtrack act as their rows say.)

**Sets as a row of cards.** All sets are visible side by side; the built-in ones (**Standard**, **Flowing**, **Wild**)
carry 🔒, the one in use is outlined. Click a card to use it. You can change a built-in set directly: it becomes
**● changed** (on the card and in a yellow bar) and acts at once, but it is never overwritten – the bar offers
**Save as a new set** with a name field you fill in (suggested: “Standard – mine”; letters, digits, spaces and
`. + - –`, at most 32 characters, no name twice) and **Discard**. A set of your own shows **Save** and **Discard**
while changed; on its card **✎** renames it and **🗑** deletes it – “Undo” in the message brings it back. After saving,
the new card is there and in use, with a short confirmation. Switching to another card keeps the changes of the set
you leave marked with ● – come back to save or discard them (they are kept in Dream's memory until then, not in the
file, so a restart of Dream drops them). The set is also chosen in the Movement card, with a MIDI button, in Dream
Control and in a playlist scene's `dance_set`. Your sets (at most 24) and the one in use are kept in
`~/.config/dream/dance.json`, beside the tables of the mood and of Flowtrack.

**Tables of earlier versions become sets – once.** Before, Dream Dance had a table to change row by row and movement
sets that were such tables. On the first start after the update Dream turns them into sets of sentences, as well as
they go: your own dance table (if it was not one of the built-in sets) becomes the set **“My table”**, and each set of
your own a set of the same name (with a number after it if a built-in set is called so already). A row of a
continuous movement (energy, opening, hands circling, height) becomes a base movement, a gesture or a move of your own an
accent with the strength nearest to the row's, and the hands in the picture stay switched on as they were (at most two); what a
sentence cannot say (finger values, the AI sliders, effects that would cancel each other out) is left out, and the
strongest rows go first when a lane is full. The set that was in use stays in use. Have a look at them on the page
once – and change what got lost. A file Dream cannot read is left alone and the built-in sets act.

**Hands (AI) means: hands always included.** While Dream Dance detects with **“Hands (AI)”**, the hand model (21
points per hand) is loaded with the pose model by itself, and your hands always belong to the dance (the finger values
join the feature stream). Flowtrack never loads the hand model. “Fingers (hand AI)” in the panel (under “Camera and
detection”) and in the lab only shows whether it runs – there is nothing to switch.

**In the panel** the Movement card shows for Dream Dance what a show needs at hand: what Dream recognises right now,
the traffic light (the same three symbols as on the page, the words on hover), the clutch, the set and the strength.
“What a movement does” below it shows what Dream sees; the sentences themselves are on the page.

**Introduction and help.** The first time the page is opened, a short tour lights up its parts in the order of the
signal's way – what Dream sees, the clutch, the sentences, the beat, recording and teaching – one sentence each,
**Next** goes on. **Help off** ends it and hides the page's explanations; the **?** in the head brings both back and
starts the tour again (remembered in this browser).

**“Good” and “bad” have left the page.** The dance lab on the page keeps **● Record** for sessions; 👍/👎 (and the
voice feedback) are no longer on the page – teaching asks “recognised right?” instead. A MIDI button (or foot
pedal) and the wristband still mark a session; the panel and Dream Control have no 👍/👎 buttons any more.

### Moves of your own – teaching a movement

Below the sentences is **🕺 Your moves**: the moves you taught, and the wizard that teaches Dream a movement – a
built-in one more exactly, or one of your own. Start it with **🎓 Teach a movement …** (or key **T**), with
**＋ A move of your own …** in the accents, with **🎓 Tune** on a move in the list, or from “That was …?” when Dream
saw nothing it knows.

1. **Choose** the movement: a built-in gesture, one of your moves, or **＋ A new move of your own**.
2. **Show it 5×.** A built-in gesture or a move you have: do it five times with a short pause between them – the
   counter goes on every time Dream takes it. A new move: a countdown of three seconds, then the take runs; show your
   move **five times in a row** (three are enough, give it one more: the first and the last, where the arms come up and
   go down, are often not counted). Dream finds the repetitions itself and shows them at once, each as a small
   skeleton that runs round; **✕** throws away one that went wrong. Give it a **name** (letters, digits, spaces and
   `. + -`, at most 32 characters) – **Keep and go on →** keeps it on this Mac.
3. **Counter-check: 30 seconds dancing freely – without the movement.** Dream counts how often it would take something
   else for it (that prevents false alarms). **Skip** goes on earlier.
4. **Check.** Dance with and without it: every time Dream takes it, a dot appears and asks – **👍 recognised right**
   (key **G**) or **👎 recognised wrongly** (key **B**) – #279: for throwing up, pushing and flinging open every single
   stroke that fires is a dot of its own. **Done → result** when you have enough.
5. **Result.** Dots for hits, missed ones and false alarms, and the **tolerance** Dream chose from them (the loosest
   one without a false alarm; if every one has some, the one with the fewest). **Keep** puts it on the accent with
   this movement – a new move becomes an accent then, with the effect you chose before or the first one that fits
   (the set is then “● changed”). **Another round** shows, checks and confirms once more – the more rounds, the more
   exactly Dream knows it.

While the wizard runs, the detection takes that movement loosely (every candidate counts – you say which were right);
**✕** or **Esc** stops it, and a new move not kept yet is thrown away. The quick way (“Teach it (3×)” from a new
sentence by showing) takes three repetitions and puts the move on an accent at once.

- **A move** is a rhythmic movement of your hands, like the built-in gestures: the same way again and again, one
  repetition in a third of a second to a good second (0.3–1.25 s). One hand or both; it is measured on your own body,
  so where you stand in the picture and how near does not matter. It works with whatever Dream Dance detects (hands
  by AI or LED markers) – teach a move with the detection you will dance it with. At most 24 moves are kept.
- **Recognition.** The stage recognises a move like a built-in gesture: it compares the last two repetitions of your
  hands with the move by dynamic time warping, so a variant still fits – a little faster or slower (about 0.7 to 1.4
  times the taught tempo), larger or smaller, at any point of the repetition – while another way of the hands, the
  same way at double tempo or a shoulder width higher does not. It comes after **two to three repetitions**; one
  gesture at a time. The size of the movement is its strength. A move that looks like a built-in gesture goes before
  it. The bar under each move in the list shows how sure Dream is of it right now; the frame turns green while it is
  the recognised one.
- **What it does** is an accent: “When I dance “Lasso” → a tunnel tears open” – so it acts **only while the clutch is
  engaged** and belongs to the set. Its **prompt piece** (e.g. `fire, glowing embers`) is blended into the prompt
  while its accent acts, as strongly as the accent's strength says.
- **Rename, change, delete** in the list: the name and the prompt piece are text fields (saved when you leave the
  field), **🗑** deletes after asking once more on the button. Deleting a move empties its accents (in your sets and in
  changes not saved yet) and removes its rows from the tables.
- **What is kept:** per repetition the features, what the sources saw of the hands, the points of the skeleton, the
  hands in body units and whether the clutch was engaged, each with its time – the frames of a dance session – and
  the mean way of the hands as the template. **Numbers only, never a camera picture.** The moves are in
  `~/.local/state/dream/dance/moves/` on this Mac; only this Mac and Dream Control can read or change them, and
  nothing of them leaves the Mac.

### Your measures – calm and wild

The base movements (energy, opening, hands circling, height) reach the sentences through ranges Dream picks for an average
dancer – one dancer's calm is another's warm-up. **📏 Your measures** (below your moves) measures you, so that **your
calm is 0 %** and **your wild is 100 %** for every sentence. Start it with **📏 Measure me …** (in the section, beside
“🎓 Teach a movement …”, or key **M**). After a countdown of three seconds Dream says in big words what to do, and a small
skeleton beside them shows it (it stands still, with arrows, when your system reduces motion); each step has a bar, the first second and a half is for getting there, and while Dream does not see you the step waits:

1. **Calm** (10 s): stand still, arms hanging loosely – your calm of energy, height and the hands' circling.
2. **Wild** (10 s): dance as wild as you do in a show – the top of your energy.
3. **Arms closed** (5 s): hands together in front of you – 4. **Arms open** (5 s): wide open – your range of opening.
5. **Arms up** (5 s): as high as they go – the top of your height.
6. **Hands circle** (8 s): circle your hands as big and as fast as you do in your dance – the top of their circling.
   (This base movement is the hands running in circles, not a rotation of your body.)
7. **Result:** per base movement one bar with the standard range (grey) and yours (violet), a green dot where you are
   right now and “now … %” between your calm and your wild – move and watch it. A base movement Dream did not see well
   enough, or whose calm and wild lie too close together, keeps the standard range (it says so). Give it a **name**
   (e.g. your first name; the same rules as a set's name) and **Keep** – your measures are in use from now on. A name
   that exists already is measured anew (the field says so). **Measure again**, **Throw away**, **✕** or **Esc**
   change nothing.

- **Choosing.** The chips above the bars – **Standard measures** and every measured dancer – choose whose measures
  the dance reads; **Standard measures** brings the built-in ranges back at any time. The panel has the same choice
  under the movement set (“Measures: Kim”), and a playlist scene can carry it (the setting `dance_profile`). **🗑**
  beside the one in use deletes it after asking once more on the button (the standard measures act then).
- **What it does.** The engine on the stage reads the dance through the measures in use before any row of the dance
  table: your calm lies where the standard calm lies and your wild where the standard wild lies – so a gentle dancer
  reaches the full effect, and a restless one does not set everything off while standing. Only the four base
  movements are read so (gestures, hands, the beat stay as they are), only in Dream Dance (the mood and Flowtrack read
  the movement as it is), and the rules stay: one effect per group, at most three groups, the minimum.
- **What is kept:** per dancer a name and four pairs of numbers, in `~/.config/dream/dance-profiles.json` on this Mac
  – never a camera picture. Only this Mac and Dream Control may keep or delete measures; a guest changes nothing.
  The names of dancers and of movement sets are told to this Mac and Dream Control only – never to a guest's phone and
  never to an output (output window, Dreamy Eyes, dream windows); a guest works without them. A
  broken file is ignored: the standard measures act.
- **Limits.** The standard ranges are the built-in ones, not yet learned from real sessions. Measure with the detection
  you dance with (hands by AI or LED markers) and in the place you dance in.

### Base movements of your own – a fader by showing

Besides the four built-in base movements (moving a lot, opening the arms, circling the hands, raising the arms) you can teach
Dream base movements of your own: a **fader** between states of your body that you show and name – e.g. “upright” ↔
“deep in the knees”, or “leaning left” ↔ “leaning right”. At the bottom of the page is **🎚 Your base movements**,
folded and marked **For the advanced** – the built-in base movements need none of it; its title opens it, and it opens
by itself when teaching starts. Start with **＋ Teach a base movement …** there, with **＋ A base movement of your own …** in the base movements, or
in the choice of a base sentence's movement (then it becomes that sentence's movement).

1. **Name it** and name its states: the one at **0** and the one at **1**, and if you like up to three **steps in
   between** (**＋ A step in between**; they are spread evenly, e.g. 0 · 0.5 · 1). Names: letters, digits, spaces and
   `. + -`, at most 32 characters; no two states with the same name.
2. **Show the states.** For each state Dream counts down three seconds (take the position), then you **hold it** for
   two and a half seconds – swaying a little is good, Dream learns it the steadier. The chips show which states are
   done. If Dream did not see you through a state, it says so and you show that one again.
3. **Try it.** A **live level** follows you between the states, with the states marked on it, and a line says what
   Dream reads the fader from (e.g. “feet ↕ 62 % · knees ↕ 36 %”). **Keep** keeps it on this Mac and makes it a base
   sentence (with the effect of the sentence you started from, or the first effect that fits; when both base sentences
   are taken it replaces the second one and says so – the set is “● changed”, as always). **Again** shows the states
   once more. If the states look alike to Dream or run into each other, it is not made and Dream says why – show them
   again, more different, or change the states.

- **Learning** is a small regression, as Wekinator does it, kept small enough to be explained. What the body shows is
  a handful of numbers measured on your own body (each point of the skeleton in shoulder widths from the middle of
  your shoulders, how far one shoulder is above the other, and your hands) – so where you stand in the picture and how
  near does not matter. Dream takes the values that change between the states, weights each by how steady it was while
  you held a state (so the fader stays still while you hold still), and fits their sum so that every state comes out
  at its own value; the fader is held to 0 … 1 and glides a little (about a tenth of a second).
- **Detection.** Best with **Hands (AI)** and your whole body in the picture: the skeleton is what it is read from.
  With LED markers alone a base movement is read from your hands only (e.g. “arms down” ↔ “arms up”). Teach it with
  the detection you will dance it with. If what it is read from is out of sight (e.g. the feet leave the picture),
  the fader is not known and its sentence rests.
- **What it does** is a base sentence: “When I go towards “deep in the knees” → the waves grow stronger” – acting as
  long as you are there, only while the clutch is engaged, under the same rules as every sentence (one effect per
  group, at most three groups at once, the minimum). Its pictogram is a figure beside a fader.
- **In the list** each base movement shows its name (a text field: saved when you leave it), its states, what it is
  read from and a live level of what the stage reads right now. **🎓 Teach again** shows the states anew (name and
  sentences stay); **🗑** deletes after asking once more on the button – its sentences (in your sets and in changes not
  saved yet) are empty then. At most 12 are kept.
- **What is kept:** the regression – per body value its middle, its weight and its share – the names of the base
  movement and its states and where each state came out. **Numbers and names only, never a camera picture, not even
  the frames shown.** They are in `~/.local/state/dream/dance/faders/` on this Mac; only this Mac and Dream Control can
  read or change them, and nothing of them leaves the Mac.

### Dance lab

The **🧪 Dance lab** is the lower part of the page of Dream Dance. It shows live what Dream makes of your dance, so
the dance control can be tuned while
dancing:

- **Camera, skeleton and markers:** the camera picture with the detected skeleton, the hands and the LED markers;
  **Hand trails** draw each hand's way as a fading line in its marker colour, **Multiple exposure** lays several poses
  of the last two seconds pale over each other, so a sequence shows at a glance; **Camera picture** off leaves only the
  figure on black. It is the large view on the left, right beside the feature stream, so you can compare what Dream
  detects with what the stream makes of it. The line below it says what Dream detects with and what it found in this
  picture (skeleton found or lost, each hand with its source and how sure it is); a picture **without a skeleton**
  gets a red frame and “Skeleton lost”.
- **Output with effects:** what the audience sees.
- **Fingers (hand AI):** the 21 points of each hand enlarged as a hand skeleton, with fine trails of the finger tips
  and – with multiple exposure – the last hand poses pale behind it (a snap becomes a visible sequence); below it
  fist ↔ open hand, spread, pinch and snap with how sure the hand AI is. The checkbox **Fingers (hand AI)** below the
  view shows whether the hand model runs (it does by itself with Dream Dance and “Hands (AI)”). An empty view says
  why: fingers need the detection “Hands (AI)” in Dream Dance, the hand model is still loading (once, about 8 MB), or
  there is no hand in the picture.
- **Feature stream:** energy, tempo, phase, opening, hands circling, height and stillness as running curves over the last 12
  seconds, the recognised gesture as a band above them, and – once a hand was seen – the finger values per hand. Where
  a value is not known (a hand lost, no rhythm) the curve has a **gap**, marked by a dashed red line: that is where
  the limits of distance, light and tempo show. Where the **skeleton was lost**, a pale red band runs through all
  curves. The table below the curves says for every feature **what it is computed from** (e.g. opening: the distance
  between the two hands in shoulder widths), its **source right now** (skeleton, LED markers, motion sensor …) and
  **how sure** it is. In a playback the sources are not shown – a session keeps values and confidences only.
- **Tune a row** (on the page of Flowtrack; Dream Dance has its sentences instead): pick a row of the table and change its target, its curve (straight, early, late, S), from where to
  where the movement comes in (the lower end is the threshold), from where to where the effect goes out, and the
  smoothing. A small picture shows the curve with the live value as a dot. Every change **applies at once**, Dream
  saves it, and **↶ Undo** takes it back step by step (up to 30 steps).
- **Feedback without hands – “good” / “bad”:** each keeps the **last seconds** (slider, 1–15 s, 4 by default) as a
  feedback moment: the features, the recognised gesture, what each target was at, and the table in use. A note at the
  top of the stage confirms it. Ways to say it (#265: no buttons in the panel, in Dream Control or on the page any more – teaching asks “recognised
  right?” there):
  **by voice** – hold key V on the stage while the page is open and say “good” or “bad”; a **MIDI** button or foot pedal (targets “Button: dance lab – good / bad”); a **wristband's button** over OSC (an
  address with `btn` or `button` in it, value 1 while pressed): one press is “good”, two presses within half a second
  are “bad”. Feedback counts while the lab is open on the live dance or a recording runs.
- **Record a session** (**● Record**, key **R**, or from Dream Control; at most 5 minutes): the same numbers frame by
  frame, 30 times a second, with your feedback as marks. A recording goes on when you close the lab.
- **Sessions and feedback:** the list of everything kept, the newest first. **▶** plays a session back: **it
  steers in the place of the live dance, detected anew as if it came live** (#196: the camera's points and the
  sensor's raw values go through today's detection – its sets, tolerances and taught moves), so a setting can be tried
  without dancing again – with the stick figure, the hands and the curves running along. The time line shows the
  recognised gestures and the feedback marks: above as recorded, below (lighter) as detected now – a change of the
  detection shows on the same dance;
  play/pause, **1× · ½× · ¼×**, a position slider (a click on the band jumps there), **[ from here** / **to here ]**
  loop over a stretch (the multiple exposure then shows the poses of that stretch), **↩ Live** ends it. **Feedback
  moments of this session** lists each mark with what was recognised (a rhythmic gesture that was on for a good part of
  it, else – #279 – the last single accent that fired in it) and what the movement steered; a click jumps
  there and loops over its seconds. **⬇** writes a session as a **test file** for the detection to `~/.local/state/dream/dance/exports/` on the Mac (real movement: keep it private, never in the public repository – see “Tests”), **🗑**
  deletes it (asks once more on the button).

**What is kept, and where:** numbers only – features, confidences, the points of the skeleton and of the hands
(normalised 2D coordinates), what the sensors and markers reported, the marks and the table. **Never a camera
picture**; Dream checks every session before it writes it and refuses anything that is not numbers and short names.
The files are in `~/.local/state/dream/dance/`, readable only by you, and never leave the Mac; only this Mac and Dream
Control can list, read, add or delete them – guests, Dreamy Eyes and dream windows cannot. The page costs some frame
rate while it is open (it draws the camera and the curves): close its window when you do not need it.

**From Dream Control** (card “Dream Dance”): the **clutch**, the **movement set**, **● Record** and **Page on the Mac** (opens the page on the Mac – the browser there may ask to allow the window). The
card says what the lab is doing and confirms what was kept; everything else – the views, tuning, playback – is on the
Mac.

<sub>[↑ Contents](#contents)</sub>

## MIDI controller

A MIDI controller with faders and knobs (e.g. an older USB controller with 8 faders, a master fader, 24 knobs and
transport buttons) controls Dream live. Dream reads it directly on the Mac – whatever browser, also with the output on
the projector. USB controllers macOS recognises without a driver (“class compliant”) work at once; check under Audio
MIDI Setup → Window → Show MIDI Studio. Devices with round 5-pin sockets need a USB MIDI interface. Plugging in and out
during operation works; Dream looks for devices every 3 s.

**Mapping (MIDI learn):** in the panel under “MIDI controller” (or on the phone under “MIDI”) choose a target,
click **🎛 Learn**, then turn the knob or press the button on the controller – done. The list below shows all mappings,
✕ deletes one. Saved in `~/.config/dream/midi.json` (not in the repository), so they also hold after a restart. Which
numbers the controller sends depends on its preset – just choose a preset and stay with it.

- **Slider targets:** transformation, dream share, zoom pull, rotation, colour drift, drift, music reaction,
  movement, pose strength, **master brightness** (0 = black; acts on stage, output window and Syphon), effect
  strength, the crossfade between two style worlds (#224), **depth light**, the **patterns along the contours**, the
  **transformation of the motif**, how far its material has grown and the **clip speed**.
- **Button targets:** pause/start, next scene, new, new seed, **blackout on/off** (master to 0 and back), tap tempo,
  next pattern, next style world (#221; #224: the one after the world that shows most), each of the twelve effects on/off, roll effects anew, effects off,
  the dance lab's “good” and “bad”, the **clutch** of Dream Dance in/out, the next movement set (#251) and
  **recording the output** on/off (#276), and **the input**: one button each for dream only, camera, picture, video
  and light trails, and one for the next input, round and round.
- Sliders glide softly to the new value (no jumps) and move along in the panel and on the phone. Endless knobs (that
  only send “more/less”) are recognised by Dream after a few clicks.
- Suggestion for 8 faders + master: transformation, dream share, zoom pull, rotation, colour drift, drift, music
  reaction, movement; master fader = master brightness; buttons ▶ pause/start, ▶▶ next scene, ◀◀ new, ■ blackout.

## Knob box (8 knobs on the receiver)

Eight real knobs for the main sliders, without looking at the screen (#336): an **M5Stack Unit 8Encoder** (U153 – eight
endless knobs you can also press, a toggle switch, an RGB light beside each knob) on the **Grove port of the USB
receiver** (the AtomS3 Lite of [Worn devices](#worn-devices-sticks3-on-the-wrist), which stays on the Mac's USB). It is
a controller like a MIDI one: the same learning, the same list of targets, the same soft glide.

**Connecting:** the Grove cable from the unit into the receiver's Grove port (the small white socket on its side) –
plugging in and out during operation works, the receiver looks for the unit every second. The receiver needs the
firmware 1.2.0 or later: `firmware/flash.sh atoms3-receiver` ([Flashing](#flashing-one-command)). In the panel's card “Control (MIDI,
sensors)” the line under “Knob box” says “connected”, the chip line shows 🎚 Knob box, and each knob's light glows.

**What the knobs do** (without a mapping of your own: the main sliders of the new panel):

| Knob | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| moves | Transformation | Dream share | Rotation | Zoom pull | Colour drift | Drift | Effect strength | Master brightness |

- **Turning:** every detent is one step – 1/50 of the slider's range when you turn slowly, up to five times that when
  you turn fast. The slider glides there and moves along in the panel and on the phone.
- **Pressing** a knob brings its slider home (its default value, as “Reset” does for one slider).
- **A choice on a knob** (#350): a knob can also take “Button: next movement of the light” – then it steps through the
  ways of the depth light, right the next, left the one before, one step at a time; a press brings circling.
- **The light** of each knob shows its slider's value as brightness, in a colour of its own per target (the tiles in the
  panel show the same colour); unassigned: dark. Nothing blinks. While Dream does not listen (not running), the lights
  are off.
- **The switch** does nothing until you give it a job: a button target (e.g. “clutch in/out” or “blackout on/off” – it
  acts at every flip) or a slider target (on = its highest value, off = its lowest). The light beside it glows in that
  target's colour while it is on.
- **Two layers with the switch:** with the switch **on** every knob can move something else. Flip the switch on, choose
  the target, click **🎛 Learn** and turn the knob: that is the knob's second job, for the switch on only. Switch off, and
  it does its first job again. A knob without a second job does the same either way. The lights follow the layer that
  is on; the light beside the switch glows white while a second layer is in use (unless the switch has a job and a
  colour of its own). The knob's tile shows both jobs, the one in use bright. **✕** on the second line removes it (keys
  `box:k1+` … `box:k8+`).

**Changing a knob (learning):** in the card “Control (MIDI, sensors)” choose the target in the MIDI list, click
**🎛 Learn**, then turn the knob (or flip the switch) – done, as for a MIDI controller. A knob takes a slider target, the
switch either kind. **✕** on a knob's tile leaves it unassigned (it keeps no default then; learn it again to give it a
job). Kept in `~/.config/dream/midi.json` with the MIDI mappings (keys `box:k1` … `box:k8`, `box:sw`). Guests (Dream
Remote) cannot change them.

**Troubleshooting:**
- “Knob box: not connected” – is the receiver there (card “Worn devices”)? Is the Grove cable in the receiver's port
  (not in the unit's second socket only)? Flash the receiver with 1.2.0 or later.
- A knob jumps two steps per detent or misses some: the firmware counts two of the unit's counts as one detent
  (`COUNTS_PER_DETENT` in `firmware/lib/DreamRadio/src/DreamKnobs.h`); a unit that counts differently needs that number
  changed and the receiver flashed again.
- The lights stay dark: Dream is not running, or the knob is unassigned.

**Limits:** one knob box (on one receiver); the knob box itself has no radio – it always hangs on the receiver.

<sub>[↑ Contents](#contents)</sub>

## Sensor input (movement in the dark: phone on the arm, later a wristband)

Movement sensors on the body work in the dark and with very fast movements too. Dream takes anything that sends
numbers by OSC (UDP, port **7020**; another port: `DREAM_SENSOR_PORT=…` in `~/.config/dream/dream.env`) – only from
devices in the home network. **The preferred way needs no extra app:** the Dream Control device itself sends its
motion (“🧭 Motion”, see “Live camera and motion of the Control device”); its channels are called `/device/…`, and it
can glow as a light marker at the same time. The sensor apps below are the alternative – they **cannot glow** (an app
like Sensors2OSC or ZIG SIM shows its own screen, and Dream would not know its colour): for a phone that is sensor and
marker in one, use Dream Control. A browser reports the rotation rate in degrees a second, the apps in rad/s; Dream
converts the phone's, so the energy and the rotation of a phone and of an OSC sensor mean the same.

**With the phone on the forearm** (Android e.g. the app *Sensors2OSC*; iPhone e.g. *ZIG SIM*):
1. Start Dream with `./dream.sh --lan` (otherwise it only accepts data from the Mac itself).
2. In the app enter the Mac's IP (`ipconfig getifaddr en0`) and port 7020 as the target; switch on acceleration,
   gyroscope and orientation (or rotation), start sending.
3. In the panel under **Sensor input** “… values/s from …” appears, below it the readings as bars.

**Mapping:** choose a target (e.g. zoom pull), click **📡 Learn** and make exactly the movement it should control for
2 seconds (e.g. arm up/down, or tilt the phone). Dream takes the reading that now moves clearly more than in the moment
before – a device that was swung or turned a while earlier learns just as well. A steady turn or tilt (orientation)
wins over a shake, and an angle over the accelerometer, which every strike shakes; rotation rate and acceleration
without gravity are only taken when nothing else moved, as they jump around zero. The movement you showed is the
whole range of the slider (at least about 10° of tilt, so a tiny learning movement does not let the sensor's noise
steer), and a small dead zone keeps the slider still while the device rests – put down on the table, it stays where it
is. Learning a target again replaces its
reading (one reading per target). ⇅ reverses the direction, ✕ deletes. Saved in `~/.config/dream/sensors.json` (not
in the repository); assignments learned with an earlier version keep the old self-adapting range (now never narrower
than the sensor's noise) – learn them again for the steadiest result.

**Movement modes:** while a mode listens to it (and its kind of source is not switched off), the gyroscope (an address with `gyro` or `rotation_rate` in it)
also goes to the dance detection as it comes – energy, tempo and beat without a camera, and a second opinion with
one (see [Dance](#dance)) – and with it the leading sensor's raw acceleration, from which the stage reads the arm's
jolt (#279: the accent “Jolt of the arm”, the source “Strike (sensor)”). Nothing has to be mapped for that. This also works when port 7020 is taken by another
program: the Dream Control device's own motion comes over its connection.

**A wristband's button:** an address with `btn` or `button` in it (value 1 while pressed, e.g. `/band/1/btn`) is a
button – Dream passes each press to the stage once, however long it is held. Today it gives feedback in the
[dance lab](#dance-lab) (one press “good”, two “bad”).

**Hit (whip):** a strong, jerky movement is an impulse (at most every 0.25 s). Under “Hit →” set what it triggers:
flash, spin jolt, new motif, next scene or blackout; “Hit sensitivity” sets how strong it must be – even at the top a
hit has to stand clearly above the device's own trembling, so a phone on the table sets off nothing. The panel counts
the hits beside the values/s (“· strikes 3”): if the stage flashes without a hit, that number shows whether it came
from the sensor. **Swing** (how
fast the wrist turns) shows in the panel. The values run through the same soft gliding as with the MIDI controller.

Ideas: arm height → zoom pull or master brightness, turning the wrist (roll) → rotation, tilting → colour drift,
hit → flash. A StickS3 on the wrist sends in the same way, with its button as the clutch – see
[Worn devices](#worn-devices-sticks3-on-the-wrist); a planned finger glove will too.

<sub>[↑ Contents](#contents)</sub>

---

## Worn devices (StickS3 on the wrist)

An **M5Stack StickS3** worn on the wrist sends its motion sensor's raw values to Dream over Wi-Fi – no phone needed.
**It needs nothing done on it while worn:** switched on, it connects to the known Wi-Fi and to Dream by itself, sends,
and comes back by itself after a drop – it can sit in a plain band where its screen is not seen and its buttons are
not pressed. Optionally its big button is the **clutch** of Dream Dance, with sounds that say what Dream confirmed.
With an **M5Stack AtomS3 Lite** on the Mac's USB as a receiver (#278), the stick sends **by radio straight to the
Mac** (ESP-NOW) instead of through the Wi-Fi – fast and steady also in a full or disturbed Wi-Fi; without the receiver
it falls back to the Wi-Fi by itself. The firmware of both is in this repository (`firmware/`); one command puts it on
a device.

### What to buy

- **M5Stack StickS3** (ESP32-S3, motion sensor BMI270, two buttons, a 1.14″ screen, a speaker, 250 mAh battery,
  USB-C). Its battery lasts **about three hours** with Dream (an estimate: Wi-Fi sends 50 values a second; measure your
  own – the panel shows the battery).
- A **band** for it: a plain neoprene band, a sports wristband with a pocket, or an M5Stack watch strap for the Stick
  series. It must not slip when the arm swings (with fire: see the safety note in [Flowtrack](#flowtrack)).
- A USB-C **data** cable to flash it from the Mac.
- Optional, for the radio straight to the Mac (#278): an **M5Stack AtomS3 Lite** (ESP32-S3, one button, one RGB light,
  USB-C, about 24 × 24 mm) – it stays plugged into the Mac (directly or by a short cable, best where it “sees” the
  dancing area).

### Flashing (one command)

```bash
firmware/flash.sh sticks3            # the StickS3 plugged in by USB-C
firmware/flash.sh atoms3-receiver    # the AtomS3 Lite, the USB receiver (#278)
```

**One at a time:** both are ESP32-S3 boards with the same USB ids, so the script cannot tell them apart by USB. It
always needs the device's name, and with two such boards plugged in it flashes nothing (exit 4, with a clear line)
unless you name the port with `--port` (`firmware/flash.sh --list` shows them). So: plug in only the one to flash,
flash it, then the other. While it flashes, a running Dream lets go of its USB ports (the script leaves a note
`flashing` in Dream's state folder) – Dream need not be stopped; it finds the receiver again afterwards by itself.

The script does everything by itself and asks nothing: it installs [PlatformIO](https://platformio.org) with
`uv tool install platformio` if it is missing, finds the stick by its USB ids, builds the firmware (every version is
pinned in `platformio.ini`), uploads it, tries once more if that fails, and ends with a clear line – “Done: … has the
new firmware.” or what went wrong. So you can also simply ask Claude: “flash the stick”.

- `firmware/flash.sh --list` shows the boards plugged in right now (and which firmware fits each).
- `firmware/flash.sh sticks3 --port /dev/cu.usbmodem1101` takes this port instead of looking (several boards plugged in).
- Exit codes: 0 done · 1 build or upload failed (twice) · 2 wrong call · 3 no such board found · 4 several found
  (choose one with `--port`) · 5 PlatformIO missing and not installable.

If the stick is not found or the upload fails: hold its **power button** (on the side) for about two seconds until the
green light inside blinks (download mode), then run the command again. The AtomS3 Lite: hold its button (the whole top
is the button) while plugging it in. After the upload the AtomS3 restarts by itself (#303: by its watchdog); should its
light stay dark, unplug it once and plug it in again.

**Versions** (#303, pinned in each `platformio.ini`): PlatformIO platform `espressif32` 9.0.0 (Arduino core 3, ESP-IDF
5), M5Unified and M5GFX 0.3.1, WiFiManager 2.0.17; firmware 1.2.0 on the StickS3 and on the receiver (#336: the knob box needs it). A stick and a receiver flashed before still talk to each other and to Dream – the
radio and the serial line are unchanged – but flash both to have the fixes. `pio device monitor` shows what a board writes while it runs (stop Dream first for
the receiver: its port is Dream's while it runs). For a radio problem flash with `PLATFORMIO_BUILD_FLAGS=-DDREAM_RADIO_LOG`
in front of the command: the stick then writes every two seconds what it sent and received, the receiver a line
`# radio …` with what reached it (Dream ignores those lines).

### Wi-Fi setup (no Wi-Fi password in the code)

Once, before the StickS3 goes into its band. The first start (or a start with **button B held**) opens a setup hotspot
for five minutes – with a Wi-Fi known, the stick never opens it by itself and never waits for anyone:

1. Its screen shows the hotspot's name (`Dream-StickS3-…`) and a **password** made up just now.
2. Join that hotspot with a phone or the Mac; the setup page opens by itself (otherwise http://192.168.4.1).
3. Choose your Wi-Fi and enter its password. The field **“Dream: address of the Mac”** stays empty – Dream is found by
   itself. Only if that does not work (a network that blocks mDNS): enter the Mac's address (`ipconfig getifaddr en0`),
   with `:port` if Dream's sensor port is not 7020.
4. Save. The stick keeps the Wi-Fi in its own memory and connects by itself from now on – at every start, and again
   whenever the Wi-Fi was gone for a while.

Dream must run with `./dream.sh --lan` (otherwise it listens only on this Mac); it then announces its sensor port in
the Wi-Fi (mDNS `_dream-osc._udp`, with macOS's own Bonjour). The panel says under **Control → Worn devices** which
port that is.

### Pairing: allowing the StickS3's button

The motion of a StickS3 counts at once (like any sensor in the home network, as a **Wristband** source in the Movement
card). **Its button moves the clutch only once you allow it** – so a stray packet in the Wi-Fi never engages your dance:

1. Switch the StickS3 on. In the panel under **Control → Worn devices** it appears (“StickS3 E5F6 – there · 50
   values/s · battery 80 %”).
2. Click **Allow the clutch**. Dream gives the stick a key of its own; its screen changes from “allow in Dream” to the
   clutch. From now on the button is a clutch like key K or a MIDI button – also after a restart of either.
   If the line says the stick did not get its key (it was out of reach for half a minute), revoke and allow again.
3. **Revoke** takes it back (allow it again at any time; a reflashed stick needs allowing again).

### The USB receiver: radio straight to the Mac (AtomS3 Lite, #278)

The AtomS3 Lite on the Mac's USB takes the stick's packets by radio (**ESP-NOW**: from the wrist straight to the Mac,
no router, no Wi-Fi in between) and hands them to Dream over its USB line. Dream finds it by itself (no setting, no
`--lan` needed for it) and feeds the packets into the same path as over the Wi-Fi: the same motion, the same clutch,
the same line in the panel. The **delay** is shown in the panel's line (“by radio · 50 values/s · ≈ 3 ms”) – the goal
is under 10 ms; over the Wi-Fi it is often 5–50 ms and jumps when the Wi-Fi is busy.

**Setting up (once):**

1. Flash both, one at a time (above): `firmware/flash.sh atoms3-receiver`, then `firmware/flash.sh sticks3`.
2. Plug the AtomS3 Lite into the Mac and start Dream (or leave it running). In the panel under **Control → Worn
   devices** a line “📡 AtomS3 receiver …” appears, its light turns **red** (no wristband yet).
3. **Pair** – blind, nothing to press on the stick: hold the receiver's button for **2 seconds** (its light blinks
   white; or click **Pair a wristband** in the panel), then **switch the StickS3 on** near the receiver within 30
   seconds. At every start the stick first asks on all channels whether a receiver is waiting for it (about two seconds);
   the receiver gives it a key of its own and blinks **green three times**, the stick plays two rising tones and shows
   “paired”. Its motion counts at once, and since you pressed the receiver's button – the owner's word, like allowing it
   in the panel – its button is the clutch at once (**Revoke** in the panel takes that back as for any stick).
4. Done: from now on the stick finds its receiver by itself at every start.

**The receiver's light:** **green** = a wristband is there by radio and the clutch is **engaged** · **blue** = there,
clutch **released** · **red** = no wristband (by radio) · **yellow** = Dream is not listening (not running) · **blinking
white** = pairing (30 s). Three green flashes: paired; three red: all forgotten.

**The receiver's button:** pressed briefly, it turns the **clutch** the other way – like key K, a MIDI button or the
phone (a short white flash says it went to Dream; a yellow double flash: Dream is not listening, nothing changed). The
panel shows “📡 Clutch engaged on the receiver”. Held 2 s: pairing. Held 10 s: **every paired wristband is forgotten**.

**Falling back to the Wi-Fi:** when the stick gets no answer from its receiver (unplugged, the Mac asleep, out of
reach) it looks for it on every channel once (about two seconds) and then goes into the Wi-Fi as before (if a Wi-Fi is
set up) – the panel's line says “over the Wi-Fi”. When the receiver is back, Dream tells the stick over the Wi-Fi and it
moves to the radio by itself (a stick that does not reach it waits a minute before it tries again, twice as long after
every further miss, so it is not taken off the Wi-Fi again and again); on the Wi-Fi without Dream for half a minute it
tries the receiver again too. A stick that
knows its receiver but no Wi-Fi simply keeps looking for the receiver. Nothing to press either way.

**The channel:** the receiver never joins a Wi-Fi, so it stays on one fixed radio channel – **1** unless you set
`DREAM_ESPNOW_CHANNEL=6` (1 … 13) in `~/.config/dream/dream.env`; Dream tells the receiver. A stick on the radio is not
on the Wi-Fi either (one radio, one channel at a time), learns the channel at the pairing and finds a changed channel by
itself. Choose one away from your home Wi-Fi's (the router's settings show it; for a Wi-Fi on 1 take 6 or 11, for one on
6 take 1 or 11) – the radio works on any, but the less traffic on it, the steadier. **WLED** (#212) and the Hue lamps
are not affected: they stay in the Wi-Fi, Dream talks to them as before.

**Security:** only sticks paired with the receiver are heard – the receiver keeps its own list (at most six; a seventh
pushes out the longest paired) and drops every other packet, Dream checks it again and that a packet names the stick it
came from. Everything between a stick and the receiver is **encrypted** with a key of that stick's own (made at random
at the pairing; it travels once, during the 30-second window, unencrypted from the receiver to the stick). The clutch
still needs the stick's token of #277. The receiver itself is trusted because it is on the Mac's USB, like key K.

**Battery:** on the radio the stick's receiver part listens all the time (ESP-NOW cannot sleep between packets like the
Wi-Fi's modem sleep), so the battery may last **shorter than over the Wi-Fi** – not measured yet; the panel shows the
battery.

### Wearing and using it

Switch the StickS3 on, put it into its band on the forearm or wrist – that is all: it sends its motion as soon as it
has found Dream, and the panel shows it (below). **The clutch** comes, as before, from the panel, key K, a MIDI button
or Dream Control (the phone in your pocket) – the stick needs no hand for that.

**Button A** (the big one on the front) is an optional clutch of its own, once allowed (above). Since the screen is
often not in sight, the stick **says** what Dream confirmed: **two rising tones** = engaged, **two falling tones** =
released, **a low buzz** = Dream did not confirm (no connection, or the stick is not allowed) – then nothing changed.
The screen, where it is seen, shows the same: a full green disc “IN” (engaged), a ring “OUT” (released), and a **“?”**
while Dream has not answered for a moment (it never shows a state it only assumes; a press while it shows “?” does
nothing). The line under the clutch's button in the panel says “the button on the wrist engages and releases”, and
a short note “⌚ Clutch engaged on the wrist” appears when it does. **Button B** (the smaller key – not the power
button) gives the [dance lab](#dance-lab) its feedback: one press “good”, two quickly “bad”.

**With glowing poi** worn on the arm that spins, it keeps the poi's turning going while the camera loses them (see
[Glowing poi](#glowing-poi-led-poi)).

Its motion goes into the [sensor input](#sensor-input-movement-in-the-dark-phone-on-the-arm-later-a-wristband) as
`/sticks3/<id>/accelerometer` and `/sticks3/<id>/gyroscope` – learnable onto sliders, strikes, swing, and the dance
detection, exactly like a phone on the arm – and, with its own timestamps, into the dance lab's sessions (below).

**In Dream Dance (#279)** the stick gives the sentences two movements of their own: **“When I turn my arm with the
stick → …”** (a base movement: the arm's rotation about its liveliest axis, either way) and **“When I jolt my arm with
the stick → …”** (an accent: a short, hard jerk – it works in the dark and comes faster than the camera). Its jolt also
helps the camera: for a quarter of a second after it, a throw, push or flinging open counts from 70 % of its
threshold, so it fires sooner. Choose them in the movement choice of a sentence (their stick figure wears the stick).
Without a stick they are offered but do nothing; a stick that rests – on the table, or on the arm that does not
move – changes nothing of what the camera detects.

**What the panel shows of it** (Control → Worn devices, and a badge in the status line): whether the stick is there
(values a second) or gone (for how long), its battery – from 15 % on as a warning, line and badge in red – and its last
press (“Last press: engaged, 12 s ago”).

**When the stick is gone** (battery empty, out of the Wi-Fi): Dream notices within three seconds; the panel shows it as
gone, and a red badge “⌚ StickS3 … gone” stands in the status line. **The clutch stays as it was** – your last word
stands; the panel's clutch button, key K or a MIDI button still change it. (Releasing it by itself would make the
picture jump in the middle of a piece because a battery ran out.)

**Battery:** the radio sleeps between packets, the screen dims after four seconds without a change, while the arm rests
for 20 seconds the StickS3 sends ten values a second instead of 50, and it switches itself off after half an hour
without Dream. Charge it by USB-C; the power button on the side: one click on, a double click off.

### Sessions keep the sensor's raw values (#196)

A [dance lab](#dance-lab) session now also keeps the motion sensor's **raw values with their times** – acceleration
(with and without gravity), rotation rate and orientation of the leading sensor (a StickS3, a phone lending its motion,
any OSC sensor), every value as it came, not only one per frame. A test file made of a session carries them too.
**Playing a session back feeds them to the detection as if they came live:** every frame the playback passes goes
through the stage's detection once, in order, at any speed – the camera's points and the raw values on the session's
clock, exactly what the live sources hand it. So the wristband's jolt (#279) fires again where it was recorded, and a
change since – a looser or tighter tolerance of a sentence, another set, a move taught since – acts on the same dance.
A session is detected by a detector of its own, set like the live one – the live detection keeps its clock and memory
meanwhile, and **↩ Live** hands back to it at once. A jump (the position slider) starts the session's detection anew a
second before the new place; a loop feeds its stretch again from its beginning each time round. Limits: the raw values go to the dance's detection, not to
the sensor sliders learned in the panel (#240) – a session keeps the kind of a value, not the device's address and
channel a learned slider follows.

### The protocol (for your own devices)

OSC over UDP to the sensor port – or by radio through the USB receiver (#278: the same packets; `receiver.py` and
`firmware/lib/DreamRadio/src/DreamRadio.h` describe the radio frames and the receiver's serial line) –, everything under
`/dream/wear/` (`wearables.py` describes it in full): a device sends
`hello` once a second (id, kind, its key, battery, firmware), `imu` 50–100 times a second (id, its clock in ms,
acceleration in g, rotation rate in °/s) and `clutch` on a press (id, key, the wished state, a number – repeated until
Dream answers). Dream answers `state` (clutch, allowed, the number it took) to the address it came from, and `pair`
(the key) once you allowed it. #278: Dream sends `ping` (a number) once a second and the device answers `pong` (id,
that number) at once – half that way is the delay in the panel; to a stick on the Wi-Fi whose receiver is plugged in,
`radio` (the channel).

### If something does not work

- **The stick does not appear in the panel:** Dream running with `--lan`? Stick and Mac in the same Wi-Fi (not a
  guest network that keeps devices apart)? The StickS3 shows “looking for Dream” for long: enter the Mac's address in
  the setup (hold B while switching on). A firewall on the Mac must let Dream (Python) receive.
- **The StickS3 shows “no Wi-Fi”:** the Wi-Fi changed – hold B while switching it on and set it up again.
- **A low buzz after pressing button A:** Dream did not confirm – not allowed yet (panel: **Allow the clutch**), or no
  connection; the clutch did not change.
- **“?” on the screen:** Dream does not answer – Dream stopped, the Mac asleep, or Dream got a new address (the stick
  looks for it again after ten seconds).
- **“allow in Dream” on the screen, the clutch does not move:** click **Allow the clutch** in the panel (the line there
  counts the refused presses).
- **`flash.sh` finds no stick (exit 3):** a charge-only cable, or the stick is off – use a data cable, switch it on or
  put it into download mode (above). **Several found (exit 4):** unplug the others or name one with `--port`.
- **The upload fails twice (exit 1):** another program holds the USB port (close a serial monitor), then the download
  mode above.
- **Two boards plugged in (exit 4, “the same ids”):** the StickS3 and the AtomS3 Lite look alike over USB – unplug the
  one you do not mean to flash, or name the port with `--port`.
- **The receiver does not appear in the panel:** a data cable? Its light **yellow** means Dream does not listen to it
  – Dream starts listening within a few seconds once a page is open (its sensor part starts with the first panel or
  Dream Control); still yellow: plug it in again. Another program holding its port (a serial monitor) keeps Dream out.
- **The receiver's light stays red, the stick says “looking for receiver” or runs “over the Wi-Fi”:** not paired with
  this receiver (pair it: hold the button 2 s, then switch the stick on next to it), too far away, or a channel changed
  just now (the stick finds it within seconds). Moving the receiver up (a USB extension) helps through bodies and walls.
- **The delay in the panel is high over the radio** (well over 10 ms): another radio on the same channel – choose
  another with `DREAM_ESPNOW_CHANNEL`.

<sub>[↑ Contents](#contents)</sub>

---

## Cloud GPU

A rented GPU computes much faster than the Mac, especially SDXL-Turbo and the style models. Dream rents it
at **RunPod** (data centres in Europe, billed in $ per second): under “Computing” → **Cloud GPU** the list has RunPod's
GPUs, the RTX 4090 chosen. **Scaleway** (Paris, billed in €) is currently unavailable – Scaleway accepts no new GPU
instances for the time being – and not in the list; it is still usable from the command line, see
“[Scaleway (currently unavailable)](#scaleway-currently-unavailable)”. After every restart Dream first computes
locally again – the cloud is not remembered, so it is never chosen
by accident. Camera, picture and video frames and the prompt then go to your own machine at the provider; speech and
music analysis stay on the Mac.

**Starting:** choose the GPU, **Start**. A question shows the price and three buttons: **“Start – if not free: RTX
5090 …”** (falls back to the other RTX, 4090 ↔ 5090, each in the same kind secure or community), **“Try only RTX
4090”** and **“Cancel”** – Cancel (or Esc) starts nothing. A running GPU is never switched, the H100 has no fallback.
The card Computing shows what is happening; **Delete** ends it at once.

### Who computes right now

A cloud GPU costs from the moment it starts, but it paints only minutes later. The **badge** at the top of the card Computing, the same in Dream Control, says what is true this moment:

| Badge | What it means |
|---|---|
| **Computing now: Mac** | “Local” is chosen. If a cloud GPU runs beside it, the line below says at which step it is and that it costs. |
| **The Mac bridges – cloud: … · about X min left (it costs already)** | “Cloud GPU” is chosen, but the cloud sends no pictures yet: the Mac paints meanwhile. |
| **The cloud prepares: … · no pictures until then** | The same with bridging switched off: the picture holds. |
| **Computing now: Cloud ✓** | The cloud GPU paints. |
| **Computing now: Cloud · not optimised (a little slower)** | The cloud GPU paints, but this kind of picture was not prepared at its start (see below): the same look, no pause, somewhat fewer pictures per second. |
| **Cloud not reachable – the Mac computes** | A machine is there (and costs), but does not answer. “Start” connects again, “Delete” ends the costs. |
| **No cloud GPU started – the Mac computes** | “Cloud GPU” is chosen, none runs. |

- **The steps of a start**, with the one it is at marked: *GPU starts → Model is downloaded (with per cent) → Model
  loads → Is optimised → Ready*, and a rough time until pictures come. A fresh machine downloads the model on every
  start (SD-Turbo about 2.6 GB, SDXL-Turbo about 7 GB). No line of a log is shown; what `dream-cloud` last said is in
  the tooltip of the line under the buttons while it works.
- **“Is optimised” happens only at the start, never on stage.** Before its first picture the cloud GPU compiles the
  model for the usual pictures (512 and 384 px, each square and 16:9 – 896×512 and 704×384; with the reference picture's technique if a reference picture
  was chosen at the start) – it cannot paint during that, so this is a step of the start and the Mac bridges it.
  Afterwards nothing is compiled any more: when something arrives the model was not prepared for – another size, the
  16:9 format, pose or outlines, the first reference picture, a model switched to on stage – the **cloud paints on
  uncompiled**: no pause, the same look, a little slower, and the Mac does **not** step in. The badge then says
  “Cloud · not optimised (a little slower)”. It may say so for a size that in fact still runs compiled (PyTorch
  decides picture by picture and does not tell). **Limit:** an unprepared kind of picture stays unoptimised until the
  machine is deleted; optimising it while the cloud paints is not possible on one machine (measured on an RTX 4090:
  0.2–0.4 pictures/s and broken pictures meanwhile).
- **Bridge on the Mac automatically** (switch in the card and in Dream Control, on unless you switch it off): while
  the chosen cloud GPU cannot paint – it starts, downloads, loads, optimises before its first picture, or does not
  answer – the Mac paints, and the cloud takes over by itself as soon as it delivers pictures. It never steps in while
  the cloud paints, optimised or not. Mind: the Mac is **slower** (SDXL-Turbo very much so), and it **loads
  its own model** for it (some seconds to a minute; the very first time a download) – which then stays loaded, so the
  next bridge starts at once. The look can differ a little between the two. With the switch off nothing is painted
  until the cloud is ready.
- **Switching to “Local” does not stop the cloud GPU:** it goes on preparing (and costing) – only “Delete” or the
  automatic deletion ends it. The costs so far stay visible while the Mac computes: in the line under the buttons and
  as a red chip below the preview.
- **When the cloud GPU is ready** Dream says so three ways: a chip and the status line in the panel, a **notification
  of macOS** titled “Dream” (it comes from “Script Editor”; allow its notifications in the system settings once –
  switch them off with `DREAM_NOTIFY=0` in `dream.env`), and in Dream Control the button **“☁ Cloud ready – switch?”**
  (also in the panel) while the Mac still computes. With “Cloud GPU” chosen it switches by itself.
- A machine started with an earlier version of Dream has none of these words: it shows “GPU starts” until its model
  is loaded, then “Ready”.

**Compiling and the compile cache:** on the cloud GPU the model is compiled for the card before its first picture
(torch.compile, TF32), slim in one variant. `dream-cloud` brings the compiled code to the Mac as a **cache**
(`~/.cache/dream/compile`, per GPU type, PyTorch version and model) and takes it to the next machine: the **first**
start on a GPU type takes about 7 minutes until the first picture, later ones about 1.5 (measured on an RTX 4090 with
SDXL-Turbo, square and 16:9 at 512 and 384 px: the step “Is optimised” took about 5 minutes without the cache and
half a minute with it; the first start after this change compiles anew, the earlier cache does not hold the 16:9
pictures). With
a style reference picture in the cloud, its technique comes with the first reference picture; the cloud then paints
uncompiled (measured about 4.5 instead of 5 pictures/s) – if a reference picture is chosen at the next start, it is
compiled in at once. If compiling fails, the model simply runs normally (switch it off: `DREAM_COMPILE=0`). After
this one compile PyTorch only runs what is compiled and compiles nothing new (`eager_on_recompile`), so no picture
ever waits for a compile – see “[Who computes right now](#who-computes-right-now)”.

**Overlapping pictures:** with live inputs (camera, video, light trails) two to three pictures are on their way at the
same time, so the GPU does not wait for the way over the internet; with “Dream only” and “Picture” each picture builds
on the previous one, so it stays one. Below the preview it says “… pictures/s · GPU … ms · way … ms · overlapping”:
GPU = computing time per picture, way = transfer.

**Saving the line (automatically, cloud GPU only):** pictures go both ways as WebP instead of JPEG, live inputs go up
at 5/8 of the size, the cloud scales them back to full size before dreaming; the picture comes back at full size, the
projector stays sharp. “Dream only” and “Picture” stay at full size (they build on the last picture and would get
softer round by round). With a camera picture the upload fell from about 57 to 25 KB per picture, the download from
79 to 46 KB. Below the preview: “↑ … KB ↓ … KB”.

- The machine is **deleted automatically after 2 hours at the latest** (a timer on the Mac; in addition the machine
  switches itself off). If the Mac is off in that time, check yourself: `./dream-cloud status`.
- The panel and Dream Control show the GPU's state without asking all the time (#176): Dream looks itself – every
  few seconds while a GPU starts, stops or is in use, every half minute otherwise, rarely while no provider is set up –
  and tells them. Guests see nothing of the cloud.
- In the terminal:

```bash
./dream-cloud status
./dream-cloud start --type runpod:RTX-4090 --model sdxl-turbo
./dream-cloud stop
```

`stop` deletes machine, disk and IP. Nothing costs afterwards.

<sub>[↑ Contents](#contents)</sub>

### RunPod: set up once

1. An account on runpod.io, top up credit under **Billing** (from $10 for many hours). Without credit nothing starts.
2. Under **Settings → API Keys** create a key: REST API → **read and write pods** (optionally read billing), nothing
   else. Put it into the keychain on the Mac (it asks for the key; never in files or chat):
   ```bash
   security add-generic-password -a dream -s runpod-api-key -w
   ```
3. An SSH key on the Mac (`~/.ssh/id_ed25519.pub` or `id_rsa.pub`) is enough – Dream gives it to the pod, nothing needs
   to be stored at RunPod. Do not create anything in the RunPod web interface itself (“Deploy” costs at once).

Recommended: RTX 4090 (for Dream as fast as more expensive cards). Billed by the second; a started GPU is yours until
“Delete” (no spot machines). The pod also deletes itself if the Mac is off. Error messages in the card: no credit, no
fitting GPU free in Europe right now (choose another GPU or try later), key without rights. Dream's PyTorch is built for
CUDA 13; on machines with an older driver (12.6 or newer) `dream-cloud` installs the matching PyTorch.

**Measured (RTX 4090):** the GPU computes a picture (512 px, 1 step) in **26 ms** – seven times faster than the Mac
(≈ 190 ms). The picture rate depends mostly on the line, not the GPU: each picture must go up and come back, the way to
the data centre costs ~35 ms. What helps: a faster upload (cable instead of Wi-Fi, fibre), **384 px** instead of 512,
and the line saving above.

### Scaleway (currently unavailable)

Scaleway accepts no new GPU instances for the time being, so the panel and Dream Control do not offer its GPUs. The
way stays in `dream-cloud` and is still usable from the command line: `./dream-cloud start --type L4-1-24G` (also
`L40S-1-48G`, `H100-1-80G`); status, `stop`, the cost display and the automatic deletion work as with RunPod. Without
`--type`, `dream-cloud start` takes RunPod's RTX 4090. Set up once:

```bash
brew install scw
scw init
```

`scw init` asks for access key and secret key (they stay in `~/.config/scw/config.yaml` on the Mac); choose the default
zone **fr-par-2**, telemetry **no**, **add** the local SSH key. `dream-cloud` creates machines only in the default
project of this configuration (`scw config get default-project-id`).

**SSH key:** Scaleway console → IAM → SSH keys – the key from `~/.ssh/id_rsa.pub` must be there, otherwise Dream does
not get onto the machine (it costs anyway, until `dream-cloud stop`).

**GPU quota:** new accounts are often not allowed to create a GPU (“quota exceeded … 0/0”). Check in the Scaleway
console → Organization → Organization Dashboard → tab **Quotas**, product “Instances”, search “L4”: if L4-1-24G shows at
least 1, it works. Otherwise have it unlocked: **“Verify ID”** at the top or **“Contact support”** with “Instances,
L4-1-24G, fr-par-2, quota 1”. Prices: L4 (24 GB) about €0.79 per hour, L40S (48 GB) about €1.47, H100 (80 GB) about
€2.87; every type needs its own quota.

---

## Claude

Dream can ask **Claude** (Anthropic's AI) for what needs judgement rather than speed: turning a wish in words into
settings or a new picture, finding out why the picture stutters, and answering questions about Dream from this manual. It is optional and paid per use from your own
Anthropic account; without it everything works as before (the small local model via Ollama, plain rules).

Everything Claude does is in **one card, “Claude”**, at the top of the panel (and the same card in Dream Control): the
switch **“Dream may ask Claude”**, a lamp (green: ready · yellow: waits · red: cannot · grey: off) with one sentence on
what Claude does or why it cannot, the **Claude field**, and what it cost this month. Budgets and the sign-in check are
folded away under **Fine points**.

### Sign in once

Either (recommended) the sign-in of Anthropic's command-line tool – nothing to copy anywhere:

```sh
brew install anthropics/tap/ant     # once (or see platform.claude.com/docs for other ways)
ant auth login                       # opens the browser; the SDK finds the sign-in by itself
```

or an API key from the [Claude Console](https://platform.claude.com/) as a line in `~/.config/dream/dream.env`
(`chmod 600` that file):

```sh
DREAM_ANTHROPIC_API_KEY=sk-ant-…
```

Then **🔌 Check the sign-in** (under **Fine points**): it asks Anthropic whether the sign-in works, **without cost** (it
reads the list of models, no tokens). The key is never shown, logged, written into the ledger or sent to a page.

### Budget and what it cost

- **Budget per month** and **per day** (under **Fine points**; defaults 20 $ and 5 $): a request goes out only while what
  this month and today cost, plus what requests under way may still cost, plus this request's **worst case** (every
  character a token, the full answer length) stay below both. A request that does not fit is not made – the lamp turns
  red, “The budget is spent”.
- Every answered request is written at once to the **ledger** `~/.local/state/dream/claude/ledger.jsonl` (time, what
  for, model, tokens, dollars – never a text, a picture or the key). The sums on the card are read from it; a new month
  starts at zero by itself. A test copy (`--test-copy`) keeps a ledger and budgets of its own.
- The model (as of 2026-12): **Claude Haiku 5.5** at low effort – about 0.1 ct per request. Another model by
  environment variable in `dream.env`: `DREAM_CLAUDE_WORDS` (the field) and `DREAM_CLAUDE_LIVE` (the sign-in check); a
  model Dream does not know is priced like the dearest one, so the budget stays safe.
- The same system text is cached (prompt caching): repeated requests cost a fraction.

### The Claude field

One line for everything: type what you want – and **Do it** (or Enter), or hold **🎙** and speak – or tap it, speak, and
tap again (Whisper on this Mac; the 🎙 turns red while it records).
In Dream Control speak with the microphone of the phone keyboard. Claude decides what the words are:

- **A change** – “slower and bluer, more ink”, “fly in faster”, “darker, the waves effect on the beat”: Claude (about
  0.1 ct) gets the settings a wish may change – the picture's numbers (transformation, zoom, rotation, colour drift,
  drift, smoothing, morph, music and movement sensitivity), the prompt, the effects and their strength, style, style
  world and crossfade, master brightness – and every other setting that is safe to change by words: the input (“switch
  to the camera”), quality and format, music on/off and its patterns, the playlist's pace, the movement mode and
  the clutch, the autopilot, outlines and pose, Syphon, the LED chain and the Hue lamps on/off and their brightness –
  each with its range and current value, and changes only those the wish needs. Dream checks every value against its
  range before it is taken. Never among them: the cloud, the model, the size, devices and addresses, files (playlists,
  reference pictures, calibration), names, the movement detection kind and Claude's budget. What Claude asks for that
  words may not change, the line says (“Not possible by words: …”). **Pause and blackout stay your buttons:** words
  never pause the dream, and the master brightness never goes below 10 % by words – also not when Claude declines a wish.
- **A new motif** – “a lighthouse at night”, “black and white, film noir”: besides the prompt Dream **paints a fresh
  picture** of it (as **✨ Picture** does) and dreams on from there – so the new motif is really seen at once, not only
  nudged into the old picture. “Paint a new picture” paints a fresh one of the same prompt.
- **A problem** – “it stutters”, “no picture”: Claude reads Dream's own numbers right now and answers what is most
  likely wrong, with the number that shows it, and the one step to take; the lamp beside the answer shows how bad it is
  (green fine, yellow tight, red bad). The numbers: pictures per second, GPU time and the way of a picture, this Mac's
  load, memory and swap, model, size, quality, local or cloud and the cloud's state, how many stages are open, whether a
  model loads, and what went wrong in the last half hour (no pictures for 30 s, the stage gone, Claude or the cloud
  lost – kept in memory only). Numbers and setting names only – never a picture, an address or a name. Smooth is about
  2 or more pictures a second locally and 6 or more in the cloud.
- **A question** – “how do I get the output onto the projector?”, “where do I record?”: Claude reads this manual (in the
  stage's language) and answers in one or two sentences, with the name of the section that tells more. When Dream can
  do it itself – settings a wish may change, or opening the output window, the page of Dream Dance or of Flowtrack on
  this Mac – the answer shows what it would set as chips and a button **✓ Do that**; **↶ Undo** brings the values back.
  Nothing that costs money (the cloud GPU, Claude's budget) or changes your files (saving, deleting, recording) is ever
  offered – the sentence only names it. Dream Control offers settings only, never a page. The manual goes to Claude
  cached (prompt caching): the first question costs about 1 ct, further ones within five minutes about 0.1 ct
  (estimated from the manual's length; the ledger shows the real cost).

One sentence comes back (in the language you spoke) and a chip per changed setting: ▲ up, ▼ down, from → to.
**↶ Undo** brings the values – and the input, after a fresh picture – from before the last wish back.

- **Without Claude:** words about a problem get plain rules on the same numbers (the line says “by rules”): more than one
  stage open, no stage, paused, the model loading, memory running out, a long way to the cloud, or a size, quality or
  model too big for the pictures per second. A question (a question mark, or words like how, where, can) gets the
  titles of the sections whose words match best (“perhaps in the manual: …”). Any other words become the prompt, as before (rewritten into English by
  the small local model via Ollama); the line says why. With “Words only on this Mac” the field never asks Claude.
- Only this Mac and Dream Control can use the field; a guest (Dream Remote) never.

### Words: Claude first, the local model after

Three things need a language model: the **spoken prompt** (🎙 or key V), the **✨ AI playlist** from a keyword and the
words for **calm and wild** (“Content reacts to energy”). They ask **Claude** first (Haiku at low effort, about 0.1 ct a
request; the same budgets and ledger as above – in the ledger as `voice`, `playlist`, `energy`). When Claude cannot
answer (switched off, not signed in, no network, the budget spent) or **“Words only on this Mac”** is on, Dream asks the
small **local model** through Ollama (`llama3.2:3b`).

- **Ollama starts by itself:** if it does not answer, Dream starts `ollama serve` in the background, waits up to 15 s and
  asks then – the pictures go on meanwhile, the card says “Language model starting …”. An Ollama that already runs (the
  Ollama app, another program) is left alone; Dream ends only an Ollama it started itself, when Dream ends.
- **The model is let go after 2 minutes** without a request (Ollama's `keep_alive`): warm for a few requests in a row,
  then the memory belongs to the image models again. Another time by `DREAM_OLLAMA_KEEP_ALIVE` in `dream.env` (e.g.
  `10m`; `0` lets it go at once).
- **Neither answers:** as before without a language model – the spoken words become the prompt as said, calm and wild
  get general words, the AI playlist says that nobody answered.
- The line under the switch shows **which way wrote the last words** – “Words by: Claude”, “… the local model (Ollama)”
  or “… none” (red lamp) – and what is missing: “Ollama is not installed (brew install ollama)”, “The local model is
  missing: ollama pull llama3.2:3b”.

**Privacy:** the audio never leaves the Mac (Whisper runs here). But with Claude, the **text** of what you said, the
keyword of a playlist and the current prompt go to **Anthropic** (the Claude API; Anthropic's
[privacy policy](https://www.anthropic.com/legal/privacy) applies). **“Words only on this Mac”** (card “Claude”, in the
panel and in Dream Control; off by default; a guest cannot change it) keeps them here: they go only to the local model,
never to Claude. The Claude field then uses its ways without Claude too (“Words only on this Mac – your words became
the prompt”).

### Without Claude

Switched off, not signed in, no network, Claude busy, the budget spent, a declined request: Dream carries on without
it – the field uses its ways without (above), and the card says why. Nothing waits for Claude on stage.

**Pictures:** Claude never gets a picture – only words, settings, Dream's own numbers and this manual.

### If something does not work

| The card says | What to do |
|---|---|
| “The Claude SDK is missing on this Mac” | `uv sync` in the Dream folder, then start Dream again. |
| “Not signed in” | `ant auth login` in the Terminal (or the key in `dream.env`), then **Check the sign-in**. |
| “Claude cannot be reached” | No internet (hall Wi-Fi?). Dream carries on; check again later. |
| “The budget is spent” | Raise the budget on the card – or wait for tomorrow / next month. |

<sub>[↑ Contents](#contents)</sub>

## When something gets stuck

- **A picture that turns, races or flickers and you don't know why:** look for the orange and red sliders and card
  strips (see “What the sliders show”), or tap **↺ Reset** – it glides back to the defaults and can be undone for 10 s.
- **🔮 Relieve** (title bar of the panel and of Dream Control, not for guests): when Dream gets slow and you don't want
  to hunt for the cause. The face on the button is the load right now – 😌 plenty of power, 🔮 dreams smoothly, 😬 getting
  tight, 🥵 overloaded, 🤯 far overloaded, 😴 paused (smooth means about 3 AI pictures a second on the Mac, 4 in the
  cloud). A tap takes back, one step after the other, what costs most: diagnostics → style model and style reference
  picture (only with SDXL, faded out first – the style goes early) → quality “Fluid” → outlines, depth and pose (their strength
  slides to zero first, then they switch off) → resolution 512 px. The model is never
  switched and the movement detection never changed – those stay your choice. After every step it waits a few seconds and measures; as soon as Dream
  runs smoothly it stops, the rest stays as it was. While it works the face exhales (😮‍💨) and the button counts the
  steps with a bar underneath. The chip “🐢 relieved: …” says what was taken back; **↶** puts everything back as it
  was. **The autopilot presses it too** when Dream stays overloaded (🥵/🤯) for 15 seconds, at most every two minutes
  (“🤖 Autopilot relieved: …”).
- **“⚠ Memory short” (red chip, red tile “swapping”):** the Mac pushes memory onto the disk, everything gets sluggish.
  Most common reason: a big language model in Ollama that is still loaded (e.g. from another program). `ollama ps`
  shows it, `ollama stop <name>` frees it (it loads again on next use). Also helps: close unused programs and browser
  tabs, SD-Turbo instead of SDXL-Turbo, 512 px instead of more.
- **The stage stays black or dark:** restart and update Dream (see above). In prompt mode drift helps; an entirely black
  picture after an update usually means the old version still runs.
- **The picture on the stage or in the output window looks wrong (stripes, black, wrong colours), stutters, or the
  AI makes clearly fewer pictures than it used to:** the graphics card draws the picture (WebGL 2) and shares its time
  with the AI. Open the page with `?render=canvas` at the end of the address (http://127.0.0.1:7860/?render=canvas,
  http://127.0.0.1:7860/output?render=canvas): then it draws with Canvas 2D. If that helps, please report it with the
  browser and the Mac. In the first seconds after a start the AI is slower either way (the model warms up) – compare
  after that. A badge “The graphics card’s drawing (WebGL 2) stopped …” means the browser lost its graphics context;
  Dream goes on with Canvas 2D and returns by itself.
- **The controls are extremely slow:** is a second Dream, a second stage or another GPU program running? Keep only one
  stage open.
- **“site can't be reached” on the phone:** see “If the phone does not connect”. The macOS firewall was not the reason
  in a test; Firefox instead of Chrome on Android helped.
- **“Not enough memory for this picture”** (#177): the Mac's GPU memory ran out – choose a smaller size, SD-Turbo,
  or close other programs and AI models (e.g. Ollama). Dream logs every failed picture and dreams on with the next one.
- **“No answer from the AI for a while – reconnecting …”** (#177): the stage got no answer for 10 s (the first
  picture of a connection: 3 minutes) and opens the line anew by itself; a single broken picture never stops it.
- **Speech input shows an error:** restart Dream; really hold key V (too short → “Too short”).
- **Scaleway “quota exceeded”** (command line only for now): the GPU quota is missing, see “Scaleway (currently
  unavailable)”. Dream says so in the Computing
  card (“Start failed: no GPU quota for … – … Quotas”) and switches back to “Local” by itself; nothing costs. The ID
  verification alone is not enough – the quota must also be requested from the support.
- **Chip “☁ …” below the preview:** red means a GPU runs or starts (it costs money); neutral “not started” means the
  cloud is only chosen as the computer. “Delete” is active only when something runs, and shows “Deleting …” and
  “Deleted ✓”.
- **Red movement warning at the top:** no camera (allow access in the browser, connect a camera) or the AI model could
  not be loaded (the very first time “Hands (AI)” needs the internet). Key D shows what the detection sees.

**Still stuck, or found a bug?** Open an issue on GitHub (the form asks for what helps; leave out keys, QR codes and
your own paths). A security problem goes privately – see `SECURITY.md`. Pull requests are welcome, see
`CONTRIBUTING.md`; their authors sign the Contributor License Agreement (`CLA.md`) once, by a comment the CLA bot
asks for.

<sub>[↑ Contents](#contents)</sub>

## Disk space and removal

Locally: the Python environment `.venv` in the Dream folder (about 1.2 GB) and the models in the Hugging Face cache
(SD-Turbo about 2.6 GB, SDXL-Turbo about 7 GB if used locally, style models 10–320 MB each, the reference adapter about
3 GB, the depth model about 50 MB). The depth of clips and pictures (#344) lies in `~/.local/state/dream/depth/`, about 10 MB per minute of clip. Saved pictures and clips lie in `~/Pictures/Dream/`,
the clip library in `~/Pictures/Dream/Library/`. To remove:

```bash
rm -rf <Dream folder> ~/.cache/huggingface/hub/models--stabilityai--sd-turbo ~/.cache/huggingface/hub/models--stabilityai--sdxl-turbo ~/.cache/huggingface/hub/models--madebyollin--taesd*
```

<sub>[↑ Contents](#contents)</sub>

## Acceptance

With `./acceptance/run 282` the Presenter takes you step by step through the acceptance of a story – with several stories one after the
other: `./acceptance/run 282 279 284`. It is a tool beside Dream, used only for acceptances: Dream itself is not
changed for it, and it needs nothing but a running Dream on this Mac (port `DREAM_PORT`, default 7860).

**What happens**
- A small window opens beside Dream: the **Presenter** (a window of its own – Google Chrome when it is there, else your
  default browser – never a tab beside the stage). Each story starts with **“So soll es wirken”**: what the feature is
  meant to achieve, in a sentence or two, and what you need for it (devices, a dark room, music). Then come 3–6 short
  steps, each with one line **Do** and one line **You see**, big; background, what to do when it does not work and the
  list of settings the step set are behind **More …**. At the top a dot per step (a click jumps there) and whether
  Dream is connected.
- **The showcase comes first:** the first step of every story sets Dream up so that the feature shows its strongest,
  most convincing effect (input, the AI on with a fitting prompt and strength, mode, effects, room light) – then only
  the few checks that matter, with a short counter-check where it helps.
- **Every step sets Dream itself**: the runner connects to Dream's control line like the panel does and sends the
  step's settings – input, movement mode, detection, sliders, switches. You do not hunt for settings, and no step
  depends on how you left Dream: what a step compares acts with everything it needs set by the flow (e.g. rotation only
  with the AI on). Steps with **Compare** have buttons (A, B, …) to switch between variants live, e.g. a slider at 0
  and at 0.6. Going back takes a later step's settings back too.
- **What is new** is shown as a screenshot of the panel (or of Dream Control) with the new element
   framed in pink – made in the background in a headless Chrome that shows the panel with your current
  settings but talks to nobody else (it is not a second stage; your Dream does not notice it). A click enlarges it.
- **✓ Fits / ✗ Does not fit** and a **note** per step. "Fits" goes on to the next step; "Does not fit" puts the
  cursor into the note. ← and → on the keyboard go back and forth.
- **Steps left without a verdict** are listed before the end ("Done ✓" or **End**): tap one to go back to it, or
  **✓ All without a note fit** – a step with a note stays open, the note says something is not quite right.
- **At the end** – "Done ✓" on the last step, **End** at the top, closing the window, or Ctrl-C in the terminal –
  Dream's settings go back to how they were before the acceptance – also what Dream changed by itself along the way
  (e.g. the values "⚡ Fast" replaces) and what you changed by hand during the acceptance. What you set up while following a step stays: device addresses and
  selections (WLED, Hue, star projectors), the calibration, cameras, profiles and movement sets, the marker colours,
  the cloud and Claude's budget, and the style worlds. When the next story starts, Dream is first put back to how it
  was too, so every story starts from the same Dream.
- **The result** is written to `~/.local/state/dream/acceptance/<date>-<time>-<stories>.md` (to read) and `.json`
  (for Claude), after every verdict: each story "fits", "does not fit" (a step did not fit) or "open", every step
  with its verdict and note, the version of Dream (git commit, code fingerprint). Screenshots lie beside it.
- **When something goes wrong:** if Dream restarts during an acceptance (e.g. #262 asks you to), the Presenter waits and
  goes on. If the runner itself was cut off (killed, crashed), the next `./acceptance/run` first brings back what it
  had set and what still stands as it set it – nothing you changed since. `./acceptance/run --restore` brings back
  everything of that acceptance, as the end of a normal run does.
  `./acceptance/run --list` lists the stories that have a flow.

Steps you do yourself – getting keys, flashing a device, holding poi, darkening the room – are steps with text only.
What the runner cannot set (rows of a mode's table, buttons like Blackout) is a text step too and says so.

**Flow files.** Each story's branch carries its flow, `acceptance/flows/<story>.json` (schema:
`acceptance/flow.schema.json`): the story's number and title, `effect` (what the feature is meant to achieve – one or
two sentences, shown as “So soll es wirken”), `needs` (optional: what the runner cannot set) and 3–6 steps – `title`,
`showcase` (`true` on the first step, and only there), `do` (what you do, one line of at most 180 characters), `see`
(what you should see, at most 220; a step without it is an instruction), `more` (background behind “More …”), `set`
(Dream setting keys and values exactly as the panel sends them, kept for the story's later steps), `compare` (2–4
variants, each with a `label` and a `set`, only for this step) and `new` (`selector`: a CSS selector of the new
element – every match is framed; `label`; `page`: `/` or `/remote` – the pages of Flowtrack and Dream Dance live only
from the stage that opened them, so their new elements are named in the text). **Self-contained steps:** every story
starts from `BASE` in `acceptance/flow.py` (not paused, master up, no autopilot, playlist, style, movement mode or
effect – a flow sets its own where it needs one), and a step or variant that changes a setting which acts only
through others sets those too (in itself or an earlier step), never relying on Dream's current state – the table
`NEEDS` there (e.g. rotation needs the AI on: an input, a prompt and strength > 0), else the `needs` of the setting in
`settings.SETTINGS`. The texts of a flow are German (they are the owner's
script); everything else is English. `tests/test_acceptance.py` checks every flow file against the schema, against
Dream's settings table (a key Dream does not have, or a value Dream would clamp or refuse, fails) and against `NEEDS`
(a step that would depend on the owner's state fails), that it has 3–6 steps and starts with its showcase, and runs the runner against a stand-in for
Dream's control line on 127.0.0.1 (never a real Dream): each step's settings, back and forth, variants, the next story
starting from how Dream was, a Dream that restarts, Ctrl-C, a run that was cut off, a Dream that does not answer at the
end, and a screenshot in the runner's own Chrome (skipped without one).

## Tests

`uv run pytest -n auto` runs the automated tests on every core of the Mac (about half a minute; `uv run pytest` runs them one after
the other; no model, no GPU, no network – they use a stand-in for torch and
a temporary home folder, so your own settings, keys and pictures are never touched). They check who may do what (every
route of the server for this Mac, Dream Control, guests, Dreamy Eyes and devices without a key), the origin check, the
ranges of every setting, the folders, the home-network certificates, the MIDI, sensor and playlist helpers, the
translations and what keeps Dream running smoothly (the prompt encoded once per prompt, no waiting for a loading model
or a slow device, the state file written once the hands rest, the small preview), and that a picture size Dream does
not have becomes the nearest one for the stage, Dream Control and whoever sent it (`tests/test_size.py`;
`node --test tests/js/size.test.mjs`: the stage's picture always has a size, whatever its list says). `node --test tests/js/morph.test.mjs` (#215) plays the motion between the pictures as plain numbers
(`static/morph.js`) – 1 to 8 pictures a second, uneven and late ones, several requests at once, a pause – and checks
that nothing on the stage ever moves back. `node --test tests/js/beat.test.mjs` tests the beat detection (#195) on synthesised music (house with
room noise, a dotted kick at 100 BPM, a half-time section, a 4-bar break with a drop, drum & bass with taps, music
without drums, a 120 Hz display; #377: a break that fades in with a lone soft kick in it, a dry kick before the bass
line comes in, an 8-bar break with its expected drop, a drop quieter than before, the volume turned down for good) and
the beat grid. `tests/js/drops.test.mjs` (#377) runs the detection over real electronic tracks of your own – they never
come into this repository: `DREAM_DROP_TRACKS=<folder> node --test tests/js/drops.test.mjs` with the audio files
(`<name>.mp3`, `.wav`, `.flac` or decoded `.f32`; ffmpeg decodes them) and a `reference.json` beside them that names
each track's tempo and breaks (`{"<name>": {"bpm": 138, "breaks": [{"start": 210.0, "drop": 240.1, "bars": 17.3}]}}`,
seconds in the track; optional goals under `"expect"`). Each track runs `DREAM_DROP_RUNS` times (default 3) with
slightly uneven frames, as live; it says how many main drops (after 8 bars or more) were heard, how many without a
false drop before them, and how late. Skipped when the variable is unset. `node --test tests/js/director.test.mjs`
(#366, #374) plays the autopilot's direction without a browser: chapters as a theme with variations, contrast,
liveliness, plans from elsewhere; #374: in a break the chapter stands (no part used up, nothing set) and the picture
thins out and tightens towards the drop – calm hardly at all –, a big drop brings the next part in a chapter's first
half and the next chapter later, with the motif it announced in the break and a peak that is over after a few
seconds, a short drop changes nothing, and a new section of the music turns nothing in a break. `node --test tests/js/soft.test.mjs` (#211) tests the shares of the soft switches
(old input picture, old and new prompt, a change during a running fade). `node --test tests/js/keyframe.test.mjs` (#355) tests when the key picture of a new motif is asked for (only once the motif stands, only in “Dream only”, a late one for an old motif dropped) and how it rises and falls in the inputs. `tests/test_wled.py` and `node --test tests/js/roomlight.test.mjs` (#212) test the room light against a fake WLED receiver (a UDP socket on 127.0.0.1): the DDP packets (header, push flag, LED count, several packets for a long chain), the smoothed colour, strength, master and blackout, the beat pulse and the flash, #270 the dance's dimming, flash and running pulse (one per gesture, its direction, under master and blackout, packets at the fake receiver), that a device that does not answer slows nothing, that light goes only to the home network, that guests change none of it, and the mDNS answers (`tests/test_mdns.py`); `tests/test_roomlight_mood.py` (#274) the light with the autopilot's mood (calm: no flash on a drop, a soft pulse, slow colour changes; wild: a strong pulse and a brighter flash; in the middle and without the autopilot as before; a trance's flash stays; the room light's settings untouched). `tests/test_hue.py` and `node --test tests/js/huecard.test.mjs` (#272) test the Hue lamps against a fake Hue Bridge (an https server on 127.0.0.1 with a certificate of its own): pairing with and without the link button, the key (only in the config folder, mode 0600, never in a log or a message to a page, never to a device whose certificate is not the bridge's), the rooms, zones and lamps, the colour in each lamp's gamut, at most one change a second per lamp and ten a second in all, master and blackout, the previous state back after every kind of end, that a slow or gone bridge slows nothing, and that guests change none of it. `tests/test_stars.py` and `node --test tests/js/starcard.test.mjs` (#271) test the star projectors against fake Tuya devices (Tuya's local protocol 3.3 on a TCP port of 127.0.0.1, encrypted with each device's Local Key – the real tinytuya talks to them – and their broadcasts sent to 127.0.0.1 only): the device file (only in the config folder, mode 0600, made private again when someone loosened it), the DP families and an owner's own mapping, the colour with strength, master and a turn of the mood, the perceptual strength curve, the laser's cap, its switching off when too low and its breathing with the picture, at most one change a second per projector, blackout and laser at once, a scene's `laser=…`, the previous state back after every kind of end, that a slow projector or one with another key slows nothing, that the Local Keys are never in a log (not even with every logger at DEBUG), a test's output or a message to a page, that nothing goes to an address outside the home network, finding the devices by their broadcasts, and that guests change none of it. `tests/test_recording.py` and `node --test tests/js/recorder.test.mjs` (#276) test recording the output: the pieces appended in order (a piece sent twice is not written twice, a missing one is refused), the end after 15 minutes – by the stage, else by Dream –, a stage that went away (the file stays and plays), the disk limit (the stop before it is full, no start with too little room), size and bit rate, path-safe names Dream gives itself, that only the stage on this Mac hands video in and only this Mac and Dream Control start or stop (guests neither start nor hear it), and – with ffmpeg at hand – a real WebM and MP4 cut into pieces, joined and checked with ffprobe, whole and broken off; the engine of the stage with a fake MediaRecorder and a fake Dream (format choice, the stop's last piece, the 15 minutes, Dream's stop, a failing or lagging upload) and the button's words (one button: the running time, the last minute, what was saved; no settings, no hotkey). `tests/test_library.py` and `node --test tests/js/clipplay.test.mjs` (#316, #329) test the clip library and its deck with stand-ins (no model, no GPU): every video in the folder listed (title from the file name, picture and length made once by Dream, nothing written beside the owner's video, hidden, half-written and sharpened copies left out), a scene of the subconscious with its title, world and scene text, only the library's own files served, favourites and collections (kept in the config folder by file name, a selection at once, what is refused), deleting (everywhere, the stage dreams on), a clip from the dream temporary on top until kept (its picture and prompt with it, old ones gone), the Finder only on this Mac, moving earlier test folders in once without duplicates, that no page makes a clip, that guests never hear what the deck plays, and – with ffmpeg at hand – a real scene checked with ffprobe; the player on a fake video element (the lists, the search, what follows in each order, the autopilot's world clips with favourites three times as often, every change crossfaded, one clip in a loop by default, the held position slider, the stepless speed (down to a still picture, below the browser's slowest picture by picture), ±2 s, back into the dream, a kept clip playing on, Dream Control's commands) and the deck in a real browser (mini player, window, search, collections, the held slider, selecting with ⌘/⇧ and ⌘A into a collection at once, Esc and a tap outside). `tests/test_journey.py` (#317) tests the dream journey: the way through the stations and back, the colour drift that ends where it began, the pull back to the first picture, that prompt and noise blend from motif to motif with more steps than live (with a stand-in for one picture's painting), the finer size, rolling a journey anew, and – with ffmpeg – a journey through the whole queue: 120 frames at 24 fps whose last frame is next to the first. `tests/test_motion.py` (#318) tests real motion with a stand-in for the video model: its size, that the text encoder is let go before the model is loaded, that a step that stops ends it and frees the GPU, every picture model gone before the video model comes, and (#327) that the queue no longer takes real motion – it is made only in the subconscious: an old job is dropped, an earlier clip is not rolled anew there. `tests/test_autodream.py` (#334) tests the subconscious planning dreams itself: due only after the gathering time, with nothing waiting and only when it could compute, one planner at a time, an hour's rest after a failure, the `dream` command, the switch and the menu bar. `tests/test_diary.py` (#332) tests the dream diary with stand-ins: impressions kept at once as given (a photo copied without EXIF, only its id kept), their joint reading with the dream-work (Claude and the rule; archetypes recognised by name, none out of duty; unknown archetypes, dreams and photos dropped), `add --write` from the day and the memory, a finished dream's entry and last picture, a dream going on from an earlier one's last picture (no new start picture), notes on what mattered, recurrence and fading, the diary's commands (never a photo in it) and the picture a pod needs. `tests/test_loratrain.py` (#342) tests a style LoRA of one's own with a painted film and a fake pod: black, fades, blur, subtitles, doubles, the bars and a logo cut off, the most different pictures, one scene of a film, pictures of one's own without EXIF, the review page (only this Mac's key, only the set's files), the captions in small pictures (and from Ollama on this Mac where Claude gives none or declines, or with `--local` only), the plan, the training's start only with a cap and the owner's word, the pod deleted after a training, at the cap (what was learnt kept), on a failure and a slow line, the LoRA among the owner's own, sample pictures per look; the trainer itself was run with a tiny SDXL by hand. `tests/test_styleloras.py` (#338) tests the style LoRAs with stand-ins: the curated list (named, licensed, no file in the repository), your own ones from the config folder, the strength's bounds, the download into the Hugging Face cache (a stand-in), the interpreter's choice (at most one, never one of the last dreams', the rule now and then), every new picture painted with it (the realistic first picture without, a face's pass weaker), painting without when it cannot be fetched, the archetype's own LoRA beside it, the command line and what goes to a pod. `tests/test_interpreter.py` (#331) tests the dream interpreter and the finish with stand-ins: the plan (one idea, looks, act lengths, at most 20 s, only known archetypes, two figures left and right), the prompts (calm ends, signs, black and white), the estimate in `add`, face crops (512 px, no EXIF), start pictures to choose from with a separate face pass per person and only their own crops, a further round when Claude rejects all, Claude seeing small pictures only, the first picture without Claude, a style picture, a look change at an act's boundary, the colour grade (LUT) and ffmpeg's chain, RIFE's in-between frames and its installation, the menu bar's states and what goes to a RunPod pod. `tests/test_zimage.py` (#339) tests the second painter: the model in the plan (never with figures or a style picture), the rule taking turns, the switch, Z-Image painting the start picture variants and a cut's picture with its few steps, SDXL whenever it cannot paint (tried once, logged, the clip's licence then SDXL's), the refusal before anything is loaded (an old diffusers, too little free memory, switched off on the pod), the video model let go first, and that a RunPod dream gets its Z-Image pictures on the Mac. `tests/test_subconscious.py` (#326) tests the subconscious with a stand-in painter, stand-in probes of the Mac and stand-in workers: when the service starts, freezes, thaws and stops (battery, Dream, your activity, the night window, memory, a long freeze, pause, stop, “Start now”), `yield` from dream.sh, a real process frozen and stopped by signals, a scene's parts in order and joined forward only, a stop in the middle that loses no finished act, the video model going on from its last step with the solver's state (the same result as without the stop), an archetype's portrait painted once, Claude writing the acts (or the rule), the queue, the plan, the menu bar's lines and the launchd agents; #327 with
invented pictures only: several reference pictures per archetype (no EXIF, private files, mixed with new weights per
scene, the adapter weaker than 0.6), influences with a kind and a photo (kept without EXIF, deleted with the influence,
the #326 format taken over), Claude reading the photo small and writing from it, the memory step (the photo as the
video's first frame, a late frame the start picture's ground, the photo never in the clip, not made twice after a stop)
and the command. `tests/test_subconscious_cloud.py` (#319) tests the RunPod run with a fake pod (no GPU, no SSH, no money):
only scenes for RunPod go there and the Mac's service never takes them, the plan (count, hours, dollars, cap), nothing
without `--cap` and `--ok`, one run at a time, the pod's own name and deadline, only the pictures the scenes need,
clips into the library and scenes marked done, the pod deleted after the batch, at the cap, on stop and on errors (and
said loudly when it will not go), no new scene past the cap, the batch on the pod, the pace learned, and the video
model chosen by `DREAM_MOTION_MODEL`; #333: the volume (pods in its data centre, filled once, then no download and no
check; forgotten when deleted in the console; made and deleted only with `--ok`), the speed check (a slow pod deleted
at once, one other tried, its cost counted), the cheapest card per scene first, the start picture made on the Mac and only the video on the pod, the batch order (only with `--ok`, from
`--min` scenes, the month's cap, the pauses after a run that could not work) and the service on the Mac looking at it. `node --test tests/js/gl-stage.test.mjs` (#204) opens
`tests/js/gl-stage.html` in a headless Chrome or Chromium (found by itself, or named with `CHROME_BIN`; a software
WebGL is enough) and compares picture by picture what the WebGL 2 chain and the Canvas 2D drawing make of every effect
and every step of the chain (cross-fade, motion, smoothing, touch layers, colours, master; #215: that the smoothed
picture keeps its place when a new picture takes over), plus the fallback when the
graphics context is lost, that the chain draws sparingly (#210: nothing while nothing moves, the canvas no finer
than the picture), and #205: that the morph along a flow field shows a moved picture half-way where the cross-fade
shows it twice – also within the camera's motion – and that the strongest smoothing arrives at the new picture; #282: that the movement's field shows the picture moved where it pushes, bends nothing at rest and draws nothing new for the same field, and that the sharpening changes a picture but leaves a flat one exactly as it is. `uv run pytest tests/test_depth.py` and `node --test tests/js/depthlight.test.mjs` (#344) test the depth light without a model (brightness stands in for nearness): the maps and their files, cuts, flicker, what is made ahead and what is cleared away, the live route, the lights' way and which depth a picture gets; `gl-stage.test.mjs` checks in the real shader that the light shines around a figure, that the figure stands dark before it, and that every edge of the picture stays where it is, and that the patterns follow a round form, wander, and are not there without depth; #350: the four ways of the light (a ring at every beat and in a calm time of its own, the breath that swells and stays, the fan from side to side, the colours turned on by a drop, no jump between ways – `depthlight.test.mjs`), and in the shader that a ring lights the room in its colour, the near figure's shadow darkens it behind, the fan lights the side it turns to, no edge moves and the patterns light up where a ring passes. `node --test tests/js/motionfield.test.mjs` (#282) plays simulated movements into the motion field frame by frame (a camera at 30, a screen at 60 frames per second): a hand pushes the picture around it its way and nothing far away, no shift longer than the limit, there within the first camera frames and settled back to exactly nothing after a short wake, a still body's jitter moves nothing, a jumping point is a new one, points without a name are followed, two joints of one arm do not add up, the grid takes the picture's format, and the packed field for the output windows fits the relay and comes out the same; with `KEEP=1` the page stays open and shows both pictures side by side. `node --test tests/js/window.test.mjs` (#214) opens four dream windows of different sizes in the same browser and is
their Dream itself (it speaks their picture stream): one large motif each, the dream as clouds with darkness between,
the pair of eyes looking together, a painted face that moves by its points and one without points that stays still, a
motif wandering from one window to another, wave, blush and trance, and a weak device drawing fewer pixels; with
`KEEP=1` the windows stay open. `node --test tests/js/vis.test.mjs` (#220) tests the rule itself as plain numbers (`static/dreamvis.js`): only the eyes more than four fifths of the time, hints 60–120 s apart (the outline with them, at half strength), mouth, nose and hair 4–11 min apart, clearly to be seen then and never above four fifths, no jump from one picture to the next, one face at a time (stepping the clock through changes of face: the one shown fades out completely before the next fades in, no frame with a jump, never two at once), the same for both windows of a pair, a nose only at the rare level – and that the pages draw every line of a face through the rule (no grin; a nose only in the faces of light and only by the rule; no face fitted to the screen's height; no fullscreen with `?debug`). `node --test tests/js/style.test.mjs` (#221) tests the style layer: the registry in Node (a world by its name, today's look for an unknown name, a part a world does not draw comes from the first world; every world of `settings.WORLDS` is a file `static/world-<name>.js` that registers itself, and the panel and Dream Control offer it), and in the same headless browser `tests/js/style.html` draws today's look through the layer with a seeded random and a clock that stands still – eyes with every look, iris world and pupil, every living thing, the six faces of light with hints and in the rare moment, the six window motifs – and compares small copies with the pictures kept in `tests/js/style-ref.json` (`STYLE_REF=write` keeps the ones drawn now, only when the look is meant to change). It also draws what moved behind the layer with #222 (the night behind the eyes, a window's sky, flames, trance, what surrounds “you in the dream”). `node --test tests/js/worlds.test.mjs` (#222) tests every other world (`tests/js/worlds.html`, the same scenes from `tests/js/style-scenes.js`): every scene is drawn without an error and does not look like Classic; the world draws every part and every window motif itself; its faces show nothing while only the eyes show, leave the place of the nose empty with the hints, show a nose in the rare moment and ask the face rule only for parts it knows; where Classic draws a heart, a star or a letter the world draws a form of its own (nothing is borrowed from Classic, no text is drawn); Aurora (#226) draws less the weaker the device is said to be – fewer drawings for the same scenes, a window's motif from a kept picture – and every scene is the same picture again once the device keeps up; and no world file talks to the network or exports a picture. `you.test.mjs` runs its checks of the face in every world. **A new world:** write `static/world-<name>.js` (take `world-deepsea.js` as the pattern; register every part), add the name to `settings.WORLDS`, its name, short name and a few words about it to `static/worldband.js` (`NAMES`, `SHORT`, `ABOUT` – the band of worlds in the panel and in Dream Control; its picture there is drawn by the world itself) with their German in `static/i18n/de.json`, the script to `eyes.html`, `window.html` and the three test pages – the tests name whatever is missing. `node --test tests/js/brush.test.mjs` tests the shared brushes as numbers (`static/dreambrush.js`: seeded random and noise, a tile of noise that repeats, smooth lines and swelling bands, the dream's brightness, the lids, the skeleton of a face – one size, the eyes', never fitted to a screen; between the eyes and the mouth lies its nose and nothing else, and the nose belongs to the rare level). **A new style world** is one file `static/world-<name>.js` that calls `DreamStyle.register('<name>', { eye, life, face, motif })` with the parts it draws (the rest comes from Classic), one name in `settings.WORLDS`, a script tag in `eyes.html` and `window.html`, and its name in `static/worldband.js` with the German (#224: the panel and Dream Control get the list of worlds from Dream and show each with a picture it draws itself). `node --test tests/js/eyes-face.test.mjs` (#230) opens Dreamy Eyes in the same browser and is their Dream too: a painted face with its points comes through the pupils and moves (blink, smile, brows, a slight turn), its own eyes are what lies on the pupils, a phone that runs short gets a smaller net and no turn of the head, and a face without points stays still. `node --test tests/js/worldband.test.mjs` (#224) tests the band of worlds: as plain values in Node what the settings mean, what a tap asks for, the switch and the pace, and every text of the status line in German; and in the same headless browser (`tests/js/worldband.html`) one picture per world with its name, the marks on the world that shows and the one it is blended with, a tap and the keyboard, the crossfade as a slider (a drag sends the mix at most about 15 times a second and ends where the hand lets go, a late echo does not pull it back, a tap on the bar, the keys, the line “Mix by hand”), the switch and the three paces, the status line, that every world draws a picture of its own, that it fits a wide and a narrow column, and that only transform and opacity are animated. `node --test tests/js/blend.test.mjs` (#224) tests the crossfade: the plan of a frame as plain numbers (`static/dreamstyle.js`: one world, or two whose weights add up to 1; a hand on the mix is followed softly; another world comes in a short fade; a device that does not keep up shows one world at a time and does not see-saw, the weakest goes through black), and the real pages – Dreamy Eyes and a dream window, each in a frame of `tests/js/blend.html` with a clock the test steps (`tests/js/still.js`) – in the same browser: what Dream says reaches the style layer, half and half is the mean of both worlds' pictures, every pair of worlds draws with fire, trance and a face, a weak device never draws two pictures for one frame, and a face of light held in view changes one at a time (another face after 20 seconds, the other world's face when the world changes: frame by frame no jump, and the next face only once the one before is gone – of two worlds drawn at once only one draws the face). `node --test tests/js/you.test.mjs` (#219, #229) draws “you in the dream” for an invented person in the same browser: the person runs out softly instead of ending in a line, in the middle of the moment the face is exactly the camera's picture with nothing over it, before and after it is soft and wavers, the room is never shown, and the picture leaves by coming apart into streaks, the face last, until nothing is left; and the drawing's code uses no network, no model, no blur filter and no loop over a large picture. `node --test tests/js/remote.test.mjs` (#256) is Dream Control's Dream: it serves the real page, greets it as a guest and as Dream Control, and a probe (`tests/js/remote-probe.js`) touches every control a person sees – the same controls as before the page was drawn from the settings' schema, each with its label and the table's range and values, a guest only a guest's; one touch of each sends the same message to Dream as before, and every control shows what Dream says (`tests/js/remote-before.json` is the probe's report on the page before #256; numbers now go as numbers). `node --test tests/js/statusbar.test.mjs` (#358) checks the status row: one symbol per slot (the strongest level, all words), and in the same browser that the row keeps its height and width with every state on, nothing in it is cut off, the words are in the tooltip, and a short event moves nothing; and that the old panel, the new panel and Dream Control draw it with the one module. `node --test tests/js/ui.test.mjs` (#256) tests the building blocks of the control pages: the store in Node (a dragged slider sends its last value once it rests, 70 ms, a tap at once; what a guest may change; how a value is shown) and every kind of control in the same browser (`tests/js/ui.html`: labels, sending, showing, a text never overwritten while it is typed, a card that folds and is remembered, the chips) – and that a change redraws only its own control, a fast live value only its own element; and that the vendored modules are listed with their licences and import only each other. `node --test tests/js/sliders.test.mjs` (#216) tests the sliders: the rules (influence, fill, snap, colours) in Node and
`tests/js/sliders.html` in the same headless browser (zero mark and button, double tap, shimmer, card strips, the
reset button). `node --test tests/js/signs.test.mjs` (#217) tests the moving signs and the shape: slider → sign (kind,
strength, direction, the real tempo, standing still at 0) and sliders → axes in Node, and `tests/js/signs.html` in the
browser (the signs beside the names, pausing while hidden, the shape). `node --test tests/js/fire.test.mjs` (#218) tests
how Dreamy Eyes find fire (`static/dreamfire.js`) on painted camera pictures (`tests/js/fire-frames.mjs`; no real
pictures): flames from a campfire to a lighter and a swung poi count; silent for a minute each stay lamps (still, small
in a noisy camera, a string of them, dimmed, with the phone touched or carried), a dim warm room and warm walls in a
noisy camera, the camera's exposure pumping, warm LEDs beating (slowly, fast, with bands running through, a string of
them), a screen with warm moving pictures, an orange jacket and skin from pale to dark in warm light; the strength,
flaring up, dying down, the gaze following within two samples, the moods taking turns and getting used to a steady
fire. `node --test tests/js/eye.test.mjs` tests how often which hypnotic pupil comes. `node --test tests/js/dance.test.mjs`
(#235) tests the dance detection (`static/dance.js`) on a simulated dancer (`tests/js/dance-sim.mjs`): every gesture in
144 variants of size, tempo, place and size of the body, jitter and frame rate (it prints the hit rate and how soon a
gesture is recognised), the false alarms on standing, walking, waving, talking hands, a single reach, a slow stretch and
swaying (none); #279: single throws, pushes and openings in 90–108 variants of way, speed, height, body size, jitter and
frame rate (each must fire once, within 0.75 s of the stroke's start), repeated strokes (each fires), the tolerance's
thresholds, everyday movements that must fire no single accent at any tolerance (walking, talking, scratching, a shrug,
clapping, a stretch, one arm), half a circle and one stroke of a wave (nothing), the arm's jolt from raw acceleration
(a sharp jolt fires, a swing that builds up and a resting arm do not) and how it eases the camera's stroke; the movement clock against known tempos, markers alone, one hand alone, the sensor alone and with the
camera, LED markers in painted pictures (lamps and fire are none) and the finger values on painted hands of every
size and turn. `node --test tests/js/dancemap.test.mjs` tests the mapping table (`static/dancemap.js`: curve, ranges,
smoothing, letting go when a source is not known) and what the table's display makes of a hand on a row.
`node --test tests/js/flowauto.test.mjs` (#252) tests Flowtrack's automatic (`static/flowauto.js`) on painted camera
pictures: fire, LEDs and markers in a dark room and a bright one, each kind with its reason; a proposal that must hold
before the kind changes; the exposure (also that a short exposure does not make the automatic take a bright room for
a dark one); the one person followed to the edge while spectators there are ignored; and the calibration – the same
view in other light is the same view, a turned camera is not, a dark room claims nothing.
`node --test tests/js/flowprofile.test.mjs` (#253) tests the performers' profiles (`static/flowprofile.js`) on synthetic
performers – invented people with a way of moving of their own (`tests/js/flow-sim.mjs`; nobody real): a profile is
learned from one performance and used on another one of the same person (another place in the picture, another size,
other noise). Measured: the effect follows a large, fast mover and a small, gentle one in at least 90 % of the frames
with their profile and in at most 60 % without; what is learned (speed, turning, planes, tempo, the energy curve, the
view, a guess at the prop); a figure the person comes back to is answered in at least 90 % of its frames and other
movement is not taken for it; a profile holds numbers and the chosen name only; what is no profile is refused.
`tests/js/flowprofiles.test.mjs` tests what the page says of a profile and that its part reaches nothing but the
profiles and the lab's sessions; `tests/js/flowauto.test.mjs` also that an automatic tuned to a performer waits for
them and keeps their kind of detection; `tests/test_flowprofiles.py` what Dream keeps of a profile, who may reach it,
where an export goes, that a deleted profile is no longer in use and that a guest hears the choice only as a number,
never the person's name.
`node --test tests/js/reloadnote.test.mjs` and `tests/test_build.py` (#262) test the note after an update: the code's
fingerprint (only code changes it; every role may ask), the note on an operated page (never a reload by itself,
“Later”), the quiet reload of an unattended page (only once Dream is back, after its own wait, never under a hand;
`DREAM_RELOAD=manual`), that every page loads it, and the movement pages asking the stage for its code.
`node --test tests/js/movepage.test.mjs` (#251) tests what the pages of the modes share (`static/movepage.js`): the
page finds the stage that opened it and notices when it is reloaded, who gives the beat when the dancer's clock and
the music's are compared, and that the page of Dream Dance opens no socket and no camera of its own;
`tests/js/movement.test.mjs` also plays the clutch (in within a third of a second, out gliding in 1.5 s, without a step) and the
dance on top of the base. The new panel (#291): `node --test tests/js/consolecore.test.mjs` checks its rules (the main
sliders and their settings, at most three effect groups, who moves a slider and the bars of
music and body), `tests/test_looks.py` the looks (the fixed ones set only the sliders and the camera, own ones keep and
bring back the stand, a broken file, the transition, and that only this Mac and Dream Control play, keep or delete one);
`node --test tests/js/inspire.test.mjs` the inspirations (at most two, strong first, then woven in).
`tests/test_dance.py` checks the tables (kept in the file, who may change them – the dance's
never by rows) and how a set is chosen (MIDI, scene).
The sentences of Dream Dance (#265): `node --test tests/js/dancemap.test.mjs` checks the engine's rules (one effect
per group, at most three groups at once – the weakest steps back for an accent and returns softly – and every
sentence visible; only for the dance's table), `tests/js/danceslots.test.mjs` what fits into which place, the glowing
sentences and the introduction, `tests/js/movecard.test.mjs` the traffic light; `tests/test_slots.py` how sentences
become rows, that a built-in set can't be changed (not through `/ctl` either), renaming, deleting and its undo, and the
one-time migration of the tables and sets of earlier versions (a typical file, an empty, a broken and an over-full
one, names that collide with the built-in sets).
`node --test tests/js/movecard.test.mjs` (#250) tests the movement card (`static/movecard.js`): the same modes in
both pages, the energy in a word, the chips of the sources, the line that says what Dream detects, and that its
styles move only transform and opacity; `tests/test_movecard.py` that the one card holds everything the three cards
held and that Dream Control offers nothing of movement the panel lacks.
`node --test tests/js/movement.test.mjs` (#249) tests the movement engine (`static/movement.js`): which mode opens the
Mac's camera, the room's energy as a mean weighted by confidence, Dreamy Eyes alone or with the camera in one stream,
a mode as nothing but its table, the change of mode without a step from one frame to the next, and the energy Dreamy
Eyes work out from two small pictures (noise is no movement, only two numbers come out). `tests/test_movement.py`
checks Dream's part: the register of sources, that Dreamy Eyes can report a number and nothing else, that “nobody
there / someone comes” is read from Dreamy Eyes only and never from the Mac's camera, and that the settings of earlier
versions are carried over once.
`node --test tests/js/dancemoves.test.mjs` (#236) tests the moves of one's own (`static/dancemoves.js`, recognised in
`static/dance.js`) the same way: the simulated dancer teaches four moves that are no built-in gesture and dances them
in 108 variants each (size, tempo, place, body size, jitter, frame rate) – the hit rate, the false alarms on walking,
waving, talking hands and the like (none), the built-in gestures beside the taught ones, repetitions and hysteresis,
the ends of the tolerance, and how a take is cut into its repetitions. `node --test tests/js/moveteach.test.mjs` tests
the teaching card's parts without a page (a take, the file that is kept, the row of the table, the clutch);
`tests/test_dancemoves.py` what Dream keeps of a move, who may reach it and that deleting one removes its rows.
`node --test tests/js/dancecal.test.mjs` (#266) measures the simulated dancer (calm, wild, arms closed and open, arms
up, turning) and checks the bounds that come out, that what was not seen or lies too close keeps the standard, and that
the engine reads the dance through the measures – a gentle dancer reaches the full effect, only in Dream Dance, with
the groups still in force; `tests/test_danceprofiles.py` what a profile may say, a broken file (the standard measures
act), choosing, keeping and deleting, and that only this Mac and Dream Control may.

`node --test tests/js/dancefaders.test.mjs` (#267) tests the base movements of one's own (`static/dancefaders.js`,
read in `static/dance.js`) on a simulated body: a fader learned from two shown states (upright ↔ deep in the knees) is
read from the legs and goes evenly between them – further away, nearer, elsewhere in the picture; holding a state
under the pose model's jitter, the stream keeps it still; three states with a step between (leaning), two faders that
keep out of each other, markers alone (the hands), a fader that cannot be one says why, a skeleton out of sight is no
value, a session plays it back, and a broken model is refused. `node --test tests/js/faderteach.test.mjs` tests the
teaching card's parts without a page and the sentence of a base movement of one's own;
`tests/test_dancefaders.py` what Dream keeps of it (numbers and names only), who may reach it, a broken file, and that
deleting one empties its base sentences.
`node --test tests/js/dancerec.test.mjs` (#243) tests the dance lab's sessions (`static/dancerec.js`): a recorded
simulated dance plays back the very features it was made from and holds nothing but numbers, feeding its inputs to a
fresh detector gives the same gestures, a feedback keeps exactly its seconds, playback (pause, slow motion, jumps, a
loop), the list of feedback moments, and the test files: every file in `tests/js/dance-sessions/` is run through the
detection and must do what it expects. That folder holds **only synthetic sessions** (made by the simulated dancer,
named `synthetic….json`; the test and `.gitignore` refuse anything else). **A test file from your own dance:** in the
lab, **⬇** on a session writes `~/.local/state/dream/dance/exports/dance-<id>.json` on the Mac that runs Dream (the lab
shows the path; nothing is downloaded, and Dream never writes it into its code folder or anywhere else) – what the
detector was fed, and per feedback mark what is expected: after a “good” the gesture that was recognised then (or
`none`), after a “bad” `"want": null` with what was recognised in `was` – write the gesture it should have been (or
`"none"`) into `want`. The file holds the real trajectories of your hands and body (no picture): **it never belongs in
the public repository.** Move it to a private place of your own – for this project the private board repository,
folder `testdaten/dance-sessions/` – and let the same test run over that folder by naming it:
`DREAM_DANCE_SESSIONS=/path/to/dream-board/testdaten/dance-sessions node --test tests/js/dancerec.test.mjs`
(without the variable that test is skipped; a file with no `want` yet is listed, not failed). The folder may hold
folders (one per day, say), and #279: besides test files it may hold the lab's sessions as they are kept
(`<id>.json` with its `.meta.json`): each is played through the detector, which lists the single accents that fired
in it (gesture and second) – to tune the thresholds on real dancing. `node --test tests/js/dancefigure.test.mjs`
(#279) checks the stick figures: one for every movement, only transform and opacity animated, and each single accent's
stroke as far and as fast as the detection wants it. `node --test tests/js/poi.test.mjs` (#284)
tests the poi with a simulated poi spinner (`tests/js/poi-sim.mjs`: circles, a change of direction or plane, flowers,
figures of eight, one or two colours, colour changes, a quick rainbow, dropouts, a wristband that turns or rests): the
turning's way and speed, one accent per change and none for steady figures, the wristband keeping the turning through a
dropout and never weakening it, how calm it is (the turning the effects get moves at most 1.2 a second, an accent swells
and ebbs without a jump and never stacks, the table's rows keep the flash soft and the turning at half), the colour mix
and its changes, the strips of the light painting (a smooth path steadier than the spots, no line across to a stray
spot), a deep blue or red LED
found in the dark with its colour, and a recorded session playing the poi back. Recordings of real poi stay private
like the dance's: export a session of the page of Flowtrack with **⬇**, keep it for example in `testdaten/poi-sessions/`
of the private board repository and run `DREAM_POI_SESSIONS=/path/to/dream-board/testdaten/poi-sessions node --test
tests/js/poi.test.mjs` – it reads every session there as poi, checks that every value stays in its range and accents
come at most about once a second, and says what it read. To see the eyes with a fire
without lighting one: `node scripts/fire_video.mjs fire.y4m` writes a 70 s film of the same painted fire (about 90 MB),
and a Chrome or Chromium started with `--use-fake-device-for-media-stream --use-fake-ui-for-media-stream
--use-file-for-fake-video-capture=fire.y4m` shows it to Dreamy Eyes as its camera (a Dream started only for that:
with `DREAM_AIMASK=0`, or the eyes make it load the image model for their painted faces). GitHub runs all of the tests on
Linux and macOS for every pull request to `main` and after every merge (`.github/workflows/tests.yml`); a pull request
can only be merged when both are green. All JavaScript tests at once, side by side: `node --test tests/js/*.test.mjs` (the CI runs the files that need no
browser on every core and the ones in Chrome two at a time; #304: about 5 minutes on GitHub's macOS runner, under 4 on Linux, before 9–15 and 7; a new file in `tests/js/`
runs without being named anywhere). The painted camera pictures of the fire test are the same pixels as before #304,
only drawn faster (a thing tells the box it stays in, still things are drawn once), and a taught move is matched with
the same numbers, each distance worked out once – nothing is shorter, skipped or weakened for the speed. The real AI on a graphics card and the 📏 measurements are not part of it –
they run on your own Mac, as below.

What the drawing costs the AI is measured by hand (#210), with the real model: start a second Dream in a sandbox HOME
on a port of its own (never your own Dream – the script changes the effects setting), set it to what you want to
compare (e.g. sd-turbo, 1 step, transformation 0.5), then `PORT=7885 node scripts/measure_stage.cjs <playwright>`
(the folder of an installed Playwright). It opens the stage in a headless Chromium on the real graphics card and
counts the AI pictures that come back in windows of 20 s after 8 s of warming up – drawn with Canvas 2D and with
WebGL 2, for the stage alone and the panel with an output window, at device scale 1 and 2, alternating and three
times each – and prints mean, spread and the difference, plus how many passes and megapixels per second the WebGL
chain drew. `SECONDS`, `WARMUP`, `RUNS`, `SCENES`, `SCALES`, `FX` (effects on) and `HEADED=1` (real windows) change
the run. Let the model warm up first: the first seconds after a start are slower whatever draws.

What one start picture of the subconscious costs (#339) is measured on the Mac too – the cloud cannot: stop Dream and
the subconscious (`./dream-subconscious stop`; `resume` afterwards), then `uv run python scripts/measure_still.py --model zimage`
and `uv run python scripts/measure_still.py --model sdxl` (`--look woodcut`, `--size 1344x768`, `--prompt …`). It
paints one picture with the very functions the subconscious uses and prints the seconds in all, the seconds before the
first step (loading; the first Z-Image run also downloads about 33 GB), the steps, the highest memory of the process and
of the GPU and the least free memory of the Mac; picture and numbers go to `~/.local/state/dream/measure/`
(`still-<model>-<time>.png`, `still.jsonl`). The subconscious's estimate for a Z-Image picture (`ZIMAGE_S` in
`subconscious.py`, 60 s) and its memory floor (`models.ZIMAGE["need_gb"]`, 16 GB) are guesses until then. Should
Z-Image refuse, the script says why (the subconscious would paint with SDXL).

Where the code is, if you want to change something: `server.py` is what `./dream.sh` starts and only puts the parts
together – one file each for painting (`render.py`, `render_api.py`, `flow.py` for the flow field between two pictures), the rights (`rights.py`: the roles and what each
may do), the settings (`settings.py`: one table with every setting, its range and whether a guest may change it), the
shared state (`hub.py`), the control line (`ctl.py`), playlists (`scenes.py`), MIDI and sensors (`inputs.py`), the dance mapping table (`dance.py`; the detection itself is
`static/dance.js`, the mapping `static/dancemap.js`, the card `static/dancepanel.js`), the dance lab (`dancelab.py`
keeps the sessions; `static/dancerec.js` is their format, recording and playback, `static/dancelab.js` the lab), the
outputs (`output.py`), Dreamy Eyes (`eyes.py`), dream windows (`windows.py`), the room light (`roomlight.py` the dream's colour, `wled.py` the LED chain, `hue.py` and `static/huecard.js` the Hue lamps, `stars.py`, `tuya.py` and `static/starcard.js` the star projectors, `mdns.py` finding devices, `static/roomlight.js` the stage's part), the cloud GPU (`cloud.py`), measuring
(`measure.py`), uploads and the gallery (`media.py`), voice (`voice.py`), and the pages with their links (`pages.py`,
`net.py`). The pages are in `static/`; what they share is in `static/common.js`, the sliders of the panel and of Dream
Control in `static/sliders.js` (drawn from the settings table: default, range and `weight` of a setting), their moving
signs and the shape of the picture's character in `static/signs.js`. The worn devices (#277) are `wearables.py` (the
protocol, pairing, the answers), `receiver.py` (#278: the USB receiver – finding it, its serial line, its light) and
`static/wearcard.js` (their lines in the panel); their firmware is in `firmware/`.

**Worn devices (#277):** `tests/test_wearables.py` plays a fake StickS3 – OSC packets built in the test,
the answers caught, and once the real sensor loop on a free port of 127.0.0.1 with a fake device's socket: the hello and
its answer, the raw motion in the sensor input's units with the device's own spacing (late packets dropped, a
restart), the device as a wristband source, the button refused without allowing, with a guessed key or another
device's id, a press taken once however often it is repeated, allowing and revoking (the key only in the state folder,
mode 0600, never to a page), the clutch moved like every other way and every device told, a device that is gone (the
clutch stays), the token never to another address, the home network only, and that guests and Dreamy Eyes allow
nothing. `tests/test_flash.py` runs `firmware/flash.sh` against a fake `pio` (and a fake `uv`): the stick found by its
USB ids among other ports, none or several (exit 3, 4), `--port`, `--list`, a failed upload tried once more, wrong calls
(exit 2), and PlatformIO installed when it is missing – no device, no network.
`tests/test_firmware_osc.py` compiles the firmware's OSC (`firmware/lib/DreamWear/src/DreamOsc.h`) for this computer
and checks it against python-osc in both directions (skipped without a C++ compiler). `node --test
tests/js/wearcard.test.mjs` tests the panel's lines; `tests/js/dancerec.test.mjs` and `tests/test_dancelab.py` the raw
values in the sessions (#196): a simulated wristband (`tests/js/dance-sim.mjs` `wristband`) is recorded, played back at
several speeds and frame rates and its jolts must come again – only from the raw values, and with a changed tolerance
as the detection is now; `tests/js/dance-sessions/synthetic-wristband.json` is made by that test
(`DREAM_WRITE_SESSIONS=1` writes it anew). With `DREAM_DANCE_SESSIONS` set, the test says for every private session with raw values
how many of its recorded jolts came again (a session recorded with a looser tolerance may hold more).
**The USB receiver (#278):** `tests/test_receiver.py` plays a fake receiver on a pty – its lines written in the test,
Dream's lines read back: who it is (odd lines refused), a paired stick's motion in the one path of the worn devices,
unpaired sticks and a stick naming another refused, a stick paired by the button allowed at its first hello (and only
then; revoked it stays revoked), the clutch from its button, the light green/blue/red and only while it answers, the
channel, the panel's pairing window, the delay (half the way there and back, also over the Wi-Fi), the hint back to
the radio and the fallback to the Wi-Fi, a port that says nothing never written to, finding and letting go (unplugged,
`flash.sh` running, a port held by another). `tests/test_firmware_radio.py` compiles the receiver's serial line and
peer table (`firmware/lib/DreamRadio/src/DreamRadio.h`) for this computer and checks them against `receiver.py`;
`tests/test_flash.py` covers `flash.sh atoms3-receiver` and two ESP32-S3 boards plugged in. #336, the knob box:
`tests/test_knobs.py` (the main sliders by default, learning, a press brings home, the switch, the acceleration, the
lights, its lines over a fake receiver, the glide into the setting, forgetting), `tests/test_firmware_knobs.py` (the
unit's counts as whole detents, compiled from `DreamKnobs.h`) and `tests/js/knobbox.test.mjs` (the panel's tiles). **The firmware** is compiled
in the CI (#303, `.github/workflows/firmware.yml`, only for a pull request that touches `firmware/`): `pio run` for
`firmware/sticks3` and `firmware/atoms3-receiver` – built, never flashed. By hand the same: `pio run -d firmware/sticks3`.

**Language models compared** (`scripts/llm_bench.py`, optional, costs a little money): which Claude model writes good
live visual directions (prompt, calm/wild words, world, effect, sliders as JSON), how fast and at what cost – the method,
the table and the recommendation are in [docs/llm-comparison.md](docs/llm-comparison.md). In short: Haiku 5.5 at
effort low for live use (about 2 s, a few cents an hour), Sonnet 5.5 when quality counts more, Opus 5.5 for planning
offline. It needs `ant auth login` (or `DREAM_ANTHROPIC_API_KEY` in `dream.env`) and stops before its budget
(`--budget`, default 30 USD, counted over all runs).

<sub>[↑ Contents](#contents)</sub>

## Adding a setting

A setting is one entry in `settings.SETTINGS` (`settings.py`): its default (which also gives its type), the range and
step of a number, the values of a choice with their names, whether a guest may change it, whether a MIDI controller or a
sensor can move it, how strongly it shapes the picture, and (#256) its label, a sentence of help and how its value is
shown (`fmt`, `off`). Add the German of the label, the help and the value names to `static/i18n/de.json`
(`python3 scripts/i18n_check.py` names what is missing). That is all Dream Control needs: the server sends the table to
the pages as their schema (`settings.page_schema()`), and `static/ui/` draws every control from it – a slider for a
number, a list for named values, a switch for a yes/no, a text field for a text (`<Setting name="…">`, `<Card>` and
`<Chips>` in `static/ui/setting.js`; the shared state as signals in `static/ui/store.js`).

To show a setting in Dream Control, name it in a mark of `static/remote.html`, e.g. `<div data-ui="strength mix"></div>`
(`data-as="seg"` a row of buttons, `toggle` one big button, `number`, `area`; the head of `static/ui/remote.js` lists
them all). A guest sees it only if the table allows it, and the server checks the rights anyway. The panel on the Mac is
still wired by hand until #257/#258: every control of Dream Control needs its twin in the panel
(`tests/test_panel_parity.py` names what is missing).

The control pages use Preact, htm and Preact Signals as plain modules from `static/vendor/` – no npm, no build step, no
CDN, works offline (versions and how to update them: `static/vendor/README.md`). The stage, the output window, Dreamy
Eyes and the dream windows stay plain JavaScript.

<sub>[↑ Contents](#contents)</sub>

## Translations

The code and this README are English; the German texts of the interface lie in `static/i18n/de.json` (English text →
German), used by the pages (`static/i18n.js`, `T('text {x}', { x })`) and by the server and the scripts (`i18n.py`).
The names of built-in playlists and music patterns are stored in English; `de.json` gives their German names under
`_names`. `python3 scripts/i18n_check.py` reports every shown text without a German version.

<sub>[↑ Contents](#contents)</sub>

## Licences

**Dream's own code** is free software under the **GNU Affero General Public License v3.0 or later** (`LICENSE`).
You may use, change and pass it on; whoever passes on a changed version, or lets other people use a changed version
over a network (Dream Remote counts), must offer them its source code under the same licence. The remote shows a
“Source code” link for that (`DREAM_SOURCE_URL=…` in `~/.config/dream/dream.env` points it to your own copy).

The licence covers the code only. **The AI models are not part of this repository** – Dream downloads them on first
use, and each comes with its own licence:

| Model | Used for | Licence | Commercial use |
|---|---|---|---|
| [SD-Turbo](https://huggingface.co/stabilityai/sd-turbo), [SDXL-Turbo](https://huggingface.co/stabilityai/sdxl-turbo) | the dream | [Stability AI Community License](https://stability.ai/community-license-agreement) | free below USD 1 million annual revenue, after [registering](https://stability.ai/community-license); above that, an enterprise licence from Stability AI |
| [TAESD](https://huggingface.co/madebyollin/taesd), [TAESDXL](https://huggingface.co/madebyollin/taesdxl) | fast decoder | MIT | yes |
| [ControlNet SD 2.1 openpose/canny/depth](https://huggingface.co/thibaud/controlnet-sd21-openpose-diffusers) (local) | pose, outlines, depth | “other” – the card refers to the preprocessors' licences (OpenPose: non-commercial) | check yourself; for commercial work use the SDXL ones |
| [ControlNet SDXL openpose/canny/depth](https://huggingface.co/xinsir/controlnet-openpose-sdxl-1.0) (cloud) | pose, outlines, depth | Apache 2.0 | yes |
| [IP-Adapter](https://huggingface.co/h94/IP-Adapter) | style reference picture; an archetype in the subconscious (IP-Adapter plus, Plus Face for faces) | Apache 2.0 | yes |
| [ControlNet SDXL canny](https://huggingface.co/xinsir/controlnet-canny-sdxl-1.0) (xinsir) | the subconscious: restyling a realistic picture or a look change, edges kept | Apache 2.0 | yes |
| [RIFE](https://github.com/hzwer/ECCV2022-RIFE) / [rife-ncnn-vulkan](https://github.com/nihui/rife-ncnn-vulkan) | the subconscious: in-between frames for the slow motion (installed on request) | MIT | yes |
| Style LoRAs: watercolour, crayon ([ostris](https://huggingface.co/ostris)), illustration | styles | Apache 2.0 | yes |
| Style LoRAs: pixel art, paper cut | styles | CreativeML OpenRAIL-M | yes, with its use restrictions |
| Style LoRA: sticker | style | MIT | yes |
| [Wan 2.2 TI2V-5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers) (Alibaba) | the subconscious's acts and memories (picture → video, on first use: 34 GB) | Apache 2.0 | yes |
| [Wan 2.2 I2V-A14B](https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B-Diffusers) (Alibaba) | the subconscious on RunPod, if chosen (`--model a14b`, H100) | Apache 2.0 | yes |
| Subconscious style LoRAs (#338): [the-point](https://huggingface.co/alvdansen/the-point), [haunted-linework](https://huggingface.co/alvdansen/haunted-linework), [colorized-blockprints](https://huggingface.co/alvdansen/colorized-blockprints), [wood-block-xl](https://huggingface.co/alvdansen/wood-block-xl), [m3lt](https://huggingface.co/alvdansen/m3lt), [paintinglight](https://huggingface.co/alvdansen/paintinglight), [dimension-w](https://huggingface.co/alvdansen/dimension-w) (alvdansen) | a dream's image language (on first use) | CreativeML OpenRAIL-M | the cards ask to contact the author before use in a commercial service; free private and non-commercial use |
| Subconscious style LoRA (#338): [embroidery](https://huggingface.co/ostris/embroidery_style_lora_sdxl) (ostris) | a dream's image language | Apache 2.0 | yes |
| Subconscious style LoRA (#338): [Chinese ink](https://huggingface.co/ming-yang/sdxl_chinese_ink_lora) (ming-yang) | a dream's image language | CreativeML OpenRAIL-M | yes, with its use restrictions |
| A style LoRA of your own (#342): trained with Dream's own trainer (`lorafit.py`) on SDXL 1.0 base | a dream's image language | Dream's code AGPL; the LoRA is a derivative of SDXL (CreativeML OpenRAIL++-M) and of your pictures – a film's style for private use only | as SDXL; the pictures' rights stay their owners' |
| [Z-Image-Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) (Tongyi-MAI, Alibaba) | the subconscious: a dream's new pictures, if chosen (on first use: about 33 GB) | Apache 2.0 | yes |
| [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) (Black Forest Labs) | the music video: new pictures on a rented GPU (16 GB there, nothing on the Mac) | Apache 2.0 | yes |
| [SDXL 1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) + [refiner](https://huggingface.co/stabilityai/stable-diffusion-xl-refiner-1.0) | the start picture of a subconscious scene (on first use: about 13 GB) | CreativeML Open RAIL++-M | yes, with its use restrictions |
| [ffmpeg](https://ffmpeg.org/legal.html) `minterpolate` (installed by you, not downloaded by Dream) | in-between frames of a dream journey | LGPL 2.1+ (Homebrew's build: GPL) | yes, as a separate program |
| [Whisper large-v3-turbo](https://huggingface.co/openai/whisper-large-v3-turbo) (MLX) | speech | MIT | yes |
| [Llama 3.2 3B](https://www.llama.com/llama3_2/license/) via Ollama (optional) | prompt ideas, playlists | Llama 3.2 Community License | yes (below 700 million monthly users; “Built with Llama”) |
| [Claude](https://www.anthropic.com/legal/commercial-terms) via Anthropic's API (optional, nothing downloaded) | the Claude field: wishes, new motifs, why it stutters, questions | Anthropic's Commercial Terms (a paid service, per request) | yes (the output is yours; Anthropic's usage policies apply) |
| [Depth Anything V2 Small](https://huggingface.co/apple/coreml-depth-anything-v2-small) (Apple's Core ML package) | the depth light: how near every place of a picture is (the larger sizes are non-commercial and not used) | Apache 2.0 | yes |
| [MediaPipe](https://ai.google.dev/edge/mediapipe) models (pose, hands, face, segmentation) | movement, Dreamy Eyes | Apache 2.0 | yes |

The Python libraries (PyTorch, diffusers, transformers, FastAPI, uvicorn, Pillow, NumPy, cryptography, qrcode,
python-osc, mido, python-rtmidi, syphon-python, mlx-whisper, psutil, anthropic, tinytuya, pyobjc, …) are under permissive licences (BSD, MIT,
Apache 2.0, MIT-CMU, Unlicense). The firmware of the worn devices (`firmware/`, AGPL like the rest) builds on the
Arduino core for the ESP32 (LGPL 2.1) and the libraries M5Unified, M5GFX and WiFiManager (all three under the MIT licence).
The star projectors (#271) are spoken to with [tinytuya](https://github.com/jasonacox/tinytuya) (MIT licence, commercial
use allowed; it brings requests, Apache 2.0, and colorama, BSD). The control pages are drawn with
Preact and Preact Signals (MIT) and htm (Apache 2.0), kept with their licences in `static/vendor/` (#256). This list is a guide, not legal advice; the model cards are what counts.

<sub>[↑ Contents](#contents)</sub>
