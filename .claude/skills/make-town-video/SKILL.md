---
name: make-town-video
description: Make a finished vertical "In this town..." Roblox-style story Short from an idea or a script, start to finish (script, characters, staging, voice, checks, render). Use when the user says "make a video", gives an "in this town / in this world" idea, pastes a script, or says "render it". Talks to the user like a beginner and does all the commands for them.
---

# Make a town story video

The user talks; you do the work. Keep them posted in short, friendly lines ("Writing the script...", "Now drawing
the video, this part takes a while"). Never show them JSON or code unless they ask.

## Keep it cheap: one chat per round, short outputs (read this first)

Every message re-reads the whole chat, so a long chat makes every small step expensive (one chat that made four
videos averaged 250,000 tokens per step). So:
- **One chat per video, and a new chat for each round of notes.** At the end of every round (a draft sent, waiting
  for notes) write `STATE.md` next to the video's `make_plan.py` (in the user's own videos folder, outside the
  repo): the video's name and folders, what is done, the latest draft's path, the user's open notes, decisions
  made (voice settings, pauses, cast, sets), anything half-finished, and the exact next commands. Then tell the
  user: "To keep your usage low, start a new chat for the next round and say: continue <name>." A new chat that
  is asked to continue a video reads `STATE.md` and `bounce/CORE.md`, nothing else, before working.
- **Read little:** `bounce/CORE.md` is the only doc to read before staging. Look up anything else by section
  (CORE.md's index tells you which heading to grep). Never read a whole long file, and never re-read a doc.
- **Print little:** pipe long outputs through `tail`, `grep` or `head`; `check` already prints only problems; renders
  print one summary line. Put several commands in one call when they don't depend on each other.
- **Look little:** after the first preview, look only at the beats you changed (`make_video.py review <name>
  --beats 3,7`). One whole-video look (`review <name>`) before sending a draft. Pictures stay in the chat and are
  paid for on every later step.

## Who does what: the main model and helpers (saves usage limits)

A full video uses a lot of Claude usage. Keep the judgment work in this conversation and hand recipe work to a
cheaper helper: the Agent tool with `model: "sonnet"` and `run_in_background: true`, one job per helper.

| this conversation (the strongest model) | a Sonnet helper |
|---|---|
| the script, the beat map, the acted voice script | building a new set from a written spec (new files only) |
| staging (`make_plan.py`), the first `check` rounds | clearing the `check` list once staging is done (camera and spacing fixes) |
| acting on the user's notes | props, pictures, sound effects and test scenes from a written spec |
| new engine features and engine bug fixes | renders, overview sheets, transcripts, doc rows |
| **looking at every render before the user sees it** | |

**Writing the brief.** The helper starts with no memory of this conversation, so the brief must stand alone:
- The folder to run in, `.venv/bin/python`, and which docs to read (LESSONS "Gotchas", the STORY_PIPELINE section).
- What it may change and what not: no git; only new files when another session edits the engine; never the beat
  texts. Name the exact files.
- The facts it would otherwise guess: coordinates of the set's key spots, facing (`yaw` θ faces (-sin θ, cos θ)),
  that `check` takes ~15 s and its PICTURE lines count as problems (waive picture words with `not_shown`, never
  camera problems).
- **Long jobs (renders) run with `run_in_background` and it waits for the notification. Never a `while pgrep ...;
  sleep` loop:** those loops outlive the job (any later render keeps them alive) and show as "running" for hours.
- What to hand back: paths of its outputs and of its best test frames, a one-line change list, anything still
  wrong that it didn't fix, and anything in the brief or docs that confused it.

**After every helper:** look at its test frames or contact sheets yourself before using the work. `check` can't
see a camera behind a curtain, a glow filling the frame, a camera inside a far building or a mirrored picture. In
one trial video the helpers' sets were right first time, but the helper that cleared `check` to 0 still left about
12 shots that needed restaging.

**Keep a log** in the video's own folder (outside the repo): one row per handoff with the job, the model, the
result, whether it was right first time and what you had to fix. It shows what to hand off next time.

## 0. Ready?

If `settings.json` is missing or a command says something isn't installed, use the `setup` skill first.

## 1. The story

- **They pasted a script:** use it word for word. Only change it if they ask. If a line names something the engine
  can't show (see step 3), tell them which line and suggest a small rewording.
- **They gave an idea:** write the script with the `town-story-scripts` skill. Show them the script (just the text,
  plus the title) and ask "Want me to make this, or change anything?" Wait for a yes.
- **They have nothing:** use `town-story-scripts` to pitch 3 ideas and let them pick.
- **They want to rebuild an existing video** (a file, e.g. in `reference_videos/`): get the exact words with
  `python tools/ref_transcript.py <video> --out <folder> --sheet` (speech-to-text + the video's own captions; see
  STORY_PIPELINE "Script from a reference video"). Fix what `changes.md` lists, then use the script word for word.
  Look at `reference_sheet.jpg` and the word times to match the original's places, actions and pacing.
  Then, before staging: (1) write the original's **action list** line by line from dense frame sheets (LESSONS
  section 1, step 10): who does what, in what order; every action must be in ours. (2) **Match the narrator's
  pitch**: after the first `voice`, run `python tools/voice_pitch.py <reference> bounce/clips/<name>` and save the
  `voice.json` it prints, then `voice` again (no `--redo`) (STORY_PIPELINE section 2).
  (3) Big moments get the same weight as in the original (LESSONS section 2, "Show very loud").
