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
5. **`preview` and `final` redraw only what changed.** Each segment remembers a fingerprint of its baked scene, the
   render settings, the drawing code, its characters' files and any picture it shows (`segs/N/render_key.txt`);
   an unchanged segment keeps its frames. So a fix round redraws only the beats you edited. A re-voice or a new
   `--pauses` changes the word times of most beats, so most of them redraw once. `--force` redraws everything
   (e.g. after changing a texture file the fingerprint doesn't cover: set models and textures in `assets/`).
   **Re-render only what changed, by hand:** `python bounce/tools/story_render.py bounce/clips/<name> --segs 20 --samples 8`
   (frames land in `bounce/clips/<name>/segs/N/frames/`, and it re-joins `out.mp4`). Use it to try a camera angle in
   seconds instead of re-rendering everything. It only works while the **timings are unchanged** since the last full
   render: after a re-voice or a new `--pauses`, every later beat shifts and the join fails ("segment 17 has 53
   frames, expected 61"). Then run a full `preview` once, and use `--segs` again after that.
   **Test-render only the beats you changed before every full render** (`--segs a,b,c`, a few minutes) and look at
   their frames (`segs/N/frames/`): a full 540x960 render of a 2.5-minute video is about 30 minutes, and in one
   video three quick test rounds caught a mirrored picture, a camera backed out through a window and cameras inside
   far buildings, each of which would have cost a full render. If the timings or the beat count changed, the
   segments still render and only the final join fails (missing `bake.json` / wrong frame count): that is fine for
   a test, look at the frames. Tell the user before every long render how long it takes, so it doesn't look stuck,
   and don't render in two sessions at once (they share the CPU and both slow down).
6. **Never start `final` until the user approved the preview.** `final` is about an hour of heavy CPU (3 Blender
   processes): keep the laptop plugged in.
7. **Test anything new on its own first** (a new creature or prop): copy `bounce/scenes/cattest.py`, render a still
   sheet, look at it, then stage it.
8. **To choose between options, render one frame of each and put them side by side in one image** (OpenCV `hstack`),
   instead of guessing and re-rendering. Keep the winning numbers (an angle, a height): when a later shot needs the
   same view, copy them exactly instead of guessing again.
9. **See the whole video in one picture:** `ffmpeg -i out.mp4 -vf "fps=1,scale=180:-1,tile=11x4" -frames:v 1
   sheet.jpg` (1 frame a second), and for one part `ffmpeg -ss 30 -i out.mp4 -vf "fps=2,scale=180:-1,tile=8x4"
   -frames:v 1 part.jpg`. Read it before sending any draft: a wall where a roof should be, or a shot of the wrong
   thing, shows at once.
10. **Rebuilding a reference video: copy its ACTIONS, not just its places.** Before staging, cut the reference into
   dense sheets (the same `fps=2 ... tile=8x4` command, one per 15 s) and write, line by line, who does what: who
   hears the sound, who turns, who runs where, who watches from the doorways. Every action on that list must happen
   in ours. Seeing the right *places* is not enough: one rebuild's first draft had every place right but
   missed "the narrator hears the call and runs home", and the user caught it at once.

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
- **Give the big moment room.** A sound the story turns on (a call, a scream, a crash) gets about 1 s of silence in
  the narration right after its line (`--pauses "<word>:1.0"`), so it is heard and seen on its own. A happy ending
  holds 2-3 s after the last word (`--pauses "<last word>:3.0"`).
- **Show "very loud" with everything at once:** a camera `shake` (amp ~0.03 for 0.7 s), sound rings (`soundwave`),
  a soft white `flash` (peak ~0.2), and a louder sound with an echo. One of these alone reads as "a bit loud".
  Size the rings to the shot: radius ~9 fills a medium shot, ~4.5 for a close-up (bigger shows only arcs).
- **A sound heard far away:** cut to the listener in another place, play the same sound quietly (gain 0.3-0.4) and
  put faint big rings in the sky; the listener's head snaps toward it with a `shock` face before they move.
- **Night outdoors:** the `night` look turns rooftop and sky shots almost black on a phone. Use `twilight` (deep blue
  sky, lamps on) for night stories; keep `night` for indoor darkness.
- **Narrator pitch differs per reference video** (we measured 170, 205 and 271 Hz). `tools/voice_pitch.py <reference>
  bounce/clips/<name>` measures both and prints the clip's `voice.json` (STORY_PIPELINE section 2). Users notice a voice that is
  too low before they notice anything else about it.
- **Same-spot swaps:** a creature or prop that changes pose is two objects: the first `hide`s and the second `show`s
  at the same spot on the same word (sitting cat → running cat, static skateboard → carried skateboard).

### What made a video feel rich (2026-12-14, three_knocks_v2)
The user rated three_knocks_v2 far above every other video for effects and immersion. It was drawn at only 540x960
preview quality, so the gap came from staging and light, not render settings. Measured against all the other
videos, these are the parts to carry into every video (whatever the genre: a bright comedy keeps its brightness):
- **Quick cuts:** about 60 shots a minute (a new shot about every second); other videos ran 34-50.
- **Shots of objects:** about 40% close shots, many of them inserts on the thing the line is about (a knob, a hand
  knocking, feet under a door, a photo on the wall): `"on": "prop:<name>"` with a small frame box.
- **Dressed sets:** 2-3 named props per beat that belong to the place and story (family photo, key hook, lamp,
  missing-cat poster); other videos had 0-1.
- **Light from a visible source:** tune each beat's `look` (exposure, ambient colour) so light comes from somewhere
  you can see: a lamp (`fx` `lamp` plus a `lamp` prop at the same spot), a porch light, the glow through a door's
  glass or under it. Evenly lit scenes read flat.
- **A colour mood arc:** `clips/<name>/post_fx.json` tints whole stretches of the video after drawing (costs no render
  time): `[{"t0": s, "t1": s, "kind": "cold" | "warm" | "peephole", "amount": 1.0}]`, times in seconds of the whole
  video (read them off timings.json). Cold while the threat is near, warm when safe; pick the arc that fits the story.
- **Characters touch the world and the world answers.** This is what made it feel immersive. A physical verb in a
  line (knock, slam, shove, open, grab, back away) is acted as a short sequence, not one stock move. Use as much of
  this as the moment needs; a big moment gets most of it, a small one a couple of parts:
  - a wind-up and a contact pose (an arm pulled back, then rapping the door; hands out on a shove),
  - the touched thing reacts: doors swing, chairs rock, things fly (props with a `path`, not frozen scenery),
  - a sound on the contact itself, one per hit (two knocks = two raps, two knock sounds),
  - for big hits, an effect at that spot (dust, sparks, flash) and a short camera `shake`,
  - an after-beat: brace against the door, flinch with a guard pose, back away facing the threat (`backwards`),
    creep instead of walk.
  Examples to copy: beat 5 (the pizza guy knocks twice, shields, backs away) and beat 37 (shove, door slams shut
  in 0.15 s, door sound + boom, dust, shake, both brace) in `projects/my-videos/three_knocks_v2/make_plan.py`
  (`knock_pose`, `knuckle`, the door helpers). Hand-build a pose (joint values) when no stock move reaches the
  target; three_knocks_v2 hand-built about 20 poses a minute, other videos 0-9.

### The movement standard (2026-12-15)
The user loved santa_and_mom for HOW it moves: smoothness, custom expressions, bending elbows. A first version of the check
also demanded a number of actions a second; the user rejected it: "very specific to Santa... has to be completely
generalized to any possible video, even one that doesn't require as much motion". So: never turn one video's pace into a rule.
Tested by rebuilding 16 older videos with fluid motion: no crashes, about two thirds fewer sudden jumps in speed on the four
measured. It found two faults one video had never shown (a shock while still sitting up froze the body too high; an elbow stayed
bent into the next action). After changing `core/fluid.py`, test it on several different videos, not only the current one.

### The quality bar: what turned a "not up to par" draft into the approved one (2026-12-14, not_in_this_town)
not_in_this_town draft 02 was rejected ("facial expressions aren't great, some shots are just empty"); draft 03,
restaged the three_knocks_v2 way, was approved as "the quality that's expected on every single video going forward".
Same script, voice, sets and render settings: every difference below is staging and checking. Do all of it, every
video. Copy from `projects/my-videos/not_in_this_town_rebuild/make_plan.py` (draft 02 kept as make_plan_draft02.py).

**Faces (the biggest single fix).**
- A lead's own face set decides how every shot reads. Jerome's set had been drawn with `--eyes sleepy`, so his
  neutral, happy, talk and worried faces all looked half-asleep and nothing seemed to change. Redrawn with
  `tools/draw_face.py jerome --eyes round --eye-size 1.15 --brows thick`, every line came alive. Leads get round or
  anime eyes; keep `sleepy` for a character whose whole joke is being sleepy, never for a lead.
- Every named side character who is on screen for a line gets a drawn face set too (mom, dad, grandma, painter,
  crew), each in its own style. Never redraw a shared cast avatar for one video: copy the folder as
  `<video prefix>_<name>` (fix `"name"` in its avatar.json) and draw faces on the copy.
- 2-3 face changes in every beat, timed to words: `talk` while a character speaks to us, then the reaction (sus,
  smug, shock, teary...). Extras get faces too (`blank` for the walk-in-a-circle robots, `shock` when soup lands).
  Draft 02 used about 1 change a beat, mostly neutral/sad/smug.

**No empty shots.**
- About a shot a second (draft 02: about one every 1.6 s), and the extra shots are close inserts on what the line
  names: the paper, the ball on a stick, the alarm clock, the monster in the freezer, the comment counter.
- **A shot `on` a frame box aims near its top (about z + 0.8 x height), not its centre.** A box drawn round a small
  thing makes the camera look above it, at sky, ceiling or blank wall. Put the box's `pos` z low (desired aim point
  minus 0.8 x its height) or the insert will be empty. Most of draft 02's empty shots were this.
- Before sending, look at EVERY shot: `make_video.py review <name>` (whole video, 1 frame a second) and
  `--beats N` for any doubtful one. A blank wall, sky, solid colour or white frame means the camera missed or is
  inside something: read `segs/N/bake.json` `frames[i]["cam"]` (pos, target) and fix it. `check` passing is not
  enough; it cannot see these.
- Test the hardest beats alone first (`story_render.py ... --segs 14,17`) and fix them before the full render.
- An insert that won't frame after two tries: replace it with a clean shot of a face. A face beats an empty insert.

**Act the line, don't just place it.** The waking-up line became: asleep in a sunny room (side view from above his
chest), the alarm clock rings on the nightstand with a small shake, the wall clock shows it's late, he grins awake.
The dark secret became: he pulls the freezer door open (REACH/PULL poses, the door swings on its hinge), the monster
growls inside the real aisle, he turns and gives us a bored look, pushes it shut (sound on each contact). Draft 02
had a monster in a tight box with no supermarket around it.

