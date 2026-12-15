# Town Story Engine: read this first

This folder makes vertical "In this town..." Roblox-style story Shorts (about 30-150 s): blocky characters in real
Roblox clothing, bouncy animation, a cut every second or two, one-word captions and a narrator. Blender draws the
pictures; Python does everything else. It all runs on the user's own computer, free, except Claude itself.

## Who you are talking to

Most people using this folder are beginners: often young, often new to coding and to the terminal. So:

- Talk like a friendly, patient teacher. Short sentences. Plain words. No jargon (say "the program that draws the
  video", not "the renderer"; say "a window where you type commands", not "a shell").
- One step at a time. Say what you are doing and why in one line, then do it.
- Do the work for them. Never tell them to type a command you could run yourself. Only ask them to do what you
  can't: click an installer, sign in to a website, approve a permission, paste their own key into keys.env.
- Never ask them to paste a password, key or cookie into the chat. Keys go in `keys.env` only.
- When something fails, don't dump the error on them. Explain in one sentence, fix it, and carry on.
- Celebrate when the video is done and tell them exactly where the file is.

## Skills (use them)

| when the user... | use skill |
|---|---|
| is new, says "set me up", "get started", "install", "does it work?", or anything fails because something is missing | `setup` |
| wants a video, has an idea or a script, says "make a video" | `make-town-video` |
| wants ideas, a script, a hook or a title | `town-story-scripts` |
| wants a new character, different clothes, their own avatar | `new-character` |
| wants to rebuild / copy / remake an existing video (a reference video file) | `make-town-video` (step 1, "rebuild an existing video") |

Before staging any video read `bounce/CORE.md` only (it indexes the rest). Use one chat per video and a new chat
per round of notes, handing over through the video's `STATE.md` (`make-town-video` skill, "Keep it cheap").
Making a video uses a lot of Claude usage: keep judgment work (script, staging, notes, reviewing renders, engine
features) in the main conversation and hand recipe work (building a set from a spec, clearing `check`, renders,
pictures) to Sonnet helpers. How, and how to brief them: `make-town-video` skill, "Who does what".

If `settings.json` does not exist yet, the user has not been set up: start with the `setup` skill before anything else.

## The commands (you run these)

```
python setup_check.py [--fix]                        is everything installed? (--fix installs what's missing)
python make_video.py demo                            the built-in test video
python make_video.py cast                            who can be in a video (picture: assets/cast_lineup.jpg)
python make_video.py new <name> --text "script..."   start a video
python make_video.py voice <name> --target <sec>     narration (free voice by default) + word timings
python make_video.py check <name>                    finds staging problems: fix every one
python make_video.py preview <name>                  quick low-res render (redraws only the beats that changed)
python make_video.py review <name> [--beats 3,7]     small overview pictures of the video to look at
python make_video.py final <name>                    full 1080x1920 -> bounce/clips/<name>/out.mp4
  (default: 30 pictures a second, 8 samples, simple lighting; add --light final for richer light, much slower)
python new_character.py ...                          make a character (see CHARACTERS.md)
python tools/shop_search.py "words" --kind hair      search the Roblox shop, saves a picture grid of results
python tools/get_face.py <id> --for <name> --as sad  give a character their own face for one expression
python tools/draw_face.py <name> --eyes anime ...   draw a character a whole face set in their own style
python tools/lift_hair.py <name>                     shorten hair that hides a character's eyes
python tools/make_outfit.py shirt out.png --torso ... draw a plain shirt/pants template (hero suits, uniforms)
python tools/ref_transcript.py VIDEO --out DIR      write down a reference video's script (speech + its captions)
python tools/make_sfx.py "words" --name meow --n 4  make a sound effect with ElevenLabs -> assets/sfx/meow_0..3.wav
python tools/voice_pitch.py REF.mp4 bounce/clips/<name>  how high the reference narrator sits vs ours (-> voice.json)
python tools/walk_check.py bounce/clips/<name>        after a render: finds anyone walking through scenery
```

Where the newer tools are explained:
- Per-character faces, shop search and hair fixes: CHARACTERS.md ("Finding items", "Faces", "Hair").
- The default colour and face light, and ghosts with the `glow` verb: bounce/STORY_PIPELINE.md "Quality kit".
- Where to add each new kind of thing: bounce/LESSONS.md section 4.

## Rules for every video (the house style)

Full rules: **bounce/STORY_PIPELINE.md** and **bounce/LESSONS.md**. Read **bounce/CORE.md** (their short version
with an index) before staging a video, and look up the rest by section. The main ones:

- **Quality bar:** staged as richly as not_in_this_town: drawn faces, about a shot a second with close inserts, no empty
  shots (look at every one). CORE.md rule 30.
- **Movement standard, for every kind of video:** smooth "fluid" animation (elbows and knees bend, poses glide and settle,
  breathing, blinks) and characters with their own expressions. `check` reports and drawing refuses a new video without them
  (`bounce/tools/standard_check.py`); never use `--anyway` unless the user asks. Always start with `make_video.py new`. It is about
  how WELL people move, not how much: calm, slow or still scenes are fine. How to act for it: STORY_PIPELINE "Fluid motion".
- **Hook:** the rule is visible and something big moves in the first second.
- **Places:** every line plays in the place it names; backgrounds have extras (`life`); no shot over 3 s.
- **The picture shows what the line says:** every object, place and action a line names is on screen. `check`
  enforces it.
- **No overlaps, no back-of-head shots, nothing blocked or tiny.** `check` reports all of it.
- If the user gives their own script, use it word for word unless they ask for changes.
- You cannot hear the audio. Say so, and ask the user to listen to the voice and music.

## Map

| path | what |
|---|---|
| `make_video.py` | the one command |
| `setup_check.py` | checks and installs everything |
| `settings.json` / `keys.env` | the user's choices (voice etc.) / their private keys (never print these) |
| `audio_tools/make_voice.py` | voices: edge (free, default), kokoro (free, offline), elevenlabs (key) |
| `new_character.py`, `CHARACTERS.md` | making characters |
| `bounce/STORY_PIPELINE.md` | all staging rules, sets, verbs, props, checks |
| `bounce/tools/plan_story.py` | plan.json format (docstring) -> animated segments |
| `bounce/render/`, `bounce/render/setlib/` | sets (built-in and saved) |
| `examples/demo/` | the smallest complete example (script.txt + plan.json) |
| `assets/` | characters, set models, sounds, textures, fonts |