- **Length:** for a first video suggest 45-60 seconds (renders faster). Default otherwise ~90 s.
- Pick a short folder name: lowercase, underscores (`nose_grows`).

## 2. Start it

```
python make_video.py new <name> --text "<the whole script>"
python make_video.py cast
```

That makes `bounce/clips/<name>/` with `script.txt` and a starter `plan.json` (one beat per sentence).
Look at `assets/cast_lineup.jpg` to choose who plays whom. Ask the user only if they care ("Want to pick the
characters, or should I?"). Need someone who doesn't exist (a coach, a robot kid)? Use the `new-character` skill.
Prefer fresh leads for each story, each with their own faces (`new-character` step 2b). Then change the
`"face"` through the beats as the mood turns, instead of one face the whole time.

## 3. Stage it: write plan.json

Before staging, read **`bounce/CORE.md`** (plan.json in brief, the checks, the rules that cause the most rework, and
an index of where every detail lives). **Before using any set, verb, prop, creature or effect for the first time in a video, read its section** (CORE.md
"Required lookups"): sets' walls and open areas, and verbs' arguments, are only written there. Look up only the
sections you need from its index: a set's layout, a verb's
arguments (`sed -n 1,43p bounce/tools/plan_story.py`), a prop. `examples/demo/plan.json` is a small working example.

Then fill in every beat:
- `"cast"`: role -> character name (`{"leo": "red", "mia": "mia"}`).
- Each beat: `"set"` (the place the line names: school_front, school_hall, cafeteria, bedroom, driveway, park,
  playground, dining_room, doctor_office, north_pole, baseplate, ...), `"place"` (where everyone stands:
  `[x, y, yaw]`, yaw 0 faces the camera), `"do"` (actions on words: `"at": "w3"` = the 4th word of that beat).
- **Beat 1 is the hook:** the rule happening with big motion from the first frame (run, fall, crash, crowd...).
- Every object, place and action a line names must be on screen (props, `hold`, verbs). See STORY_PIPELINE.
- **Movement standard (any mood or pace):** new videos get the smooth fluid animation by themselves. Give every character in
  `cast` their own drawn expressions before staging (copy an older character first, so older videos keep their faces);
  `check` reports FLUID / FACES and drawing is refused until they are fixed. How MUCH people move is the story's choice: busy
  for comedy, still and breathing for tension or sadness. Act for this character and line, don't copy another video.
- **Meet the quality bar** (CORE rule 30, LESSONS `### The quality bar`; the approved example is
  `projects/my-videos/not_in_this_town_rebuild/make_plan.py`): hand-pick about a shot a second, with close inserts
  on what each line names (`"shots"`; sizes `wide`, `medium`, `close`, `xclose`); give leads and every on-screen side
  character open-eyed drawn face sets (`tools/draw_face.py`) and change faces 2-3 times a beat; act each line as a
  little sequence (wind-up, contact, reaction, a sound on each hit); add a `post_fx.json` mood arc.
- Busy places get extras automatically; `"life": [walkers, groups]` changes it (`[0, 0]` = nobody).
- If no set fits a place in the script, you can build one (STORY_PIPELINE "Making and keeping new sets"), or pick
  the closest set. Tell the user which.

## 4. Voice

```
python make_video.py voice <name> --target <seconds>
```

Uses the voice in settings.json (free Microsoft voice by default; falls back to free Kokoro if that fails).
`--target` is the length they wanted. If the user recorded their own voice, put it at
`bounce/clips/<name>/audio/vo_raw.mp3` first; it always wins. `--redo` makes a fresh voice after a script change.
If settings.json uses ElevenLabs v3, first write `bounce/clips/<name>/voice_script.txt`: the same words with acting
cues (`[whispers]`, `[shouting]`, `[nervous]`, CAPS on stressed words, `...` pauses) so the narrator doesn't sound
flat. See STORY_PIPELINE section 2.

## 5. Check and fix (repeat until 0 problems)

```
python make_video.py check <name>
```

Fix **every** problem it lists in plan.json, then run it again. What the tags mean and how to fix each is in
STORY_PIPELINE section 5 (PICTURE, BACK, BLOCK, INSIDE, EDGE, TINY, CLIP, HOOK). Typical fixes: turn people to face
the camera, move them apart, give a shot a different `az` or size, fewer extras (`life`).

## 6. Preview and look

Tell the user: "Making a quick preview so I can check how it looks (a minute or two)."

```
python make_video.py preview <name>
```

Then look at it yourself: `python make_video.py review <name>` makes one small overview picture per minute of video
(`bounce/clips/<name>/review/`). Check: the right place for each line, faces visible, nobody tiny or cut off, no
camera inside a wall, the hook moves. Look at EVERY shot before sending a draft: any blank wall, sky,
solid colour or white frame is a missed camera (a shot `on` a frame box aims near its top: lower the box). Fix what's wrong in plan.json, then check + preview again. `preview` redraws
only the beats that changed (it prints "N drawn, M reused"), so a fix round takes minutes. After a fix, look only at
the beats you changed: `review <name> --beats 3,7` (4 frames a second). One or two rounds is normal.

You can offer the preview to the user too: `bounce/clips/<name>/out.mp4` (small, quick quality).

## 7. Final

Tell the user: "Now drawing the full-quality video. This is the slow part: roughly 13 minutes per minute of video, depending on the
length and your computer. I'll tell you when it's done."

```
python make_video.py final <name>
```

Run it in the background if you can. If the computer struggles, set `"render_jobs": 1` in settings.json.

## 8. Done!

- Tell them the file: `bounce/clips/<name>/out.mp4` (1080x1920, ready for YouTube Shorts / TikTok). Open the
  folder for them if you can.
- Say what you checked (the pictures) and what you could not (you can't hear it): ask them to listen to the voice.
- **Music (optional):** without a music file, a soft background bed is made automatically. For real music: free
  instrumental tracks from the YouTube Audio Library (studio.youtube.com -> Audio library) or pixabay.com/music.
  Save it as `bounce/clips/<name>/audio/music.mp3` (no singing!), then run `python make_video.py post <name>` (a
  few seconds; it only redoes the sound and captions).
- Want changes? Small sound/caption changes: `post`. Picture changes: edit plan.json, `check`, then `final` again.
