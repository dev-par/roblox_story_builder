"""Shorten hair that hangs over a character's eyes, so their face (and its expressions) can be seen.

    python tools/lift_hair.py sam                  squash every head accessory up toward its top by 18%
    python tools/lift_hair.py sam --id <hair id> --amount 0.25

The hair keeps its top where it is and its lower edge (fringe, sides) moves up. Run it once; running again lifts
more. To undo, rebuild the character with new_character.py.
"""
import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser()
ap.add_argument("name")
ap.add_argument("--id", type=int, help="only this accessory (default: every accessory on the head)")
ap.add_argument("--amount", type=float, default=0.18, help="0.18 = lower edge moves 18%% of the hair's height up")
a = ap.parse_args()

path = os.path.join(ROOT, "assets", "avatars_classic", a.name, "avatar.json")
d = json.load(open(path))
done = 0
for acc in d.get("accessories", []):
    if acc.get("part") != "Head" or (a.id and acc["id"] != a.id):
        continue
    top = max(v[1] for v in acc["verts"])
    k = 1.0 - a.amount
    acc["verts"] = [[x, round(top - (top - y) * k, 5), z] for x, y, z in acc["verts"]]
    done += 1
    print("lifted", acc["id"], acc.get("name", ""))
if not done:
    raise SystemExit("no head accessory found on %s" % a.name)
json.dump(d, open(path, "w"))
