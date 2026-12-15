"""Draw a character's own face in every expression, in one consistent style (no shop, no key needed).

    python tools/draw_face.py hg_me --eyes round --iris "#7a4a24" --brows thick --freckles
    python tools/draw_face.py flash --eyes anime --iris "#a855f7" --lashes --brows thin --brow-color "#6b21a8"
    python tools/draw_face.py gus --eyes dot --brows bushy --brow-color "#f2f2f2" --wrinkles
    python tools/draw_face.py hg_me ... --sheet look.png        also save a sheet of every expression to look at
    python tools/draw_face.py x ... --only happy,sad --out dir  just some expressions, saved somewhere else

Writes assets/avatars_classic/<name>/faces/<expression>.png (1024x1024, see-through, features centred where faces
sit on the head) for every expression the renderer knows (CHARACTERS.md "Faces"). Give each character a different
look so the cast doesn't share one face:
  --eyes round | anime | dot | sleepy     round = white eyes with a coloured iris; anime = tall shiny iris;
                                         dot = black dots (classic); sleepy = half-shut round eyes
  --iris #hex        iris colour (round, anime, sleepy)
  --eye-size 1.0     bigger or smaller eyes;  --spacing 1.0  eyes further apart or closer
  --brows thin | thick | bushy | none,  --brow-color #hex
  --lashes           eyelashes;  --freckles (--freckle-color #hex);  --blush  rosy cheeks always;  --wrinkles  old age
  --glasses          round glasses over the eyes on every expression (--glasses-color #hex)
  --raise-by 70      move every feature up this many px (keeps the mouth above a beard)
  --line #hex        outline / mouth colour (default near-black)
"""
import argparse
import json
import math
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = 2                      # draw at 2x, scale down (smooth edges)
W = 1024 * K

