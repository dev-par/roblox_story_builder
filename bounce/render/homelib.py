"""Family-home props (Blender side): bedroom doors that swing, a light switch, a name mailbox, hand-written marker
letters for walls/mailboxes, a hairbrush microphone, a step stool, a plush bunny, a crayon drawing. Same rules as
proplib.py: 1 unit = 1 stud, front +y. Sizes: core/homeinfo.py. Registered through proplib (BUILDERS update)."""
import math

WHITE, TRIM, BRASS = "#efeae0", "#dcd5c6", "#c9a64b"


def room_door(k, kid=False):
    k.box((4.1, 0.24, 7.7), (2.05, 0, 3.85), WHITE, rough=0.5, bevel=0.03)
    for sy in (-1, 1):
        for (x, z, w, h) in ((1.1, 5.9, 1.3, 2.6), (3.0, 5.9, 1.3, 2.6), (1.1, 2.2, 1.3, 3.2), (3.0, 2.2, 1.3, 3.2)):
            k.box((w, 0.05, h), (x, sy * 0.125, z), TRIM, rough=0.55, bevel=0.02)
            k.box((w - 0.3, 0.05, h - 0.3), (x, sy * 0.15, z), WHITE, rough=0.5, bevel=0.02)
        k.cyl(0.2, 0.06, (3.65, sy * 0.15, 3.8), BRASS, rot=(90, 0, 0), rough=0.3)
        k.sphere(0.2, (3.65, sy * 0.34, 3.8), BRASS, rough=0.25)
    if kid:                                                                   # a paper sign at a small child's height + stickers
        k.box((2.5, 0.05, 1.5), (2.05, 0.2, 4.6), "#fff6c9", rot=(0, 3, 0), rough=0.95, bevel=0.01)
        k.box((0.5, 0.03, 0.2), (2.05, 0.24, 5.4), "#f3a6c8", rot=(0, -8, 0), rough=0.9, bevel=0.0)      # tape
        for (x, z, c) in ((0.95, 5.15, "#f472b6"), (3.15, 5.1, "#60a5fa"), (0.95, 4.1, "#4ade80"), (3.15, 4.05, "#fb923c")):
            _star(k, (x, 0.24, z), 0.2, c)
        for (x, z, r, c) in ((0.7, 2.9, 0.34, "#facc15"), (1.5, 6.2, 0.26, "#f472b6"), (2.9, 6.6, 0.3, "#a78bfa"),
                             (2.6, 3.1, 0.24, "#34d399")):
            _star(k, (x, 0.2, z), r, c)


def _star(k, p, r, c, emit=0.0):
    for a in (0, 60, 120):
        k.box((r * 2, 0.05, r * 0.55), p, c, rot=(0, a, 0), rough=0.7, bevel=0.0, emit=emit)


def room_door_kid(k):
    room_door(k, kid=True)


def _switch(k, on):
    k.box((0.7, 0.08, 1.1), (0, 0.04, 0), "#fbfaf6", rough=0.4, bevel=0.03)
    k.box((0.32, 0.1, 0.56), (0, 0.1, 0), "#e6e1d6", rot=(10 if on else -10, 0, 0), rough=0.35, bevel=0.02)


def light_switch(k):
    _switch(k, True)


def light_switch_off(k):
    _switch(k, False)


def mailbox_name(k):
    green, dark = "#3f7a52", "#2f5f3f"
    k.box((0.42, 0.42, 3.3), (0, 0, 1.65), "#6b4226", rough=0.8, bevel=0.04)
    k.box((1.6, 0.9, 0.16), (0, 0, 3.28), "#5a3620", rough=0.8, bevel=0.03)
    k.box((2.6, 1.2, 1.0), (0, 0, 3.85), green, rough=0.4, bevel=0.05)
    k.cyl(0.6, 2.6, (0, 0, 4.3), green, rot=(0, 90, 0), sides=24, rough=0.4, bevel=0.03)
    k.box((0.06, 1.1, 0.9), (1.32, 0, 3.85), dark, rough=0.4, bevel=0.02)
    k.sphere(0.09, (1.4, 0, 4.4), "#e5e7eb", rough=0.3)
    k.box((0.14, 0.08, 1.1), (-0.95, -0.66, 4.75), "#dc2626", rough=0.5, bevel=0.02)          # flag up, behind
    k.box((0.6, 0.08, 0.4), (-0.72, -0.66, 5.15), "#dc2626", rough=0.5, bevel=0.02)


