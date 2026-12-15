"""Mirror-story props (Blender side): the antique standing mirror's stand, its swinging glass panel (origin = the pivot),
a hammer, a big iron nail, a tear drop and a crumpled old sheet. Same rules as proplib.py: 1 unit = 1 stud, base at
z = 0 (except mirror_glass), centred on x/y, front +y. Sizes and grips: core/mirrorinfo.py. Registered through
proplib (BUILDERS update)."""
import math

from foodlib import _seg

WOOD = "#5a3420"
WOOD_LT = "#7a4a2c"
WOOD_DK = "#3b2214"
BRASS = "#c9a227"
STEEL = "#b8bec8"
IRON = "#4a4d55"
GLASS = "#cfe3f0"
GLASS_ALPHA = 0.30
SHEET = "#e9e2d0"
CREASE = "#d9d1bc"


def mirror_stand(k):                   # the stand of a cheval mirror: two carved posts on feet, crossbar, brass pivot knobs
    for s in (-1, 1):
        x = s * 2.6
        k.box((0.8, 2.2, 0.3), (x, 0, 0.15), WOOD_DK, rough=0.45, bevel=0.1)            # flat foot plate (nails go through)
        k.box((0.95, 0.9, 0.35), (x, 0, 0.45), WOOD_LT, rough=0.45, bevel=0.1)          # carved block above the foot
        for y in (-0.9, 0.9):                                                             # carved scroll ends on the foot
            k.sphere(0.24, (x, y, 0.3), WOOD_LT, rough=0.45)
        k.box((0.5, 0.5, 9.0), (x, 0, 4.9), WOOD, rough=0.45, bevel=0.08)               # the post
        for z in (2.2, 7.9):                                                              # lighter trim bands
            k.box((0.62, 0.62, 0.22), (x, 0, z), WOOD_LT, rough=0.4, bevel=0.06)
        k.sphere(0.34, (x, 0, 9.55), WOOD_LT, rough=0.4)                                 # finial
        k.sphere(0.12, (x, 0, 9.85), BRASS, rough=0.25)
        k.cyl(0.22, 0.34, (x - s * 0.27, 0, 5.0), BRASS, rot=(0, 90, 0), sides=20, rough=0.25)   # pivot knob (inner face)
        k.cyl(0.32, 0.06, (x - s * 0.12, 0, 5.0), BRASS, rot=(0, 90, 0), sides=20, rough=0.25)   # knob washer
    k.box((5.2, 0.4, 0.4), (0, 0, 1.4), WOOD, rough=0.45, bevel=0.08)                   # low crossbar
    k.box((5.2, 0.2, 0.14), (0, 0.22, 1.4), WOOD_LT, rough=0.4, bevel=0.03)             # carved trim on its front


def _glass_panel(k, solid_back):
    W, H, T = 4.8, 8.4, 0.35
    k.box((W, T, 0.4), (0, 0, -H / 2 + 0.2), WOOD, rough=0.45, bevel=0.08)                # bottom rail
    k.box((W, T, 0.35), (0, 0, 3.2), WOOD, rough=0.45, bevel=0.08)                         # top rail
    for s in (-1, 1):
        k.box((0.4, T, 7.4), (s * (W / 2 - 0.2), 0, -0.4), WOOD, rough=0.45, bevel=0.08)  # side rails
        k.box((0.12, T + 0.06, 7.4), (s * (W / 2 - 0.46), 0, -0.4), WOOD_LT, rough=0.4, bevel=0.02)  # inner carved trim
        k.sphere(0.14, (s * (W / 2 - 0.2), T / 2 + 0.01, 3.2), BRASS, rough=0.3)
    k.cyl(0.9, T, (0, 0, 3.3), WOOD, rot=(90, 0, 0), sides=28, rough=0.45, bevel=0.06)     # rounded crest arch on the top rail
    k.cyl(0.62, T + 0.08, (0, 0, 3.3), WOOD_LT, rot=(90, 0, 0), sides=28, rough=0.4, bevel=0.03)
    k.sphere(0.17, (0, T / 2 + 0.06, 3.55), BRASS, rough=0.3)
    # the glass: pale silver-blue, see-through, a little glow so it reads on dark looks
    k.box((W - 0.8, 0.06, 6.9), (0, T / 2 - 0.1, -0.55), GLASS, alpha=GLASS_ALPHA, emit=0.25, bevel=0.0)
    for x, w in ((-0.9, 0.35), (0.1, 0.12)):                                               # soft diagonal sheen streaks
        k.box((w, 0.02, 4.2), (x, T / 2 - 0.06, -0.3), "#ffffff", rot=(0, 18, 0), alpha=0.22, emit=0.4, bevel=0.0)
    if solid_back:                                                                         # dark plank backing board
        k.box((W - 0.5, 0.1, 7.9), (0, -T / 2 + 0.05, -0.2), WOOD_DK, rough=0.55, bevel=0.02)
        for x in (-1.5, -0.5, 0.5, 1.5):                                                   # plank lines
            k.box((0.04, 0.03, 7.9), (x, -T / 2 - 0.0, -0.2), "#1c0f08", bevel=0.0)
        for z in (-2.2, 1.6):
            k.box((W - 0.6, 0.07, 0.3), (0, -T / 2 - 0.03, z), WOOD, rough=0.5, bevel=0.02)   # cross battens
    else:                                                                                  # open back: thin battens only
        for z in (-2.2, 1.6):
            k.box((W - 0.6, 0.07, 0.3), (0, -T / 2 - 0.0, z), WOOD, rough=0.5, bevel=0.02)


