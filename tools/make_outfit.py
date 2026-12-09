"""Draw a simple Roblox shirt or pants template (585x559 .png) from solid colours, for outfits the shop doesn't have:
hero suits, uniforms, team kits, jumpsuits, lab coats.

    python tools/make_outfit.py shirt out.png --torso "#ffffff" --arms "#f28c1b" --belt "#f28c1b" --emblem sun
    python tools/make_outfit.py pants out.png --legs "#ffffff" --boots "#f28c1b" --belt "#f28c1b"

Then: python new_character.py <name> --like <someone> --shirt out.png --pants out2.png

Shirt options: --torso, --arms (sleeve colour), --cuffs (hand-end band), --belt (band at the waist, with a star buckle
if --buckle), --emblem sun | star | bolt | circle | none, --emblem-color, --collar (a band at the neck), --stripe
(a centre stripe down the front, e.g. a lab coat's opening).
Pants options: --legs, --boots (lower 40 % of each leg), --belt, --stripe (a stripe down the outside of each leg).
Colours are "#rrggbb". The layout is the standard Roblox template (torso front at 231,74 128x128, arms at y 289-549).
"""
import argparse
import math

from PIL import Image, ImageDraw

W, H = 585, 559
TORSO = dict(front=(231, 74, 128, 128), back=(427, 74, 128, 128), left=(165, 74, 64, 128), right=(361, 74, 64, 128),
             top=(231, 8, 128, 64), bottom=(231, 204, 128, 64))
# each limb: 4 sides 64x128 at y 355, plus top (y 289) and bottom (y 485) 64x64 squares
LIMBS = dict(right=dict(sides=[(19, 355), (85, 355), (151, 355), (217, 355)], top=(217, 289), bottom=(217, 485)),
             left=dict(sides=[(308, 355), (374, 355), (440, 355), (506, 355)], top=(308, 289), bottom=(308, 485)))


def rect(d, r, col):
    x, y, w, h = r
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=col)


def star(d, cx, cy, r, col, points=5):
    pts = []
    for k in range(points * 2):
        a = -math.pi / 2 + math.pi * k / points
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def emblem(d, kind, cx, cy, col):
    if kind == "sun":                                       # a rising half sun with rays
        for k in range(9):
            a = math.pi + math.pi * k / 8
            d.line([(cx + 20 * math.cos(a), cy + 20 * math.sin(a)), (cx + 38 * math.cos(a), cy + 38 * math.sin(a))],
                   fill=col, width=7)
        d.pieslice([cx - 22, cy - 22, cx + 22, cy + 22], 180, 360, fill=col)
        d.rectangle([cx - 30, cy + 3, cx + 30, cy + 9], fill=col)
    elif kind == "star":
        star(d, cx, cy, 30, col)
    elif kind == "bolt":
        d.polygon([(cx + 6, cy - 34), (cx - 18, cy + 4), (cx - 2, cy + 4), (cx - 8, cy + 34), (cx + 18, cy - 6),
                   (cx + 2, cy - 6)], fill=col)
    elif kind == "circle":
        d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=col)


def shirt(a):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r in TORSO.values():
        rect(d, r, a.torso)
    for limb in LIMBS.values():
        for (x, y) in limb["sides"]:
            rect(d, (x, y, 64, 128), a.arms)
            if a.cuffs:
                rect(d, (x, y + 110, 64, 18), a.cuffs)
        rect(d, (*limb["top"], 64, 64), a.arms)
        rect(d, (*limb["bottom"], 64, 64), a.cuffs or a.arms)
    if a.belt:
        for k in ("front", "back", "left", "right"):
            x, y, w, h = TORSO[k]
            rect(d, (x, y + h - 18, w, 18), a.belt)
        if a.buckle:
            fx, fy, fw, fh = TORSO["front"]
            star(d, fx + fw / 2, fy + fh - 9, 11, a.buckle)
    if a.collar:
        for k in ("front", "back"):
            x, y, w, h = TORSO[k]
            rect(d, (x + 34, y, w - 68, 10), a.collar)
    if a.stripe:
        x, y, w, h = TORSO["front"]
        rect(d, (x + w // 2 - 5, y, 10, h), a.stripe)
    if a.emblem != "none":
        x, y, w, h = TORSO["front"]
        emblem(d, a.emblem, x + w / 2, y + h * 0.42, a.emblem_color)
    return im


def pants(a):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r in TORSO.values():                                 # the hips (pants cover the torso's lower part)
        rect(d, r, a.legs)
    for limb in LIMBS.values():
        for i, (x, y) in enumerate(limb["sides"]):
            rect(d, (x, y, 64, 128), a.legs)
            if a.boots:
                rect(d, (x, y + 77, 64, 51), a.boots)
            if a.stripe and i in (0, 2):
                rect(d, (x + 27, y, 10, 128), a.stripe)
        rect(d, (*limb["top"], 64, 64), a.legs)
        rect(d, (*limb["bottom"], 64, 64), a.boots or a.legs)
    if a.belt:
        for k in ("front", "back", "left", "right"):
            x, y, w, h = TORSO[k]
            rect(d, (x, y + h - 18, w, 18), a.belt)
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["shirt", "pants"])
    ap.add_argument("out")
    ap.add_argument("--torso", default="#ffffff")
    ap.add_argument("--arms", default="#ffffff")
    ap.add_argument("--cuffs", default=None)
    ap.add_argument("--legs", default="#ffffff")
    ap.add_argument("--boots", default=None)
    ap.add_argument("--belt", default=None)
    ap.add_argument("--buckle", default=None, help="star buckle colour on the belt")
    ap.add_argument("--collar", default=None)
    ap.add_argument("--stripe", default=None)
    ap.add_argument("--emblem", default="none", choices=["sun", "star", "bolt", "circle", "none"])
    ap.add_argument("--emblem-color", default="#facc15")
    a = ap.parse_args()
    (shirt if a.kind == "shirt" else pants)(a).save(a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