**Small things that added up:** hand-built poses (STOP_HAND, SLUMP, REACH/PULL/PUSH, PHONE_EAR, TO_CAM: joint dicts
at the top of make_plan.py); 8 new specific sounds made with `tools/make_sfx.py` (clapper, alarm_ring,
freezer_open/shut, phone_buzz, splash, growl, crunch); a `post_fx.json` mood arc that make_plan.py writes from
timings.json (warm normal life, cold for the secret, the lake eye, the scream, the giant); dressing props per beat.

**Gotchas found on the way:**
- `lie` with yaw 0 = face up, head toward -y. The best sleeper shot is from above the chest looking at the head
  (a box at the head, `az` ~8, `height` ~8); a side view at bed height sees only the sheet's edge and hair.
- A centred prop (freezer_door) can swing on a hinge: move its centre round the hinge edge with each yaw key
  (`fdoor()` in the make_plan.py above). A swung-open leaf is still a BLOCK for cameras on that side.
- Frosted glass (freezer_door_frost) hides what's behind it completely, even with a light behind; use clear glass.
- Check avatars for real logos before casting them: `doctor_suit` is an astronaut with a real space agency's patch
  and a black visor (no face). Use `pw_scientist`, `doctor`, `pw_nurse` for lab staff.
- Read a set's .py header for its walls before placing wall props (buddy_bedroom: walls at x -12 / 12, back y -9;
  a prop "on the wall" at x 7.8 floats in the room).

