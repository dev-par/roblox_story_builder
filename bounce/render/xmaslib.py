"""Christmas and family-comedy props (Blender side), made for the "Santa and mom" rebuild, usable in any story.
Same rules as proplib.py: base at z = 0, centred on x/y, front +y. Sizes: core/xmasinfo.py.

The spinning clock: put clock_dial, clock_hour and clock_minute at the SAME pos (the dial's centre, not its base) with
the SAME yaw (90 = facing +y); give the two hands a "path" whose pitch grows: [["w0", x, y, 90, z, 0], ["w4", x, y,
90, z, -1440]] = four fast turns (negative = clockwise from the front)."""
import math

from foodlib import _seg, _prism

RED, RED_D, WHITE, GREEN, GOLD = "#e0242c", "#a3141b", "#fbfaf6", "#1f8a4c", "#f2b824"


def _heart_pts(w, h, n=14):
    """a heart outline, width w, height h, lowest point at y 0"""
    pts = []
    for i in range(n * 2):
        t = 2 * math.pi * i / (n * 2)
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x / 32 * w, (y + 17) / 29 * h))
    return pts


def _bow(k, x, y, z, r, col):
    for s in (-1, 1):
        k.torus(r, r * 0.28, (x + s * r * 0.95, y, z), col, rot=(90, 0, s * 20), seg=18, ring=8)
    k.sphere(r * 0.4, (x, y, z), col)


def santa_letter(k):                   # a kid's letter on white paper; "text" prints big and red on top
    k.box((2.0, 0.05, 1.6), (0, 0, 0.8), WHITE, rough=0.85, bevel=0.0)
    for i in range(3):
        k.box((1.6, 0.02, 0.05), (0, 0.035, 0.72 - i * 0.22), "#9aa7c7", bevel=0.0)


def flower_bouquet(k):
    k.cyl(0.18, 1.2, (0, 0, 0.6), "#f7d9e6", r2=0.62, sides=10, rough=0.8)                 # paper cone
    k.torus(0.3, 0.07, (0, 0, 0.55), "#e64980", seg=18, ring=8)
    cols = ("#ff6fa8", "#c77dff", "#ffffff", "#ff8fb8", "#ffd43b", "#f06595", "#e5b8ff")
    for i in range(7):
        a = i * 2 * math.pi / 6
        x, y, z = (0, 0, 1.75) if i == 6 else (0.48 * math.cos(a), 0.4 * math.sin(a), 1.5)
        for j in range(5):
            b = j * 2 * math.pi / 5
            k.sphere(0.17, (x + 0.2 * math.cos(b), y + 0.08, z + 0.2 * math.sin(b)), cols[i], scale=(1, 0.8, 1), rough=0.7)
        k.sphere(0.12, (x, y + 0.2, z), "#ffe066", rough=0.6)
    for i in range(6):
        a = i * math.pi / 3 + 0.5
        k.sphere(0.24, (0.6 * math.cos(a), 0.45 * math.sin(a), 1.18), GREEN, scale=(1.2, 0.5, 0.6), rough=0.8)


def chocolate_heart(k):                # a padded red heart box with a gold ribbon, standing upright, facing +y
    _prism(k, _heart_pts(2.2, 2.0), 0.5, RED, loc=(0, 0.25, 0), rot=(90, 0, 0), rough=0.35, bevel=0.1)
    _prism(k, _heart_pts(1.75, 1.6), 0.12, "#f04650", loc=(0, 0.34, 0.2), rot=(90, 0, 0), rough=0.35, bevel=0.05)
    k.box((0.24, 0.62, 1.5), (0, 0, 0.82), GOLD, rough=0.35, bevel=0.03)
    _bow(k, 0, 0.42, 1.1, 0.26, GOLD)