# per expression: brow tilt (deg, + = inner ends up: sad / worried, - = inner ends down: angry), brow lift (px),
# upper lid (0 open .. 1 shut), lower lid, pupil scale, look (dx, dy), eye mode, mouth, extras
E = {
    "neutral":  dict(tilt=0, lift=0, lid=0.12, low=0.0, pupil=1.0, mouth=("smile", 120, 22)),
    "happy":    dict(tilt=-4, lift=12, lid=0.08, low=0.12, pupil=1.05, mouth=("smile", 230, 75)),
    "joy":      dict(tilt=-4, lift=20, eye="arc_up", mouth=("open_smile", 250, 150), blush=True),
    "grin":     dict(tilt=-6, lift=8, lid=0.1, low=0.25, pupil=1.0, mouth=("teeth", 300, 95)),
    "smug":     dict(tilt=-6, lift=0, lid=0.48, low=0.1, pupil=1.0, look=(18, 0), asym=1, mouth=("smirk", 200, 45)),
    "sad":      dict(tilt=20, lift=8, lid=0.3, low=0.0, pupil=1.0, look=(0, 22), mouth=("frown", 170, 45)),
    "cry":      dict(tilt=24, lift=10, lid=0.35, low=0.1, pupil=1.15, look=(0, 18), mouth=("open_frown", 170, 70),
                     tears=2),
    "sob":      dict(tilt=26, lift=12, eye="squeeze", mouth=("open_frown", 240, 120), tears=3),
    "teary":    dict(tilt=20, lift=10, lid=0.2, low=0.15, pupil=1.25, shine=2, mouth=("wobble", 150, 18), tears=1),
    "worried":  dict(tilt=17, lift=18, lid=0.08, low=0.0, pupil=0.9, mouth=("wobble", 150, 14), sweat=True),
    "shock":    dict(tilt=6, lift=46, lid=0.0, low=0.0, pupil=0.55, mouth=("o", 95, 120)),
    "terror":   dict(tilt=22, lift=44, lid=0.0, low=0.0, pupil=0.45, mouth=("scream", 170, 200), sweat=True),
    "scream":   dict(tilt=-12, lift=28, lid=0.0, low=0.0, pupil=0.6, mouth=("scream", 220, 230)),
    "angry":    dict(tilt=-24, lift=-14, lid=0.32, low=0.08, pupil=0.9, mouth=("frown", 170, 30)),
    "furious":  dict(tilt=-30, lift=-20, lid=0.38, low=0.12, pupil=0.75, mouth=("grit", 260, 80)),
    "rage":     dict(tilt=-34, lift=-22, lid=0.26, low=0.06, pupil=0.6, mouth=("roar", 330, 230)),       # an angry scream
    "gritted":  dict(tilt=-14, lift=-4, lid=0.16, low=0.22, pupil=0.6, mouth=("grit", 340, 96), sweat=True),  # "it's fine"
    "evil":     dict(tilt=-28, lift=-10, lid=0.42, low=0.15, pupil=0.7, mouth=("teeth", 330, 110)),
    "sus":      dict(tilt=-6, lift=0, lid=0.5, low=0.25, pupil=1.0, look=(36, 0), asym=1, mouth=("flat", 120, 0),
                     mouth_dx=40),
    "love":     dict(tilt=-4, lift=14, eye="heart", mouth=("smile", 220, 70), blush=True),
    "blushing": dict(tilt=12, lift=6, lid=0.25, low=0.1, pupil=1.0, look=(0, 25), mouth=("wobble", 110, 12),
                     blush=True),
    "sleep":    dict(tilt=0, lift=-6, eye="closed", mouth=("o", 50, 40)),
    "pain":     dict(tilt=22, lift=0, eye="squeeze", mouth=("grit", 230, 70)),
    "dizzy":    dict(tilt=10, lift=10, eye="spiral", mouth=("wobble", 170, 20)),
    "talk":     dict(tilt=0, lift=6, lid=0.1, low=0.0, pupil=1.0, mouth=("talk", 150, 80)),
    "creepy":   dict(tilt=0, lift=24, lid=0.0, low=0.0, pupil=0.35, mouth=("teeth", 380, 70)),
    # a smile that slowly spreads: use spread1 -> spread2 -> spread3 as timed face swaps (wide, unblinking, tiny pupils)
    "spread1":  dict(tilt=0, lift=26, lid=0.0, low=0.0, pupil=0.3, mouth=("teeth", 520, 110)),
    "spread2":  dict(tilt=0, lift=30, lid=0.0, low=0.0, pupil=0.2, mouth=("teeth", 700, 170)),
    "spread3":  dict(tilt=0, lift=34, lid=0.0, low=0.0, pupil=0.12, mouth=("teeth", 860, 240)),
    "blank":    dict(tilt=0, lift=0, lid=0.0, low=0.0, pupil=1.0, mouth=None),
}


