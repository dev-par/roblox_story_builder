# Story pipeline: script to finished "In this world" Short (bounce engine)

This is the template every new video follows. The smallest complete example is `examples/demo/` (script.txt +
plan.json); `python make_video.py demo` renders it. The steps are:

1. Script.
2. Voice + timings.
3. `story.py` (segments).
4. Preview.
5. Fix.
6. Final.
7. Post.

## 0. What every video needs (fixed decisions)

| area | rule |
|---|---|
| animation | Smooth fluid motion: `### Fluid motion` below. (STYLE.md, ENGINE.md and BOUNCE_ANIMATION_GUIDE.md describe the older snappy style; only for engine work.) |
| cuts | A cut or camera change at least every 3 s. Hard cuts. A whoosh only when the place changes. |
| scenes | **Every line happens in the place the script names.** School → hallway with lockers and kids. Walking to school → sidewalk with the school behind and a bus passing. Cafeteria → counter, trays, lunch lady. "In the mirror" → bedroom with a real mirror. |
| fullness | Backgrounds are never empty. Extras walk the lanes and stand in groups (moves/crowd.py), set dressing fills every angle. Skip extras only where it makes no sense (alone in a bedroom, at night). |
| captions | ONE word at a time, lowercase. Fredoka Bold, white, thick black outline, soft shadow, pop-in. Cap height 34/540 of the width, baseline 61 % down. No speech bubbles. |
| colour | Vivid but not crunchy: `tools/grade.py` preset `vivid` (v2: slightly brighter, less contrast/saturation than v1). Applied to every frame in post. |
| music | Instrumental only: no sung words. Check a downloaded track with faster-whisper and cut around any vocals. Bed 21 dB under the voice, ducked under speech. |
| sound | Foley on everything visible: footsteps per surface, body falls, cloth, landings. Story accents (sparkle, ding, boing) on the beats. Quality samples only (assets/sfx). **No ambience beds** (street/hallway/park noise reads as hiss): `story_render.py` leaves them out unless `--ambience` is passed. |
| voice | `python make_video.py voice <name>` makes it from script.txt with the voice in settings.json (free Microsoft voice by default; Kokoro offline; ElevenLabs with a key). A recording at `audio/vo_raw.mp3` always wins. |

## 0b. The hook: motion from frame 1 (rule 2026-11-18)

The first 1-2 s must show the rule happening AND be full of motion: the first frames are what stops the swipe.
- The line's action is visible in the first frames, not after a setup (no standing, no slow push-in on a still person).
- Something big and fast happens immediately, and it is **this story's own action** (rule 2026-11-19):
  - Design the hook from the premise. Ask: what is the most eye-catching moment of THIS rule firing? Show that.
    "Every photo makes you fall 10 feet" -> a flash goes off and the kid drops out of frame mid-pose.
    "Followers follow you" -> a flood of kids pours around a corner behind one boy.
  - It does NOT have to be someone running at or past the camera. That is one option among many and must not
    become the default. Don't repeat the previous video's hook action.
  - Other kinds of action: a fall or launch, a transformation at its peak, a crowd surging, an object crashing in,
    a reaction chain (one thing knocks over the next), a sudden reveal, a slam, a collision, a counter exploding.
    Start mid-action at its peak.
  - The test: with the sound off, does the first second make someone stop scrolling, AND hint at the rule?
- Use the strongest camera energy here: a low wide with the action crossing frame, a `kick`/`punch` on the impact,
  a whip or fast follow. One cut inside the first 1.5 s is fine; three static shots are not.
- Sound lands with it from frame 1 (whoosh, impact, sparkle on the rule), on top of the first spoken words.
- Check: export frames 1-12 of the hook segment as a strip. If any of the first 6 frames looks like a still photo,
  restage the hook.

## 0c. Viral hooks: how to design the first 2 seconds

The hook is the most important part of the video. It must stop the swipe in the first frames.

1. **Show the rule's payoff, not its setup.** Start at the most visual moment of the premise, the one that makes
   a viewer think "wait, what?". For example, if the rule were "you earn a coin per step": a kid sprints with
   coins spraying out behind him. (Example only; don't reuse.) **Every video gets its own hook action, invented
   from its premise. Never default to "character runs into or past the camera"; vary it from video to video.**
2. **Motion fills the frame within 6 frames.** Whatever action fits this premise: a fall, a launch, a crowd
   surge, a transformation in progress, a crash, a chain reaction, a reveal. Plus a camera hit on the peak (kick
   or punch).
3. **Close and tight.** Medium or close framing, a low or wide angle with depth, the subject big in frame. No
   establishing wides.
4. **Sound on frame 1.** A whoosh, impact or sparkle under the first spoken words.
5. **It connects instantly.** The action IS the rule from the first sentence, so the narration and the picture
   say the same thing within 1 s.
6. **Fast.** At least two cuts or one continuous fast move in the first 2.5 s. Nothing holds still.

In plan.json, the first beat starts its main action at "w0", in frame and close to the camera. `make_video.py check`
passes the hook if, in the first second, a person moves 2.5+ studs from where they started (run, fall, launch,
crowd surge), a moving prop with a `path` travels 2.5+ studs (crash, thrown object, vehicle), or a body changes
size (girth 0.3+). Otherwise it fails the hook and prints what it measured.

## 0d. Making and keeping new sets

When no set in `core/setinfo.py` or `render/setlib/*.json` fits the line's place, build one:

1. Create `render/setlib/<name>.py` with `build(rng, lk)`. Use the helpers from `sets.py` and `sets_school.py`:
   - `Batch` boxes;
   - `grass_mat` / `concrete_mat` / `asphalt_mat` and `checker_mat`;
   - `text`, `place(model_id, ..., occ=True)` for free-standing props;
   - `cutaway(...)` for indoor walls;
   - `school_bus`.
   Model `render/setlib/north_pole.py` on these. Actors stand around the origin and the camera comes from +y: keep
   that side clear.
2. Write `render/setlib/<name>.json` with use, look, surface, stage, lanes and spots (copy `north_pole.json`).
3. Check every catalogue model with `tools/model_preview.py` before using it, since many are broken.
4. Run `SET=<name> python bounce/run.py bounce/scenes/settest.py --fps 24 --sheet-only --out <tmp>`. Render frames
   3, 7, 11, 15, 19 and 23: six angles, each held for 4 frames, because a one-frame cut blurs. Check them for a full
   background, no camera inside props, and no empty sky or void, including the reverse angle toward +y. Add `LOOK=day`
   or `LOOK=night` to check other looks.
5. Keep it. It is now in the catalogue for every future video.

Saved sets: `north_pole` (Santa's Workshop, snow, tree, sleigh, reindeer); `rail_yard` and `city_park` (see
"Quality kit").

Shared pieces for new sets, all in `render/sets.py`:

| piece | what it makes |
|---|---|
| `S.city_skyline(rng, night, tall_side=-1)` | a ring of towers with windows. Lit at night; glass in varied stone tones by day. |
| `S.tower_block(x, y, w, d, h, yaw, night)` | one tall concrete tower with corner columns, window rows and a roof crown |
| `S.leafy_tree(B, x, y, s, rng, leaves, trunk)` | a full round park tree, about 12 studs at s 1, made of lumpy leaf clumps |
| `B.blob(center, r, material, rng)` | a lumpy ball, for bushes, rocks and leaf clumps |
| `S.park_bench(B, x, y, yaw, wood, iron)` | a slatted bench with its seat at z 1.6 |
| `S.cobble_mat(name, colors, scale)` | rounded cobblestones, one random muted colour per stone, dark gaps, domed bump (ground planes) |
| `S.cottage(B, x, y, yaw, w, d, h, rng, wall, roof, trim, glass, door, ...)` | a storybook village house: plinth, corner stones, pitched roof, arched door, shuttered windows with flower boxes, optional chimney and wall lantern; (x, y) is the middle of its front wall; returns the ridge height |
| `S.string_lights(B, a, b, rng, bulb, cord, flags)` | a sagging cord of glowing bulbs with bunting pennants between two points |
| `S.clock_face(pos, r, "7:01", yaw)` | an upright round clock showing that time (tower clocks; `lit` glows at night) |
| `S.moon(pos, r)` | a big full moon disc with craters and a halo, facing the origin |
| `S.lit_look(lk)` | True for dusk/twilight/night looks: switch windows and lanterns on |

The **bleak look** (poor, grey, overcast; put it in each beat's `look`):
`{"base": "day", "sat": 0.62, "contrast": 0.03, "exposure": -0.1, "sky": [[0.0, "#b9bcbd"], [0.25, "#9a9fa3"],
[1.0, "#6f767c"]], "clouds": [[0.4, "#8d9296"], [0.8, "#c2c5c6"]], "haze": {"color": "#a3a7a8", "start": 30.0,
"scale": 110.0, "max": 0.75}, "sun": {"energy": 1.3, "elev": 60.0, "az": -30.0, "color": "#e6e9ec", "angle": 12.0},
"ambient": {"color": "#aeb4ba", "strength": 0.95}}`.

Shared looks: `city_night` for any outdoor night in a city; `sepia` for an old daytime memory (washed brown-gold film).

**Don't use these catalogue models:**
- `park_bench` (model 14874085291) renders as a dark block. It is still in the old `park` and `school_front` sets.
- The free "leafy tree" models tested 2026-12-08 were all worse than `leafy_tree`.

## 0e. Characters

`python make_video.py cast` lists every character (picture: `assets/cast_lineup.jpg`). 33 come bundled, in real
catalogue clothing:
- **Kids:** red (Leo), mia, jax, nora, theo, zoe, ben, kai, lily, remy, tess, skye, rosa, milo, ivy, dex.
- **Adults:** mom, dad, dad_rain, teacher, principal, lunchlady, mayor, grandma, doctor, doctor_suit, fogg, gary,
  pizza_guy.
- **Christmas:** santa, mrsclaus, and the elves pip and holly.

To add a character: `python new_character.py` (see CHARACTERS.md).

**Give every story its own leads, and give them their own faces.**
- Reusing the same people with the same surprised face in every video was the biggest quality gap against the
  reference videos.
- Build new leads per video from shop items (`tools/shop_search.py`).
- Give each lead an expression set in their own drawing style (`tools/get_face.py ... --for <name> --as <expr>`).
  Those faces live in `assets/avatars_classic/<name>/faces/` and override the shared ones for that character only.
- Vary the faces through each beat: neutral, then happy, angry, sad or shock as the line turns. Don't hold one face.
- CHARACTERS.md "Faces" has the full steps, the expression names and the close-up check.

## 1. Script

Use the `town-story-scripts` skill. In the script's beat table, name the **place** of every beat. The place
decides the set (section 3).

### Script from a reference video (rebuilds)

To remake an existing video, get its words with `tools/ref_transcript.py` (do not type them out by ear):

```
python tools/ref_transcript.py reference_videos/<name>.MP4 --out ../projects/my-videos/<name>_rebuild --sheet
```

- It combines two free, offline tools: **faster-whisper** hears every word with its start/end time, and
  **EasyOCR** reads the video's own on-screen captions, but only at the words the captions can improve (not in the
  dictionary, heard with low confidence, or swear words), 3 frames each. That keeps it to about 45 s for a 70 s
  video; reading every word took minutes. The caption spelling wins only for made-up words and names that read the
  same in 2+ frames, e.g. heard "hustling", caption "HUSSING". Ordinary words keep the speech spelling: caption
  reading is noisy (stylised fonts glue words and read "!" as "l"). A made-up word that sounds like a real one
  (heard "husks" for "husses") can slip through: skim the script against the sheet's captions.
- Rebuild ONE reference video at a time: transcript, then staging, drafts and final for that video, then the next.
- Out: `script.txt` (ready to voice), `words.tsv` (every word: time, heard, caption, kept, note), `changes.md` (what
  changed + "worth a check": bleeps and doubtful words; listen at those times), `reference_sheet.jpg` (60 frames).
- Read `changes.md`, fix what's left by hand, split `script.txt` into lines, then voice it (section 2). Bleeped
  swear words: keep them bleeped in the captions like the original.
- The word times in `words.tsv` give the original pacing: use them for beat lengths and where the cuts fall; the
  sheet shows what each moment looks like (place, who, action).
- Optional install (only for rebuilds; `setup_check.py` lists them): `pip install faster-whisper easyocr`. The first
  run downloads the speech model (~250 MB) and the reading models. If faster-whisper fails with
  `open() got an unexpected keyword argument 'metadata_errors'`, the tool already avoids it by passing the audio as
  an array (a PyAV version clash).

## 2. Voice and timings

```
python make_video.py voice <name> --target <seconds>
```

This makes `audio/vo_raw.*` (if there is none yet), tightens pauses, speeds the voice to the target length and force-aligns every word into `timings.json`.

- `--redo` makes the narration again (after changing the voice).
- **Match the reference narrator's pitch (2026-12):** it changes from video to video (three references measured
  170, 205 and 271 Hz). `python tools/voice_pitch.py <reference video> bounce/clips/<name>`
  measures both (median F0 of the voiced frames) and prints the voice.json to use. Put `voice.json` in the clip folder: `{"pitch": 9.3, "tape_pitch": 3.6}`. `pitch` = total
  semitones up; `tape_pitch` = how much of that also speeds the voice up (the tape effect; the rest keeps the
  tempo). Set tape_pitch so the length matches the reference. Each +1 semitone = +6 % Hz. `voice` (no `--redo`)
  re-applies it to the same recording; words are aligned on a tape-pitch copy because the recogniser loses a voice
  pitched that high.