def tiny_dress(k):                     # doll-sized red party dress, flared skirt, white trim and a bow
    _prism(k, [(-0.42, 0.75), (0.42, 0.75), (0.36, 1.45), (-0.36, 1.45)], 0.22, RED, loc=(0, 0.11, 0), rot=(90, 0, 0))
    _prism(k, [(-0.75, 0.0), (0.75, 0.0), (0.42, 0.8), (-0.42, 0.8)], 0.26, RED, loc=(0, 0.13, 0), rot=(90, 0, 0))
    k.box((1.54, 0.32, 0.14), (0, 0, 0.07), WHITE, rough=0.9, bevel=0.05)
    k.box((0.76, 0.3, 0.12), (0, 0, 1.42), WHITE, rough=0.9, bevel=0.05)
    k.box((0.88, 0.3, 0.13), (0, 0, 0.78), "#17181c", bevel=0.02)
    for s in (-1, 1):
        k.box((0.36, 0.24, 0.3), (s * 0.48, 0, 1.28), RED, rot=(0, s * 35, 0), bevel=0.08)
    _bow(k, 0, 0.2, 0.8, 0.15, GOLD)


def nice_list(k):                      # Santa's long scroll: two columns with green ticks and red crosses
    k.box((2.0, 0.05, 3.2), (0, 0, 1.8), "#fff6df", rough=0.9, bevel=0.0)
    for z in (0.2, 3.42):
        k.cyl(0.16, 2.25, (0, 0, z), "#b5793a", rot=(0, 90, 0), sides=14, rough=0.5)
    k.box((1.7, 0.02, 0.3), (0, 0.035, 3.0), RED, bevel=0.0)
    for i in range(6):
        z = 2.5 - i * 0.38
        k.box((1.05, 0.02, 0.09), (-0.25, 0.035, z), "#5c4a3a", bevel=0.0)
        c = (0.65, 0.04, z)
        if i % 3 == 1:
            for r in (45, -45):
                k.box((0.28, 0.02, 0.07), c, RED, rot=(0, r, 0), bevel=0.0)
        else:
            k.box((0.26, 0.02, 0.07), (0.6, 0.04, z + 0.03), GREEN, rot=(0, 50, 0), bevel=0.0)
            k.box((0.14, 0.02, 0.07), (0.74, 0.04, z - 0.03), GREEN, rot=(0, -45, 0), bevel=0.0)


def gold_key(k):                       # a chunky golden house key held upright, flat toward +y: ring low, teeth up
    k.torus(0.34, 0.12, (0, 0, 0.45), GOLD, rot=(90, 0, 0), seg=22, ring=10, rough=0.3, emit=0.15)
    k.cyl(0.11, 1.5, (0, 0, 1.5), GOLD, sides=14, rough=0.3, emit=0.15)
    for z, w in ((2.12, 0.5), (1.78, 0.36)):
        k.box((w, 0.16, 0.2), (w / 2, 0, z), GOLD, rough=0.3, emit=0.15, bevel=0.03)


def _gift(k, s, h, box, rib, x=0.0, y=0.0, z=0.0, rot=(0, 0, 0)):
    k.box((s, s, h), (x, y, z + h / 2), box, rot=rot, rough=0.45, bevel=0.05)
    k.box((s * 1.03, s * 0.2, h * 1.03), (x, y, z + h / 2), rib, rot=rot, rough=0.4, bevel=0.02)
    k.box((s * 0.2, s * 1.03, h * 1.03), (x, y, z + h / 2), rib, rot=rot, rough=0.4, bevel=0.02)


def gift_red(k):
    _gift(k, 1.5, 1.3, RED, GOLD)
    _bow(k, 0, 0, 1.5, 0.28, GOLD)


def candy_cane(k):
    for i in range(7):
        k.cyl(0.13, 0.2, (0.28, 0, 0.1 + i * 0.2), RED if i % 2 else WHITE, sides=14, rough=0.3, bevel=0.0)
    for i in range(7):
        a0, a1 = math.pi * i / 7, math.pi * (i + 1) / 7
        _seg(k, (0.28 * math.cos(a0), 0, 1.4 + 0.4 * math.sin(a0)), (0.28 * math.cos(a1), 0, 1.4 + 0.4 * math.sin(a1)), 0.13,
             WHITE if i % 2 else RED, sides=14, rough=0.3, bevel=0.0)


SACK = "#9b6234"


