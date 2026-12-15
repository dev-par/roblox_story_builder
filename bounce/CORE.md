# CORE: the only thing to read before staging a video

This is the short version of STORY_PIPELINE.md, LESSONS.md and the plan_story.py docstring.
Read it, then stage. Look up details with grep, by section, only when you need them (index at the bottom).

**Required lookups:** before you use a set, verb, prop, creature or effect for the FIRST time in a video, read its
section (find it with the index below, or `grep -n "<name>"` in STORY_PIPELINE.md / the plan_story.py docstring). Sets
especially: their walls, stages and open areas are only written there. Never stage one from memory or a guess.
If a draft goes wrong in a way the full docs would have prevented, add that rule to section 3 below.

## 1. plan.json in brief

Top level: `"cast"` (role -> avatar, e.g. `{"leo": "red", "mia": "mia"}`) and `"beats"`. Optional top level:
`"heights": true` (real character heights, use for new videos) and `"ghosts": {"spirit": "#ff8fd0"}`.

A beat. Keys nearly every video uses:
- `text`: the exact script words of this beat, in order. `set`: the place. `place`: `{"who": [x, y, yaw]}`.
- `do`: actions, `{"who", "do", "at", ...}`. `shots`: camera shots (leave out for automatic coverage).
- `life`: `[walkers, groups]` of extras (`[0, 0]` = nobody). `sfx`: `[["sparkle", "w5", 0.5]]`
  (name, time, gain, optional seconds). `look`: a look name or a dict `{"base": "day", ...}`.

Word timing: `"at": "w3"` = start of the beat's 3rd word (0-based). `"w3+0.3"` / `"w3-0.2"` = offset in seconds.
A plain number = seconds from the beat start. Times before the beat clamp to 0. Count words twice.

Shot keys: `on` (actor, `"prop:<name>"`, a list, or `{"x","y","yaw"}` spot), `size` (close / medium / wide),
`height` (chest / high / ground / top / a number in studs), `az` (degrees), `at`, `follow`, `fov` (lens),
`el` (negative = camera below, looks up), `move` (default push) with `amount`, `kick`, `punch` (+ `punch_amount`),
`shake` (`[["w3", "w3+0.7", 0.03]]`), `world_az`, `pose_at`.
An `on` dict with `"to": [x, y]` makes an invisible running stand-in (`gait`).

```json
{"text": "Leo! Leo! Leo!", "set": "school_hall",
 "place": {"leo": [-2.5, 0.5, 60], "mia": [2.5, 0.5, -60]},
 "do": [{"who": "mia", "do": "face", "face": "joy", "at": 0},
        {"who": "leo", "do": "fall", "at": "w1"},
        {"who": "mia", "do": "shock", "at": "w2"}],
 "sfx": [["boing", "w0", 0.6]], "life": [2, 1],
 "shots": [{"on": "leo", "size": "wide", "height": "chest", "az": 35, "at": 0},
           {"on": "mia", "size": "medium", "height": "chest", "az": -35, "at": "w2"}]}
```

Other beat keys (names only; look each up): `props`, `frames` (invisible framing boxes), `fx`, `signs`, `raised`,
`turkeys` (creatures), `followers`, `audience`, `bus` / `bus_dir`, `bugs`, `flying`, `girth`, `contacts`, `not_shown`.
Verbs are listed in the plan_story.py docstring (top of file) and in STORY_PIPELINE "Using the set".
Faces: `"face": "<expression>"` uses the character's own `faces/<expression>.png` if it exists.

## 2. What `check` enforces

Run `python make_video.py check <name>` and fix every line. Also: no shot over 3 s, beats under ~0.9 s merged.

| tag | meaning |
|---|---|
| PICTURE | a word from `core/picture_words.json` is in the line but nothing in the beat shows it. Stage it, reword before voicing, or waive with `"not_shown": {"word": "why"}` |
| BACK | the subject's face is turned more than 80 deg from the lens |
| BLOCK | a cast member or box prop stands between lens and subject (creatures not counted) |
| INSIDE | the camera is inside a body or prop |
| EDGE | head out of frame or at the edge |
| TINY | subject under 12 % of frame height |
| CLIP | extras, crowd or creatures pass through someone (also elbows in an audience if `gap` < 4) |
| HOOK | in the first second nobody moves 2.5+ studs, no moving prop travels 2.5+ studs and no body changes size (girth 0.3+) |
| PROP | a prop the line names (`"name"`) is never clearly in frame (needs 7 % of frame height, centred, just after a cut and mid-shot) |