- Clock times: write them as `7:01` in script.txt (the caption shows 7:01; the aligner hears "seven oh one") and spell
  them out in voice_script.txt ("seven oh one A.M.") so ElevenLabs doesn't say "seven point zero one". `--pauses "189:0.7"` adds silence after word 189.
- **The "In this town" narrator sound (2026-12):** ElevenLabs Adam on the Flash engine, played back faster like a
  tape so the pitch rises with the speed (what CapCut does with "keep pitch" off). settings.json `voice`:
  `"provider": "elevenlabs", "elevenlabs_voice": "pNInz6obpgDQGcFmaJgB", "elevenlabs_model": "eleven_multilingual_v2",
  "elevenlabs_stability": 0.3, "elevenlabs_similarity": 0.75, "elevenlabs_style": 0.7, "speed": 1.0, "pitch": 3,
  "tape": true` (or eleven_v3 with an acted voice_script.txt, below). The low stability and high style give the emphasis the real narrator has (the Flash engine reads
  flatter: about 2/3 of the pitch movement).
  `"tape": true` ignores `--target`, keeps the voice's own pauses (up to 1.2 s) and speeds it by 2^(pitch/12)
  (pitch 3 = 1.19x). Measured against a real video, this beat every other ElevenLabs voice we tried.
  Too long for the reference? `voice <name> --target 64 --fit` speeds the tape voice up a little more (pitch kept,
  at most 1.25x) to reach the target; pauses from `--pauses` come on top. ElevenLabs v3 ignores `--speed`, so use
  `--fit` instead of re-recording.
- **Acting, not reading (2026-12):** put `voice_script.txt` in the clip folder: the SAME words as script.txt, plus
  delivery cues for ElevenLabs v3 (`"elevenlabs_model": "eleven_v3", "elevenlabs_stability": 0.5`): `[whispers]`,
  `[shouting]`, `[nervous]`, `[sad]`, `[dramatic]`, `[mysterious]`, `[excited]`... at the start of a line, CAPITALS
  on the word to stress, `...` for a beat of silence. It is used only for ElevenLabs; captions and timings still come
  from script.txt. Check the words match (ignore cues, case, punctuation) before spending credits. Use stability 0.5
  ("Natural"); 0.0 ("Creative") improvises extra words. With acting the read gets ~10 % longer; `--pause 0.7` trims.
- **More emotion (2026-12-15, fourth_wall draft 02):** write one clear FEELING per line and let it change from line to line
  ([laughing] -> [mocking, amused] -> [in awe] -> [hurt, voice breaking] -> [menacing]), not "low" and "mysterious" everywhere.
  Record 3-4 takes at stability 0.5 and 0.0 and measure them (`projects/my-videos/fourth_wall_rebuild/voice_takes/record.py`,
  `measure.py`: wrong words, pitch movement, change between lines, long gaps). 0.0 gave the most feeling with no extra words on
  one script and a spoken "ha ha ha" on another, so always check the words. Keep the speed-up small (`--target` near the
  reference's own length; 1.03x here instead of 1.18x): squeezing flattens the acting.
- **Hold at the end:** a pause after the LAST word (`--pauses "...,<last word number>:2.0"`; numbers count from 0, so
  the last word of a 439-word script is 438) always goes after the whole voice (fixed 2026-12: it used to land in the
  gap before the last few words, splitting the final sentence). It leaves 2 s of silence, and
  the final shot keeps running over it: a creepy ending that lingers instead of cutting off.
- **Redo one line only:** record just that line (same voice and model) with the cues you want, cut the old line out
  of `audio/vo_raw.mp3` at a silence (find it with the aligner in audio_tools/narrate.py), join the new take in with
  ffmpeg, then run `voice` again WITHOUT `--redo`. Lines you liked stay exactly as they were.
- **Silencing the narrator under a sound:** an sfx `["vo_mute", "w12-0.03", 0.7]` (the third value is the
  length in seconds) mutes the voice there, so a sound effect can BE the word (one single loud "HUSS!" instead of
  the narrator and the effect on top of each other).
- **A long silent ending:** after the voice step, pad `audio/vo.wav` with silence (`ffmpeg -i vo.wav -af
  apad=pad_dur=1.4`) and add the same to timings.json `"duration"`; the last beat stretches and its last shot holds
  (give it a slow push, `"amount": 0.12`). Running `voice` again undoes this, so redo it afterwards.
- **No music:** settings.json `"music": "none"` leaves the music track silent (sound effects stay), for when the
  user adds their own music when posting. A clip's own `audio/music.*` still wins.

## 3. Staging: `plan.json` (automatic) or a hand-written `story.py`

The normal path is `plan.json`: per beat, give the line, the set, the marks and the actions. `bounce/tools/plan_story.py` turns it into segments, with automatic shots, extras, a bus and sound. Its docstring is the format reference. Hand-write `story.py` only for something the verbs can't do.

### Segments on sets

`SEGMENTS = [(name, t0, t1, set_name, builder), ...]`. Each segment is one place and one beat group (0.9-8 s),
built fresh: actors, moves, shots and extras. Times in builders are absolute video seconds; `L(t)` makes them local.

### Sets (render/sets.py + render/sets_school.py; metadata in core/setinfo.py)

| set | use it for | surface | ambience |
|---|---|---|---|
| `school_hall` | inside school, lockers, between classes, running, fire drill | tile | hallway murmur |
| `school_hall_night` | same hallway after hours (lights off, moonlight, exit signs) | tile | hallway murmur |
| `cafeteria` | lunch, lunch lady, food | tile | hallway murmur |
| `school_front` | walking to school, sidewalk, bus, outside the school, street | concrete | street |
| `driveway` | home: house, front yard, driveway, mornings, family | concrete/grass | suburb |
| `bedroom` | at home inside, mirror, getting ready, alone | wood/carpet | house |
| `park` | park, playground, weekend | grass/path | park |
| `baseplate` / `baseplate_night` | abstract Roblox world, rule explainers | grass | park / night |

- Coordinates are in studs. Actors stay near the origin, inside `setinfo.get(set)["stage"]`. The default camera sits
  on the +y side.
- In `school_front` the road and the school are behind the actors (−y). In `school_hall` the hallway runs along x,
  with lockers at y = ±7.7.
- Indoor sets cut away any wall the camera is behind, so every shot angle works inside.

### Sets and looks added 2026-12

Saved sets (render/setlib/, metadata next to each; the docstring at the top of each file gives the layout):

| set | use it for | look |
|---|---|---|
| `quiet_street` | a suburb street of porch houses: neighbours, porch talk, a fence row (fences at x 15 / 45), mailbox spots (8, 3) and (38, 3), and a whole town of roofs from the air. Look keys `"windows"`, `"sun_disc": true` (a big sun: with `"base": "dusk"` and a rising `rail` camera = a real sunrise) | day / dusk / city_night |
| `family_upstairs` | upstairs of a family house: hall with a ceiling light, the kid's room, the older brother's blue room. `"room": "guest"` erases the kid (same room, bare and white), `"lamp"`, `"time"` night / dawn / day, `"gap"` = light under the shut door, `"focus"` hall / kid / blue = which room the camera is in | night / room |
| `family_living` | living room with a sofa, TV, blue front door (`"door": "open"`) and a big empty rug for toys. A wide thing on the rug (the brick city): stand people in FRONT of it (y 7+), never behind | room |
| `attic_bedroom` | kid's attic bedroom at night, window over the city, hero poster, desk with a phone | room_night |
| `hospital_room` | hospital room + nursery corner (bed, bassinet, toys, bunting) | room |
| `party_yard` | birthday party on a driveway: house front, garage, HAPPY BIRTHDAY banner (env BANNER_TEXT), cake table, crate seat | day |
| `dream_bedroom` | small purple kid's bedroom at night (bed on the left wall, moon window) | dream |
| `dream_sky` | dark hilltop under stars with glowing constellation lines and a floating red cottage | night / dream |
| `city_rooftop` | a roof ledge high above a glittering night city; with a high camera on a frames box over the city it is an aerial | city_night |
| `dusk_road` | sidewalk by a road at blue hour, railing, lamps, billboard (env BILLBOARD) | twilight |
| `house_window` | outside a house at night looking into a lit living room with a TV | city_night |
| `vault_gate` | round vault door in a concrete cliff, road into a dark tunnel, guards | day |
| `lab` | dark blue lab, yellow floor square, white lab chair with wires (sit "on": "lab_chair") | room_night |
| `cobble_lane` | storybook village street of cobblestones at a cat's eye level: cottages, string lights + bunting, a garden-wall ledge (z 3), a shop window with a lit display bay, a clock tower (look key `clock`), the highest roof in town (ridge z 43.1), a moon at night | dusk (day, twilight, night) |
| `game_square` | a town square on game day: tiled plaza, a stage (top z 1.5) under a banner (look key `banner`, default "THE ANNUAL GAME"), bunting, a red game table piled with board games (`"table": false` hides it), a carved rules stone (`rules` = its text) and a wall of 100 tally marks, glass office blocks | day |
| `race_track` | a straight running track: six lanes along y, a FINISH line and banner at y 0 (look key `finish`), bleachers on the left (rows at x -14.5, -16.1.. rising), a bench by the finish at (12, 3), grass | day (`sepia` for an old memory) |
| `school_gym` | an indoor school gym: plank court with lines, a stage (x -10..10, y -24..-16, top z 2.5) with a curtain and a banner (look key `banner`, default "HERO DAY"), 5 bleacher rows a side (x ±16..26, tops z 1.4, 2.8, 4.2, 5.6, 7.0: stand kids on them with `"raised"`), hoops, a scoreboard; `"lights": false` turns the ceiling lights off | hall |
| `city_center` | a big city at night at street level: road along x with sidewalks, lit buildings, 3 billboards (centres (-23.5,-11.4,24) 14x8, (37.5,-11.4,30) 20x11, (-72,-11.4,32) 18x10), a red-and-white TV tower at (0,-40) with an outside stair and a platform (deck top z 50, x -5..5, y -45..-35; open +y side for the camera), an elevated train bridge along y at x -40 (underside z 7; hide under it at (-40, 0)). `"lights": false` = BLACKOUT (everything dark, blue moonlight); `"searchlights": true` = pale see-through beams sweeping the sky. Camera no-go: y < -12 outside the avenue x -14..14 | city_night |
| `night_meadow` | tall grass taller than a cat, dark trees, hills, full moon, no houses: lost, following a firefly | twilight (night) |
| `capitol_plaza` | a white columned capitol on a stone plaza: red-carpet stage under an arch, a bowl of names on a pedestal, flag poles, roped rows for a standing crowd, brick buildings round the square (look keys `banner`, `arch`, `bowl`) | day |
| `goo_arena` | a game-show stadium: a painted round fighting ring with torches, a glowing goo pool (centre (0, -21), r 6) with drips for whoever is knocked out, bleachers packed with a blocky crowd all round, flags, floodlights, a big screen (look keys `title`, default "THE GAMES"; `sign`, default "GOO POOL (YOU'RE OUT)") | day |
| `shack_district` | a poor, bleak dirt lane of grey weathered shacks (boarded and broken windows, rusty roofs, each hides itself when it blocks a shot) with dead trees, junk, litter, puddles, weeds, a broken fence and rags on a line; a district sign (look key `sign`), three ready corners: a shopping cart, a wall map with one blank square, a lonely trophy table (`map`, `trophy`); `capitol`: true = a huge lit capitol far down the lane (-x) for an ending stare. For the drained overcast feel use the bleak look below | day / dusk |

- Seats for plan `sit`: hospital_room `bed`, `visitor_chair`; party_yard `party_crate`; attic_bedroom `bed`,
  `bed_edge`; lab `lab_chair` (core/propinfo.py SEATS).
- Looks: `dream` (soft purple-pink glow, for memories), `twilight` (blue hour: a deep blue sky gradient, lamps on).
  Any look can recolour the night sky with `night_sky` gradient stops.
- **Set options through the look (2026-12):** a beat's `"look"` can be a dict with `"base"` (the look's name) plus
  keys the set reads, e.g. `{"base": "day", "clock": "7:01"}` sets cobble_lane's tower clock by day. Each set's
  docstring lists its keys.