def gift_sack(k):                      # a bulging brown sack tied with a rope, presents peeking out of the top
    k.sphere(1.3, (0, 0, 1.15), SACK, scale=(1.05, 1.0, 0.9), rough=0.95)
    k.cyl(1.05, 0.9, (0, 0, 1.9), SACK, r2=0.62, sides=14, rough=0.95)
    k.torus(0.62, 0.11, (0, 0, 2.32), "#e8c98f", seg=20, ring=8, rough=0.9)
    k.cyl(0.6, 0.5, (0, 0, 2.6), "#8a5429", r2=1.0, sides=14, rough=0.95)
    _gift(k, 0.75, 0.65, "#2563eb", "#facc15", -0.35, 0.1, 2.65, (0, 18, 10))
    _gift(k, 0.65, 0.6, RED, WHITE, 0.4, 0.0, 2.7, (0, -20, 25))
    k.box((0.75, 0.06, 0.75), (0, 1.3, 1.15), "#7c4a22", rot=(0, 45, 0), rough=0.95, bevel=0.0)       # patch


def sack_hand(k):                      # the same sack, small enough to carry: hangs from the fist of a lowered right arm
    k.sphere(0.95, (0, 0, 0.85), SACK, scale=(1.05, 1.0, 0.9), rough=0.95)
    k.cyl(0.78, 0.7, (0, 0, 1.4), SACK, r2=0.4, sides=14, rough=0.95)
    k.torus(0.4, 0.09, (0, 0, 1.74), "#e8c98f", seg=18, ring=8, rough=0.9)
    k.cyl(0.36, 0.35, (0, 0, 1.92), "#8a5429", r2=0.62, sides=14, rough=0.95)
    _gift(k, 0.5, 0.45, "#2563eb", "#facc15", -0.5, 0.35, 1.45, (0, 25, 10))
    k.box((0.55, 0.06, 0.55), (0, 0.95, 0.85), "#7c4a22", rot=(0, 45, 0), rough=0.95, bevel=0.0)


def cereal_spoon(k):                   # a big spoon of cereal, pointing +y
    k.box((0.12, 1.3, 0.07), (0, 0.0, 0.1), "#cfd6e0", rough=0.2, bevel=0.02)
    k.sphere(0.27, (0, 0.8, 0.1), "#cfd6e0", scale=(1, 1.3, 0.45), rough=0.2)
    for x, y, c in ((-0.1, 0.75, "#ff6b4a"), (0.1, 0.9, "#ffd23f"), (0.02, 0.65, "#5bc26a")):
        k.sphere(0.11, (x, y, 0.24), c, rough=0.7)


def gift_sack_open(k):                 # the sack on its side, mouth toward +x, presents spilled on the floor
    k.sphere(1.2, (-1.4, 0, 0.95), SACK, scale=(1.15, 1.0, 0.8), rough=0.95)
    k.cyl(0.95, 1.0, (-0.1, 0, 0.8), SACK, rot=(0, 90, 0), r2=0.75, sides=14, rough=0.95)
    k.torus(0.75, 0.12, (0.4, 0, 0.8), "#e8c98f", rot=(0, 90, 0), seg=20, ring=8, rough=0.9)
    for s, h, b, r, x, y, yw in ((1.0, 0.8, "#2563eb", "#facc15", 1.2, 0.3, 20), (0.8, 0.7, RED, WHITE, 2.2, -0.8, -15),
                                 (0.9, 0.7, "#16a34a", RED, 1.9, 1.3, 40), (0.7, 0.6, "#9333ea", "#f9a8d4", 1.0, -1.4, 10)):
        _gift(k, s, h, b, r, x, y, 0, (0, 0, yw))