### Framing, logic and voice patches: lessons from notes rounds (2026-12-14, monster_game_part2)
Picture quality was already at the bar; the notes were about how shots were framed and whether the story's logic
held. These apply to every video.

**Script logic.** Run the "Logic pass" in the town-story-scripts skill (section 9) before showing a script and
again before re-recording any line: real rules only, the hero never does the losing move, the win comes from
rules already stated, follow-ups stand alone, the ending pauses and the last line is slow.

**Framing.**
- **A face shot shows the whole face** (brows, eyes, mouth, a little of the body), for people and creatures alike.
  A crop on one feature (only teeth, only eyes) reads as "awkwardly zoomed". Size the frame box to the whole head.
- **Text shows in full.** Any sign, board, list, screen or label is framed at its full width with every letter in
  view: make the frame box about 1.2 x the text's width and check the edges in a test frame.
- **A line that names an image shows that image literally** ("I could see myself in its eyes" = a tiny copy of
  the character, made with `shrink` and `raised`, standing in each eye). If it can't be shown, change the line.
- **A physical action is shot where it happens** ("nailed into the ground": the nail visibly enters the ground,
  shot low; effects like dust sit beside the action, never on top of it).
- **Measure, don't compute, where parts of a posed rig or prop are.** Rotations stack in ways hand math gets
  wrong. A short Blender script that builds the thing, sets its pivots' `rotation_euler` and prints each mesh's
  world bounding box gives exact positions in one run.

**Voice patches without re-recording everything.**
- Re-record only from the first changed line (about 3 takes; keep the one whose words match the script exactly by
  faster-whisper). Splice at the quietest 10 ms between words with 12 ms fades and matched loudness, then run
  `voice` WITHOUT `--redo`. A line changed back to an earlier wording: cut it from the earlier recording (keep
  every raw voice file as a dated backup) so it matches the original read.
- Word-index `--pauses` shift whenever words are added or removed: recompute them from script.txt every time.
- Any voice change re-times every later beat, so most of the video redraws (about 15 min for ~2 min at
  720x1280). Tell the user up front.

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