def mirror_glass(k):                   # swinging panel, ORIGIN = THE PIVOT (spans z -4.2 .. +4.2); glass faces +y
    _glass_panel(k, True)


def mirror_glass_see(k):               # same panel but with no solid back board: a model behind shows through the glass
    _glass_panel(k, False)


def hammer(k):                         # a hammer held with the arm forward: handle along +y, head across x at the far end
    _seg(k, (0, -0.4, 0.0), (0, 1.25, 0.0), 0.085, "#9a5b2c", r2=0.07, sides=12, rough=0.55)
    k.box((0.2, 0.2, 0.2), (0, -0.42, 0.0), WOOD_DK, bevel=0.04)                          # butt cap
    k.box((1.0, 0.36, 0.38), (0, 1.35, 0.0), STEEL, rough=0.25, bevel=0.05)                # steel head
    k.box((0.12, 0.4, 0.42), (-0.56, 1.35, 0.0), "#d5dae2", rough=0.2, bevel=0.03)         # striking face
    k.box((0.12, 0.36, 0.3), (0.56, 1.35, 0.0), IRON, rough=0.3, bevel=0.03)               # claw end


def nail(k):                           # a big iron nail, point DOWN at z 0, head at the top (z ~1.3)
    _seg(k, (0, 0, 0.0), (0, 0, 0.35), 0.01, IRON, r2=0.12, sides=10, rough=0.4)
    k.cyl(0.12, 0.85, (0, 0, 0.775), IRON, sides=10, rough=0.4, bevel=0.0)
    k.cyl(0.3, 0.1, (0, 0, 1.25), "#5a5e68", sides=14, rough=0.35, bevel=0.02)


def tear(k):                           # a small teardrop, ~0.18 across, pale blue and glowing, point up
    k.sphere(0.09, (0, 0, 0.09), "#bfe3ff", rough=0.1, emit=1.5)
    _seg(k, (0, 0, 0.13), (0, 0, 0.34), 0.075, "#bfe3ff", r2=0.005, sides=14, rough=0.1, emit=1.5)


def cloth_sheet(k):                    # the old sheet yanked off and crumpled mid-air: a flattish irregular lump ~4 x 3 x 1.2
    k.box((3.2, 2.4, 0.8), (0, 0, 0.55), SHEET, rot=(4, 6, 12), rough=0.95, bevel=0.35)
    k.box((2.0, 1.7, 0.7), (-0.9, 0.3, 0.8), SHEET, rot=(-6, 10, -20), rough=0.95, bevel=0.3)
    k.box((1.9, 1.6, 0.6), (1.1, -0.3, 0.7), SHEET, rot=(8, -12, 25), rough=0.95, bevel=0.28)
    k.box((1.6, 1.1, 0.5), (0.1, 0.7, 1.0), SHEET, rot=(-10, 4, 40), rough=0.95, bevel=0.25)
    k.box((1.4, 1.2, 0.35), (1.5, 0.9, 0.35), SHEET, rot=(0, 20, -10), rough=0.95, bevel=0.2)      # trailing corners
    k.box((1.3, 1.0, 0.3), (-1.6, -0.7, 0.3), SHEET, rot=(0, -15, 30), rough=0.95, bevel=0.2)
    for x, y, rz in ((-1.0, 0.1, 20), (-0.2, -0.2, -15), (0.6, 0.3, 30), (1.3, -0.1, -25)):      # creases
        k.box((0.12, 2.1, 0.1), (x, y, 1.02), CREASE, rot=(0, 0, rz), rough=0.95, bevel=0.04)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "mirror_stand mirror_glass mirror_glass_see hammer nail tear cloth_sheet").split()}

LABELS = {}
SCREENS = {}