def mail_truck(k):                     # a boxy white mail van, front at +x, 9 long, lit headlights, MAIL both sides
    import math as m
    import sets_school
    body, blue, red = "#f4f6fa", "#2456a8", "#d7263d"
    k.box((6.2, 4.2, 4.0), (-1.4, 0, 3.0), body, rough=0.4, bevel=0.14)                    # cargo box
    k.box((2.4, 4.1, 2.0), (2.9, 0, 2.0), body, rough=0.4, bevel=0.14)                     # cab, lower
    k.box((1.8, 4.0, 2.0), (2.4, 0, 3.9), body, rough=0.4, bevel=0.14)                     # cab, upper
    k.box((1.2, 4.1, 1.2), (4.1, 0, 1.6), body, rough=0.4, bevel=0.14)                     # bonnet
    k.box((0.1, 3.5, 1.35), (3.33, 0, 3.95), "#22364f", rough=0.08, bevel=0.02)            # windscreen
    for s in (-1, 1):
        k.box((1.2, 0.08, 1.2), (2.4, s * 2.02, 3.95), "#22364f", rough=0.08, bevel=0.02)
        k.box((6.24, 0.06, 0.42), (-1.4, s * 2.12, 1.75), blue, bevel=0.0)                 # stripes
        k.box((6.24, 0.06, 0.2), (-1.4, s * 2.12, 1.38), red, bevel=0.0)
        k.box((0.1, 0.75, 0.5), (4.71, s * 1.35, 1.75), "#fff3c4", emit=7.0, bevel=0.02)   # headlights
        k.box((0.1, 0.5, 0.5), (-4.52, s * 1.6, 1.6), "#ff3b30", emit=3.0, bevel=0.02)
        t = sets_school.text("MAIL", (-1.4, s * 2.16, 3.4), 1.5, blue, rot=(m.radians(90), 0, m.radians(180 if s > 0 else 0)),
                             extrude=0.02)
        t.parent = k.root
        for x in (-3.1, 2.9):
            k.cyl(0.85, 0.6, (x, s * 1.95, 0.85), "#15171c", rot=(90, 0, 0), rough=0.8)
            k.cyl(0.42, 0.66, (x, s * 1.95, 0.85), "#b4bac4", rot=(90, 0, 0), rough=0.4)
    k.box((0.3, 4.3, 0.4), (4.75, 0, 1.0), "#3a3f49", bevel=0.05)
    k.box((6.0, 4.0, 0.3), (-1.4, 0, 5.15), "#ffffff", rough=0.9, bevel=0.12)              # snow on the roof
    k.torus(0.5, 0.15, (4.78, 0, 2.0), GREEN, rot=(0, 90, 0), seg=20, ring=8, rough=0.8)    # wreath on the grille
    k.sphere(0.16, (4.9, 0, 1.55), RED)


def wreath(k):                         # hangs on a door: centre at z 1.2, flat back at y 0
    for i in range(16):
        a = 2 * math.pi * i / 16
        k.sphere(0.34, (0.85 * math.cos(a), 0.15, 1.2 + 0.85 * math.sin(a)), GREEN if i % 2 else "#2fa35c",
                 scale=(1, 0.6, 1), rough=0.85)
        if i % 3 == 0:
            k.sphere(0.12, (0.85 * math.cos(a), 0.4, 1.2 + 0.85 * math.sin(a)), RED, emit=0.4)
    _bow(k, 0, 0.42, 0.42, 0.3, RED)


def mistletoe(k):                      # hang it with its string's top (z 4.6) at the ceiling
    k.cyl(0.04, 3.0, (0, 0, 3.1), "#5b4630", sides=8, bevel=0.0)
    for i in range(6):
        a = i * math.pi / 3
        k.sphere(0.5, (0.5 * math.cos(a), 0.35 * math.sin(a), 0.95), "#2fa35c" if i % 2 else GREEN, scale=(1.1, 0.45, 0.5), rough=0.7)
        k.sphere(0.42, (0.32 * math.cos(a + 0.5), 0.3 * math.sin(a + 0.5), 0.55), GREEN, scale=(0.6, 0.45, 1.0), rough=0.7)
    for x, y, z in ((-0.2, 0.3, 0.4), (0.18, 0.34, 0.32), (0.0, 0.36, 0.6)):
        k.sphere(0.17, (x, y, z), "#ffffff", rough=0.3, emit=0.3)
    _bow(k, 0, 0.1, 1.5, 0.32, RED)


def santa_hat(k):                      # a Santa hat that has been left behind (flopped over to +x)
    k.torus(0.62, 0.21, (0, 0, 0.21), WHITE, seg=22, ring=10, rough=1.0)
    pts = [((0, 0, 0.25), 0.6), ((0.08, 0, 0.7), 0.48), ((0.35, 0, 1.0), 0.33), ((0.72, 0, 0.95), 0.2), ((0.95, 0, 0.68), 0.1)]
    for (p0, r0), (p1, r1) in zip(pts, pts[1:]):
        _seg(k, p0, p1, r0, RED, r2=r1, sides=18, rough=0.9, bevel=0.0)
        k.sphere(r1, p1, RED, rough=0.9)
    k.sphere(0.24, (1.0, 0, 0.5), WHITE, rough=1.0)


