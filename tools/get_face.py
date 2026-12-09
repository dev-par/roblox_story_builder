"""Download a Roblox face decal (Creator Store image) as an engine face (1024x1024, see-through background).

    python tools/get_face.py <decal id> <out.png>
    python tools/get_face.py <decal id> --for sam --as happy     -> assets/avatars_classic/sam/faces/happy.png

Find decal ids with: python tools/shop_search.py "roblox sad face" --kind decal
Faces with a solid background (white, grey) get it removed by filling in from the edges, so eye whites and teeth
inside the outlines stay. Needs ROBLOX_API_KEY (keys.env) like any Roblox download.
"""
import argparse
import io
import os
import re
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "rbx"))
import fetch  # noqa: E402


def image_of(decal_id):
    """Decal asset -> the image it shows (a decal is a small file pointing at an image asset)."""
    data = fetch.fetch(decal_id)
    if data[:4] == b"\x89PNG" or data[:3] == b"\xff\xd8\xff":
        return Image.open(io.BytesIO(data))
    ids = re.findall(rb"(?:id=|rbxassetid://)(\d{4,})", data)
    if not ids:
        raise RuntimeError("decal %s: no image inside" % decal_id)
    return Image.open(io.BytesIO(fetch.fetch(int(ids[0]))))


def clear_background(im, tol=40):
    """Make the background see-through: flood-fill from the border over pixels close to the border colour."""
    a = np.asarray(im.convert("RGBA")).astype(np.int16)
    if (a[..., 3] < 250).mean() > 0.05:          # already see-through
        return Image.fromarray(a.astype(np.uint8))
    h, w = a.shape[:2]
    border = np.concatenate([a[0, :, :3], a[-1, :, :3], a[:, 0, :3], a[:, -1, :3]])
    bg = np.median(border, axis=0)
    near = np.abs(a[..., :3] - bg).max(axis=2) <= tol
    seen = np.zeros((h, w), bool)
    stack = [(y, x) for x in range(w) for y in (0, h - 1)] + [(y, x) for y in range(h) for x in (0, w - 1)]
    while stack:
        y, x = stack.pop()
        if 0 <= y < h and 0 <= x < w and not seen[y, x] and near[y, x]:
            seen[y, x] = True
            stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    a[..., 3][seen] = 0
    return Image.fromarray(a.astype(np.uint8))


def fit_layout(im, box=(620, 600), centre=(512, 545)):
    """Crop to the drawn features and place them where the engine's faces sit on the 1024x1024 head picture,
    so every downloaded face is the same size on the head however big the original drawing was."""
    im = im.crop(im.getbbox() or (0, 0) + im.size)
    k = min(box[0] / im.width, box[1] / im.height)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    out.paste(im, (centre[0] - im.width // 2, centre[1] - im.height // 2), im)
    return out


def get_face(decal_id, out, scale=1.0, drop=0):
    im = clear_background(image_of(decal_id))
    a = im.split()[-1].point(lambda v: 255 if v > 20 else 0)   # bbox ignores faint fringe
    im = im.crop(a.getbbox() or (0, 0) + im.size)
    im = fit_layout(im, box=(round(620 * scale), round(600 * scale)), centre=(512, 545 + drop))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("decal", type=int)
    ap.add_argument("out", nargs="?")
    ap.add_argument("--for", dest="who", help="character name: saves into their own faces folder")
    ap.add_argument("--as", dest="expr", help="expression name (neutral, happy, sad, angry, shock, ...)")
    ap.add_argument("--drop", type=int, default=0, help="move features down this many pixels (for hair that covers the eyes, try 80)")
    ap.add_argument("--scale", type=float, default=1.0, help="bigger/smaller features than standard (e.g. 0.85)")
    a = ap.parse_args()
    out = a.out or os.path.join(ROOT, "assets", "avatars_classic", a.who, "faces", a.expr + ".png")
    print("face ->", get_face(a.decal, out, a.scale, a.drop))