- Props for animal stories: `pet_bowl` (a blue food bowl of kibble; counts as "breakfast"), `cucumber`.
- Never end a set's name in `_night`: the engine reads `<name>_night` as "set <name> at night".
- `render/sets.py` helpers: `city_lights_below(rng, z)` (a lit night city seen from high up: a street grid of
  blocks with lit window bands and glowing roads; strike it with a `beam`, a big `bubble` dome and ground `arcs`), `plank_mat`,
  `Batch.quad`, `backdrop` (a painted sky wall for windows).

### Background life (moves/crowd.py)

```python
life(S, walkers=4, groups=2, seed=11, keep_out=(x0, y0, x1, y1))   # helper in story.py
crowd.walkers(S, 0, S.duration, n=8, gait="scurry", speed=7.0)     # fire drill
```

- Walkers use the set's lanes. Front-lane walkers start away from the action and walk away from it, so they never
  block the hero.
- Groups idle at the set's spots: they breathe, look around and gesture.
- Use a different seed per segment.

### Prop library (real props, 2026-11-19)

Never use a coloured box for an object the line names. Real props live in `render/proplib.py` (geometry: chunky,
bevelled, Roblox-style) and `core/propinfo.py` (sizes, which can be held, furniture surfaces per set).

- Place: `"props": [{"prop": "cookie_jar", "on": "dining_table", "x": 2}]` (sits on the table top) or
  `{"prop": "lamp_broken", "name": "lamp", "pos": [x, y, z], "yaw": 25}`. `name` is the word the line uses.
- Hold: `{"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}` puts it in the right hand
  with the classic Roblox tool hold (arm out front). `"arm": "down"` keeps the arm at the side.
- Frame it: a shot `"on": ["leo", "prop:controller"]` or `"on": "prop:night-lights"`. `check` fails a prop the line
  names that is never clearly in frame (PROP).
- Have: controller, mug, knife, soda, toothbrush, ticket, remote, cookie, pizza_slice, homework, tray (hand);
  lamp, lamp_broken, mud, cookie_jar, plates_broken, plate_stack, pizza_box, nest, night_light, homework_desk,
  console (TV + game), skateboard, bike, swing_set, bleachers, stairs, chair (wooden armchair), lawn_chair (placed).
- Also (2026-12): bed, bassinet (clear sides), fire_helmet, toy_shelf, bunting, wall_clock,
  notice_board, billboard, headstone, tv_screen, rock_golem (fly it with a `path`), birthday_cake, party_table,
  crate (a seat, h 1.8), balloon (each one the next colour), cottage, lab_chair (a seat with a ring lamp and wires),
  lantern and grocery_bag (hand); slip (a paper with a name: a draw or a lottery). Held with words:
  `{"do": "hold", "item": "slip:BENJI", "arm": "down"}` plus a raised-arm pose
  `{"rarm.swing": 172, "rarm.raise": -6}`: the slip stands upright above the fist, name to the front. Any held
  prop in `proplib.LABELS` takes words this way (`item:WORDS`).
- Also (2026-12): fridge (someone hides inside), bookshelf and bookshelf_empty (a library), chess_table
  (top z 2.6, board and pieces), board_games (a stack of boxes), card (a white invitation lying flat), ribbon (hand:
  a long red finish ribbon held across the body), fridge_open (a kid fits inside; door open), name_card (a white card standing up with a name on it: `"text": "MAX"`), paper_list (a big lined
  sheet, 11 lines of `"text"`; pin it to a wall), highlight (a yellow marker bar: place it just BEHIND a line of
  raised words so the letters stick out through it; scale it to the line).
- Also (2026-12): police_car (9 x 4.4 x 3.6, front at +x; red and blue roof lights FLASH about 4 times a second and
  light the street: any proplib part built with `k.box(..., blink=(phase, hz))` does this, see `sets._blink_parts`).
- Highlighting one line of words (rules, a list): cut between angles that each show the WHOLE text, and move the
  highlight from line to line on the words (`"show"`/`"hide"` on the highlight props). Find each line's real height
  with a ruler render (small coloured boxes every 0.2 studs beside the text) instead of guessing: text line spacing is
  about 0.97 x the text size.