def hairbrush(k):
    k.cyl(0.11, 1.1, (0, 0, 0.55), "#ec4899", sides=14, rough=0.35)
    k.sphere(0.36, (0, 0, 1.5), "#ec4899", scale=(1, 0.45, 1.35), rough=0.35)
    k.sphere(0.29, (0, 0.12, 1.5), "#fde7f2", scale=(1, 0.4, 1.35), rough=0.8)
    for i in range(4):
        for j in (-1, 0, 1):
            k.cyl(0.02, 0.16, (j * 0.14, 0.28, 1.22 + i * 0.18), "#4b5563", rot=(90, 0, 0), sides=6, bevel=0.0)


def marker(k):
    k.cyl(0.12, 0.95, (0, 0, 0.5), "#1f2937", sides=14, rough=0.35)
    k.cyl(0.09, 0.2, (0, 0, 1.06), "#e5e7eb", sides=14)
    k.cyl(0.05, 0.14, (0, 0, 1.22), "#111111", sides=10, r2=0.02, bevel=0.0)


def step_stool(k):
    k.box((2.6, 2.0, 0.26), (0, 0, 1.17), "#f2b632", rough=0.45, bevel=0.08)
    for sx in (-1, 1):
        k.box((0.24, 1.8, 1.1), (sx * 1.05, 0, 0.55), "#e09b1f", rough=0.5, bevel=0.05)
    k.box((2.0, 0.2, 0.3), (0, 0, 0.6), "#e09b1f", rough=0.5, bevel=0.04)
    _star(k, (0, 1.03, 1.17), 0.1, "#ffffff")


def plush_bunny(k):
    fur, pink = "#f3e9e4", "#f2a7bd"
    k.sphere(0.6, (0, 0, 0.6), fur, scale=(1, 0.85, 1), rough=1.0)
    k.sphere(0.48, (0, 0.06, 1.4), fur, rough=1.0)
    k.sphere(0.36, (0, 0.28, 0.58), "#fffaf6", scale=(1, 0.8, 1), rough=1.0)
    for s in (-1, 1):
        k.sphere(0.17, (s * 0.2, 0.0, 2.12), fur, scale=(1, 0.6, 2.8), rough=1.0)
        k.sphere(0.09, (s * 0.2, 0.09, 2.12), pink, scale=(1, 0.5, 3.6), rough=1.0)
        k.sphere(0.06, (s * 0.17, 0.5, 1.46), "#1f1410", rough=0.2)
        k.sphere(0.24, (s * 0.42, 0.5, 0.22), fur, scale=(1, 1.4, 0.9), rough=1.0)
        k.sphere(0.17, (s * 0.55, 0.2, 0.85), fur, scale=(0.8, 0.8, 1.6), rough=1.0)
    k.sphere(0.06, (0, 0.54, 1.34), pink, rough=0.5)
    k.box((0.7, 0.1, 0.22), (0, 0.42, 1.02), "#a78bfa", rough=0.8, bevel=0.04)