def hexc(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def s(v):
    return int(round(v * K))


class Face:
    def __init__(self, o):
        self.o = o
        self.line = hexc(o.line)
        self.lw = s(18)

    # ---------------------------------------------------------------- eyes
    def eye(self, d, cx, cy, side, e):
        o = self.o
        rx, ry = 120 * o.eye_size, 140 * o.eye_size
        mode = e.get("eye", o.eyes)
        if mode == "sleepy" and "lid" in e:
            e = dict(e, lid=max(e["lid"], 0.45))
            mode = "round"
        if mode == "arc_up":                                     # ^ ^ (laughing)
            self.arc(d, cx, cy + 20, 95 * o.eye_size, 70, 200, 340, s(22))
            return
        if mode == "closed":
            self.arc(d, cx, cy - 20, 95 * o.eye_size, 55, 20, 160, s(18))
            return
        if mode == "squeeze":                                    # > <
            x0, x1 = (cx - 80, cx + 70) if side < 0 else (cx + 80, cx - 70)
            d.line([(s(x0), s(cy - 60)), (s(x1), s(cy)), (s(x0), s(cy + 60))], fill=self.line, width=s(22),
                   joint="curve")
            return
        if mode == "spiral":
            pts = [(s(cx + math.cos(a / 8) * a * 0.9), s(cy + math.sin(a / 8) * a * 0.9)) for a in range(0, 110)]
            d.line(pts, fill=self.line, width=s(14))
            return
        if mode == "heart":
            self.heart(d, cx, cy, 105 * o.eye_size, hexc("#e11d48"))
            return
        look = e.get("look", (0, 0))
        if o.eyes == "dot":
            r = 34 * o.eye_size * (1.3 if e.get("pupil", 1) < 0.7 else 1.0)
            if e.get("lid", 0) > 0.4:                            # half-shut dots: a flat line over them
                d.ellipse(self.box(cx + look[0] * 0.5, cy + 8, r, r * 0.8), fill=self.line)
                d.line([(s(cx - 50), s(cy - 22)), (s(cx + 50), s(cy - 22))], fill=self.line, width=s(14))
            else:
                d.ellipse(self.box(cx + look[0] * 0.5, cy + look[1] * 0.5, r, r * 1.15), fill=self.line)
                d.ellipse(self.box(cx + look[0] * 0.5 + 10, cy + look[1] * 0.5 - 14, 9, 9), fill=(255, 255, 255, 255))
            return
        # white, iris, pupil, shine, lids (drawn on a layer so lids can cut the eye)
        L = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        g = ImageDraw.Draw(L)
        g.ellipse(self.box(cx, cy, rx, ry), fill=(255, 255, 255, 255))
        iris_r = (78 if o.eyes != "anime" else 88) * o.eye_size
        iris_ry = iris_r * (1.0 if o.eyes != "anime" else 1.35)
        ix, iy = cx + look[0], cy + look[1]
        ps = e.get("pupil", 1.0)
        if ps < 0.6:                                             # shocked: small iris
            iris_r *= 0.7
            iris_ry *= 0.7
        g.ellipse(self.box(ix, iy, iris_r, iris_ry), fill=hexc(o.iris))
        if o.eyes == "anime":                                    # darker top half of the iris
            g.chord(self.box(ix, iy, iris_r, iris_ry), 180, 360, fill=hexc(o.iris, 255)[:3] + (255,))
            g.ellipse(self.box(ix, iy + iris_ry * 0.35, iris_r * 0.7, iris_ry * 0.45),
                      fill=tuple(min(255, int(c * 1.25 + 30)) for c in hexc(o.iris)[:3]) + (255,))
        g.ellipse(self.box(ix, iy, iris_r * 0.5 * ps, iris_ry * 0.5 * ps), fill=(18, 14, 20, 255))
        sh = e.get("shine", 1)
        g.ellipse(self.box(ix + iris_r * 0.35, iy - iris_ry * 0.38, 24 * sh ** 0.5, 24 * sh ** 0.5),
                  fill=(255, 255, 255, 255))
        g.ellipse(self.box(ix - iris_r * 0.35, iy + iris_ry * 0.4, 11, 11), fill=(255, 255, 255, 230))
        lid, low = e.get("lid", 0.1), e.get("low", 0.0)
        if e.get("asym") and side > 0:
            lid *= 0.55
        tilt = e.get("tilt", 0)
        if lid > 0:                                              # upper lid: cut a slanted band off the top
                                                                 # (tilt < 0 = angry: the INNER end is lower)
            yl = cy - ry + 2 * ry * lid
            k = (tilt * 1.6 if tilt < 0 else tilt * 0.7) * (1 if side < 0 else -1)
            g.polygon([(s(cx - rx - 20), 0), (s(cx + rx + 20), 0), (s(cx + rx + 20), s(yl - k)),
                       (s(cx - rx - 20), s(yl + k))], fill=(0, 0, 0, 0))
        if low > 0:
            yl = cy + ry - 2 * ry * low
            g.rectangle([s(cx - rx - 20), s(yl), s(cx + rx + 20), W], fill=(0, 0, 0, 0))
        self.img.alpha_composite(L)
        d2 = ImageDraw.Draw(self.img)
        # outline only where the eye is still open
        top = cy - ry + 2 * ry * lid
        d2.arc(self.box(cx, cy, rx, ry), 0, 360, fill=self.line, width=s(14)) if lid <= 0.02 and low <= 0.02 else None
        if lid > 0.02 or low > 0.02:
            for a in range(0, 360, 2):
                x, y = cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))
                if top - 2 <= y <= cy + ry - 2 * ry * low + 2:
                    d2.ellipse(self.box(x, y, 7, 7), fill=self.line)
            if lid > 0.02:
                k = (tilt * 1.6 if tilt < 0 else tilt * 0.7) * (1 if side < 0 else -1)
                half = rx * math.sqrt(max(0.0, 1 - ((top - cy) / ry) ** 2))
                d2.line([(s(cx - half), s(top + k * half / (rx + 20))), (s(cx + half), s(top - k * half / (rx + 20)))],
                        fill=self.line, width=s(16))
        if self.o.lashes and lid < 0.4:                          # three lashes on the outer corner
            for j in range(3):
                a = math.radians(-150 + j * 22) if side < 0 else math.radians(-30 - j * 22)
                x, y = cx + rx * math.cos(a), cy - ry * 0.85 + ry * lid * 1.6 + ry * math.sin(a) * 0.35
                d2.line([(s(x), s(y)), (s(x + 34 * math.cos(a)), s(y + 34 * math.sin(a) - 10))], fill=self.line,
                        width=s(12))

    # ---------------------------------------------------------------- pieces
    def box(self, cx, cy, rx, ry):
        return [s(cx - rx), s(cy - ry), s(cx + rx), s(cy + ry)]

    def arc(self, d, cx, cy, rx, ry, a0, a1, width):
        d.arc(self.box(cx, cy, rx, ry), a0, a1, fill=self.line, width=width)

    def heart(self, d, cx, cy, r, col):
        d.ellipse(self.box(cx - r * 0.45, cy - r * 0.25, r * 0.55, r * 0.55), fill=col)
        d.ellipse(self.box(cx + r * 0.45, cy - r * 0.25, r * 0.55, r * 0.55), fill=col)
        d.polygon([(s(cx - r * 0.98), s(cy - r * 0.1)), (s(cx + r * 0.98), s(cy - r * 0.1)), (s(cx), s(cy + r))],
                  fill=col)

    def brow(self, d, cx, cy, side, e):
        o = self.o
        if o.brows == "none":
            return
        tilt = e.get("tilt", 0) + (-14 if e.get("asym") and side > 0 else 0)
        lift = e.get("lift", 0) + (22 if e.get("asym") and side > 0 else 0)
        w = {"thin": 16, "thick": 34, "bushy": 46}[o.brows]
        half = 105 * (1.1 if o.brows == "bushy" else 1.0)
        y = cy - 215 * o.eye_size - lift
        inner = cx - side * half                                 # the end toward the nose
        outer = cx + side * half
        k = math.sin(math.radians(tilt)) * half * 1.5            # + tilt: inner end up (sad); - : down (angry)
        yi = y - k
        yo = y + k * 0.35
        col = hexc(o.brow_color)
        pts = []
        for k in range(21):
            u = k / 20
            x = inner + (outer - inner) * u
            yy = yi + (yo - yi) * u - math.sin(u * math.pi) * 26
            pts.append((s(x), s(yy)))
        d.line(pts, fill=col, width=s(w), joint="curve")
        for p in (pts[0], pts[-1]):
            d.ellipse([p[0] - s(w / 2), p[1] - s(w / 2), p[0] + s(w / 2), p[1] + s(w / 2)], fill=col)
        if o.brows == "bushy":
            for k in range(0, 21, 4):
                px, py = pts[k]
                d.line([(px, py), (px + s(side * 10), py - s(20))], fill=col, width=s(12))

    def mouth(self, d, e):
        m = e.get("mouth")
        if not m:
            return
        kind, w, h = m
        cx, cy = 512 + e.get("mouth_dx", 0), 765
        line, lw = self.line, s(16)
        dark, tongue = (58, 18, 28, 255), (232, 100, 120, 255)
        if kind == "smile":
            d.arc(self.box(cx, cy - h, w / 2, h), 20, 160, fill=line, width=lw)
        elif kind == "frown":
            d.arc(self.box(cx, cy + h + 10, w / 2, h), 200, 340, fill=line, width=lw)
        elif kind == "flat":
            d.line([(s(cx - w / 2), s(cy)), (s(cx + w / 2), s(cy))], fill=line, width=lw)
        elif kind == "smirk":
            pts = [(s(cx - w / 2 + 20 * u * 0 + w * u), s(cy - (u ** 2) * h + 10)) for u in [i / 20 for i in range(21)]]
            d.line(pts, fill=line, width=lw, joint="curve")
        elif kind == "wobble":
            pts = [(s(cx - w / 2 + w * u), s(cy + math.sin(u * math.pi * 3) * h)) for u in [i / 24 for i in range(25)]]
            d.line(pts, fill=line, width=lw, joint="curve")
        elif kind == "roar":                                     # wide open, top and bottom teeth showing
            bb = self.box(cx, cy + 12, w / 2, h / 2)
            d.rounded_rectangle(bb, radius=s(70), fill=dark, outline=line, width=lw)
            d.chord(self.box(cx, cy + h * 0.34, w * 0.28, h * 0.26), 180, 360, fill=tongue)
            for (y0, y1) in ((cy + 12 - h / 2 + 12, cy + 12 - h / 2 + 62), (cy + 12 + h / 2 - 46, cy + 12 + h / 2 - 12)):
                d.rounded_rectangle([s(cx - w / 2 + 42), s(y0), s(cx + w / 2 - 42), s(y1)], radius=s(14), fill=(255, 255, 255, 255))
        elif kind in ("open_smile", "teeth", "grit", "talk", "o", "scream", "open_frown"):
            if kind in ("open_smile", "teeth"):
                bb = self.box(cx, cy - h * 0.15, w / 2, h)
                d.chord(bb, 0, 180, fill=dark, outline=line, width=lw)
                if kind == "teeth":
                    d.chord(self.box(cx, cy - h * 0.15, w / 2 - 10, h - 10), 0, 180, fill=(255, 255, 255, 255))
                    d.line([(s(cx - w / 2 + 12), s(cy + h * 0.25)), (s(cx + w / 2 - 12), s(cy + h * 0.25))],
                           fill=(210, 210, 215, 255), width=s(6))
                    d.arc(bb, 0, 180, fill=line, width=lw)
                    d.line([(s(cx - w / 2), s(cy - h * 0.15)), (s(cx + w / 2), s(cy - h * 0.15))], fill=line, width=lw)
                else:
                    d.chord(self.box(cx, cy + h * 0.55, w * 0.28, h * 0.35), 180, 360, fill=tongue)
            elif kind == "open_frown":
                bb = self.box(cx, cy + h * 0.6, w / 2, h)
                d.chord(bb, 180, 360, fill=dark, outline=line, width=lw)
            elif kind == "grit":
                d.rounded_rectangle(self.box(cx, cy, w / 2, h / 2), radius=s(30), fill=(255, 255, 255, 255),
                                    outline=line, width=lw)
                d.line([(s(cx - w / 2), s(cy)), (s(cx + w / 2), s(cy))], fill=line, width=s(8))
                for k in range(1, 5):
                    x = cx - w / 2 + w * k / 5
                    d.line([(s(x), s(cy - h / 2)), (s(x), s(cy + h / 2))], fill=line, width=s(6))
            else:                                                # talk / o / scream: an oval
                d.ellipse(self.box(cx, cy, w / 2, h / 2), fill=dark, outline=line, width=lw)
                if kind != "o":
                    d.chord(self.box(cx, cy + h * 0.28, w * 0.32, h * 0.22), 180, 360, fill=tongue)

    def extras(self, d, e, eyes):
        o = self.o
        if o.freckles:
            col = hexc(o.freckle_color)
            for (ex, ey) in eyes:
                for (dx, dy) in ((-40, 0), (0, 18), (40, -4), (-18, 40), (24, 42)):
                    x = ex + (dx if ex < 512 else -dx) + (0 if ex < 512 else 0)
                    d.ellipse(self.box(x, ey + 185 + dy, 11, 11), fill=col)
        if o.blush or e.get("blush"):
            for (ex, ey) in eyes:
                B = Image.new("RGBA", (W, W), (0, 0, 0, 0))
                ImageDraw.Draw(B).ellipse(self.box(ex + (-25 if ex < 512 else 25), ey + 190, 85, 42),
                                          fill=(255, 110, 140, 120 if e.get("blush") else 70))
                self.img.alpha_composite(B)
        if o.wrinkles:
            for (ex, ey) in eyes:
                sx = -1 if ex < 512 else 1
                for k in range(2):
                    d.arc(self.box(ex + sx * 150, ey + 10 + k * 30, 30, 22), 90 + sx * 90 - 40, 90 + sx * 90 + 40,
                          fill=self.line, width=s(8))
            d.arc(self.box(512, 205 - 70, 120, 18), 200, 340, fill=self.line, width=s(8))
        for i in range(e.get("tears", 0)):
            for (ex, ey) in eyes:
                x = ex + (-60 if ex < 512 else 60) + i * 10
                d.rounded_rectangle([s(x - 16), s(ey + 90), s(x + 16), s(ey + 170 + i * 90)], radius=s(16),
                                    fill=(120, 190, 255, 230))
        if e.get("sweat"):
            x, y = 820, 300
            d.polygon([(s(x), s(y - 60)), (s(x - 30), s(y)), (s(x + 30), s(y))], fill=(140, 200, 255, 255))
            d.ellipse(self.box(x, y + 5, 30, 30), fill=(140, 200, 255, 255))

    def specs(self, eyes):
        """round glasses: a rim round each eye (a faint white lens), a bridge and two short arms"""
        col, r = hexc(self.o.glasses_color), 162 * self.o.eye_size
        L = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        (lx, y), (rx, _) = eyes
        for cx in (lx, rx):
            d.ellipse(self.box(cx, y, r, r), fill=(255, 255, 255, 34), outline=col, width=s(24))
        d.arc(self.box((lx + rx) / 2, y - 8, max(30, (rx - lx) / 2 - r + 26), 34), 180, 360, fill=col, width=s(22))
        d.line([(s(lx - r), s(y - 20)), (s(lx - r - 150), s(y - 44))], fill=col, width=s(22))
        d.line([(s(rx + r), s(y - 20)), (s(rx + r + 150), s(y - 44))], fill=col, width=s(22))
        self.img.alpha_composite(L)

    def draw(self, name):
        name, _, blink = name.partition("~")             # "happy~half" / "happy~shut": the same face mid-blink
        e = E[name]
        if blink:
            if blink == "small":                         # the same face with its mouth half closed: talking, laughing
                m = e["mouth"]
                e = dict(e, mouth=(m[0], m[1] * 0.82, m[2] * 0.42))
            else:
                e = dict(e, eye="closed") if blink == "shut" else dict(e, lid=max(0.5, e.get("lid", 0)))
        self.img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        d = ImageDraw.Draw(self.img)
        sp = 168 * self.o.spacing
        eyes = [(512 - sp, 478), (512 + sp, 478)]
        self.extras_under = True
        self.extras(d, dict(e, tears=0, sweat=False), eyes)
        for (cx, cy), side in zip(eyes, (-1, 1)):
            self.eye(d, cx, cy, side, e)
        d = ImageDraw.Draw(self.img)
        for (cx, cy), side in zip(eyes, (-1, 1)):
            self.brow(d, cx, cy, side, e)
        self.mouth(d, e)
        if self.o.glasses:
            self.specs(eyes)
        o2 = self.o
        save = (o2.freckles, o2.blush, o2.wrinkles)
        o2.freckles = o2.blush = o2.wrinkles = False
        self.extras(d, dict(e, blush=False), eyes)
        o2.freckles, o2.blush, o2.wrinkles = save
        return self.img.resize((1024, 1024), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name")
    ap.add_argument("--eyes", default="round", choices=["round", "anime", "dot", "sleepy"])
    ap.add_argument("--iris", default="#5b3a24")
    ap.add_argument("--eye-size", type=float, default=1.0)
    ap.add_argument("--spacing", type=float, default=1.0)
    ap.add_argument("--brows", default="thick", choices=["thin", "thick", "bushy", "none"])
    ap.add_argument("--brow-color", default="#2b1d14")
    ap.add_argument("--lashes", action="store_true")
    ap.add_argument("--freckles", action="store_true")
    ap.add_argument("--freckle-color", default="#c8743c")
    ap.add_argument("--blush", action="store_true")
    ap.add_argument("--wrinkles", action="store_true")
    ap.add_argument("--glasses", action="store_true", help="round glasses over the eyes")
    ap.add_argument("--glasses-color", default="#1c1a1f")
    ap.add_argument("--raise-by", type=int, default=0, help="move every feature up (px)")
    ap.add_argument("--line", default="#161214")
    ap.add_argument("--blinks", action="store_true", help="only the blink frames (<name>~half, <name>~shut) and half-open mouths (<name>~small), "
                                                             "for a set drawn before they came along (a full set includes them)")
    ap.add_argument("--only", help="comma list of expressions (default: all)")
    ap.add_argument("--out", help="folder (default: the character's faces folder)")
    ap.add_argument("--sheet", help="also save a sheet of the expressions on a skin-coloured square")
    ap.add_argument("--skin", default="#f2c9a0", help="sheet background (the character's skin)")
    o = ap.parse_args()
    names = o.only.split(",") if o.only else list(E)
    extra = ["%s~%s" % (n, k) for n in names if "eye" not in E.get(n, {"eye": 1}) for k in ("half", "shut")] + \
            [n + "~small" for n in ("talk", "joy", "scream", "terror", "grin") if n in names]
    names = extra if o.blinks else names + extra         # blinks (open-eyed faces only) and half-open mouths come with every set
    out = o.out or os.path.join(ROOT, "assets", "avatars_classic", o.name, "faces")
    if not o.out and not os.path.isdir(os.path.dirname(out)):
        sys.exit("no character called %s (assets/avatars_classic/%s)" % (o.name, o.name))
    os.makedirs(out, exist_ok=True)
    f = Face(o)
    tiles = []
    for n in names:
        im = f.draw(n)
        if o.raise_by:
            up = Image.new("RGBA", im.size, (0, 0, 0, 0))
            up.paste(im, (0, -o.raise_by))
            im = up
        im.save(os.path.join(out, n + ".png"))
        tiles.append((n, im))
    print("%d faces -> %s" % (len(tiles), out))
    if not o.out:                                        # the look, so anyone can add to the set later in the same style
        json.dump({k: v for k, v in vars(o).items() if k not in ("out", "sheet", "only", "blinks", "name")},
                  open(os.path.join(out, "look.json"), "w"), indent=1)
    tiles = [t for t in tiles if "~" not in t[0]] or tiles
    if o.sheet:
        cols = 7
        rows = (len(tiles) + cols - 1) // cols
        sh = Image.new("RGB", (cols * 256, rows * 280), (40, 40, 46))
        dd = ImageDraw.Draw(sh)
        for i, (n, im) in enumerate(tiles):
            x, y = (i % cols) * 256, (i // cols) * 280
            bg = Image.new("RGBA", (256, 256), hexc(o.skin))
            bg.alpha_composite(im.resize((256, 256), Image.LANCZOS))
            sh.paste(bg.convert("RGB"), (x, y))
            dd.text((x + 6, y + 258), n, fill=(255, 255, 255))
        sh.save(o.sheet)
        print("sheet ->", o.sheet)


if __name__ == "__main__":
    main()