### Gotchas: monsters, stages and signs (2026-12)
- Floating `"signs"` start with `"show"`, not `"at"`: a sign with `"at"` is on screen from the first frame.
- Someone standing on a stage, a bleacher row or a bench needs `"raised": {"name": height}` in the beat; without it
  they stand inside the stage. A smaller person (a little cousin) is `{"do": "shrink", "to": 0.72, "dur": 0.01, "quiet": true}`.
- Two people facing each other: the one on the +x side gets a POSITIVE yaw (yaw 60 faces toward -x and the camera).
  Facing direction for yaw a is (-sin a, cos a); a shot with `az` equal to someone's yaw sees their face.
- In a vertical frame, a wide flat thing (a sign, a paper) needs a frame box about as tall as the thing is wide, or
  its sides get cut: frame the whole paper, not one strip of it.
- With the camera at az 0 (on the +y side), +x is on the LEFT of the screen.

### Gotchas: cameras, pictures, darkness and faces (2026-12)
- **Where did the camera go?** Each rendered segment's `segs/N/bake.json` has `frames[0]["cam"]` (`pos`, `target`,
  `fov`). A blank, foggy or wall-filled shot is usually a camera inside a building: read its `pos` and compare it
  with the set's open areas.
- **Framing something tall with a big box** (a crowd and a tower top, a flyer high over a street) puts the camera
  far back, often inside the buildings behind. Instead frame a SMALL box near where you want to look and set the
  angle and lens on the shot: `"el": -36` (negative = camera below, looking up) and `"fov": 75`. The distance is
  about 1.9 x the box height at fov 75, so a 14-stud-tall box puts the camera ~27 studs away along `az` and `el`.
  Behind a crowd looking up at someone on a tower: box between them, `el` -36, `fov` 75, crowd in the bottom third.
- **Sets filmed through a window** (`house_window`): a big prop (a 6-stud TV) makes the camera back out through
  the window. Scale the prop down (`"scale": 0.7`, more natural anyway) and give the shot `"fov": 80`.
- **A 16:9 screen in a 9:16 frame:** `medium` on a box a little wider than the screen shows nearly all of it;
  pictures meant to read on a TV should be built for it (big text, a lower-third bar). A "news report" reads as news
  only with the TV chrome: LIVE tag, channel logo, a red BREAKING NEWS bar with a headline, a ticker (composite it
  with PIL from portrait renders; keep the script next to the clip so it can be re-made).
- **Pictures on props showed mirrored** before 2026-12-10 (`sets.image_panel` UVs). Re-render anything older that
  shows text on a screen.
- **Blackouts and power cuts:** a lights-off look needs fill so shapes still read on a phone: add
  `"ambient": {"color": "#8a9cc8", "strength": 0.55}` to the look dict. "...and the room went dark" needs the dark
  look ON those words: split the line into two beats and give the second a darker look (`"lights": 0.1`,
  `"exposure": -0.6`, low ambient).
- **`raised` is positive:** `{"kid": 50}` = standing 50 studs up (a tower platform). A negative number sinks them
  underground and every shot of them is grey fog.
- **Flyers hover over open ground.** A flyer placed over a set's building block shows half his body inside a wall
  on most angles: read the set's no-go zones (its STORY_PIPELINE row) and put him over the street.
- **Someone climbing stairs:** `run` along one flight while `fly` rises to the top step over the same time
  (`"ease": "linear", "quiet": true`), and shoot the whole flight from a fixed camera (a `frames` box round the flight).
  A `follow` camera on a climber slides into nearby buildings.
- **Dropping something:** a library prop with a `"path"` from the hand (`[t, x, y, yaw, z, pitch]`, z ~3) to the floor
  in 0.3 s, `show` on the word, `hide` as it lands, a broken-pieces prop shown at the same moment, and a crash sfx.
- **Characters with only smiling faces of their own** (a "perfect hero") borrow every other expression from the
  shared set, in a different style, so their angry or scared moments look wrong. Draw just the missing ones in a
  matching style and look at the sheet first: `python tools/draw_face.py <name> --eyes dot --brows thick --only
  furious,angry,shock,terror,evil,sus --out <tmp> --sheet <tmp>/sheet.png`, then copy them into
  `assets/avatars_classic/<name>/faces/`.
- **Checker blind spots seen again:** a camera behind a stage curtain, a glow bubble filling a close-up (keep a
  glow on a person at radius ~0.8-1.2), a camera inside a far building. Only the contact sheets show these.

### Gotchas: acting out lines, throws and chase shots (2026-12, throwing_food)
- **`check` passing is not "the line is acted out".** It checks that named THINGS are on screen, not that the ACTION
  happens. Before staging, write a shot list with one row per line: what moves, from where to where, and the shot
  that sees it start and end. "A lion walks up to the door" = the lion walking the path, the person at the door
  watching it arrive, and their reaction, not a lion standing near a door. The user rejected a whole draft for this.