def _seg2(k, a, b, y, w, c):
    """a flat stroke from a to b, (x, z) points, on the +y face."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dz)
    k.box((n + w, 0.05, w), ((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2), c, rot=(0, -math.degrees(math.atan2(dz, dx)), 0),
          rough=0.85, bevel=0.0)


def kid_drawing(k):
    k.box((2.2, 0.04, 1.7), (0, 0.02, 0), "#fffdf5", rough=0.95, bevel=0.0)
    k.box((2.1, 0.03, 0.3), (0, 0.05, -0.65), "#7bc96f", rough=0.95, bevel=0.0)
    _star(k, (0.75, 0.06, 0.55), 0.2, "#fbbf24")
    for (x, s, body) in ((0.28, 1.0, "#8b1f2b"), (-0.36, 0.7, "#a78bfa")):             # the big one and the small one, holding hands
        z0 = -0.5
        _seg2(k, (x, z0 + 0.25 * s), (x, z0 + 0.7 * s), 0.07, 0.12 * s, body)
        for sx in (-1, 1):
            _seg2(k, (x, z0 + 0.28 * s), (x + sx * 0.13 * s, z0), 0.07, 0.05, "#1f2937")
            _seg2(k, (x, z0 + 0.6 * s), (x + sx * 0.3 * s, z0 + 0.45 * s), 0.07, 0.05, body)
        k.sphere(0.16 * s, (x, 0.06, z0 + 0.88 * s), "#8a5a3a", scale=(1, 0.3, 1), rough=0.95)


def quilt(k):                          # pulled up over someone lying in a bed: front (+y) = the feet, the head shows past -y
    k.box((5.3, 5.6, 1.35), (0, 0, 0.62), "#f06aa8", rough=0.95, bevel=0.3)
    k.box((5.36, 0.9, 1.4), (0, -2.5, 0.64), "#fff3fa", rough=0.95, bevel=0.3)
    for i, (x, y) in enumerate(((-1.7, -1.0), (0.1, -0.2), (1.8, -1.1), (-0.9, 1.2), (1.1, 1.6), (-2.0, 2.2))):
        k.box((0.8, 0.8, 0.05), (x, y, 1.3), "#ffd1e6", rot=(0, 0, 45), rough=0.95, bevel=0.0)


def _clock(hour):
    """a round wall clock showing hour:00 (the stock wall_clock always shows 9:00)"""
    def f(k):
        k.cyl(0.8, 0.15, (0, 0, 0), "#1f2937", rot=(90, 0, 0))
        k.cyl(0.7, 0.17, (0, 0.01, 0), "#ffffff", rot=(90, 0, 0))
        for h in range(12):
            a = math.radians(h * 30)
            k.box((0.05, 0.04, 0.12), (-0.58 * math.sin(a), 0.1, 0.58 * math.cos(a)), "#6b7280", rot=(0, -h * 30, 0), bevel=0.0)
        a = math.radians(hour * 30)                                          # screen right = -x on a +y face
        k.box((0.06, 0.04, 0.52), (0, 0.12, 0.24), "#111827", bevel=0.0)
        k.box((0.09, 0.04, 0.36), (-0.17 * math.sin(a), 0.14, 0.17 * math.cos(a)), "#b91c1c" if hour % 12 == 0 else "#111827",
              rot=(0, -hour * 30, 0), bevel=0.0)
    return f


def folded_towels(k):
    for i, c in enumerate(("#e9e4da", "#dcd6c9", "#efebe2")):
        k.box((1.8 - i * 0.1, 1.3, 0.24), (0, 0, 0.13 + i * 0.25), c, rough=1.0, bevel=0.08)


# hand-written capitals: strokes between points on a 0..1 grid (u right, v up as the READER sees it)
_L = {
    "A": [((0, 0), (.48, 1)), ((.48, 1), (1, 0)), ((.2, .38), (.82, .4))], "B": [((.1, 0), (.1, 1)), ((.1, 1), (.75, .85)), ((.75, .85), (.1, .52)), ((.1, .52), (.85, .3)), ((.85, .3), (.1, 0))],
    "C": [((.9, .9), (.3, .95)), ((.3, .95), (.05, .5)), ((.05, .5), (.3, .05)), ((.3, .05), (.95, .1))], "D": [((.1, 0), (.1, 1)), ((.1, 1), (.85, .7)), ((.85, .7), (.85, .25)), ((.85, .25), (.1, 0))],
    "E": [((.1, 0), (.12, 1)), ((.12, 1), (.9, .97)), ((.1, .52), (.75, .54)), ((.1, 0), (.95, .03))], "F": [((.1, 0), (.12, 1)), ((.12, 1), (.9, .97)), ((.1, .52), (.75, .54))],
    "G": [((.9, .9), (.3, .95)), ((.3, .95), (.05, .5)), ((.05, .5), (.3, .05)), ((.3, .05), (.9, .1)), ((.9, .1), (.9, .45)), ((.9, .45), (.55, .45))], "H": [((.08, 0), (.1, 1)), ((.9, 0), (.88, 1)), ((.1, .5), (.9, .54))],
    "I": [((.5, 0), (.5, 1)), ((.2, 1), (.8, .98)), ((.2, 0), (.8, .02))], "J": [((.7, 1), (.7, .2)), ((.7, .2), (.35, 0)), ((.35, 0), (.1, .25))],
    "K": [((.1, 0), (.1, 1)), ((.1, .45), (.85, 1)), ((.35, .6), (.95, 0))], "L": [((.12, 1), (.1, 0)), ((.1, 0), (.9, .03))],
    "M": [((0, 0), (.1, 1)), ((.1, 1), (.5, .35)), ((.5, .35), (.9, 1)), ((.9, 1), (1, 0))], "N": [((.1, 0), (.1, 1)), ((.1, 1), (.9, 0)), ((.9, 0), (.9, 1))],
    "O": [((.3, 1), (.75, .95)), ((.75, .95), (.95, .5)), ((.95, .5), (.7, .03)), ((.7, .03), (.25, .05)), ((.25, .05), (.05, .5)), ((.05, .5), (.3, 1))], "P": [((.1, 0), (.1, 1)), ((.1, 1), (.85, .8)), ((.85, .8), (.1, .48))],
    "Q": [((.3, 1), (.75, .95)), ((.75, .95), (.95, .5)), ((.95, .5), (.7, .03)), ((.7, .03), (.25, .05)), ((.25, .05), (.05, .5)), ((.05, .5), (.3, 1)), ((.6, .3), (1, -.05))], "R": [((.1, 0), (.1, 1)), ((.1, 1), (.85, .8)), ((.85, .8), (.1, .48)), ((.4, .5), (.95, 0))],
    "S": [((.9, .88), (.35, 1)), ((.35, 1), (.1, .75)), ((.1, .75), (.85, .35)), ((.85, .35), (.65, .02)), ((.65, .02), (.08, .1))], "T": [((.5, 0), (.5, 1)), ((.02, 1), (.98, .97))],
    "U": [((.1, 1), (.12, .2)), ((.12, .2), (.5, 0)), ((.5, 0), (.88, .2)), ((.88, .2), (.9, 1))], "V": [((.05, 1), (.5, 0)), ((.5, 0), (.95, 1))],
    "W": [((0, 1), (.22, 0)), ((.22, 0), (.5, .65)), ((.5, .65), (.78, 0)), ((.78, 0), (1, 1))], "X": [((.08, 0), (.92, 1)), ((.08, 1), (.92, 0))],
    "Y": [((.05, 1), (.5, .5)), ((.95, 1), (.5, .5)), ((.5, .5), (.5, 0))], "Z": [((.08, 1), (.92, .97)), ((.92, .97), (.08, 0)), ((.08, 0), (.95, .03))],
}


def _scrawl(ch):
    def f(k):
        for a, b in _L[ch]:
            _seg2(k, (0.5 - a[0], (a[1] - 0.5) * 1.5), (0.5 - b[0], (b[1] - 0.5) * 1.5), 0.03, 0.15, "#14110f")
    return f


BUILDERS = {n: globals()[n] for n in ("room_door room_door_kid light_switch light_switch_off mailbox_name hairbrush marker "
                                      "quilt step_stool plush_bunny kid_drawing folded_towels").split()}
BUILDERS.update({"clock_%d" % h: _clock(h) for h in range(1, 13)})
BUILDERS.update({"scrawl_" + c: _scrawl(c) for c in _L})
LABELS = {"room_door_kid": (2.05, 0.25, 4.6, 0.85, "#7c3aed")}
SCREENS = {}