- Words on a prop: `{"prop": "notice_board", "pos": [...], "text": "NO POWERS\nWITHIN 1 MILE"}`. Works on the
  props listed in `proplib.LABELS` (notice_board, billboard, headstone, tv_screen, slip); `"text_color"` overrides. Add a
  LABELS line (x, y, z, letter size, colour in the prop's own space) to give another prop words.
- **Running up stairs (2026-12):** `run` to the top of a flight together with `fly` to the top step's height over
  the same time, with `"ease": "linear", "quiet": true` (steady rise, no hover bob, no whoosh). Put him on the
  first step with an instant `fly` (`"dur": 0.01`, also linear and quiet).
- **Lens and angle on a shot (2026-12):** `"fov": 80` = a wider lens (default about 40-50): the camera comes closer
  for the same framing, so a whole TV or a big group fits inside a small room instead of the camera backing out
  through a wall. `"el": -35` tilts the camera to look UP that many degrees (positive looks down): a low camera
  behind a crowd looking up at someone in the sky. Both are degrees.
- **Pictures on a prop** (a face on a billboard, a school photo on the news, a memory on every screen):
  `{"prop": "tv_screen", "pos": [...], "image": "pictures/hero_poster.png"}`. The path is looked up in the clip
  folder, then story_builder. Works on the props in `proplib.SCREENS`: tv_screen, billboard, screen_panel (a flat
  16 x 9 screen to hang on a building), picture (a framed poster/photo, 4 x 5.2), cereal_box, lunchbox. The picture
  fills the screen, cropped to fit (never stretched), and lights itself (`"image_glow"` overrides). A held prop
  takes one too: `{"do": "hold", "item": "lunchbox", "image": "pictures/x.png"}`. Add a SCREENS line (x, y, z
  centre, width, height, glow) to give another prop a picture.
- **Making the picture:** `WHO=red FACE=grin BG=#f59e0b python bounce/run.py bounce/scenes/portrait.py --fps 24
  --res 600x750` renders a head-and-shoulders still on a plain backdrop (bounce/out/portrait_<WHO>/frames/0003.png):
  school photos, hero posters, WANTED posters, a face on the news. A portrait-shaped picture also reads well on
  wide screens (they crop it to the face). For a picture of a SCENE (a memory on every screen), render that beat
  first, pick a frame from bounce/clips/<name>/segs/<n>/frames, copy it into the clip's pictures/ folder, then
  render the beats that show it.
- See-through parts: `k.box(..., alpha=0.3)` in a builder (clear plastic, glass).
- Add one: a builder in proplib.py + a size line in propinfo.py, then check it with
  `HANDS=1 python bounce/run.py bounce/scenes/proptest.py --fps 24 --sheet-only` (hand items) or without HANDS (all).
- Keep props off walls by ~0.8 studs (the wall is thick) and above rugs (z 0.1).

### Using the set: actions (2026-11-19)

Characters use the furniture and do the thing the line says, instead of standing in a line-up:

| verb | plan.json | notes |
|---|---|---|
| sit | `{"do": "sit", "on": "chair3"}` | seats in `core/propinfo.py` SEATS: dining_room chair1-5 (behind the table), park bench1-4, school_front bench, bedroom bed (edge); `"floor"`; `"swing1"`/`"swing2"` on a swing_set prop in the beat (hands go up on the chains) |
| sit on a placed chair | `{"do": "sit", "on": "chair"}` + a beat prop `{"prop": "chair", "name": "chair", "pos": [x, y, z], "yaw": 0}` | any prop with a `seat` height in propinfo PROPS works (`chair`, `lawn_chair`, `rocking_chair`); `"on"` is the prop's `name` (or `prop:<kind>`). Add `"seated": true` (with `"at": 0`) to start the beat already sitting instead of watching them sit down |
| (beat key) girth | `"girth": {"mo": 0.9}` | a big round belly for the whole beat (0..1); with a tall character (`--height 2.1` and plan `"heights": true`) makes someone huge |
| launch | `{"do": "launch", "to": [x, y], "h": 7, "dur": 1.4, "spins": 2, "splash": "goo", "face": "scream"}` | blasted away: leaves at full speed and slows on a smooth arc that peaks early, flips a whole number of times (lands upright), arms flailing, ends at `to`. `splash` goo/water/dust = burst, ring and sound on landing. For force: a shot `kick` + `shake` on the blast and a `shake` on the landing, a `flash`, two `ring`s, `streaks`, `dust` and a big sound (see LESSONS "A hit with force") |
| drift | `{"do": "drift", "to": [x, y], "dur": 0.7}` | slides across the ground with no walk cycle: ghosts, floating, sliding on ice, being pulled. Pair with `fly`/`land` for height |
| stand | `{"do": "stand"}` | gets up from sitting |
| lie / sleep | `{"do": "sleep", "on": "bed"}` or `{"do": "lie", "x", "y", "z", "yaw"}` | on the back; sleep adds the closed-eye `sleep` face and breathing. `"already": true` (with `"at": 0`) = already lying there when the beat opens (a body on the tracks, someone asleep) |
| eat | `{"do": "eat", "item": "cookie", "until": "w9"}` | hand to mouth, repeated |
| ride | `{"do": "ride", "to": [x, y], "until": "w9"}` | pedals a library bike that follows him |
| give | `{"do": "give", "to": "mia", "item": "pizza_slice"}` | they turn to each other, the item changes hands |
| hold | `{"do": "hold", "item": "controller"}` | classic Roblox tool hold (see Prop library) |

Also automatic now: everyone in a beat gets a small always-on drift (no statues between actions), and a held
reaction `pose` relaxes back to rest after ~1.6 s unless the next action comes first (`"keep": true` holds it,
`"hold": s` changes the time). New face: `sleep`. Test them with
`SET=dining_room|bedroom|park python bounce/run.py bounce/scenes/actiontest.py --fps 24 --sheet-only`.

### Dying, falling, capes (2026-12)

- `{"do": "slump", "at": "w2", "dur": 0.7}`: the person goes limp where they are (seated, standing or lying): head
  drops, eyes close (`"face"` overrides), arms hang, then no breathing or sway at all. Use it for a death or a
  faint. `"dur": 0.01, "at": 0` = already limp. `{"do": "still"}` only stops the idle motion.
- A dying or dead person faces the camera: sit them on the ground (`"sit", "on": "floor", "seated": true`,
  yaw toward the lens) and slump them, rather than lying them flat (a lying face reads upside down or edge-on).
- Falling out of the sky: `{"do": "fly", "h": 0, "dur": 1.1, "ease": "in", "spin": 420}`: speeds up like gravity
  and tumbles head over heels. Add a `drift` for sideways travel, and land the next beat with `fly` h 4 (instant) then
  h 0 `"ease": "in"` over 0.2 s plus a ring, dust and a boom.
- Capes: a character folder's `extras.json` `{"cape": {"color": "#d9480f", "inner": "#f6f1e7", "length": 3.6}}`
  (optional `width`, `clasp`). The cape flutters, and flares back when they fly or run. It shows best from a side or
  3/4 angle (az 60-90).
- Dramatic pause in the voice: `make_video.py voice <name> --target <sec> --pauses "189:0.7,236:1.3"` adds silence
  after those word numbers (0-based, from timings.json). Plans use word times, so beats shift by themselves.
  The silence goes in at the quietest spot between the word and the next one, with short fades, so a word is never
  cut in half. A long pause is total silence and can sound like the audio dropping out: put a sound in it (a gasp,
  a crowd murmur) with the beat's `sfx`, e.g. `["gasp", "w4+0.35", 0.9]` right after the last word.
- Floating signs (`"signs"`) turn to face the camera of the world-angle shot that is on screen when they pop in
  (seen from behind they are a blank coloured box). Give `"yaw"` to point one yourself.

### Start-of-beat states (2026-12)

- `{"do": "fly", "h": 9, "dur": 0.01, "at": 0}` and `{"do": "shrink", "to": 0.6, "dur": 0.01, "at": 0, "quiet":
  true}` mean "already up there / already that size" from the very first frame, so the camera frames them right.
- Body size (shrink / grow) counts in the camera framing and the overlap check (Actor.size_at).
- A `"height"` below about 0.7 in a character keeps an adult-width body. For a baby or a toddler, also `shrink` them.

### Audiences: rows of seated extras (2026-12)

A beat `"audience"` list seats extras in rows of chairs, already sitting when the beat starts: a ceremony, a
funeral, a talent show, a waiting room, an outdoor class.

```
"audience": [{"at": [0, -7.5], "rows": 2, "cols": 5, "gap": 4.0, "row": 3.6, "yaw": 0, "chair": "lawn_chair",
              "avatars": ["grandma", "gary"], "faces": ["neutral", "happy"], "in_order": true}]
```

- `at` is the middle of the front row; they face `yaw`. Row 1 sits `row` studs behind and is offset half a seat.
- `chair`: any seat prop (`lawn_chair`, `chair`), or `null` for the ground. `skip: [[r, c]]` leaves seats empty.
- `avatars` defaults to the crowd pool minus the cast; `in_order` deals them out evenly instead of at random.
- Hands rest in laps (`"arms_in": false` keeps the propped-out seated arms). Keep `gap` at 4 or more, or `check`
  reports elbows passing through each other.
- They breathe and look about (sit_idle). Code: `add_audience` in `tools/plan_story.py`.

### Moving props

`bus_pass(S, t_mid)` drives a school bus along the road behind the action, with its sound. Any converted Roblox
model can be a prop: `S.props.append(dict(kind="model", id=..., pos=..., yaw=..., path=[(t, x, y, yaw), ...]))`.
Preview models with `python bounce/tools/model_preview.py out.png <id> ...`; the catalogue is in
`assets/models/*/model.json`.

### Sound in the story

Only the accents go in the story: `sfx(S, t, "sparkle" | "ding" | "boing" | "rise" | "thud" | "fire_alarm", gain, dur=None)`.

Footsteps, falls, landings, cloth, whooshes at place changes and ambience are automatic (`tools/foley.py`). They
come from the baked events (`step`, `impact`, `land`, `takeoff`, `flop`, `up`, `sit`), the surface under each
actor and the distance to the camera.

### Automatic protections (built in, nothing to write)

- **Cutaways:** inside rooms, any wall (with everything mounted on it) and the ceiling are hidden on frames where
  the camera is behind them. Floors and ceilings run past the walls, so wide shots never see the void.
- **Occluders:** free-standing props (tables, benches, lamps, bins, vending machines; `place(..., occ=True)`) are
  hidden on frames where they stand between the camera and the shot's subject.
- **Extras:** an extra within 5.5 studs of the lens, or inside the view, nearer than the subject and within
  10 studs, is hidden for those frames (`anim._hide_blocking_extras`). Foley skips hidden extras.
- **First frame:** a segment's first shot is clamped to t = 0, so frame 1 never shows the default camera.

### Staging lessons (from the "fall for you" video)

- Mirrors: EEVEE planar reflections did not work here. Do the film trick instead: a side shot as he walks up to
  the mirror, then the reverse shot from inside the mirror (camera behind the cut-away wall, he points at us).
- Counters and tables hide people behind them. Put the lunch lady in front of the serving line.
- A slide or a run toward a low camera fills the lens. Shoot slides from the side (az ~100).
- Moving vehicles: time a pass for shots whose camera is on the +y side; never during a high wide shot that
  hangs over the road.
- Pick props with `tools/model_preview.py`. Many catalogue "rooms" are closed boxes, so build interiors.

### v3 rules (review 2026-11-18): apply to every video

- **Roblox clothing:** actors render from `assets/avatars_classic/<name>` (real catalogue shirts/pants, built by
  `tools/classic_cast.py`) when it exists; painted outfits only as a fallback (`PAINTED=1` forces them).
  New cast members get classic clothing too.
- **Textured ground:** lawns, sidewalks and roads use `sets.grass_mat / concrete_mat / asphalt_mat` (CC0 ambientCG
  textures in `assets/textures`, tinted to Roblox greens and greys). Never flat noise for ground.
- **Collisions:** run `S.collisions()` on every segment before rendering and fix every pair it reports. Falls need
  their body length (~5 studs) clear in the fall direction. Side-by-side falls need about 5 studs between them.
  Someone helping a fallen person stands ~6 studs from the faller's start mark.
- **Vehicles:** use the procedural `school_bus()` (sets_school), not catalogue vehicle models (they render broken).
  Before using any other catalogue model, check it with `tools/model_preview.py`.
- **Signs:** keep window sills, trims and other boxes out of the area in front of text.
- **Dark scenes:** night looks must keep faces readable (hall_night: ambient 0.9, lights 0.4).
- **Sound balance:** effects calibrated to peak about 5 dB over the voice RMS. Footsteps are light (walk 0.14), the
  music bed is 21 dB under the voice, ambience 26-34 dB under. Effects support the voice and never compete with it.

### Plan features added for cold_turkey (2026-11-18)

- **Turkeys / creatures:** `"turkeys": [{"id", "at": [x, y, yaw] | actor, "walk": [["w4", x, y]], "speed",
  "pecks": ["w9"], "z", "trail": actor}]`. Verbs `turkey` (the person poofs into it) and `unturkey` (they pop back).
  `trail` glues the creature to an actor's path, which is how the hook's poof-mid-sprint works.
- **Spot shots:** `"on": {"x", "y", "yaw"}` frames a place or creature (an invisible stand-in). Spot shots are never
  "close".
- **Box props:** `"props": [{"pos", "size", "color"}]` (pizza box, mug, homework).
- **`loop` verb:** a repeated arm motion (sharpening, stirring).
- **Moving props hide per frame** whenever they would block the lens or the subject (`sets.MOVERS`), like extras.
- **Extras never wear a cast member's avatar.**
- **Saved sets now:** north_pole, dining_room (Thanksgiving table with the ham). The bedroom has a beanbag.

### Follower crowds (followers video, 2026-11-18)

`"followers": [{"leader": "jax", "n": 28, "cols": 4, "gap": 2.2, "back": 2.6, "row": 2.3, "gait": "walk"|"run",
"appear": "w13", "appear_step": 0.03, "leave": "w14", "leave_step": 0.07, "loop": "scrub", "loop_at": "w5"}]`.

- A block of extras stands behind the leader. They walk where he walks, pop in on a cue (`appear`), copy an action
  (`loop`), or turn around one by one and leave (`leave`).
- Keep n at 40 or fewer per beat (render time). A high wide shot sells "hundreds".
- Pigeons: a turkey with `"style": "pigeon", "scale": 0.35`.

### selfie_pound additions (2026-11-18)

- **No phasing (rule):** nothing may pop in or out mid-shot. Extras, occluding props and moving creatures that
  would block a shot are hidden for that WHOLE shot, so changes only happen on cuts (`fr["cut"]` in the bake,
  `sets.precompute_shot_hides`). Story-driven pop-ins (poofs, appear) still use a sparkle so they read as magic.
- **Line of sight:** every plan shot checks whether another cast member stands between the lens and the subject
  and rotates the angle (+-45, +-90, +-135 degrees) until it's clear. Facing pairs never show the back of a head.
- **Verbs:**
  - `sink` (`to` depth in studs, or `by`): heavy characters sink into the floor. A 4th value in `place` starts them
    already sunk.
  - `selfie` (arm up, flash, shutter; `sink` per snap).
  - `photo` (camera to the eye, flash; the `target` rises by `lift`).
- **Characters:** 26 in catalogue clothing. New this video: remy, tess, skye, rosa, milo, ivy, dex. Milo, ivy and dex
  also join the crowd pool. Reuse a few familiar faces per video, but give every new story its own leads.

### Hand props and belly (2026-11-18)

- `selfie` puts a phone in the right hand around the snap. `photo` does the same with a camera. Use
  `{"do": "hold", "item": "phone"|"camera", "at", "until"}` to keep one in hand for a whole beat.
  These come from the bake's `held` field and are built in blender_render.
- Belly: `sink` also sets a girth (sink depth / 2.6, so full at 2.6 studs), and the renderer widens a copy of the
  torso (same shirt texture) to match. It slims back down as the character rises. Limbs and head are untouched.

- **Holes (rule):** nobody may go into the floor invisibly. Anyone below floor level stands in a visible pit
  (a dark hole and cracked chunks around the rim). It follows them and grows with depth.

### Cooties kit: bugs, flying, new verbs, sets (2026-11-19)

Built for the "cooties" video; reusable for any creature or transformation premise.

- **Bug stages on a person** (rendered on their own body): `{"who": "lily", "do": "bug", "to": 1|2|3, "dur"}`.
  0-1: green spots climb from the left arm over the torso and legs to the head (over `dur`, default 0.9 s);
  2: antennae pop out; 3: buzzing wings. `{"do": "cure"}` clears everything at once (sparkle) and lands a flyer.
  Start a beat already infected with `"bugs": {"lily": 2}`.
- **Flying:** `{"do": "fly", "h": 5}` hovers at that height with a buzz bob; `{"do": "land"}`. Start a beat in
  the air with `"flying": {"fogg": 5}`. Pair with bug stage 3 for wings.
- `"raised": {"kid": 1.5}` (2026-12): someone stands on something that high for the whole beat (a stage, a
  bleacher row, a step); their walks stay up there. Without it a person "on" a stage stands inside it.
- **Bug creatures** (`render/creatures.py`), through the turkey system (`"turkeys": [...]` + `turkey`/`unturkey`
  verbs to poof a person into one and back): styles `beetle` (`"beetle:#ef4444"` = wearing a cap in that colour),
  `ladybug` (`"ladybug:sash"` = the mayor), `firefly` (glowing tail, flapping wings; use `"z"` or `"hover"`),
  `cootie` (small bug; scale 0.3-0.5 for swarms), `queen` (the Cootie Queen, scale 3.5-4.5). Extra keys:
  `"z_keys": [["w3", -14], ["w5", 0]]` (rise out of the ground / dive), `"scale_keys": [["w9", 1], ["w11", 0.2]]`
  (shrink / grow), `"hover": 0.3` (bob). Wings flap automatically.
- **New verbs:** `hug` (`"to"`), `high_five` (`"to"`, slap + sparkle), `draw` (`"on"` a person, marker in hand,
  small circles; pair with `cure` on the target), `scoop` (`"target"`: lifts a person into his arms).
- **New props:** marker, pool_noodle, oven_mitt, mailbag (hand); microphone, soccer_ball, cereal_bowl, wedding_arch,
  rocking_chair, shelf_photo, sandbox, slide, jungle_gym, exam_bed, medical_cabinet (placed).
- **New sets:** `playground` (night by default; sandbox at (0, -10) right behind the stage, slide, jungle gym,
  swings, fence, lamps; `"look": "day"` for daytime) and `doctor_office` (exam bed, cabinet, eye and height charts).
- **New cast:** grandma, doctor, fogg (Mr. Fogg the mailman).
- **Checks:** `picture_words.json` knows spots, antennae, wings, beetle, ladybug, firefly, bug/cooties, queen,
  marker, draw, high-five, fly, sandbox, doctor, wedding, noodles, mitts, tv, announcements, soccer, breakfast.
- **Tests:** `python bounce/run.py bounce/scenes/bugtest.py --fps 24 --sheet-only` (stages + every bug);
  `ONLY=marker,sandbox python bounce/run.py bounce/scenes/proptest.py --fps 24 --sheet-only` (any props).

### Loud sounds and camera shake (2026-12)

- **`soundwave` fx:** `{"kind": "soundwave", "at": "w3", "pos": [x, y, z], "radius": 9, "n": 5, "gap": 0.1,
  "dur": 0.85, "color": "#fff4d6", "strength": 4}`: glowing rings burst out of a point one after another, always
  facing the camera (a shout, an alarm, a meow heard across town). Far away and faint (`strength` 1.5, big
  `radius`) it shows a sound arriving from a distance.
- **Shot `"shake"`:** `[["w3", "w3+0.7", 0.03]]` = a hard camera shake between those times (amp = fraction of the
  frame width). Use it on the loudest moment of a beat.
- **A sound heard far away:** the same sfx at gain 0.3-0.4 in the next beat (another place), plus a faint
  `soundwave` in the sky.

### Acting cats: the `kitty` creature (2026-12)

For stories where the characters are animals that act (faces, looking around, talking in meows). Built in
`render/creatures.py` (`kitty`), animated each frame by `sets.update_rigs`, keyed in `tools/plan_story.py`
(`_kitty_rig`). Use it through a beat's `"turkeys"` list like any creature:

```json
{"id": "noodle", "style": "kitty:sit;fur=#f0902a;dark=#c4631a;eye=#58c46a;collar=#14b8a6;bell",
 "at": [0, 0, 0], "face": [[0, "smug"], ["w4", "happy"]], "head": [[0, 0, 0], ["w3", 30, 25]],
 "dots": [[0, 3]], "meows": ["w6"], "silent_meows": ["w9"]}
```

- **Style:** `kitty[:sit|:stand][;fur=#hex][;dark=#hex][;belly=#hex][;eye=#hex][;collar=#hex][;bell][;plain]`.
  `sit` (default) sits upright; `stand` is on four legs, and its legs swing while it walks (`"walk"`, `"speed"`
  as for any creature). `dark` paints the tabby stripes and ear tips, `plain` drops the stripes, `belly` is the
  chest/muzzle colour, `collar` adds a collar and `bell` a gold bell. A sitting cat's head is about 3.5 studs up.
- **Faces** (`"face"`): `neutral happy meow sad smug shock closed`. Neutral and happy blink by themselves
  (each cat at its own moment). `meow` is the open mouth.
- **Head** (`"head"`: `[time, turn, nod]` in degrees, eased): turn + is to the cat's own left, nod + looks up.
- **Meow dots** (`"dots"`: `[time, n]`): three dots float above the head, `n` of them glowing, the rest empty
  rings. Leave `dots` out for no dots.
- **`"meows"`**: the mouth opens for 0.55 s, one dot goes out, and the `meow` sound plays (`meow_gain`, default
  0.8; real meows from `assets/sfx/meow_*.wav` when present, made with `tools/make_sfx.py`, else a synth
  meow). **`"loud_meows"`**: a huge meow: mouth open 0.9 s, a dot goes out, an echoing `meowbig` sound
  (`tools/make_sfx.py --echo meow --name meowbig`), sound rings burst out of the head (`soundwave` fx,
  `"meow_ring"` colour, `"ring_radius"`) and a soft white flash. Pair it with a shot `"shake"` for the camera.
  **`"silent_meows"`**: the mouth opens and nothing comes out (no sound, no dot); the face falls back to sad.
- Two cats can't swap pose on one object: a sitting cat that gets up is a `kitty:sit` that `hide`s and a
  `kitty:stand` that `show`s at the same spot on the same word.
- Framing cats: put an invisible box round each cat (beat `"frames"`) and shoot `"on": "prop:<box>"`. A box's
  `pos` is its BOTTOM centre and the camera aims at 0.8 of its height: a sitting cat is `pos [x, y, z]`,
  `size [2.4, 2.4, 3.2]` + `"size": "medium"` = chest-up with the dots; `pos [x, y, z + 0.8]`, `size [2.2, 2.2,
  4.4]` + `"close"` = the face and dots (both tested side by side). For a cat
  up high (a wall, a roof) give the shot a numeric `"height"` near the cat's own z: `"chest"` means a lens about 3
  studs above the GROUND, so it looks steeply up. In a narrow street keep `az` within about ±35 of the street's
  axis, or the camera ends up inside a house.
- **Checks:** a kitty counts as `creature:cat`; a kitty with `dots`, `meows` or `silent_meows` shows the words
  "meow"/"meows" (`verb:meow`).
- **Test:** `SET=park python bounce/run.py bounce/scenes/kittytest.py --fps 24 --sheet-only` (every face, dots,
  walking, looking up, four coats; sheet in `bounce/out/kittytest/`).
- Coat ideas: orange tabby `fur=#f0902a;dark=#c4631a;eye=#58c46a`; grey-blue `fur=#7c84a8;dark=#4f5679;
  belly=#e6e8f2;eye=#2a2340`; white `fur=#f2f0ec;dark=#d9d3c8;belly=#ffffff;eye=#22223a;plain`; cream and ginger
  `fur=#f7efe2;dark=#e08a3c;belly=#ffffff;eye=#3a2a1a`.

### Monsters: the `grinner` creature and the joint rig (2026-12)

A tall grinning monster (about 12.5 studs, twice a grown-up): grey blocky body with ribs, long arms whose claws
almost touch the ground, slanted glowing white eyes that never blink, and a jagged grin that wraps past where
its ears would be. Built in `render/creatures.py` (`grinner`), keyed in `tools/plan_story.py` (`_grinner_rig`).

```json
{"id": "it", "style": "grinner", "at": [0, -15, 0], "z": 0,
 "lean": [[0, 0], ["w8", 78]], "head": [[0, 0, -10], ["w8", 0, 58]], "jaw": [[0, 0], ["w3", 20]],
 "grin": [[0, 1.0], ["w4", 1.16]], "arms": [[0, 0, 0, 0], ["w8", 50, 50, 30]],
 "eats": ["w5"], "laughs": ["w2"]}
```

- **Style:** `grinner[;skin=#hex][;dark=#hex][;eye=#hex][;teeth=#hex][;glow=4]`.
- **Keys** (all `[time, ...]` lists, eased): `lean` (degrees forward from the hips), `head` `[t, turn, nod]` (nod
  + looks up), `jaw` (degrees open), `grin` (width, 1 = normal, 1.16 = "smiled wider"), `arms`
  `[t, raise_left, raise_right, spread]` (raise 80 = reaching forward). `"eats": [word]` lunges, opens the jaw and
  snaps it shut on the word with a `chomp` sound; `"laughs": [word]` throws the head back and flaps the jaw 1.2 s.
- **Leaning down to a kid:** lean 78 + head nod 58 puts its face about 5.9 studs in front of its feet at z ~4.6
  (a kid standing 10 studs in front looks it in the eye). Frame the face with a box at `(x, y + 5.6, 4.6)`.
- **Framing boxes** (monster standing straight at `(x, y)`, feet at z): head `pos (x, y+0.8, z+9.0)` size
  `[3.6, 3.0, 3.4]` + `close`, numeric `height` z+12; eyes `(x, y+1.2, z+11.3)` size `[3, 2, 1.3]`; grin
  `(x, y+1.2, z+9.7)` size `[2.8, 2, 1.5]`.
- **The joint rig (any creature):** name a creature's pivot groups `rig_<joint>` (`rig_spine`, `rig_head`,
  `rig_jaw`, `rig_arm_L`, `rig_leg_0` ...) and `sets._update_joint_rigs` poses them every frame from
  `p["rig"] = {"joints": {j: [[t, rx, ry, rz]]}, "scale": {j: [[t, sx, sy, sz]]}}`. `rig_leg_*` and `rig_arm_*`
  swing while the creature walks, and `rig_spine` breathes. Signs: rx + tilts a part's top backward, so a forward
  lean or an open jaw is rx −. Write friendly keys for a new creature the way `_grinner_rig` does.