- **Anything that travels gets a chase or a start/end pair.** A fixed camera turns a thrown food into a dot that
  leaves the frame. Use a `track` shot (`{"at": t, "track": "prop:<name>" | "creature:<id>", "size": "wide", "az": 0,
  "world_az": true, "follow": 0.35}`; creatures need `"box": [w, d, h]` or the camera sits on them).
- **A throw is three cuts:** thrower medium (wind-up) -> `track` on the food in the air -> a frame box at the landing
  with whoever catches it. One wide shot of the whole arc reads cheap.
- **Chase cameras crash into scenery** and `check` does not see it: hills, poles, the ground at a landing, clouds.
  Make arcs higher and longer than the terrain, chase at `"height": "high"`, and cut away before the thing lands
  (to the landing box or a reaction). Test-render every chase shot (`--segs`) and look for empty or wall-filled frames.
- **A set used in many beats needs depth.** Brief a set helper for a crowd behind the hero, landmarks near/mid/far
  and something on the skyline; a flat field with a few props looked cheap in every one of ~25 beats.
- **Walk starts:** a creature's walk must start in open ground: read the set's no-go zones (a T-Rex started inside
  a wall). Furniture sets (kitchen tables) block low cameras: move the person clear of the table.

## 4. Extending the engine (the pattern that worked)

| to add | where |
|---|---|
| smoother, livelier movement | on by itself in new videos (STORY_PIPELINE "Fluid motion"); timing and life in `core/fluid.py`, bending limbs in `blender/fluid_limbs.py` |
| a creature (cat, dog, bugs) | `render/creatures.py`: a `def`, the `STYLES` list, the `build()` branch. Use in a beat: `"turkeys": [{"id","style":"cat:sit","at":[x,y,yaw],"walk":[["w3",x,y]],"speed","show","hide","petted_by":["leo"]}]` |
| an animal that acts (faces, head turns, meows) | the `kitty` creature (STORY_PIPELINE "Acting cats"); another animal: copy its rig pattern (pivots + face groups in `creatures.py`, keys in `plan_story._kitty_rig`, animation in `sets.update_rigs`) |
| a monster or any creature with joints | name its pivots `rig_<joint>` in `creatures.py`; `sets._update_joint_rigs` poses them, friendly keys go in a `plan_story._<name>_rig` (copy `_grinner_rig`; STORY_PIPELINE "Monsters") |
| a prop | `render/proplib.py` builder + its name in the `BUILDERS` list + a size in `core/propinfo.py` |
| an animal (no rig needed) | `render/zoo.py`: a builder + its name in `STYLES` (creatures.build calls it). New files only: safe while another session edits creatures.py |
| a themed prop family | its own `render/<name>lib.py` + `core/<name>info.py` (copy `xmaslib`), then add the name to the two `for _lib in (...)` loops at the end of `render/proplib.py` and in `core/propinfo.py` |
| a food / small prop family | `render/foodlib.py` (`BUILDERS`) + `core/foodinfo.py` (`PROPS` sizes, `hand=True`); merged into proplib/propinfo on import |
| an effect without touching sets.py | `render/fx_more.py`: `fx_<kind>(e, f0, fps, rng)` + its name in `FX` (merged into `POWER_FX`) |
| a word that needs evidence | `core/picture_words.json` (`creature:cat`, `prop:teddy`, `verb:pet`, `held:x`) |
| a prop that rides with a creature | `{"prop": "...", "carried_by": "<creature id>", "off": [right, forward, up]}` |
| effects in a beat | `"fx": [{"kind": "flash"/"dust"/"sparkle"/"impact", "at": "w9", ...}]` and `"sfx": [["boom","w9",0.9]]` |
| a verb | `tools/plan_story.py` (see `pet`) |
| a repeated arm motion (clap, cook, stir) | a `kind` in `moves/act.py` `loop()`: base `pose()` + `_wave_layer` (see `clap`, `flip`); used as `{"do":"loop","kind":..}` |
| a progressive facial change (a smile that spreads) | numbered expressions in `tools/draw_face.py` `E` (`spread1..3`), swapped by timed `face` verbs |
| a synth sound | `audio_tools/mix.py` `SFX` dict (`purr`, `boom`); real samples go in `assets/sfx/<name>_0.wav` |
| a real-sounding effect (animal, voice-like) | `python tools/make_sfx.py "a single short cute cat meow, close up, no background" --name meow --n 6 --dur 1.0` (ElevenLabs credits), measure each take (one burst? a pitch glide?), keep the good ones as `<name>_0..k.wav`; the mixer picks one at random each time |
| a set | `render/setlib/<name>.py` + `.json` (see `classroom`; outdoor city: `rail_yard` / `city_park`, built from the shared pieces listed in STORY_PIPELINE 0d). Check it with `settest.py` (render the 3rd frame of each 4-frame angle) |
| an invisible framing box | beat `"frames": [{"name","pos","size"}]`, shoot it with `{"on": "prop:<name>"}` |
| a character's own expression | `python tools/get_face.py <decal id> --for <name> --as <expr>` -> `assets/avatars_classic/<name>/faces/` (CHARACTERS.md "Faces") |
| a shop item (hair, shirt, face) | `python tools/shop_search.py "<words>" --kind hair --out grid.jpg`, look at the grid, use the id |
| a glowing power effect | beat `"fx"` kinds `streaks` `ring` `arcs` `bubble` `sparks` (any colour; STORY_PIPELINE "Quality kit"). A new kind: an `fx_<kind>(e, f0, fps, rng)` in `render/sets.py` + its name in `POWER_FX` + its line in the module docstring + `fxtest.py` |
| something to sit on | a prop with `seat=` in `core/propinfo.py` PROPS (see `chair`); `"sit"` finds it by the beat prop's `name` |
| rows of seated people | beat `"audience"` (STORY_PIPELINE "Audiences") |
| words on a sign / billboard / TV / headstone | a prop with a `LABELS` line in `render/proplib.py`, then `"text"` on the beat prop |
| a very loud sound you can see | `loud_meows` on a kitty, or any beat: `soundwave` fx + shot `"shake"` + a loud sfx (STORY_PIPELINE "Loud sounds") |
| a power / screen effect | an `fx_<kind>` function in `render/sets.py`, added to `POWER_FX`, plus a row in STORY_PIPELINE's effects table |
| a village / old-town street (any story) | `cobble_lane` or build one from `S.cottage`, `S.cobble_mat`, `S.string_lights` (STORY_PIPELINE 0d) |
| options a set reads per beat (a clock time, a moon) | look keys: beat `"look": {"base": "day", "clock": "7:01"}`; read them with `lk.get(...)` in the set |
| a new time of day | a `LOOKS[...]` entry in `render/sets.py` (`night_sky` recolours the night sky) |
| a word the check doesn't know a set covers | add `set:<name>` to its entry in `core/picture_words.json` |
| a ghost / spirit | plan `"ghosts": {"<actor>": "#colour"}` + verb `glow` (STORY_PIPELINE "Quality kit") |
| a colour/lighting change for every video | `LOOK_DEFAULTS` in `render/sets.py`; one set only: its entry in `LOOKS` |
| a picture on a screen, poster, box or billboard | `"image"` on a beat prop listed in `render/proplib.py` SCREENS (add a SCREENS line for a new prop); portraits for it: `bounce/scenes/portrait.py` (STORY_PIPELINE "Pictures on a prop") |
| flashing lights on a prop (sirens, alarms) | `k.box(..., blink=(phase, hz))` in the builder; `sets._blink_parts` animates them |
| a wider lens or a camera looking up / down | shot keys `"fov"` and `"el"` (STORY_PIPELINE "Lens and angle on a shot") |