def santa_beard(k):                    # the beard alone, facing +y, a strap at the back
    for row, (n, z, r, w) in enumerate(((5, 1.15, 0.27, 0.62), (4, 0.85, 0.29, 0.5), (3, 0.55, 0.28, 0.36), (2, 0.3, 0.22, 0.16))):
        for i in range(n):
            x = (i / (n - 1) - 0.5) * 2 * w
            k.sphere(r, (x, 0.12 - abs(x) * 0.15, z), WHITE, scale=(1, 0.7, 1.1), rough=1.0)
    for s in (-1, 1):
        k.sphere(0.22, (s * 0.26, 0.3, 1.28), WHITE, scale=(1.5, 0.6, 0.6), rough=1.0)
    k.torus(0.62, 0.03, (0, -0.25, 1.3), "#d8d8d8", seg=24, ring=6)


def blue_slippers(k):                  # dad's fluffy slippers, toes toward +y, one per R6 leg (x -0.62 / 0.62)
    for s in (-1, 1):
        k.box((1.2, 2.2, 0.28), (s * 0.66, 0.25, 0.14), "#2f6fd0", rough=0.9, bevel=0.1)
        k.box((1.24, 1.15, 0.62), (s * 0.66, 0.85, 0.5), "#5aa2f2", rough=1.0, bevel=0.22)
        k.torus(0.42, 0.17, (s * 0.66, 0.3, 0.72), "#d8ecff", rot=(70, 0, 0), seg=18, ring=8, rough=1.0)
        k.sphere(0.2, (s * 0.66, 1.0, 0.88), "#ffffff", rough=1.0)


def clock_dial(k):                     # centre at the origin, facing local +x
    k.cyl(2.5, 0.3, (-0.1, 0, 0), "#4a2e1c", rot=(0, 90, 0), sides=48, rough=0.5)
    k.cyl(2.2, 0.1, (0.1, 0, 0), "#fbf4e2", rot=(0, 90, 0), sides=48, rough=0.6, bevel=0.0)
    for i in range(12):
        a = 2 * math.pi * i / 12
        L = 0.5 if i % 3 == 0 else 0.28
        r = 2.0 - L / 2
        k.box((0.06, 0.2 if i % 3 == 0 else 0.12, L), (0.18, -r * math.sin(a), r * math.cos(a)), "#1c1a1f",
              rot=(math.degrees(a), 0, 0), bevel=0.0)


def clock_minute(k):
    k.box((0.07, 0.16, 2.0), (0.28, 0, 0.8), "#1c1a1f", bevel=0.0)
    k.cyl(0.17, 0.14, (0.3, 0, 0), RED, rot=(0, 90, 0), sides=18)


def clock_hour(k):
    k.box((0.07, 0.24, 1.35), (0.23, 0, 0.5), "#1c1a1f", bevel=0.0)


def love_heart(k):
    _prism(k, _heart_pts(1.6, 1.5), 0.35, "#ff5fa2", loc=(0, 0.17, 0), rot=(90, 0, 0), rough=0.3, emit=0.9, bevel=0.1)


def cross_mark(k):
    for r in (45, -45):
        k.box((7.2, 0.3, 1.0), (0, 0, 3.0), "#e01010", rot=(0, r, 0), rough=0.4, emit=0.35, bevel=0.1)


def hall_sign(k):                      # bottom at z 0; hang with pos z
    k.box((6.4, 0.2, 2.6), (0, 0, 1.3), "#f3ead8", rough=0.6, bevel=0.06)
    k.box((6.0, 0.24, 2.2), (0, 0.02, 1.3), GREEN, rough=0.6, bevel=0.04)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "santa_letter flower_bouquet chocolate_heart tiny_dress nice_list gold_key gift_red candy_cane gift_sack "
    "gift_sack_open sack_hand cereal_spoon mail_truck wreath mistletoe santa_hat santa_beard blue_slippers clock_dial clock_minute clock_hour "
    "love_heart cross_mark hall_sign").split()}

LABELS = {"cereal_box": (0.0, 0.43, 2.75, 0.42, "#ffffff"),
          "santa_letter": (0.0, 0.04, 1.18, 0.3, "#d7263d"), "hall_sign": (0.0, 0.17, 1.3, 0.82, "#ffffff"),
          "nice_list": (0.0, 0.05, 3.0, 0.21, "#ffffff")}
SCREENS = {}
