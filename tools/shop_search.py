"""Browse the Roblox shop (public catalog search, no key or login) and lay the results out as a picture grid.

    python tools/shop_search.py "pink shirt" --kind shirt [--n 24] [--out sheet.jpg]

kind: shirt (classic shirts), pants (classic pants), hair, face (glasses, masks), hat, decal (Creator Store
images, e.g. faces: "angry face"), any.
Prints one line per item (grid number, id, favourites, name) and writes the grid (default: shop_<kind>.jpg in the
current folder). Use the ids with new_character.py --shirt / --pants / --hair.
"""
import argparse
import io
import json
import os
import time
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont

UA = {"User-Agent": "town-story-engine"}
SUB = {"shirt": ("Clothing", "ClassicShirts"), "pants": ("Clothing", "ClassicPants"),
       "hair": ("Accessories", "Hair"), "face": ("Accessories", "FaceAccessories"),
       "hat": ("Accessories", "HeadAccessories"), "any": (None, None), "decal": (None, None)}


def _get(url, tries=4):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and k < tries - 1:          # too many requests: wait and retry
                time.sleep(3 * (k + 1))
                continue
            raise


def search_decals(keyword, n=24):
    """Creator Store images (decals), e.g. faces: classic Roblox faces left the shop, but thousands of face decals
    are here. Returns [{id, name, favoriteCount}] like search()."""
    url = ("https://apis.roblox.com/toolbox-service/v1/marketplace/13?" +
           urllib.parse.urlencode({"limit": min(n, 30), "keyword": keyword}))
    ids = [d["id"] for d in json.loads(_get(url)).get("data", [])][:n]
    names = {}
    try:
        det = json.loads(_get("https://apis.roblox.com/toolbox-service/v1/items/details?assetIds=" +
                              ",".join(map(str, ids))))
        for d in det.get("data", []):
            a = d.get("asset", {})
            names[a.get("id")] = (a.get("name", ""), (d.get("voting") or {}).get("upVotes", 0))
    except Exception:
        pass
    return [dict(id=i, name=names.get(i, ("", 0))[0], favoriteCount=names.get(i, ("", 0))[1]) for i in ids]


def search(keyword, kind="any", n=24):
    if kind == "decal":
        return search_decals(keyword, n)
    cat, sub = SUB[kind]
    q = {"Keyword": keyword, "Limit": 30, "SortType": "Relevance"}
    if cat:
        q.update(Category=cat, Subcategory=sub)
    url = "https://catalog.roblox.com/v1/search/items/details?" + urllib.parse.urlencode(q)
    items = [d for d in json.loads(_get(url)).get("data", []) if d.get("itemType") == "Asset"]
    return items[:n]


def thumbs(ids, size="150x150"):
    out = {}
    for i in range(0, len(ids), 30):
        part = ids[i:i + 30]
        url = ("https://thumbnails.roblox.com/v1/assets?assetIds=%s&returnPolicy=PlaceHolder&size=%s&format=Png"
               % (",".join(map(str, part)), size))
        for d in json.loads(_get(url)).get("data", []):
            if d.get("imageUrl"):
                out[d["targetId"]] = d["imageUrl"]
    return out


def sheet(items, path, label=""):
    tu = thumbs([d["id"] for d in items])
    W, cols = 150, 6
    rows = (len(items) + cols - 1) // cols
    im = Image.new("RGB", (cols * W, rows * (W + 30) + 24), "#20232a")
    dr = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 13)
    except Exception:
        font = ImageFont.load_default()
    dr.text((6, 4), label, fill="#ffd54a", font=font)
    for k, d in enumerate(items):
        x, y = (k % cols) * W, 24 + (k // cols) * (W + 30)
        try:
            t = Image.open(io.BytesIO(_get(tu[d["id"]]))).convert("RGBA")
            bg = Image.new("RGBA", t.size, "#d9dde5")
            bg.alpha_composite(t)
            im.paste(bg.convert("RGB").resize((W, W)), (x, y))
        except Exception:
            pass
        dr.text((x + 4, y + W + 2), "%d  %s" % (k, d.get("name", "")[:18]), fill="white", font=font)
        dr.text((x + 4, y + W + 15), "fav %d" % d.get("favoriteCount", 0), fill="#9aa3b2", font=font)
    im.save(path, quality=88)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("keyword")
    ap.add_argument("--kind", default="any", choices=sorted(SUB))
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    items = search(a.keyword, a.kind, a.n)
    for k, d in enumerate(items):
        print("%2d  %-16s fav %-7d %s" % (k, d["id"], d.get("favoriteCount", 0), d.get("name", "")))
    out = a.out or "shop_%s.jpg" % a.kind
    sheet(items, out, "%s  (%s)" % (a.keyword, a.kind))
    print("grid ->", os.path.abspath(out))