An explosion is: a white `flash`, a `fireball` prop whose path scale grows, `ember` props on arcs, `dust`, an
`impact` ring and a `boom`. A pet is: stand ~2 studs from the cat, both facing each other (`petted_by` lets the
checker allow the touch).

### Gotchas: closed rooms, stairs and sleepers (2026-12)

- **Shot `height` is an absolute camera height in studs** (`chest` = 2.5), not "above the subject". On a steep
  staircase (rise 0.55 per stud) a chest-height camera is inside the steps for most of the run: frame a spot
  with `{"x","y","z","yaw"}` and give a number above the steps there (surface z + 3..4), cut to a normal `medium`
  only when the runner reaches the bottom. A runner coming DOWN toward the lens reads best; start him already in
  frame (an empty first second of steps reads as a blank shot).
- **Closed rooms and corridors:** `az` swings the camera sideways, out through the wall. Clamp it per set in your
  `make_plan.py` (bedroom +-10, hall/stairs +-4). A positive `az` in the bedroom is outside the left wall.
- **A sleeper placed at the bed is inside it.** Place them standing at the bed spot and let `sleep` lay them down
  (no `"already"`), then shoot them from a spot just above the pillow.
- **Hand-picked shots beat generated ones.** An auto-cut generator with random angles produced BACK flags and
  blocked frames; one explicit wide + one explicit medium per beat (faces toward the lens) cost less to fix.
- **Held pan/tool + loop:** `hold` with `"arm":"down"` so it doesn't force the classic pose, then let the `loop`
  set the arm; a long tool dips to the floor if the arm swings below horizontal.
- **Moving a count of beats** (splitting one into two) shifts every index: reference hand-picked shots by the
  beat's text (`idx("some words")`) not by number.

- **A sleeper under covers** (angry_words, 2026-12-15): the `quilt` prop over a `lie`. family_upstairs bed: sleeper at
  (15.5, -12.3, z 2.62), quilt at (15.5, -8.95, 2.15), face frame (15.5, -13.3, 2.0; 2.5 x 1.8 x 1.7), shot `el` 50.
  0.3 higher and the legs poke through; 0.2 lower and the quilt hides the mouth.
