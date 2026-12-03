# Lessons from real videos (read before staging a video)

Everything here was learned the hard way making real videos. It is about the engine, not one story.

## 1. Order of work (this is what saves hours)

1. **Script first, then check it is showable.** `bounce/core/picture_words.json` lists words that must be *seen* in the
   beat that says them (pigeon, cat, bench, tables, pizza, ...). Plan the **place of every line** before writing sets.
   If one line names two places (e.g. "slid under tables" = cafeteria, "tripped over a bench" = park), **reword or
   reorder the script now**, before voicing. Changing script words later means re-voicing and re-aligning.
2. **Voice → timings.** `make_video.py voice <name> --target <s>`. Any change to script words needs `--redo` (the
   speech is made from the whole script in one go). A 0.04 s shift in word times can tip a borderline check over its
   limit, so re-run `check` after every re-voice.
3. **Generate plan.json from a script**, not by hand: `<your-videos-folder>/<name>/make_plan.py` with small helpers (`cat()`,
   `shot()`, `carried()`, `drop2()`, `explosion()`...), one `beat(...)` per line group, and an "overrides" block
   at the end for later edits. Edits become code edits; regenerate; `check`. Keep `plan.json`, `timings.json`,
   `script.txt` and `audio/vo_raw.mp3` in a folder of your own (it can sit next to the repo, outside it: the user's
   scripts and plans are their content, so `my-videos/` and `scripts/*.md` are git-ignored here) so the video can be
   rebuilt, because `bounce/clips/` is not tracked by git either.
4. **Loop: check → preview → read the contact sheets → fix.** A full preview is about 4-5 minutes.
5. **Re-render only what changed:** `python bounce/tools/story_render.py bounce/clips/<name> --segs 20 --samples 8`
   (frames land in `bounce/clips/<name>/segs/N/frames/`, and it re-joins `out.mp4`). Use it to try a camera angle in
   seconds instead of re-rendering everything.
6. **Never start `final` until the user approved the preview.** `final` is about an hour of heavy CPU (3 Blender
   processes): keep the laptop plugged in.
7. **Test anything new on its own first** (a new creature or prop): copy `bounce/scenes/cattest.py`, render a still
   sheet, look at it, then stage it.
8. **To choose between options, render one frame of each and put them side by side in one image** (OpenCV `hstack`),
   instead of guessing and re-rendering.

## 2. Numbers and rules of thumb

- **Speeds:** a kid at `run` covers about **21 studs/s** (walking is far slower). A creature's `speed` (studs/s)
  defaults to about 5.5: to *out-run* a runner it needs about 21+ and a head start, otherwise the runner passes it.
- **Facing:** `yaw 0` faces the default camera (+y). Facing = (-sin yaw, cos yaw): yaw -90 faces +x, yaw 90 faces -x.
- **Camera `az`:** on a *moving* subject with `follow: true`, az is measured from its heading (small = front view,
  ±90 = side, 180 = from behind); the BACK check's angle then equals roughly |az|. Static shots use az from +y.
- **The frame is portrait (9:16).** Two runners side by side don't fit. Use **depth**: the camera ahead of both,
  the leader big in the foreground, the chaser small behind (a "taunting" chase).
- **Moving camera target:** a shot `on` dict with `"to": [x, y]` makes an invisible running stand-in (`"gait"` default
  run). Start it just *behind* the leader and give it the same speed.
- **Small props vanish.** Hand props (homework, pizza, phone) need `scale` 1.6-1.9 to read when a cat carries them.
  **Flat props look like thin lines edge-on**: give them a spin (path pitch) or shoot from an angle.
- **Things falling from the sky:** about 0.9 s of visible fall, landing exactly on their word. Use a **close, low-angle
  shot on the landing spot** so they enter from the top. A wide sky shot turns them into specks.
