# Characters

The easiest way: **tell Claude who you want** ("make a gym coach with a beard and a red shirt"). It runs everything
below for you. This page is for when you're curious, or want to use your own Roblox clothes.

**33 characters come ready to use.** See them all in `assets/cast_lineup.jpg`, or list them:

```
python make_video.py cast
```

## Way 1: Mix and match (easiest, no account, works offline)

Take a character and swap their shirt, pants, hair or skin with pieces from other characters:

```
python new_character.py coach --like dad --shirt-from principal --hair-from gary --skin brown --height 1.15
```

| option | what it does |
|---|---|
| `--like ben` | start from Ben |
| `--shirt-from mia` | wear Mia's shirt |
| `--pants-from dad` | wear Dad's pants |
| `--hair-from zoe` | Zoe's hair (and hats) |
| `--bald` | no hair or hat |
| `--skin tan` | light, fair, tan, brown, dark, yellow (classic Roblox), green, blue, or a colour like `#E0AC86` |
| `--height 1.15` | 1.0 = kid, 1.1-1.2 = grown-up, 2.0+ = a giant. Only shows when the plan has `"heights": true` |
| `--role "the coach"` | a note about who they are |

Then see them: `python tools/cast_picture.py coach` (saves `cast_lineup.png`).

> Making characters needs **Roblox installed** on your computer (free from roblox.com/download), because the body
> shapes come from it. Making videos with the existing characters doesn't need it.

## Way 2: Your own clothing picture

If you have a Roblox shirt or pants template image (a .png, 585x559 pixels; you can draw your own):

```
python new_character.py sam --like ben --shirt my_shirt.png --pants my_pants.png
```

**No picture? Draw one from colours.** For outfits the shop doesn't have (a hero suit, a uniform, a lab coat, a team
kit), `tools/make_outfit.py` draws a plain template:

```
python tools/make_outfit.py shirt assets/outfits/solar_shirt.png --torso "#fbfbf8" --arms "#f28c1b" --belt "#f28c1b" --buckle "#f6c445" --emblem sun
python tools/make_outfit.py pants assets/outfits/solar_pants.png --legs "#fbfbf8" --boots "#f28c1b" --belt "#f28c1b"
python new_character.py solar --like ben --bald --hair 14327068571 --shirt assets/outfits/solar_shirt.png --pants assets/outfits/solar_pants.png
```

Emblems: sun, star, bolt, circle. Also `--cuffs`, `--collar`, `--stripe`. `assets/outfits/` is not shared (git-ignored),
like the characters.

## Way 3: Use any Roblox item (needs a free Roblox API key)

Roblox only lets programs download clothing with a key. An **API key** is Roblox's official, safe way: it is NOT
your password, it can only do what you allow, and you can delete it any time.

> **Never give anyone your password or your browser "cookie" (.ROBLOSECURITY).** Anyone who asks for those, or a
> tool that needs them, can steal your account. This project never asks for them.

**Make the key (about 3 minutes):**

1. Go to **https://create.roblox.com/dashboard/credentials** and sign in to Roblox.
2. Click **Create API Key**.
3. Name it `town-story-engine`.
4. Under **Access Permissions**, open **Select API System**, pick **legacy-asset**, click **Add API System**, then
   in **Select Operations** tick **manage**.
5. Under **Security**, in **Accepted IP Addresses**, add `0.0.0.0/0` (means "from any computer"; or your own IP
   if you know it).
6. Pick an expiration date if you like, then click **Save & Generate Key**.
7. Click **Copy Key to Clipboard**. (You only see it once.)
8. Open the file **`keys.env`** in this folder (with Notepad), paste it after `ROBLOX_API_KEY=` so the line looks
   like `ROBLOX_API_KEY=abc123...`, and save. **Don't paste it into a chat.**