- **Touching a wall or door beside you:** face the camera and raise the near arm (`rarm.raise` 84 = out to +x, screen
  left). Facing the wall shows hair, and a forward `rarm.swing` puts the fist over the face.
- **Writing on something:** stand just past the LAST letter, so neither hand nor body hides the word.
- **Cups:** a held `mug` tips when the arm hangs; `coffee_cup` stays upright in a hanging or walking arm (and tips when
  the arm is raised forward).
- **An unlit lamp is dim, not black:** fx `lights` keeps 5% glow (`"floor"`); `"fade_to": "#hex"` melts a glow star
  into the ceiling colour.
- **Dark rooms need a light on the faces:** a soft moon fill from the camera's end plus ambient ~0.78. The room still
  reads as night; below ~0.6 a dark-haired face disappears in medium shots, so end sad beats on a close.
- **Angry means brows AND eyelids down to the nose.** Use `rage` for shouting, `gritted` for "it's fine".

## 5. Gotchas

- **Check a catalogue model before using it** (`bounce/tools/model_preview.py out.png <id>`): `park_bench` renders as a dark
  block. If a shared builder in `render/sets.py` already makes the thing, it is usually better.

- **Hair items named "... Head"** are whole heads with a painted face, so expressions can never change. Use
  hair-only items. Hair that covers the eyes: `tools/lift_hair.py`.
- **Test renders with several faces or characters**: hold each for 4 frames and render the 3rd. A one-frame cut
  between them comes out motion-blurred.
- Never write a scratch result over the only copy of a comparison picture: keep test renders in their own folder.

- Use the project's **Python 3.12 venv** (`.venv/bin/python`). Python 3.14 has no `pocketsphinx` build, and a
  from-source build is killed by macOS: install `pocketsphinx==5.0.4` as a binary wheel.
- The free Microsoft voice sometimes refuses the first request: just retry.
- **Times before a beat are clamped to 0**, so `"at": -1.5` still shows the whole sit-down or fall. To open a beat
  with someone already in place, use `"seated": true` (sit) or `"already": true` (lie / sleep).
- **Someone flying or resized when the beat opens**: use `fly` / `shrink` with `"dur": 0.01, "at": 0` (plus
  `"quiet": true` on shrink). Those now apply from frame 1. Before, the camera framed frame 1 with the person still
  on the ground, and every shot of a flyer failed EDGE whatever its size.
- **A flyer drifting out of a still camera** fails EDGE: add `"follow": true` and use `"size": "wide"`.
- **Facing**: yaw 0 faces +y (toward the default camera). Two people fighting in the air look best turned ~40 deg
  toward the camera (`[-x, y, 40]` and `[+x, y, -40]`), not side-on.
- **Lying close-ups**: a shot's `az` is relative to the body. For a face shot of someone lying with `"yaw": 90`,
  use `"az": 180` and `"height": "high"`, or the camera sits at their feet.
- **A long single-word set name ending in `_night` silently becomes another set.** Test every new set with
  settest and check that it actually appears.
- **Test a set's cameras from the open side**: settest `AT=x,y,0`. With yaw 180 the test cameras end up inside the
  back wall.
- **A name that is also a picture word** ("Noodle" -> pool noodle, "home" -> a house set) makes `check` demand that
  thing. Add the `not_shown` waiver once in the `beat()` helper of make_plan.py, keyed on the word, with a reason.
- **Something very high in a narrow street** (a cat on the highest roof): most angles put the camera in a house
  across the street. Shoot it from the street's open end, low (`"height": "ground"`, `"wide"`), looking up at a box
  round the roof top, so it stands against the sky; test angles side by side first. For close-ups up there give a
  numeric `height` near the subject's z.
- **Match a reference's camera, not just its set.** "wide" (0.25) looks tiny on a phone; most reference shots sit
  at medium (0.52) or a number between (0.35-0.45). A numeric `"height"` (studs) fixes the lens height when
  `chest` is too low and `high` too steep.
- **Never use a broad `sed` on a generator file.** Use a small Python script that replaces an exact string and
  prints what it could not apply, and keep edits inside one beat's block.
- A tall black box near the camera in a park shot is a set bin: change the angle or move the action, don't assume.
- Keep real brand names out of scripts (use a nickname). Keep third-party audio you don't have rights to out of the
  repo (`assets/sfx/huss_*.wav` is ignored).
- The user's finished videos and drafts live **outside** the repo in `projects/Videos/<name>/drafts/` (numbered:
  `<name>_draft_01_preview.mp4`, `..._02_...`) with a copy of the script and plan for each draft.

- The `cover` pose (arms across the chest) hides the face in medium and close shots. For someone hiding or scared, use a
  `terror`/`worried` face with a `look` turn instead, and show *what they hide from* (a searchlight `beam` sweeping
  closer, the hunter flying past).