- **Sounds:** `chomp`, `gasp`, `rumble` (make real ones with `tools/make_sfx.py`; `chomp` falls back to a loud snap).
- **`covered`** creature: something big under an old sheet (7 studs). Give it a `walk` path and it slides along,
  as if someone drags it (pair with the dragger's `backwards`).
- **Test:** `python bounce/run.py bounce/scenes/grintest.py --fps 24 --sheet-only` (full body, face, jaw, widest
  grin, leaning down to a kid, arms reaching, from below).

### Maze kit: maze sets, the Gatekeeper, moving walls (2026-11-20)

Built for "the maze". Shared pieces live in `render/maze_kit.py` (36-stud block-stone
walls with ivy, a real random grid maze, lanterns, moon fills, houses, the tiny door wall).
- **Sets** (all saved in `render/setlib/`):
  - `maze_gate`: the town plaza at the great gate. Start line at y -6. Looks day, `dusk`, night.
  - `maze_hall`: a long hall along y, 20 wide, with corners at left y -36..-24 and right y 20..32. Night by default.
    The side walls are cutaways.
  - `maze_deadend`: the hall stops at the outer wall, which holds the tiny door and a NO RUNNING plaque.
  - `maze_exit`: outside the wall at sunrise (dusk look), with a pizza shop. Its open window at x 11..17 shows a
    person standing at (14, -3.6).
  - `maze_aerial`: the town ringed by the maze.
  - `map_room`: desk (`"on": "desk"`), seat `chair`, map stacks.
- **New look** `dusk`: an orange-pink sky and a low warm sun (LOOKS in sets.py). Any look can now set `sky` and
  `clouds` colour stops.
- **The Gatekeeper**: creature style `gatekeeper[:reach|:wide][:red]` in a beat's `turkeys`.
  - Use scale 3.2, which makes it about 23 studs tall and fits a 20-wide hall. At scale 4 its arms vanish into the
    walls.
  - To change pose or eye colour, swap variants with show/hide.
  - `walk` moves it; `pecks` makes it lean down (the sniff).
  - Frame it with spot shots (`"on": {"x", "y"}`) or on the kid with the giant behind. Never use `wide` on the
    giant box from the side: the camera ends up inside a wall.
- **Props**:
  - `maze_door`: a gate leaf. It slides from x ±10.6 to ±3.7 at y -15.5.
  - `maze_slab`: a moving wall segment.
  - `door_leaf`: hinged at its x 0 edge. Swing it with a path yaw of -100.
  - The rest: `statue_broken`, `puddle`, `fallen_slab`, `map_paper` (hand), `map_stack`, `map_pile`,
    `pizza_box_open` (hand), `finish_ribbon`.
  - Every prop takes a `path` of `[t, x, y, yaw, z, pitch]`. Use it for throws, slides and swings.
- **Verb** `rock_race`: `{"to": [x, y], "dur": 3}`. The person sits in a rocking chair that rocks itself along.
- **Aerial**: add a beat `"frames": [{"name": "maze_ring", "pos": [0, 0, 0], "size": [470, 470, 36]}]`. It is an
  invisible framing box. Shoot it with `{"on": "prop:maze_ring", "size": "wide", "height": "top"}`.
- **Cast**: `gary` (long grey beard) and `pizza_guy` (red cap, beard).
- **Test**: `python bounce/run.py bounce/scenes/gktest.py ...` renders the Gatekeeper.

### Quality kit: colour, face light, ghosts (2026-12)

These came from studying successful reference videos, which the user keeps outside this repo (next to it, in
`reference_videos/`). Those videos sit at calm saturation (about 87-102), keep highlights from blowing out, and keep
faces lit in close-ups.

- **Colour (every look, by default).** `LOOK_DEFAULTS` in `render/sets.py` gives every look:
  - `"view": "AgX"` with `"view_look": "AgX - Medium High Contrast"`: soft highlights and less neon colour than
    Blender's old `Standard`;
  - `"face_fill": 150`: a soft light fixed to the camera, so close-ups always have a lit face, even at night.
  - A look can override these, e.g. `"view": "Standard", "face_fill": 0` brings back the old style.
  - For one-off tests, use the environment variables `VIEW=Standard`, `VIEW_LOOK=...`, `FACE_FILL=0`, or the
    `--view` / `--face-fill` options of `blender_render.py`.
  - AgX shows ambient colour more, so night looks need a grey-blue ambient, not navy. `dark_home` was recalibrated
    to ambient `#5d6680`, strength 0.85, sat 0.85.
- **Ghosts (see-through glowing people)**: spirits, powers, "the old him", a memory.
  - Real character heights: plan.json top-level `"heights": true` makes each character the height they were made
    with (`new_character.py --height`: 0.85 small kid, 1.2 grown-up, 2.1 a giant). Off by default because older
    videos were staged with everyone the same size; turn it on for new videos and re-run `check` (taller people
    overlap and block more).
  - In plan.json, add a top-level `"ghosts": {"spirit": "#ff8fd0"}`. The `"spirit"` actor (any avatar, often a
    copy of the lead) then renders see-through with a glowing rim, tinted toward that colour.
  - Verb `glow`: `{"who": "spirit", "do": "glow", "to": 0.3, "dur": 0.5}` fades the ghost. 0 is invisible and 1 is
    full. It errors on actors that aren't in `"ghosts"`.
  - Combine it with `fly` (`{"h": 5, "dur"}`) to float up, and `shrink` (`{"to": 1.6, "dur"}`, above 1 grows) to
    tower over someone.
  - Ghosts can pass through people: `check` skips them in the body-overlap test.
  - Code: `_ghostify` in `render/blender_render.py`; the per-frame `ghost` value is baked in `core/anim.py`.
  - Test: `python bounce/run.py bounce/scenes/ghosttest.py --fps 24 --sheet-only --out <dir>`.
- **Per-character faces**: see 0e above and CHARACTERS.md.
- **Look `city_night`**: outdoors at night in a city (streets, rail yards, rooftops, parking lots). Dim blue
  moonlight, dark blue-grey shadows, and the set's own lamps make warm pools. Lit windows and signs carry the
  background. Use it instead of `night` (the abstract baseplate's teal void) for any real place.
- **Set `city_park`**: a big lawn in a city park, day by default (dusk and `city_night` work).
  - Open lawn round the origin, with room for chairs, a crowd or a ceremony.
  - A path across the back at y -9 with benches and lamps, and a path toward the camera at x 16.
  - Full leafy trees ring the lawn and leave the camera side open.
  - A tall grey tower stands behind screen-left (x -26, y -70) and fills the upper left of most shots. The skyline
    rings the park beyond the trees.
- **Grass fix (2026-12-08)**: `grass_mat` used to brighten the texture by 1.28, which washed every lawn out to grey,
  whatever the colour handling. It is now a deeper green (#4caf1f, brighten 1.05). Lawns in every set are greener
  than before.
- **Set `rail_yard`**: a freight rail yard at the edge of the city, night by default (`city_night`); `"look": "day"` or
  `"dusk"` in a beat also works.
  - Gravel. The main track runs left-right through the origin: rails at y -2 and +2, top at z 0.55. A person can
    stand beside it or lie across it at z 0.6.
  - Two more tracks behind (y -11, -21). Parked freight cars on the back one, at x -40..-10 and 8..38.
  - A concrete wall at y -31 with a billboard above it at x 16. A lit city skyline all round.
  - Floodlight towers at x -20 and 24 make warm pools. A red signal at (-13, 4), barrels and blocks at the sides,
    and warehouses and a fence toward the camera.
  - Use it for train tracks, a night showdown, a hideout, a chase across the tracks, or someone left on the rails.
- **Power / magic effects** (beat `"fx"`, any colour): superpowers, spells, a ghost leaving a body, a portal, a
  shield, a short circuit. Every one takes `"pos": [x, y, z]`, `"color": "#hex"` and `"at"`. Add `"light": 400` (watts) to
  cast that colour on people and the ground; it shows best at night. The full arguments are in the `fx_` functions in
  `render/sets.py`.

  | kind | what | main args |
  |---|---|---|
  | `streaks` | glowing bars rain down around pos, with a glint where each lands | `area` 6, `n` 30, `height` 16, `dur` 1.5 |
  | `ring` | a spiral ring spins and spreads on the ground, then fades. It finds the floor height itself | `radius` 3, `dur` 0.9, `arms` 3 |
  | `arcs` | jagged lightning bolts crackle around pos, new every 2 frames | `radius` 3, `n` 4, `dur` 1.2, `ground` true (bolts hit the floor) |
  | `bubble` | a see-through glowing sphere swells, pulses, then pops into sparks | `radius` 2.5, `grow` 0.35, `dur` 1.5, `pop` |
  | `sparks` | glowing bits burst out, fall and fade | `n` 24, `speed` 7, `dur` 0.8 |
  | `portal` | a swirling hole opens in the air, spins, closes; `beam_to` [x,y,z] also fires a beam out of it | `radius` 2.2, `yaw`, `dur` 1.6, `beam_at`, `beam_dur` |
  | `beam` | a thick glowing beam shoots from pos to `to`, wobbles, thins away (a power fired, a laser, a strike from the sky) | `to` [x,y,z], `width` 0.45, `dur` 0.8 |
  | `flicker` | every light the set built stutters for a moment (power surges, "the lights flickered"); give any `pos` | `dur` 1.0, `rate` 0.5 |

  Example (a power raining onto someone): `"fx": [{"kind": "streaks", "at": "w3", "pos": [0, 0, 0], "color":
  "#ff8fd0", "dur": 2}, {"kind": "ring", "at": "w8", "pos": [2, 0, 0], "color": "#ff8fd0", "light": 400}]`.
  - Put body effects (`arcs`, `bubble`) at chest height: z 2.5 on a standing grown-up, z 0.8 on someone lying down.
  - Bright effects keep their colour at the default strengths. Raising `strength` washes them toward white.
  - `check` counts them as evidence for words like lightning, electric, sparks, shield, bubble, portal and glowing
    (`fx:<kind>` in `core/picture_words.json`).
  - Test any of them on any set: `FX=arcs,bubble SET=baseplate_night COLOR=#9b4dff LIGHT=800 python bounce/run.py
    bounce/scenes/fxtest.py --fps 24 --sheet-only --out <dir>`. Each effect gets a 1.5 s window, so render a few
    frames inside each.

## 4. Render

```
python bounce/tools/story_render.py bounce/clips/<name> --res 540x960 --samples 8 --jobs 4         # preview
python bounce/tools/story_render.py bounce/clips/<name> --res 1080x1920 --samples 8 --quality preview --jobs 4   # final (same as make_video.py final)
python bounce/tools/story_render.py bounce/clips/<name> --only-post        # re-grade / re-caption / re-mix only
```

Segments whose pictures can't have changed since the last render are reused, not drawn again (`segs/N/render_key.txt`
holds the fingerprint; `--force` redraws all). The summary line says how many were drawn and reused. To look at the
result: `python make_video.py review <name>` (one small sheet per minute) or `--beats 3,7` (only those beats).

Steps, in order:

1. Render the segments in parallel.
2. Join them.
3. Apply the vivid grade.
4. Generate foley and ambience.
5. Add one-word captions.
6. Mix: voice, music (`MUSIC_DB`), effects, ambience; -14 LUFS.
7. Write `out.mp4` and contact sheets.

The raw segment frames stay in `segs/` without grading or captions, so the look and the captions can change without
re-rendering.

## 5. Check before delivering

**The picture shows what the line says (rule 2026-11-19).** Every object, place and action a line names is on
screen in that line's shots, used the way the line says: the controller is in his hand, he is on the swing, the bike
goes down the stairs. A stand-in (a coloured box, the wrong place, a generic fall, someone standing with arms out)
does not count. Crowd sizes are the exception: "three thousand" only needs to look like a lot. Background:
the review of earlier videos.

`python make_video.py check <name>` now enforces it, together with the camera and collision problems from that review:

| tag | what it means | fix |
|---|---|---|
| PICTURE | the line names a word from `core/picture_words.json` and the beat stages none of its evidence | stage it (set, named prop, `hold` item, verb, face, creature); if it can't be built, rewrite the line BEFORE voicing. A beat may waive a word with `"not_shown": {"word": "why"}` (e.g. "the remote went missing"); every waiver is printed for the user |
| BACK | the subject's face is turned more than 80 deg from the lens | turn the subject toward the camera or move the camera (`waz` in front of the face) |
| BLOCK | a cast member or a box prop is between the lens and a subject | move the camera or the blocker |
| INSIDE | the camera is inside a body or prop | move the camera |
| EDGE / TINY | head out of frame or at the edge / subject under 12 % of the frame height | tighter size, recentre |
| CLIP | extras, crowd members or creatures pass through someone | spread the crowd (`gap`, `row`), move the creature |

Name props in `plan.json` (`"name": "lamp"`) so the check can see them; a named plain box is reported as a
placeholder. `preview` also runs `tools/frame_qc.py`, which flags frames that are almost one flat colour (the camera
inside a wall or counter). Then:

- Look at the contact sheets (`sheet_*.jpg`). Check that every shot shows the place the line names, that extras
  never block the hero, that no camera sits inside a wall or prop, and that the bus and other moving props read.
- Check `sfx.json` and `amb.json` exist. Run `ffprobe` on `out.mp4` and confirm 1080x1920, 30 fps (older clips 24), the right
  duration and an audio stream.
- You cannot hear the audio: say so, and list what was placed.

### Throwing-food kit: zoo animals, food props, throw, coins, field/street/shop/garage, flyover lands (2026-12)

Built for the throwing_food rebuild; all general.

- **Zoo animals** (`render/zoo.py`, plugged into `creatures.build`): use as creatures, `"turkeys": [{"id", "style",
  "at": [x, y, yaw], "scale", "walk", "speed", "show", "hide", "z", "z_keys"}]`. Heights at scale 1: `frog` 2.9
  (`frog:cool` = sunglasses + crown), `gorilla` 7, `fox` 3.6, `lion` 5, `penguin` 3.1 (light: 40 on screen is fine),
  `polar_bear` 5.2 (`polar_bear:sleep` curled, eyes shut, 1.8 tall: in the `bathroom` tub use z 1.3, scale 1),
  `trex` 10, `dragon` 10 (gold; `dragon:bow` head down, `dragon:fly` legs tucked, wings 18 wide; use scale 3-5),
  `shadow_beast` 27 (head and shoulders only, purple glowing eyes/cracks: hide its base behind mountains). An animal
  popping in: `"show": "wN"` plus a `dust` + `sparkle` fx and the `poof` sfx at the same time.
- **Food and coin props** (`render/foodlib.py` + `core/foodinfo.py`): hand props `carrot apple steak banana
  cheeseburger golden_cheese pizza_whole coin`; floor props `coin_pile coin_jar gold_pond pull_up_bar (bar at z 7.2)
  cheese_pedestal sun_lounger beach_umbrella distance_sign shop_counter mailbox`. Giant food = the same prop at
  `"scale": 15-30` with a `path` falling from z 120+ to the ground (shake, big dust, `boom` on the impact word).
- **`throw` verb**: `{"who", "do": "throw", "item": "carrot", "at": "w3" (release), "to": [x, y], "h": arc height,
  "dur": flight s, "scale": in-flight size (2-4 reads well), "stay": s on the ground (-1 = to the beat end, 0 = gone),
  "land": "none" for far throws, "trail": "#ffd34d" glowing sparks, "from": "w0" (start holding)}`. Wind-up 0.3 s before
  the release; whoosh sfx; dust + thud where it lands. Shots can't follow a flying prop: frame the throw medium, then
  cut to a wide frame box on the landing spot / the sky it crosses.
- **Chase shots** (`plan_story._track_shot`): `{"at", "track": "prop:<name>" | "creature:<id>", "size": "wide",
  "az", "box": [w, d, h] (creatures have no size: give one), "follow": 0.2-0.4}` frames the moving thing and the camera
  follows it in x, y and z. Use it for every throw (name the throw with `"name"` and track `prop:<name>`), walking
  animals ("walks up to the door"), flyovers and flying creatures. Cut away before a falling object hits the ground
  (the camera follows it into the ground). A throw = 3 cuts: thrower medium -> track the food -> the landing spot
  (frame box) with the animal arriving.
- **Light switch** (`render/fx_more.py`, 2026-12-14): `{"kind": "lights", "at": "w9", "group": "hall_lamp", "on": false,
  "dur": 0.04}` turns the set's lights AND glowing bulbs whose name starts with `group` off (or on) mid-shot; `dur` 0.4 =
  a fade. Build the look with that light ON. Groups in `family_upstairs`: hall_lamp, door_gap, desk_lamp, floor_lamp,
  kid_lamp, star_glow / glow_star (the ceiling stars). Pair it with props `light_switch` (hide) / `light_switch_off` (show).
- **Family-home props** (`render/homelib.py`): `room_door`, `room_door_kid` ("text" = the sign), `light_switch(_off)`,
  `mailbox_name`, `hairbrush` and `marker` (held), `step_stool` (stand on it: raised 1.3), `quilt` (over a sleeper, see LESSONS), `clock_1`..`clock_12` (wall clock at h:00), `plush_bunny`, `kid_drawing`,
  `folded_towels`, `scrawl_A..Z` = hand-written letters: show them one by one on the words to write a name on anything.
- **Toy bricks** (`render/bricklib.py`): `brick_city`, `brick_city_smashed`, `brick_pile`, `brick_tower_wobbly`, held
  `brick_red/blue/yellow`. Sounds made for these: `switch`, `scribble`, `brick_click`, `bricks_fall`, `vanish`, `kid_sing`,
  `kid_breath`.
- **Coins** (`render/fx_more.py`, beat `"fx"`): `coin_pop` (`pos`, `n`, `label` "+1" rises and fades),
  `coin_rain` (`pos` = ground centre, `area` [w, d], `n`, `dur`, `height`), `glint` (a soft glow ball that swells:
  treasure, magic food). Sounds: `coin`, `poof`, `fall_whistle`, `roar`, `boom`, `wings` (made with make_sfx, git-ignored).
- **Pull-ups**: pose arms up (`{"arms.swing": [172, 172]}`, `"keep": true`) under a bar, then alternate `fly` h 1.3 /
  0.15 with `"quiet": true` (see `pullups()` in the throwing_food make_plan.py).
- **Sets**: `throw_field` (throw circle at the origin, lane to -y, signs 10/25/100/1000 FT at x 4.8, river y -40, hill
  at y -115; throwers stand at (0, 0.6) yaw 180, film them at az 140-160), `bar_street` (road along y, pull-up bars at
  x +-9 every 12 studs: hangers face the road, yaw 90 on the right / -90 on the left, film at az = yaw), `food_shop`
  (counter at x -12, display pedestal top z 3 at (0, -6) under a sunburst), `garage` (sofa at (0, -11.6), door at y 2).
  Flyover lands for "it flew over ...": `fly_forest fly_desert fly_volcano fly_ocean fly_clouds haunted_carnival
  black_sun_land` (scenery +-150 studs; film a 70 x 50 frame box from height ~36 with the item's `path` crossing it);
  `night_stadium` (night football field, glow behind the mountains: giant food lands at the centre).
- **Picture check** now counts beat `fx` (`fx:<kind>`; `coin_pop` also counts as "pop") and knows the zoo animals,
  foods, `bar_street` (street) and `garage` / `capitol_plaza` / `driveway` (door).

### Night-story kit: indoor/outdoor sets, acting loops, spreading smile (2026-12)

Saved sets (`render/setlib/`, built in code; they are git-ignored, so `git add -f render/setlib/<set>.*` to keep one).
Test any of them with `settest.py` (`SET=<name> [LOOK=..] [AT=x,y,yaw] [CROWD=0] [ANGLES="size,height,az;.."]`).

| set | use it for | facts that matter |
|---|---|---|
| `night_town` | a red-brick promenade at night: lamp posts, houses, bare trees, a lit diner, a church tower with a clock | default look `city_night`; look keys `diner`, `clock` |
| `buddy_bedroom` | a kid's blue bedroom: bed, window, doorway, nightstand | bed at (3,-4.2), mattress top z 2.4, head toward -y; chair spot (-2.6,-3.6); room spans y -9..40; camera `az` must stay within about +-10 (it is a closed room) |
| `long_hallway` | a hotel-like hallway that goes on forever: doors every 13 studs, lamps every 14, a window far away at y -165 | ceiling is 13 high; camera `az` within about +-4; runs along y |
| `stairwell` | a long straight staircase climbing toward -y (rise 0.55 per 1.0 run, z = 0.55*(30-y)+0.6 at the feet) | see LESSONS "steep stairs"; az within about +-4 |
| `bathroom` | a pink-tile bathroom: tub at (0,-6.4) with its inside floor at z 0.7, window, sink | stand someone "in" the tub with `fly` `"h": 0.7` |
| `elder_porch` | a suburban porch in daylight: porch floor z 0.9, rocking chair spot (-4.5,-6.2), picket fence, neighbours' houses | default look `day`; a `dusk` look dict reads well |
| `dream_clouds` | a lilac cloud floor under a big moon and stars | nothing stands between the stage and the camera, so the camera never ends up inside a cloud |

Set helpers (`render/sets.py`): `Batch.beam(p0, p1, w, material, w1=None)` (a tapered square bar between two points),
`townhouse(...)` (a kid-scale two-storey house: door 3.4 x 6.8, windows 2.8 x 3.8), `bare_tree(...)`.

Props: `frying_pan` (held by the handle, a pancake in it, `hand`), `pancake_stack`, `stove`, `stopwatch` (held),
`alarm_clock`, `pillow`.

Acting:
- `loop` kinds `clap` (hands in front, brought together about 3 times a second; the whole class: one `loop` per
  person with the same `at`) and `flip` (cooking: the arm holding a pan lifts and dips). A cook: `{"do":"hold","item":"frying_pan","arm":"down"}` then `{"do":"loop","kind":"flip","at":0.3}`. Sound: `sizzle`, `applause`.
- `sit` takes `"sway": 0..1` (default 1 = the full rocking idle; use 0.1 for a person who just sits, or the whole
  cast rocks like a metronome).
- `"sfx": [["hum", "w5", 0.5, 6.0]]`: an optional 4th value plays only that many seconds of a long sample.

Faces: `spread1`, `spread2`, `spread3` (a smile that widens, unblinking). Swap them on three words:
`face(who, "spread1", "w6")`, `"spread2", "w9"`, `"spread3", "w11"`; draw them for a character with
`tools/draw_face.py <name> --only spread1,spread2,spread3` (the shared set is in `assets/generated/faces`).

Creature colours: the style string is `"grinner:skin=#hex;dark=#hex;eye=#hex;teeth=#hex;mouth=#hex;glow=N"`; the FIRST
separator must be `:` (with `;` there it silently turns into a turkey). Colours are 6-digit hex.

Looks can be a dict that tweaks a named look: `{"base": "room_night", "sat": 0.8, "exposure": 0.2}`.

### Endless town (2026-12, this_town)
A seamless endless zoom: ring towns inside ring towns, one season each, with no cuts. It is its own scene, not plan.json, so `check`
and the shot / face rules don't apply. How the loop works: header of `bounce/scenes/endless_town.py`. Approved example:
`projects/my-videos/this_town_rebuild/STATE.md` (all commands). To reuse it: change `SEASONS` (palettes), `house` / `tree` /
`season()` (what a town holds), `WALKERS`, `kid_coll` and `KID_AT` (the hidden kid); keep anything that moves a function of time
since its level's start, and walk cycles dividing the loop. `--period` = pictures per town (90 = 3 s, easier on the eyes than 75).
Sound, captions, mp4: `bounce/tools/endless_post.py` (`voice`, `video`; `check` proves frame N + 1 = frame 1 and no pops).
**Snow globe version** (`bounce/scenes/endless_globe.py`, a globe in a globe; final: `projects/my-videos/this_town_globe/STATE.md`): the
shape to prefer, calmer and only 14 s (4 globes of 3.5 s). What it taught:
- Keep a loop short (12-15 s), so people watch it through and again. No spinning, no name plate on the globe.
- Narration as one run-on take: `endless_post.py ramble`. Never put the big line right before the restart, it sounds like an ending:
  turn the sound round with `start_at` so the restart falls between two ordinary lines.
- Test the finished mp4 with `bounce/tools/seam_check.py`, not only the drawings. Music must loop in exactly the video's length.

### Film-set kit (2026-12, not_in_this_town)
The meta "it's all a film set" story. Approved example: `projects/my-videos/not_in_this_town_rebuild/make_plan.py`.
Every set below has its full layout (walls, zones, key coordinates) in the header of `render/setlib/<set>.py`:
read it before placing anything.
| set | what |
|---|---|
| `film_town` | toy town square that is a film set in a TV sound stage: zone A town (fountain (10,-14), NEVER OPEN THIS DOOR house (-20,-16)), B studio floor with cameras / director's chair (8,30), C grandma's living-room corner (52,30) with a chalkboard, D backstage (green flats, door at (0,-70)); `"variant": 2` = a second, differently painted town; crowd `lanes` at y 9.8, 13.8, -26.5, -30.5 |
| `dressing_room` | actor's dressing room (x -9..9, y -8..6), star door with a name plate, rack, mirror |
| `freezer_aisle` | supermarket frozen aisle; the unit at x 0 is an open lit recess for a `freezer_door` prop + monster (see LESSONS "The quality bar" for swinging it on its hinge) |
| `fishing_lake` | turquoise mountain lake with waterfall, cabin, dock; keep 12 studs round the origin clear for `rowboat` + `lake_eye` |
| `nested_stage` | sets inside sets seen from above, rings at half-width 30*2^k; frame each ring with a frame box and `el` 85; for the 1960 ring use `fov` 95 (camera far limit `clip_end` is 5000 studs: a wider lens keeps the camera inside it) |
| `stage_tower` | huge studio wall with a 22-flight zig-zag staircase to a dark void at z 222 |
| `phone_world` | Jerome on a giant phone screen held by a giant kid; thumbs at (+-20,-25), giant face centre (0,-79,66); look keys `screen_image`, `giant_eyes` |
| `apartment_night` | brick apartment block at twilight, every window someone staring at a phone |

Props (`render/filmlib.py`, sizes in `core/filminfo.py`): coffee_cup (`hold`, sits upright in the fist),
clapper_open / clapper_shut (words on the slate), script_page (words), megaphone, tennis_stick, fishing_rod,
sandwich, paint_roller, film_camera, light_stand, road_case (sittable), directors_chair, dolly_track, step_ladder,
rowboat, lake_eye (rise it with a path), freezer_door / freezer_door_frost (frost hides everything behind it),
soup_bowl, present_blue/purple/yellow, banner (words), warning_sign, chalkboard (`image`), comment_card(_b/_c/_d)
(words), count_card (words), pineapple_house, phone_frame.
Sounds made for it: clapper, alarm_ring, freezer_open, freezer_shut, phone_buzz, splash, growl, crunch.
Characters: jerome (lead, drawn faces), kid2, director, greensuit, plus this video's own copies with drawn faces
nitt_mom, nitt_dad, nitt_grandma, nitt_painter, nitt_crew.
New clips are 30 fps already. Draw drafts at the reference size with
`bounce/tools/story_render.py bounce/clips/<name> --res 720x1280 --samples 8 --quality preview --jobs 3`.
After a render, `tools/walk_check.py bounce/clips/<name> [--segs 3,7]` casts rays from every walking body and lists
anyone passing through scenery (trees, benches, stair rails); seated or near-still bodies are skipped.

### Watcher kit: screens that play films, worlds, exact camera moves (2026-12, fourth_wall)
Someone who watches every world from a control room and speaks to the viewer. Worked example:
`projects/my-videos/fourth_wall_rebuild/` (`make_feeds.py` -> `make_movies.py` -> `make_plan.py`).

| set | use it for | facts that matter |
|---|---|---|
| `watch_room` | a neon control room with five big monitors, a console, a swivel chair | look keys `screens`, `chair_yaw`, `globes`, `chair`; sit with `{"do": "sit", "on": "here", "h": 2.3, "seated": true}` at `[0, 0, 180]` |
| `world_void` | the dark between worlds: `"mode": "portal"` (a gateway someone walks into) or `"worlds"` (a cloud of planets and glass globes, `"burst": [t0, t1]` pops them in) | no actors needed in `worlds` |
| `fair_ground` | a magical night fair: turning Ferris wheel and carousel, FREE ADMISSION arch, FREE PRIZES booth | look key `turn` = speed; lamp poles at x +-9 |
| `dj_arena` | a neon DJ battle with a bobbing crowd of about 250 and sweeping lights | actors in x +-8, y 2..16; DJs need `raised` 1.2 |
| `bone_door` | a skeleton hand opens a dark front door | look keys `open_from`, `open_to`, `open_t0`, `open_t1` |
| `dusk_street` | a violet suburban street at dusk, very long, with a lit window nook to stand in | lanes at x 0, +-4.8, +-9.3; pavement x +-9..15 is `raised` 0.35; nook person at `[-22, 6, -90]` `raised` 0.3 |
| `neon_bedroom` | a viewer at night in a gaming chair; look key `phone` = a big phone that plays pictures | sit `"on": "here", "h": 2.2` at `[0, -2, 0]` |

Full layouts are in each set file's header.
- **A screen that plays a film:** film it first as its own small clip, save the pictures as `clips/<name>/movies/<film>/0001.jpg`...
  at the video's frame rate, then `"screens": {"main": [[0, "clip:movies/a/0001.jpg"], ["@w5", "clip:movies/b/0001.jpg"], ["@w9", "off"]]}`.
  `"@w5+0.2"` in any look value = that word's time. Old videos' `segs/N/frames` make good "other towns".
- **`bounce/kits/worldkit.py`**: screens, film-in-a-globe, portals, planets, soft glows, the eye mark, glowing avatar
  parts (accessory ids that start with `glow`). Kits live outside `bounce/render`, so changing one only redraws videos
  whose sets use it (the set file must contain the comment `bounce_kits`).
- **Exact camera moves:** shot `{"at": 0, "rail": [[t, [x,y,z], [tx,ty,tz], fov], ...], "ease": "smooth|linear|out|spline"}`. `spline`
  flows through 3+ keys. To pull OUT of a screen, start where the screen's 9:16 middle strip fills the picture (strip height 10,
  fov 50: 10.7 studs away). `check` complains about long shots: fine when the move is the point.
- **post_fx kinds:** `glitch` (broken signal), `screen_edge` (the picture is a monitor), `black`.
- **Captions landing on faces?** Put `{"base": 0.72}` in `<clip>/caption_style.json` (0.61 = the house height) and run
  `story_render.py ... --only-post`. Also `"last_hold": 0.3` = the final word goes away before a cut to black.
- **Quick look:** `python bounce/tools/story_stills.py bounce/clips/<name> [--segs 1,4]` draws 4 small pictures a second on overview
  sheets in `<clip>/stills/`. Do this before every first render: it finds bad framing in minutes.
- Characters: `watcher` (glowing eyes, hood), `ringmaster`, `viewer`, `storykid`, all with 28 drawn faces.

### Fluid motion: smooth, living characters (THE STANDARD for every new video since 2026-12-15)

On by itself in every video started with `make_video.py new`: its `story.py` sets `plan_story.FPS, plan_story.MOTION = 30,
"fluid"` (a hand-written story.py needs that line too). Plan `"motion": "classic"` turns it off. Videos from before keep their
own story.py and bake exactly as they did. Code: `bounce/core/fluid.py` (timing, life, elbows, knees,
blinks, mouths) and `blender/fluid_limbs.py` (bends the limbs while drawing).

**Standard drawing (user's choice, 2026-12-15): 30 fps, 8 samples, preview lighting.** Measured on santa_and_mom: the fluid
animation itself costs under 1%; 60 fps doubles the time, 16 samples and final lighting about 3x together. The whole 66 s video: 12 min 45 s
start to finish at 1080x1920, about 7 min at 720x1280 (it was 65 min at 720x1280 / 60 fps / 16 / final, part of it queueing). Use 60 fps or
`--light final` only when the user asks.

For each video:

1. plan.json top level: `"narrator": "<cast name>"`: that one moves a little more.
2. blink and mouth pictures: `tools/draw_face.py` now draws them with every full set (and saves the options in
   `faces/look.json`). `check` reports characters without them (FACES) and drawing is refused. For an older
   set add them with `--blinks <the same options>`; if the options are lost, draw the lead a new full set on a COPY of the
   character, so older videos keep their faces.

What you get without asking: poses that travel and settle instead of snapping, a small wind-up before big moves, breathing
and weight shifts, heads that pulse on the spoken words, knees that bend in walks, crouches and landings, blinks, `talk` /
`joy` / `scream` mouths that move, a tremble on screams.

What to write differently:
- Poses can bend elbows: `"arms.bend": 70` (0 straight .. 100). Swing lifts the upper arm forward, twist turns the forearm
  across the body, `raise` opens it outward. `hands_on_head`, `hips`, `shrug`, `facepalm`, `think`, `shush`, `arms_crossed`,
  `hug_self` already use it. An arm that holds a prop stays straight, so framed props do not move.
- The story sets how much people move. In lively scenes 2-3 small actions per shot (look, gesture, react) beat one long pose;
  in calm, tense or sad ones one slow action and a held look is right, and breathing and blinks keep it alive. While someone
  talks, alternate two gestures, tick a finger wag with 3-4 poses 0.2 s apart, wind up 0.24 s before a shout (`huss()` in santa's make_plan.py).
- Walks and turns take longer than before (a turn ~0.35 s): start turns 0.15-0.25 s earlier, start runs closer. Run `check` again.
- A still freeze is now a choice: use the `still` verb ("Santa froze").
- Before drawing, run `python bounce/tools/jitter.py bounce/clips/<name>`: it lists every sudden change of speed in the camera, bodies
  and limbs. It caught a shake that hopped every few frames and legs that popped at each running step; stills showed neither.
- Judge MOVEMENT, not stills: look at a strip of every 6th frame of each beat (`python bounce/tools/motion_strip.py bounce/clips/<name> <beat> out.jpg`), and watch for one-frame
  flashes at cuts (something crossing the lens).

### Christmas kit (2026-12, santa_and_mom)
Sets (read each file's docstring for coordinates): **snow_lane** (snowy village street at night: red hero house with a
porch, an openable-looking upstairs window and a porch roof people can stand on (`"raised": 11.6`), a neighbour's blue
house, a NIGHT SHIFT factory, strings of bulbs, road for vehicles; porch actors need `"raised": 0.3`), **xmas_living**
(family living room: couch seats couch1..3, fireplace, tree, hall doorway at x 12; look keys `table`, `fire` false),
**xmas_hall** (upstairs landing with a closed, lit door to listen at + a staircase at x 30..50: climb with `walk` along
x plus `fly` `"ease": "linear", "quiet": true`; each step is 1.5 long and 0.6 high).
Props (`render/xmaslib.py`, sizes `core/xmasinfo.py`): held: `santa_letter:TEXT`, `flower_bouquet`, `chocolate_heart`,
`tiny_dress`, `nice_list:TEXT`, `gold_key`, `gift_red`, `candy_cane`, `cereal_spoon` (with `eat`), `sack_hand`
(`"arm": "down"`). Placed: `gift_sack`, `gift_sack_open` (spilled), `mail_truck` (front +x), `wreath`, `mistletoe`
(string top at z 4.6 x scale), `santa_hat`, `santa_beard`, `blue_slippers`, `love_heart`, `cross_mark` (a big X),
`hall_sign` ("text"). `cereal_box` now takes "text" (its red band).
- **Keep reds readable:** the living room rug is navy so red pyjamas and Santa suits stand out. Look that works:
  `{"base": "room", "exposure": 0.18, "ambient": {"color": "#fff0e0", "strength": 0.5}}`; camera height 4.9 close, 5.8 medium,
  7+ for groups (lower shows mostly ceiling). Held `gold_key` stands upright, ring at the hand.
- **A clock that spins ("all night"):** `clock_dial` + `clock_hour` + `clock_minute` at one pos, yaw 90; the hands get a
  `path` whose 6th value (pitch) runs to -2160 / -300.
- **Something comes off a person (beard, wig, mask):** two avatars, with and without it, at the same spot. On one word
  `hide` the first, `show` the second and the loose prop, whose `path` falls to the floor.
- **Same person, two outfits (the reveal):** shoot both in the same pose, size and az on neighbouring shots (a match cut).
- Sounds made: sleigh_bells, ho_ho, truck_stop, kiss, wrap_paper, clock_fast, woman_scream, dog_huff, step_snow.

## 6. Assets added for this pipeline

| path | what |
|---|---|
| `assets/sfx/` | 141 sounds: CC0 Kenney packs and BigSoundBank. See `LICENSES.md`; rebuild with `tools/build_sfx_lib.py`. |
| `assets/fonts/Fredoka-var.ttf` | Caption font (OFL, Google Fonts). |
| `bounce/clips/<name>/audio/music.(wav|mp3)` | Optional. Your own instrumental. Without one, a soft synth bed is made automatically. |

## 7. Translated versions (dubs)

A dub reuses the finished clip's staging and its music (never regenerate the music). Make `bounce/clips/<name>_es/`
with `beats_es.json`: `{"source": "<name>", "lang": "es", "signs": {"3 DAYS": "3 DÍAS"}, "beats": [one translated line
per source beat]}`. Put the same narrator's translated voice at `audio/vo_raw.mp3` (or pick a voice that speaks that language in
settings.json, e.g. edge `es-MX-JorgeNeural`; dubs also need `pip install faster-whisper`), then:

    python make_video.py dub <name>_es      # tidy voice, align words (faster-whisper), stretch the staging per beat
    python make_video.py check <name>_es    # stretched beats can break the 3 s shot limit or end a hug early: fix in
    python make_video.py final <name>_es    # <name>_es/plan.json (a copy; the source stays as it was)

Captions come from `captions.json` (the spoken language); `timings.json` keeps the source words so every `wN` still
lands in its beat. Spanish runs ~15 % longer than English: expect the 1.25x speed cap.