`check` cannot see: scenery in the way (bin, lamp post), a creature out of frame, how a shot looks, any audio.
Always read the contact sheets: the hook (`sheet_01`), the first appearance of everything new, and the last beat.

## 3. Rules of thumb and gotchas (the ones that cause rework)

1. Plan the place of every line before voicing. A line naming two places: reword it now. Script changes need `voice --redo`, then `check` again.
2. Hook: this story's own action, moving from frame 1, big in frame, sound on frame 1. Never default to "runs at the camera".
3. Facing: `yaw 0` faces +y (the default camera). Facing = (-sin yaw, cos yaw): yaw -90 faces +x, yaw 90 faces -x. A shot whose `az` equals someone's yaw sees their face.
4. Two people facing each other: the one on the +x side gets a POSITIVE yaw. With az 0, +x is on the LEFT of the screen.
5. `az` on a moving subject with `follow: true` is measured from its heading (small = front, 90 = side, 180 = behind). Static shots measure from +y.
6. The frame is portrait 9:16. Two runners side by side don't fit: use depth (leader big in front, chaser small behind). A wide flat thing needs a frame box as tall as it is wide.
7. A kid at `run` is about 21 studs/s. A creature's default `speed` is about 5.5: to out-run a runner it needs 21+ and a head start.
8. No shot over 3 s, a cut at least every 3 s. Beats under ~0.9 s are too short. Nothing may pop in or out mid-shot (changes only on cuts).
9. Standing on a stage, bleacher, bench or step needs `"raised": {"name": height}`. Raised is POSITIVE (negative sinks them into grey fog).
10. Flyers hover over open ground, not over a set's building block. Open a beat already flying with `fly` `"dur": 0.01, "at": 0`. A flyer drifting out of a still camera fails EDGE: use `follow` + `"size": "wide"`.
11. Framing something tall with a big box puts the camera far back, often inside buildings. Frame a small box and set `el` and `fov` instead.
12. Floating `signs` start with `"show"`, not `"at"` (`"at"` = on screen from frame 1). They always face the camera on screen at pop-in; from the -y side you see a blank back.
13. A pose or object that changes is two objects: the first `hide`s, the second `show`s at the same spot on the same word.
14. A dying or dead person faces the camera: sit on the floor (`"seated": true`) and `slump`. Don't lie them flat.
15. Never use a coloured box for an object a line names. Use library props; check any catalogue model with `bounce/tools/model_preview.py` first (many render broken, `park_bench` is a dark block).
16. Give every story its own leads with their own faces; vary faces through each beat. Keep brand names out of scripts.
17. Voice: a dramatic or heard sound gets ~1 s of silence after its line (`--pauses "<word>:1.0"`); the ending holds 2-3 s. Put a sound in long silences. Re-run `check` after every re-voice.
18. Loud = everything at once: shot `shake`, `soundwave` fx, a soft `flash`, a bigger sound. One alone reads "a bit loud".
19. Test anything new (creature, prop, set) on its own first, one frame per option side by side. In test renders hold each variant 4 frames and look at the 3rd.
20. `preview` redraws only the beats whose pictures changed since the last render (it prints "N drawn, M reused"), so
    a fix round costs minutes. A first full 2.5 min preview is 8-30 min (heavy sets with many lights are slowest):
    tell the user first, and never render in two sessions at once. Look with `make_video.py review <name> --beats 3,7`.
21. Contact sheets: read them before sending any draft. A blank or foggy shot is a camera inside a building: read `segs/N/bake.json` `frames[0]["cam"]`.
22. Never start `final` (1080x1920, about 15-25 min for a 2.5 min video; plug in the laptop) until the user approved the preview.
23. Generate plan.json from a `make_plan.py` in your own videos folder (not by hand); edits become code edits. Don't use broad `sed` on it.
24. Closed rooms, corridors and stairs: clamp shot `az` (bedroom +-10, hall/stairs +-4); `height` is absolute studs, so a steep staircase needs a camera number above the steps (LESSONS `### Gotchas: closed rooms, stairs and sleepers`). Hand-pick one wide + one medium per beat instead of random angles.
25. `check` passing does not mean the line is acted out: it sees named things, not actions. Write a per-line shot list first (what moves, from where to where, which shot sees it start and end); anything that travels gets a `track` chase or a start/end cut pair; a throw is three cuts (wind-up, chase, landing). Test-render every chase: they crash into hills, poles and clouds (LESSONS `### Gotchas: acting out lines, throws and chase shots`).
26. Acting a line (a class claps, someone cooks, a smile spreads): use `loop` kinds `clap` / `flip`, `sit` `"sway"` (0.1 = barely moves), faces `spread1..3`; see STORY_PIPELINE `### Night-story kit`.
27. You cannot hear audio: say so and list what was placed. Colour, music bed and ambience are automatic (no ambience beds by default).
28. Make it feel rich (what made three_knocks_v2 the best video; LESSONS `### What made a video feel rich`): about a
    shot a second; many close inserts on the objects a line is about; 2-3 props per beat that dress the place; light
    from a source you can see (lamp, porch light, glow through a door); a colour mood arc in `post_fx.json` (cold /
    warm stretches, no render cost).