- A see-through-looking set window may be a solid glowing panel (home_dark's are): light placed outside it never
  shows. Check before staging "a glow outside the window".
- All-white clothes on a white chair in a cold lab read as "the colour is missing". Give a test subject a coloured suit
  (tools/make_outfit.py).
- "A kid with a villain's power" must show the kid USING it (beam out of the hand, lightning around them, things
  breaking), not just being hit by it.
- A row of buildings close to the stage (shacks across a lane) traps the camera inside a wall on wide or reverse
  shots. Build each building as its own `Batch` and pass it to `S.occluder(batch.build())`: it hides itself on the
  shots where it would block (shack_district does this).
- `check` PICTURE wants a *prop* named like the word ("bus", "map"): `frames` boxes and set dressing don't count.
  A small library prop with text works as a label (`{"prop": "notice_board", "name": "bus", "scale": 0.35, "text":
  "SCHOOL BUS"}`), or have a character `hold` the thing (`map_paper`).
- A standing crowd = named extras placed in rows (cast them from the bundled kids). Leave the spot in front of a hero
  empty, and don't `turn` a crowd member just before a shot of them: the shot's `az` is measured from where they
  faced at the start of the beat, so the camera ends up behind them.
- Two actors side by side in a small space (kids in a cart) get pushed apart and flagged as overlapping: use one.
- **A hit with force** (someone blasted away): put the blow ON the word that says it ("blasted"), not a word
  earlier, and launch within 0.05 s. Wind-up before (a face, `hips`), the blow pose (`hold_forward` + `scream`),
  then `launch` with `splash`. On the blast: `flash` (peak 0.35), a ring at the mouth and a bigger one at the feet,
  `streaks`, `dust`, the shot `kick` + 0.45 s `shake`; follow the flyer (`follow`, size medium, they get TINY in
  wide). Cut to the landing spot just before they land and shake again. Layer two sounds (a big variant + `blast`).
- **Listen with your eyes before reusing a sound:** plot a sound file's loudness (numpy, 50 ms steps). A
  user's sound can hold several takes in a row (`huss_0.wav` is "huss, huss, huss"): cut ONE out before making
  variants, or a "single loud huss" plays three times.
- **Audio "cuts out" mid-word = a pause landed inside speech.** `--pauses i:sec` used to drop silence right
  after the aligner's end time for word i, and the aligner can be a word off (worst near spliced takes). vo_prep
  now moves each pause to the nearest real gap. When splicing a re-recorded line, check its end is silent first
  (plot loudness): a take that runs into the next line gets chopped mid-word. Print the 50 ms loudness strip
  around every join before rendering.
- **Re-recording one line (a new tone, a changed word)** keeps the rest of the read identical: record the WHOLE
  sentence with its cue (`[whispers] Max.`) so the tone fits, find the old line's word times with faster-whisper
  (load audio with soundfile and pass the array: its own file loader can fail; it writes numbers as digits, "12"),
  cut both at the quietest 10 ms between words, 12 ms fades, match the loudness (RMS) of the line it replaces, write
  `vo_raw.mp3`, then run `voice` WITHOUT `--redo`. Update script.txt, voice_script.txt and the plan text together.
- **Count the word index twice** when an effect must land on a word: "...but it came out as HUSS!" has HUSS at
  w13, not w12. Print `text.split()` with numbers. A sound one word early plays on top of the narrator.
- **Sound variants from one sound:** pitch, layer and echo the user's sound into `<name>_big_0.wav`, `_tiny_`,
  `_duo_` (two copies 35 ms apart = "in stereo"), `_whisper_` (high-pass, quiet) with ffmpeg/numpy, then use each
  where the line asks (quiet hero = tiny, big rival = big). The mixer finds `assets/sfx/<name>_N.wav` by name.
- **Sign words sit in the middle of their board.** `sets_school.text` centres text on its point (align_y CENTER), so a
  label's z in `LABELS` is the board's centre z, not its bottom. Floating signs used to push the text down 0.45 x size
  and every sign read low (fixed 2026-12-13; slip, name_card and clapper labels re-centred too). After adding a prop
  with words, check its LABELS z against the board box's centre.
- Floating `signs` always face +y. In a shot from the -y side (the camera on a stage looking at the crowd, or at
  someone who faces -y) you see the sign's blank back as a coloured board: leave the sign out there.
- **Seated people and poses:** leave `torso.pitch` out of any `pose` dict while someone sits. It straightens the hips
  and they pop up to standing on the chair. Move arms and head only.
- **Showing what is on a held tablet or phone:** put the camera where the eyes are, just in front of the face (seated:
  about 0.75 in front of the body's y, z 5, fov 80), looking down at the screen. Over the shoulder, hair hides it.
- **A very long move (screen pull-out, street walk-in) earns its length** only if something new appears every second:
  new pictures on the screens, a person entering, the next object popping in. Otherwise cut.