- **Glow:** with bloom, strong `emit` washes out to flat yellow. `emit` 2-4 keeps the colour (10 gave a flat disc).
- **Beats under ~0.9 s** are too short: merge them with a neighbour. No shot longer than 3 s.
- **Same-spot swaps:** a creature or prop that changes pose is two objects: the first `hide`s and the second `show`s
  at the same spot on the same word (sitting cat → running cat, static skateboard → carried skateboard).

## 3. What `check` can and cannot see

It catches: words with no picture, overlaps (CLIP), back-of-head (BACK), something between lens and subject (BLOCK),
camera inside a body (INSIDE), cut-off or tiny subjects (EDGE/TINY), named props not clearly in frame (PROP), shots
over 3 s, a weak hook.

It does **not** catch: scenery in the way (a bin or lamp post in a park shot), a creature that is "in the beat" but
out of the frame, how a shot *looks*, or any audio. `BLOCK` counts box props but not creatures. `PROP` needs the prop
big enough (7% of frame height) and centred when sampled just after a cut and mid-shot, so a prop that moves fast
must start still, or be framed with a shot that tracks it. **So always read the contact sheets:** the hook
(`sheet_01`), the first appearance of every new thing, and the last beat. Zoom with
`ffmpeg -ss <t> -i out.mp4 -frames:v 1 -vf crop=...`. You cannot hear audio: say so and ask the user to listen.

## 4. Extending the engine (the pattern that worked)

| to add | where |
|---|---|
| a creature (cat, dog, bugs) | `render/creatures.py`: a `def`, the `STYLES` list, the `build()` branch. Use in a beat: `"turkeys": [{"id","style":"cat:sit","at":[x,y,yaw],"walk":[["w3",x,y]],"speed","show","hide","petted_by":["leo"]}]` |
| a prop | `render/proplib.py` builder + its name in the `BUILDERS` list + a size in `core/propinfo.py` |
| a word that needs evidence | `core/picture_words.json` (`creature:cat`, `prop:teddy`, `verb:pet`, `held:x`) |
| a prop that rides with a creature | `{"prop": "...", "carried_by": "<creature id>", "off": [right, forward, up]}` |
| effects in a beat | `"fx": [{"kind": "flash"/"dust"/"sparkle"/"impact", "at": "w9", ...}]` and `"sfx": [["boom","w9",0.9]]` |
| a verb | `tools/plan_story.py` (see `pet`) |
| a synth sound | `audio_tools/mix.py` `SFX` dict (`purr`, `boom`); real samples go in `assets/sfx/<name>_0.wav` |
| a set | `render/setlib/<name>.py` + `.json` (see `classroom`) |
| an invisible framing box | beat `"frames": [{"name","pos","size"}]`, shoot it with `{"on": "prop:<name>"}` |

An explosion is: a white `flash`, a `fireball` prop whose path scale grows, `ember` props on arcs, `dust`, an
`impact` ring and a `boom`. A pet is: stand ~2 studs from the cat, both facing each other (`petted_by` lets the
checker allow the touch).

## 5. Gotchas

- Use the project's **Python 3.12 venv** (`.venv/bin/python`). Python 3.14 has no `pocketsphinx` build, and a
  from-source build is killed by macOS: install `pocketsphinx==5.0.4` as a binary wheel.
- The free Microsoft voice sometimes refuses the first request: just retry.
- **Never use a broad `sed` on a generator file.** Use a small Python script that replaces an exact string and
  prints what it could not apply, and keep edits inside one beat's block.
- A tall black box near the camera in a park shot is a set bin: change the angle or move the action, don't assume.
- Keep real brand names out of scripts (use a nickname). Keep third-party audio you don't have rights to out of the
  repo (`assets/sfx/huss_*.wav` is ignored).
- The user's finished videos and drafts live **outside** the repo in `projects/Videos/<name>/drafts/` (numbered:
  `<name>_draft_01_preview.mp4`, `..._02_...`) with a copy of the script and plan for each draft.