It must be a key on **your own** account (keys made for a group don't work for this).

**Use it:** the catalog id is the number in an item's web address: roblox.com/catalog/**6456894334**/Cool-Shirt

```
python new_character.py sam --like ben --shirt 6456894334 --pants 6460587931 --hair 119537025570923
python new_character.py sam --copy-user SomeRobloxName      # copies what that account is wearing
```

**If it says "refused the API key":** check step 4 (legacy-asset, manage) and step 5 (IP addresses), and that the
key hasn't expired. Delete the key at the same page any time to turn it off.

## Finding items in the Roblox shop (no browser needed)

`tools/shop_search.py` searches the Roblox catalogue and saves a picture grid of the results, so you can look at
the items and pick ids. It needs no key (searching is public); building the character afterwards needs the key.

```
python tools/shop_search.py "white hair" --kind hair --n 24 --out hair.jpg
python tools/shop_search.py "plaid shirt" --kind shirt --out shirts.jpg
python tools/shop_search.py "roblox sad face" --kind decal --out sad.jpg      # faces (see below)
```

It prints `index  id  favourites  name` and writes the grid. `--kind` can be shirt, pants, hair, face, hat, decal or
any.
- **Pick by the picture, not the name.** The search matches words, so "white hair" also returns hair bows.
- **Avoid "head" items for hair** (for example "Old Man Head"). They are a whole head with a painted face, so the face can
  never change. Pick hair-only items.
- Favourites (`fav`) are a rough quality signal.

Newer 3D items (mesh format v6/v7, most hair made after 2023) need the `DracoPy` package. `setup_check.py --fix`
installs it.

## Faces: each character has their own, and they change with the mood

A video asks for a face by expression name (`"face": "happy"` in a plan, or `A.pose(a, t, "neutral", face="sad")`).
The renderer looks for the picture in this order:

1. `assets/avatars_classic/<character>/faces/<expression>.png`: that character's own face (from the shop).
2. `assets/generated/faces/<expression>.png`: the shared faces everyone else uses.

**One face that never changes** (a mascot, a creepy always-smiling hero): copy a single picture to every
expression name the story uses, e.g. the classic smile from `assets/avatars_classic/red/face.png` scaled to
1024x1024 as `faces/neutral.png`, `happy.png`, `talk.png`....

If the character has their own `neutral.png`, that is also their resting face when no expression is set. So give
each main character their own set, and the extras keep the shared faces.

**Expression names** (the shared set; use the same names for own faces): neutral, happy, joy, grin, smug, sad, cry,
sob, teary, worried, shock, terror, scream, angry, furious, evil, sus, love, blushing, sleep, pain, dizzy, talk,
creepy, blank, plus spread1, spread2, spread3 (a smile that widens: swap them on three words). A character only needs the ones their story uses. Anything missing falls back to the shared face.

**Drawing a face set (fastest, most distinctive).** `tools/draw_face.py` draws all 25 expressions in one
consistent style, no key needed. Pick a different look per character:

```
python tools/draw_face.py hero --eyes round --iris "#7a4a24" --eye-size 1.2 --brows thick --freckles --sheet look.png
# a full set includes the blink + half-open mouth pictures; add them to an OLDER set with: --blinks + the same options
python tools/draw_face.py dad --eyes dot --glasses --glasses-color "#222222"     # drawn glasses on every expression
python tools/draw_face.py santa --raise-by 95     # whole face higher, so a beard does not cover the mouth
python tools/draw_face.py host --eyes anime --iris "#b46cf5" --lashes --brows thin --brow-color "#6b21a8" --blush
python tools/draw_face.py elder --eyes dot --eye-size 0.85 --brows bushy --brow-color "#f4f4f4" --wrinkles
```

Eyes: round (white with a coloured iris), anime (tall shiny iris), dot (classic), sleepy. Brows thin/thick/bushy/
none in any colour; freckles, blush, lashes, wrinkles. `--sheet` saves every expression on one picture to look at.
Extra expressions (2026-12-14, drawn sets only): `rage` (an ANGRY scream with teeth; `scream` alone reads as fright) and
`gritted` ("it's fine" through the teeth). Angry eyelids now slope down toward the nose; sets drawn before that date
look sad when angry under a fringe: redraw with the character's own options plus `--only angry,furious,evil,rage,gritted`.
The main character should get the biggest, most memorable eyes (`--eye-size 1.2`) and a mark of their own
(freckles, a brow colour).

**Two rules from the approved quality bar (2026-12-14, not_in_this_town):**
- A lead never gets `--eyes sleepy`: it makes every expression (neutral, happy, talk, worried) look half-asleep,
  and the video reads as flat. Use round or anime eyes, `--eye-size 1.15` or more.
- Every side character who is on screen for a line gets a drawn set too. If they are a shared cast avatar (mom,
  dad, grandma...), don't redraw theirs (older videos would change): copy the folder as `<prefix>_<name>`, set
  `"name"` in its avatar.json to the new name, and draw on the copy (e.g. `nitt_mom`).

**Getting faces from the shop.** Classic faces aren't sold any more (they became 3D heads), so use **decals**:
flat face pictures people upload to the Creator Store.

```
python tools/shop_search.py "roblox angry face" --kind decal --n 18 --out angry.jpg      # look, pick an id
python tools/get_face.py <decal id> --for sam --as angry
```

`get_face.py` does the rest:
- downloads the picture (needs the API key);
- makes the background see-through by filling in from the edges, so eye whites inside outlines stay;
- crops to the drawing and places it where faces sit on the head (1024x1024, centred at 512,545).

Options:
- `--scale 0.85` makes the features smaller.
- `--drop 50` moves them down (pixels).
- `get_face.py <id> out.png` saves anywhere, for trying faces out.

**How to pick a set that looks like one person:**
- Choose one drawing style per character, for example dot eyes, brown eyes with brows, or the "man face" with
  brows. Search words that work: chill, smirk, angry, sad, shocked, evil grin, crying, happy, scared, "man face".
- Each character should get a different style, so the cast doesn't share one face.
- Use one picture for nearby names: happy and joy can be the same picture, and so can angry and furious, or cry
  and sob.

**Check them:** render a close-up of every character in several moods, one row per character.

```
CAST=sam,mia FACE=neutral,happy,angry,sad,shock python bounce/run.py bounce/scenes/casttest.py --fps 24 --sheet-only --out <dir>
blender -b --python bounce/render/blender_render.py -- <dir>/bake.json <dir>/r --res 540x960 --samples 16 --frames 3-3
```

Each face is held for 4 frames; render frames 3, 7, 11, ... (the 3rd frame of each), because the cut between
faces blurs.

## Hoods, masks and armour (a hooded or masked hero)

Never build a hero's clothes out of boxes in code: next to real Roblox clothes it looks like a Blender model. Get them
from the shop. Worked example: `projects/my-videos/fourth_wall_rebuild/build_watcher.py` (the `watcher`).
- Search words that work: "oversized hoodie hood", "hooded hoodie head" (kind hat), "cyber visor" (kind face), "half face mask",
  "techwear jacket" (kind shirt), and **"[R6] techwear" / "tactical"** for real 3D armour that fits our blocky bodies
  (one item for the body, one for each arm). Plain 3D jackets ("layered clothing") do not fit: avoid them.
- A cropped shirt shows skin at the waist: give the character a dark `--skin`.
- The shop's colours are often too dark or too grey: multiply the item's picture by a colour (see `recolor`). Dark enough to be
  mysterious, light enough that straps and folds still show at night. Test in the darkest set he visits.
- Anything whose id starts with `glow` shines in sets that call `worldkit.glow_parts()`: visor, eye marks.
- Eyes behind a mask must sit ABOVE the mask's edge, or every expression looks cut off. Angry = OUTER ends up, like \\ /.

## Hair that covers the eyes

Messy or emo hair often hangs over the eyes, and then no expression reads. Shorten it:

```
python tools/lift_hair.py sam --amount 0.25                    # every head accessory
python tools/lift_hair.py sam --id <hair id> --amount 0.25     # just the hair, not glasses or a hat
```

- The top of the hair stays and the lower edge moves up.
- It changes the built `avatar.json`. Running it again lifts more. Rebuilding with `new_character.py` undoes it.
- If the hair still sits low, place the face lower too: `get_face.py ... --scale 0.85 --drop 50`.
- A hat that disappears inside big hair can be made bigger and raised by editing that accessory's `verts` in
  `avatar.json`. A flat cap over thick hair needed scale 1.18 and +0.22 up.

## Where characters live

- `avatars_classic/<name>.json`: the recipe (skin colours, shirt, pants, accessories).
- `assets/avatars_classic/<name>/`: the built character the renderer uses.
- `assets/avatars_classic/<name>/faces/`: that character's own expressions (optional, see "Faces").
- `assets/avatars_classic/<name>/extras.json`: extra things they always wear. Now: a cape,
  `{"cape": {"color": "#d9480f", "inner": "#f6f1e7", "length": 3.6}}` (superheroes; it flutters in the wind).
- `assets/generated/faces/`: the shared expressions.
- `assets/cache/`: downloaded Roblox files (everything the bundled characters need is already here).

Downloaded items and faces are other people's uploads, so new ones stay out of the public repo (git-ignored). Each
person downloads their own with their key.
