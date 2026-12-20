# The panel (#291, #357): where every setting of the old panel went

The panel (`/`, Dream's start page since #357) steers the same settings as the old panel (`/setup`). Every control of
the old panel has a place in it: on the **surface**, in the **fine settings** of a part (a window over the panel, opened
by hand), or in **⚙ Setup** – the old panel itself, laid over the panel (the stage's own page in the panel's frame; a
setup page of its own is a later step). Nothing is removed from the old panel.

Legend: **S** surface · **F** fine settings (of which part) · **⚙** setup (old panel for now) · **—** dropped from the
new panel (owner's decision), still in the old panel.

## Main sliders and what they move today

| Main slider | Setting today | Notes |
|---|---|---|
| Transform the room | `strength` (Transformation) | acts on the whole picture as long as there is no person detection |
| Transform me | – | no setting yet: not shown (#357); a look keeps its value |
| Aura | – | no setting yet (AR): not shown (#357); a look keeps its value |
| Liveliness | `drift` (Drift – the dream stays alive) | |
| Zoom | `zoom` (Zoom pull) | |
| Colour | `hue` (Colour drift) | |
| Effects | `fx_amt` (Effect strength) | |
| Brightness | `master` (Master brightness) | |

## Card by card

| Old panel | Control | New place |
|---|---|---|
| Header | Language | S header |
| | Relieve | S header |
| | Reset (and undo) | S header |
| | Lock the layout | ⚙ (the new panel has a fixed layout) |
| Below the picture | Pause | S 2 Dream: 📌 Hold |
| | Autopilot | S players: 🤖 Autopilot |
| | New | S 3 Effects: trigger 🎲 New |
| | Fullscreen, save picture, phone QR | keys F, S, Q (also in the panel, #357) |
| | Status line, status row (#358) | S under the picture: the same status row (`statusbar.js`: pause, computing with AI pictures/s, autopilot, playlist, music, movement and clutch, recording, master), then input and motif on one line |
| | Measure, statistics | ⚙ |
| | Movement diagnostics (D) | stage key D (part 2: “What Dream sees”) |
| Autopilot | on/off | S players |
| | Liveliness (`auto_level`) | S players: strength of the autopilot |
| | Make pictures & clips, include the camera, words for the music | F autopilot |
| | Include light trails | — (the input “Light trails” is gone from the new panel) |
| Input & prompt | Dream only, Camera, Picture, Video | S 1 Source |
| | Light trails (input) | — |
| | Keep outlines, outline strength | F source |
| | Depth shapes the figure, depth strength (#348) | F source |
| | Camera | F source |
| | End a lent live camera | ⚙ |
| | Own picture or video file | ⚙ |
| | Remove picture or video | F source |
| | ✨ Picture, ✨ Clip | S 1 Source: Make a picture, Make a clip |
| | A text other than the prompt | — (the motif is the one prompt, also for “Make”; owner's decision) |
| | Gallery (feed in, save, delete, undo) | S 1 Source |
| | Gallery: delete all | ⚙ |
| | Prompt | S 1 Source: the motif (the one prompt) + at most two inspirations (setting `inspire`, woven in by the stage; six pads, each can take another word or be emptied) |
| | ✦ Inspiration (a word, at most two; guests too) | S 1 Source: the inspiration pads and the field for a word |
| | Speak (hold V) | stage key V |
| | Rephrase in English | F source |
| | What the AI really gets (prompt mix) | ⚙ |
| Dream | Transformation | S main slider “Transform the room” |
| | Style model and strength | F source |
| | Style reference picture | ⚙ (choose) · F source (strength) |
| | Dream share, rotation | S main sliders “Dream share”, “Rotation” (owner 2026-12-04) |
| | Smoothing, motion between the pictures, shapes travel, vary the prompt gently | F dream |
| | Zoom pull | S main slider “Zoom” |
| | Colour drift | S main slider “Colour” |
| | Drift | S main slider “Liveliness” |
| Effects | the twelve effect tiles | S 3 Effects: five groups (at most three at once) · F effects: single effects |
| | Effect strength | S main slider “Effects” |
| | Pulse on the beat, 🎲 Roll, All off | F effects |
| Depth light (#344) | Light around and behind the motif, patterns of light along the contours, the small picture of the depth | ⚙ (the light shows in the new panel's picture, too) |
| | Work out the depth of clips and pictures right away | ⚙ |
| Transform the motif (#343) | Transform motifs live (the input stays), more or less transformation, the cards for the look (material, pattern and light together; #345: also the dream, painted or as light), how far the material has grown and whether it grows and recedes by itself | ⚙ (it shows in the new panel's picture, too) |
| Scenes & playlists | Playlist, ⏭ Next | S looks (#357) |
| | Interval, random | F looks |
| | Edit, New, AI playlist, Keep | ⚙ |
| | Scenes as such | S looks (a look is the new scene: tap = play, hold = keep) |
| Movement | Mode (off, Mood, Flowtrack, Dream Dance) | S players: Body “reads it” |
| | Strength (`motion_sens`) | S players: strength of the body |
| | Clutch | S players: the body's switch (in Dream Dance) |
| | Directness of the hands, mirror the hands | F body |
| | Pose shapes the figure, pose strength | F body |
| | Mac camera for the mood, Flowtrack automatic and profile, movement set, dancer's measures, detection, sources, lab, pages | ⚙ and the pages of Dream Dance and Flowtrack |
| | Camera and detection (kind, camera, colour, short exposure, markers, hand model, fast, calibration, unproject) | ⚙ |
| | What a movement does (tables) | ⚙ |
| Control (MIDI, sensors) | everything | ⚙ |
| | Knob box (#336: eight knobs on the USB receiver, learned like MIDI) | ⚙ – the knobs themselves move the main sliders |
| Music | Music on/off (microphone) | S players: 🎵 Music |
| | Music from a file | ⚙ |
| | Reaction (`sens`) | S players: strength of the music |
| | Tap tempo | S players: 👆 Tap (#357) |
| | Pattern, changing patterns, drop → next scene, snap to the beat, tap off | F music |
| Output | Master brightness | S main slider “Brightness” |
| | Blackout | S 4 Output |
| | Record | S 4 Output |
| | Format | F output |
| | Syphon | F output |
| | Open an output window | S picture: ⧉ |
| | Resolution, seed (number), output over Wi-Fi, QR codes, new guest code, Dreamy Eyes, trance, style worlds | ⚙ (the seed: 🎲 Variant and ↩ in 2 Dream) |
| | Room light (WLED), Hue lamps | ⚙ |
| Computing | local/cloud, cloud bridge, GPU, model, quality | ⚙ |
| Claude | Switch, the Claude field, budgets, sign-in check | ⚙ |
| | “Words only on this Mac” (`words_local`) and which way wrote the words (#207) | ⚙ |