29. Characters touch the world and it answers: act a physical verb as a short sequence, not one stock move: wind-up,
    contact, the touched thing reacts (a door swings, a chair rocks), a sound on each hit, and for big moments dust or
    sparks, a `shake` and an after-beat (brace, flinch, `backwards`). Scale it to the moment; hand-build a pose when
    no stock move reaches the target.

30. **The quality bar** (not_in_this_town draft 03, approved as the standard for every video; LESSONS `### The
    quality bar`): leads have open-eyed drawn face sets (never `sleepy`), every on-screen side character has one
    too (copy shared avatars, don't redraw them), 2-3 face changes a beat; about a shot a second with inserts on
    what each line names; act each line as a little sequence; and look at every shot with `review` before sending:
    no blank walls, sky or solid colour.
    **Movement standard, any mood or pace** (user, 2026-12-15): smooth fluid animation with bending elbows and knees, and
    every cast character with their own expressions that blink and talk. `check` reports FLUID / FACES and story_render refuses
    to draw without them (`bounce/tools/standard_check.py`). It is about how well people move, NOT how much: let the story set
    the amount (a tense, sad or quiet scene holds still and breathes). Design faces and gestures for THIS character and
    story; don't copy another video's acting. Face never seen (helmet, robot): plan `"no_faces": {"<avatar>": "why"}`.
31. A shot `on` a frame box aims near its TOP (about z + 0.8 x height), not its centre: put small-insert boxes low
    or the camera looks above the thing. A blank insert: read `segs/N/bake.json` `frames[i]["cam"]` target.
32. First look at every beat with the quick-look tool (`bounce/tools/story_stills.py bounce/clips/<name>`, minutes), then
    draw drafts at the reference's size with `bounce/tools/story_render.py bounce/clips/<name> --res 720x1280
    --samples 8 --quality preview --jobs 3` (redraws only changed beats). This is the standard (user, 2026-12-15: 30 fps,
    8 samples, simple light, fluid motion; a hand-written story.py needs `plan_story.FPS, plan_story.MOTION = 30,
    "fluid"`). A video from before that date keeps the settings in its STATE.md. Run `tools/walk_check.py bounce/clips/<name>` after a render: it finds people walking
    through scenery, which `check` cannot see.

33. Frame the whole subject: face shots show the whole face (people and creatures); any text (signs, boards,
    lists, screens) shows its full width; an image a line names is shown literally; a physical action is shot
    where it happens. Measure posed rigs and props in Blender rather than computing positions (LESSONS
    `### Framing, logic and voice patches`).
34. Before showing a script, and before re-recording any line, do the logic pass in the town-story-scripts skill:
    real rules only, the hero never does the losing move, follow-ups stand alone, the ending pauses and slows.

## 4. Lookup index

Print one section: `awk '/^## 5/,/^## 6/' bounce/STORY_PIPELINE.md` (start pattern, stop pattern).
Find a heading: `grep -n "<heading>" <file>`. Table cells (sets, props, verbs) are found by grepping the name itself.
P = bounce/STORY_PIPELINE.md, L = bounce/LESSONS.md. Heading text below is exact.

| need | grep this heading | file |
|---|---|---|
| the quality bar every video must meet (faces, no empty shots, look at every shot) | `### The quality bar` | L |
| fixed decisions (cuts, captions, colour, music, sound) | `## 0. What every video needs` | P |
| hook rules, hook check | `## 0b. The hook` ; `## 0c. Viral hooks` | P |
| build and keep a new set, set helpers, bleak look, bad models | `## 0d. Making and keeping new sets` | P |
| characters, cast list, own faces | `## 0e. Characters` | P |
| script rules | `## 1. Script` | P |
| script from a reference video (transcript tool) | `### Script from a reference video` | P |
| voice, pitch, tape voice, acting cues, pauses, hold at end | `## 2. Voice and timings` | P |
| plan.json vs story.py | `## 3. Staging` | P |
| segments | `### Segments on sets` | P |
| sets list (school, park, bedroom, baseplate...) | `### Sets (render/sets.py` | P |
| newer sets and looks (cobble_lane, school_gym, city_center, ...), set seats, look keys | `### Sets and looks added 2026-12` | P |
| extras, walkers, groups | `### Background life` | P |
| props list, hold, frame it, pictures on a prop, lens/angle, words on a prop | `### Prop library` | P |
| verbs: sit, launch, drift, lie, eat, ride, give, hold | `### Using the set: actions` | P |
| slump, falling from the sky, capes, floating signs | `### Dying, falling, capes` | P |
| already flying / shrunk at frame 1 | `### Start-of-beat states` | P |
| rows of seated extras | `### Audiences: rows of seated extras` | P |
| props that move on a `path`, buses | `### Moving props` | P |
| sound accents, automatic foley | `### Sound in the story` | P |
| cutaways, occluders, auto extras hiding | `### Automatic protections` | P |
| mirrors, counters, slides, vehicles | `### Staging lessons` | P |
| clothing, textures, collisions, sound balance | `### v3 rules` | P |
| turkeys/creatures, spot shots, box props, `loop` verb | `### Plan features added for cold_turkey` | P |
| follower crowds | `### Follower crowds` | P |
| dubs (translated versions) | `### Translated versions (dubs)` ; `## 7. Translated versions` | P |
| no phasing, line of sight, `sink`, `selfie`, `photo` | `### selfie_pound additions` | P |
| hand props, belly, holes | `### Hand props and belly` | P |
| bugs, flying, `hug`, `high_five`, `draw`, `scoop`, more props and sets | `### Cooties kit` | P |
| `soundwave`, shot `shake`, far-away sound | `### Loud sounds and camera shake` | P |
| cats (`kitty`): faces, head, meows, framing | `### Acting cats` | P |
| monsters (`grinner`), the joint rig, `covered` | `### Monsters` | P |
| maze sets, Gatekeeper, moving walls, `rock_race` | `### Maze kit` | P |
| colour defaults, ghosts and `glow`, `city_night`, `city_park`, `rail_yard`, power effects (`fx` table) | `### Quality kit` | P |
| render commands and steps | `## 4. Render` | P |
| check tags, delivery checklist | `## 5. Check before delivering` | P |
| sfx, font, music assets | `## 6. Assets added` | P |
| order of work, test-render, contact sheet commands, rebuilding a reference | `## 1. Order of work` | L |
| speeds, facing, az, portrait frame, falling things, glow, pauses, night looks | `## 2. Numbers and rules of thumb` | L |
| what `check` cannot see | `## 3. What` | L |
| signs, `raised`, facing pairs, +x is left | `### Gotchas: monsters, stages and signs` | L |
| camera position bug, window sets, TV pictures, blackouts, stairs, dropping things, faces | `### Gotchas: cameras, pictures, darkness and faces` | L |
| stairs/closed-room cameras, sleepers in beds | `### Gotchas: closed rooms, stairs and sleepers` | L |
| acting out lines, throws, chase (`track`) shots, set depth | `### Gotchas: acting out lines, throws and chase shots` | L |
| film set, studio, dressing room, supermarket freezer, lake, nested sets, giant phone, film props (clapper, coffee cup...) | `### Film-set kit` | P |
| Christmas street, living room, hall and stairs, gifts, mail truck, spinning clock, something falling off a face | `### Christmas kit` | P |
| zoo animals, food props, `throw`, coin pop/rain, pull-ups, throw_field/bar_street/food_shop/garage, flyover lands | `### Throwing-food kit` | P |
| night-time house/street/hall/stairs/bath/porch/cloud sets, `clap`/`flip` loops, `sit` sway, `spread` faces, pan/stove props, grinner colours | `### Night-story kit` | P |
| where to add a creature, prop, set, verb, sound, effect, look | `## 4. Extending the engine` | L |
| screens that play films, control room, portal, planets, fairground, DJ arena, dusk street, `rail` camera moves, quick-look sheets | `### Watcher kit` | P |
| smooth movement, standard in new videos: elbows, knees, blinks, moving mouths | `### Fluid motion` | P |
| misc gotchas (hair, python venv, flyers, lying shots, voice splicing, crowd, hit with force) | `## 5. Gotchas` | L |
| verb argument list | top of `bounce/tools/plan_story.py` (docstring) | `sed -n 1,50p` |

Section headings in P with a number only have a short list of subsections; names and numbers above are copied as they appear.
