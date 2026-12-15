"""Film-set / TV-studio props (Blender side): clapperboards, film cameras, light stands, road cases, a megaphone,
script pages, a tennis ball on a stick, a rowboat, a fishing rod, a giant lake eye, freezer doors, comment cards and
more (made for the "not in this town" video, usable in any story). Same rules as proplib.py: base at z = 0, centred
on x/y, front +y. Hand props are built as held with the arm pointing forward: +y = away from the fist, +z = up.
Sizes and grips: core/filminfo.py. Registered through proplib (BUILDERS, LABELS, SCREENS update)."""
import math

from foodlib import _seg, _prism, _glass, _star

BLACK = "#16171b"
WHITE = "#f8fafc"
STEEL = "#b8bec8"
RED = "#dc2626"
WOOD = "#9a5b2c"


# ------------------------------------------------------------------ hand props

def coffee_cup(k):                     # a take-away coffee cup with a lid and a sleeve, ~1.1 tall
    k.cyl(0.3, 0.95, (0, 0, 0.5), WHITE, r2=0.36, sides=20, rough=0.4)
    k.cyl(0.37, 0.36, (0, 0, 0.52), "#8b5a2b", r2=0.38, sides=20, rough=0.7)     # cardboard sleeve
    k.cyl(0.4, 0.1, (0, 0, 1.0), "#3b2416", sides=20, rough=0.4)                  # lid
    k.cyl(0.3, 0.08, (0, 0, 1.08), "#3b2416", r2=0.24, sides=20, rough=0.4)


def _slate(k, shut):
    k.box((2.2, 0.14, 1.55), (0, 0, 0.78), BLACK, rough=0.35, bevel=0.05)        # the slate (text on its +y face)
    for i in range(3):                                                             # chalk lines
        k.box((2.0, 0.02, 0.04), (0, 0.08, 1.05 - i * 0.42), "#e5e7eb", bevel=0.0)
    ang = 0 if shut else 24
    a = math.radians(ang)
    piv = (-1.1, 0.0, 1.6)                                                         # hinge at the top-left corner
    for j, (z, rot) in enumerate(((1.6, 0), (1.92, ang))):                         # fixed bar + clapper stick
        cx = 0.0 if j == 0 else piv[0] + 1.1 * math.cos(a)
        cz = z if j == 0 else piv[2] + 0.32 + 1.1 * math.sin(a)
        k.box((2.2, 0.16, 0.3), (cx, 0, cz), BLACK, rot=(0, -rot, 0), bevel=0.03)
        for s in range(5):                                                         # diagonal white stripes
            off = -0.9 + s * 0.45
            sx = cx + off * math.cos(math.radians(rot))
            sz = cz + off * math.sin(math.radians(rot))
            k.box((0.18, 0.18, 0.31), (sx, 0, sz), WHITE, rot=(0, -rot - 35, 0), bevel=0.0)


def clapper_open(k):                   # a film clapperboard, clapper stick raised; "text" prints on the slate
    _slate(k, False)


def clapper_shut(k):                   # the same, snapped shut (swap open -> shut on the "Cut!" word)
    _slate(k, True)


def script_page(k):                    # a white script page held up (portrait); "text" prints on it
    k.box((1.5, 0.05, 2.0), (0, 0, 1.0), "#fbfaf5", rough=0.85, bevel=0.0)
    for i in range(3):
        k.cyl(0.05, 0.03, (-0.6, 0.03, 1.75 - i * 0.7), "#1f2937", rot=(90, 0, 0), sides=8)


def megaphone(k):                      # a red-and-white megaphone pointing forward (+y)
    _seg(k, (0, -0.1, 0.25), (0, 1.5, 0.25), 0.18, RED, r2=0.62, sides=20, rough=0.4)
    _seg(k, (0, 0.9, 0.25), (0, 1.2, 0.25), 0.47, WHITE, r2=0.55, sides=20, rough=0.4)
    k.cyl(0.6, 0.06, (0, 1.52, 0.25), "#1f2937", rot=(90, 0, 0), sides=20)
    k.box((0.16, 0.3, 0.5), (0, 0.15, -0.05), "#1f2937", bevel=0.03)              # handle


def tennis_stick(k):                   # a tennis ball on a long thin stick (the eye-line stand-in for a CGI creature)
    _seg(k, (0, -0.4, 0.0), (0, 4.8, 1.4), 0.07, "#1f2937", sides=10, rough=0.4)
    k.sphere(0.36, (0, 5.0, 1.46), "#d4f03c", rough=0.9)
    for r in (0.0,):
        k.torus(0.36, 0.025, (0, 5.0, 1.46), WHITE, rot=(60, 20, 0), seg=24, ring=6)


def fishing_rod(k):                    # a fishing rod pointing forward and up, with a reel and a line hanging from the tip
    _seg(k, (0, -0.6, -0.1), (0, 5.6, 2.6), 0.06, "#1e40af", r2=0.025, sides=10, rough=0.3)
    _seg(k, (0, -0.6, -0.1), (0, 0.4, 0.33), 0.09, "#111827", sides=10)          # grip
    k.cyl(0.2, 0.16, (0.18, 0.3, 0.18), STEEL, rot=(0, 90, 0), sides=16)          # reel
    _seg(k, (0, 5.6, 2.6), (0, 6.3, -2.2), 0.012, "#e5e7eb", sides=4)             # line
    k.sphere(0.13, (0, 6.32, -2.25), RED)                                          # float


def sandwich(k):                       # a sandwich held flat
    k.box((0.9, 0.9, 0.16), (0, 0, 0.08), "#f2c27a", rough=0.8, bevel=0.06)
    k.box((0.98, 0.98, 0.07), (0, 0, 0.19), "#4ade80", rough=0.7, bevel=0.03)
    k.box((0.92, 0.92, 0.08), (0, 0, 0.27), "#ef4444", rough=0.6, bevel=0.03)
    k.box((0.9, 0.9, 0.16), (0, 0, 0.39), "#f2c27a", rough=0.8, bevel=0.06)


def paint_roller(k):                   # a paint roller on a long handle (roller across x at the far end)
    _seg(k, (0, -0.4, 0.0), (0, 2.6, 0.9), 0.07, "#1f2937", sides=10)
    _seg(k, (0, 2.6, 0.9), (0, 2.9, 1.3), 0.05, STEEL, sides=8)
    k.cyl(0.24, 1.2, (0, 2.9, 1.5), "#f472b6", rot=(0, 90, 0), sides=16, rough=0.9)


# ------------------------------------------------------------------ studio gear (floor props)

def film_camera(k):                    # a studio film camera on a tripod, lens toward +y, lens centre at z ~5.3
    for ang in (0, 120, 240):
        a = math.radians(ang + 90)
        _seg(k, (0, 0, 4.4), (1.4 * math.cos(a), 1.4 * math.sin(a), 0.0), 0.08, "#2d2f36", sides=8)
    k.cyl(0.18, 0.6, (0, 0, 4.6), "#2d2f36", sides=12)
    k.box((1.3, 2.0, 1.2), (0, -0.2, 5.3), BLACK, rough=0.35, bevel=0.1)          # body
    k.cyl(0.42, 0.9, (0, 1.15, 5.3), "#0b0c0f", rot=(90, 0, 0), sides=20, rough=0.2)
    k.cyl(0.47, 0.12, (0, 1.6, 5.3), STEEL, rot=(90, 0, 0), sides=20, rough=0.25)
    k.cyl(0.36, 0.04, (0, 1.66, 5.3), "#1e3a8a", rot=(90, 0, 0), sides=20, rough=0.05, emit=0.15)
    for x in (-0.34, 0.34):                                                        # film reels on top
        k.cyl(0.55, 0.22, (x * 0.0, -0.55 + (0.95 if x > 0 else 0), 6.35), "#2d2f36", rot=(0, 90, 0), sides=20)
    k.box((0.5, 0.7, 0.5), (0.75, -0.6, 5.6), "#334155", bevel=0.05)               # viewfinder / monitor
    k.box((0.04, 0.5, 0.36), (1.01, -0.6, 5.6), "#93c5fd", emit=0.4, bevel=0.0)
    k.sphere(0.07, (0.4, 0.5, 5.95), RED, emit=2.0)                                # tally light


def light_stand(k):                    # a studio light: tripod, pole and a big square softbox facing +y (lit face)
    for ang in (0, 120, 240):
        a = math.radians(ang + 90)
        _seg(k, (0, 0, 2.2), (1.3 * math.cos(a), 1.3 * math.sin(a), 0.0), 0.07, "#2d2f36", sides=8)
    k.cyl(0.08, 4.8, (0, 0, 4.2), "#2d2f36", sides=10)
    k.box((2.6, 1.6, 2.6), (0, -0.4, 7.2), BLACK, rough=0.4, bevel=0.08)
    k.box((2.3, 0.05, 2.3), (0, 0.42, 7.2), "#fffaf0", emit=3.0, bevel=0.0)


def road_case(k):                      # a red equipment road case with black edges and silver corners (sit on it: z 2.0)
    k.box((3.0, 1.9, 2.0), (0, 0, 1.0), "#c81e1e", rough=0.45, bevel=0.06)
    for z in (0.05, 1.95):
        k.box((3.06, 1.96, 0.14), (0, 0, z), BLACK, bevel=0.03)
    for x in (-1.5, 1.5):
        for y in (-0.95, 0.95):
            k.box((0.22, 0.22, 2.04), (x, y, 1.0), BLACK, bevel=0.03)
            for z in (0.15, 1.85):
                k.box((0.3, 0.3, 0.3), (x, y, z), STEEL, rough=0.25, bevel=0.06)
    k.box((0.7, 0.12, 0.22), (0, 0.98, 1.3), STEEL, rough=0.25, bevel=0.03)


def directors_chair(k):                # a director's folding chair, seat z 2.4, faces +y
    for x in (-0.9, 0.9):
        for y in (-0.7, 0.7):
            _seg(k, (x, y, 0), (x, -y * 0.6, 2.3), 0.08, WOOD, sides=8)
        _seg(k, (x, -0.75, 0), (x, -0.75, 4.2), 0.08, WOOD, sides=8)
        k.box((0.12, 1.5, 0.12), (x, 0, 3.1), WOOD, bevel=0.03)
    k.box((1.9, 1.4, 0.08), (0, 0, 2.4), "#1f2937", rough=0.9, bevel=0.0)
    k.box((1.9, 0.08, 0.9), (0, -0.78, 3.65), "#1f2937", rough=0.9, bevel=0.0)


def dolly_track(k):                    # a straight camera dolly track along x, 20 long (two rails on wooden sleepers)
    for i in range(11):
        k.box((0.4, 2.6, 0.16), (-10 + i * 2.0, 0, 0.08), "#8b5a2b", rough=0.8, bevel=0.02)
    for y in (-0.9, 0.9):
        k.cyl(0.09, 20.4, (0, y, 0.26), STEEL, rot=(0, 90, 0), sides=10, rough=0.25)


def step_ladder(k):                    # an aluminium A-frame step ladder, 6.5 high (top step z ~5.6)
    for y, s in ((-1.0, 1), (1.0, -1)):
        for x in (-0.9, 0.9):
            _seg(k, (x, y, 0), (x * 0.75, 0.0, 6.4), 0.09, STEEL, sides=8, rough=0.3)
    for i in range(5):
        z = 1.1 + i * 1.1
        y = 1.0 - (z / 6.4) * 1.0
        k.box((1.6 * (1 - z / 12.8), 0.5, 0.12), (0, y - 0.1, z), STEEL, rough=0.3, bevel=0.03)
    k.box((1.5, 1.0, 0.16), (0, 0, 6.45), "#9ca3af", bevel=0.04)
    k.box((0.9, 0.7, 0.6), (0, -0.1, 6.83), "#60a5fa", bevel=0.05)               # paint tray


# ------------------------------------------------------------------ lake / boat

def rowboat(k):                        # a wooden rowboat along y (bow at +y), white hull with a red stripe; bench seat z 1.25
    out = [(-1.25, -3.4), (1.25, -3.4), (1.65, -1.6), (1.62, 1.0), (1.1, 2.7), (0.0, 3.75), (-1.1, 2.7),
           (-1.62, 1.0), (-1.65, -1.6)]
    _prism(k, out, 0.7, WHITE, loc=(0, 0, -0.35), rough=0.5, bevel=0.15)                 # bottom
    _prism(k, [(x * 0.86, y * 0.9) for x, y in out], 0.05, "#a0612f", loc=(0, 0, 0.33), rough=0.8, bevel=0.0)
    for (x0, y0), (x1, y1) in zip(out, out[1:] + out[:1]):                               # side walls round the rim
        L = math.hypot(x1 - x0, y1 - y0) + 0.12
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        k.box((L, 0.22, 0.85), (mx, my, 0.72), WHITE, rot=(0, 0, yaw), rough=0.5, bevel=0.05)
        k.box((L + 0.02, 0.26, 0.26), (mx, my, 0.62), RED, rot=(0, 0, yaw), rough=0.5, bevel=0.04)
        k.box((L, 0.32, 0.12), (mx, my, 1.18), "#7c4a22", rot=(0, 0, yaw), rough=0.7, bevel=0.03)
    k.box((3.1, 0.9, 0.2), (0, -0.3, 1.15), "#c47a3e", rough=0.8, bevel=0.04)          # bench
    k.box((2.3, 0.7, 0.2), (0, 2.0, 1.05), "#c47a3e", rough=0.8, bevel=0.04)
    for x, s in ((-1.75, -1), (1.75, 1)):                                                  # oars
        _seg(k, (x, -0.4, 1.2), (x + s * 2.6, 0.6, -0.1), 0.07, "#b07a43", sides=8)
        k.box((0.5, 0.9, 0.08), (x + s * 2.7, 0.65, -0.12), "#b07a43", rot=(0, s * 20, 0), bevel=0.03)
    k.box((1.0, 0.8, 0.6), (0.6, -2.5, 0.68), "#2563eb", bevel=0.06)                     # tackle box


def lake_eye(k):                       # a giant creature eye rising from a lake: eyeball facing +y, green scaly lid,
    k.sphere(4.2, (0, 0, 3.4), "#f5f5f0", scale=(1.0, 0.85, 1.0), rough=0.25)     # orange spikes (~11 tall, ~12 wide)
    k.cyl(2.6, 0.2, (0, 3.45, 3.4), "#f59e0b", rot=(90, 0, 0), sides=28, rough=0.25)
    k.cyl(1.7, 0.22, (0, 3.5, 3.4), "#facc15", rot=(90, 0, 0), sides=28, rough=0.25, emit=0.2)
    k.box((0.55, 0.3, 3.9), (0, 3.6, 3.4), "#111111", rough=0.15, bevel=0.2)       # slit pupil
    k.sphere(0.45, (1.0, 3.55, 4.6), WHITE, emit=0.8)                              # shine
    k.sphere(5.0, (0, -1.2, 6.3), "#16a34a", scale=(1.15, 0.9, 0.42), rough=0.6)   # upper lid (covers the eye top)
    k.sphere(5.1, (0, -0.3, 0.2), "#15803d", scale=(1.2, 1.0, 0.45), rough=0.6)     # lower lid / skin at the water
    for i in range(7):
        a = math.radians(-60 + i * 20)
        x, y = 5.2 * math.sin(a), 3.0 * math.cos(a) - 1.6
        k.cyl(0.45, 1.6, (x, y, 8.4 - abs(i - 3) * 0.3), "#f97316", r2=0.04, rot=(-25 * math.cos(a), 25 * math.sin(a), 0), sides=8)


# ------------------------------------------------------------------ supermarket

def _freezer_door(k, frost):
    k.box((3.5, 0.24, 8.0), (0, 0, 4.0), RED, rough=0.4, bevel=0.06)               # frame (opening cut by the glass)
    g = k.box((3.0, 0.1, 7.4), (0, 0.1, 4.0), "#e0f2fe" if frost else "#bae6fd", rough=0.1, bevel=0.0)
    _glass(k, g, "#f1f5f9" if frost else "#bae6fd", 0.86 if frost else 0.28)
    k.box((0.14, 0.2, 2.2), (1.25, 0.32, 4.0), STEEL, rough=0.2, bevel=0.04)       # handle
    k.box((3.5, 0.3, 0.3), (0, 0.02, 7.9), "#facc15", bevel=0.04)


def freezer_door(k):                   # a supermarket freezer's glass door in a red frame, 3.5 x 8 (clear glass)
    _freezer_door(k, False)


def freezer_door_frost(k):             # the same door frosted over (a shape behind it shows as a soft shadow)
    _freezer_door(k, True)


def soup_bowl(k):                      # a white bowl full of orange soup
    k.cyl(0.95, 0.6, (0, 0, 0.35), WHITE, r2=0.6, sides=24, rough=0.3)
    k.cyl(0.85, 0.06, (0, 0, 0.62), "#f97316", sides=24, rough=0.3)
    for i in range(4):
        k.sphere(0.1, (0.3 * math.cos(i * 1.7), 0.3 * math.sin(i * 1.7), 0.66), "#16a34a")


# ------------------------------------------------------------------ party, signs, phone world

def _present(k, box, ribbon):
    k.box((2.2, 2.2, 1.9), (0, 0, 0.95), box, rough=0.45, bevel=0.06)
    k.box((2.26, 0.4, 1.96), (0, 0, 0.95), ribbon, rough=0.4, bevel=0.03)
    k.box((0.4, 2.26, 1.96), (0, 0, 0.95), ribbon, rough=0.4, bevel=0.03)
    for s in (-1, 1):
        k.torus(0.42, 0.12, (s * 0.38, 0, 2.15), ribbon, rot=(90, 0, s * 25), seg=18, ring=8)


def present_blue(k):                   # a wrapped gift box (2.2 wide) with a bow
    _present(k, "#2563eb", "#facc15")


def present_purple(k):
    _present(k, "#9333ea", "#f9a8d4")


def present_yellow(k):
    _present(k, "#facc15", "#dc2626")


def banner(k):                         # a long yellow banner with a red border, 14 x 2.2 (faces +y, bottom at z 0); "text"
    k.box((14.4, 0.2, 2.6), (0, 0, 1.3), RED, rough=0.5, bevel=0.05)
    k.box((14.0, 0.24, 2.2), (0, 0.02, 1.3), "#facc15", rough=0.5, bevel=0.03)


def warning_sign(k):                   # a red sign board with a white border, 9 x 3.2 (faces +y); "text" in white
    k.box((9.4, 0.3, 3.6), (0, 0, 1.8), WHITE, rough=0.4, bevel=0.06)
    k.box((9.0, 0.34, 3.2), (0, 0.02, 1.8), "#dc2626", rough=0.4, bevel=0.04)


def chalkboard(k):                     # a big green chalkboard in a wooden frame, 12 x 7.5 (faces +y, bottom at z 0);
    k.box((12.6, 0.4, 8.1), (0, 0, 4.05), "#a16207", rough=0.6, bevel=0.08)       # "image" = what is written on it
    k.box((12.0, 0.44, 7.5), (0, 0.02, 4.05), "#14532d", rough=0.9, bevel=0.0)
    k.box((10.0, 0.6, 0.2), (0, 0.4, 0.2), "#a16207", bevel=0.04)                  # chalk tray


def _card(k, avatar):
    k.box((6.4, 0.18, 1.9), (0, 0, 0.95), WHITE, rough=0.4, bevel=0.35)
    k.cyl(0.62, 0.08, (2.5, 0.12, 0.95), avatar, rot=(90, 0, 0), sides=24, rough=0.4)
    for x in (2.72, 2.28):                                                       # smiley eyes
        k.cyl(0.08, 0.05, (x, 0.18, 1.12), "#111827", rot=(90, 0, 0), sides=10)
    k.torus(0.28, 0.05, (2.5, 0.18, 0.88), "#111827", rot=(90, 0, 0), seg=16, ring=6)
    k.box((0.5, 0.1, 0.32), (2.5, 0.2, 1.0), avatar, bevel=0.0)                   # hides the torus top half
    hx, hz = -2.7, 1.15                                                             # red heart (like)
    for s in (-1, 1):
        k.sphere(0.17, (hx + s * 0.13, 0.14, hz), "#ef4444", scale=(1, 0.4, 1))
    k.cyl(0.22, 0.08, (hx, 0.14, hz - 0.16), "#ef4444", rot=(90, 0, 0), sides=3)


def comment_card(k):                   # a social-media comment card: avatar circle, "text" = the comment, a red heart
    _card(k, "#f97316")


def comment_card_b(k):
    _card(k, "#22c55e")


def comment_card_c(k):
    _card(k, "#3b82f6")


def comment_card_d(k):
    _card(k, "#ec4899")


def count_card(k):                     # a comment counter pill: speech-bubble icon + "text" (e.g. 148K)
    k.box((5.2, 0.18, 1.9), (0, 0, 0.95), WHITE, rough=0.4, bevel=0.45)
    k.cyl(0.5, 0.1, (1.75, 0.12, 1.0), "#1f2937", rot=(90, 0, 0), sides=20)
    k.cyl(0.18, 0.1, (2.05, 0.12, 0.58), "#1f2937", rot=(90, 0, 0), sides=3)
    for i in range(3):
        k.cyl(0.07, 0.06, (1.55 + i * 0.2, 0.18, 1.0), WHITE, rot=(90, 0, 0), sides=8)


def pineapple_house(k):                # a giant pineapple you can live in: arched doorway at the front (+y) with a red flower
    import bmesh  # noqa                 box under it; an actor stands IN the doorway at about (0, 3.2); ~10 wide, 17 tall
    body = k.sphere(5.0, (0, 0, 6.2), "#f2a516", scale=(1.0, 1.0, 1.3), rough=0.65)
    for i in range(10):                                                            # diamond lattice bands
        a = math.radians(i * 36)
        for s in (-1, 1):
            k.torus(5.05, 0.09, (0, 0, 6.2), "#a8650f", rot=(65 * s, 0, i * 36), seg=40, ring=6)
    for i in range(9):                                                             # leafy crown
        a = math.radians(i * 40)
        _seg(k, (0, 0, 12.0), (2.6 * math.cos(a), 2.6 * math.sin(a), 17.0), 0.55, "#16a34a", r2=0.05, sides=6)
        _seg(k, (0, 0, 12.0), (1.3 * math.cos(a + 0.3), 1.3 * math.sin(a + 0.3), 16.0), 0.45, "#22c55e", r2=0.05, sides=6)
    k.box((4.4, 3.0, 6.6), (0, 4.0, 3.3), "#7c2d12", rough=0.8, bevel=0.1)        # doorway frame (dark arch)
    k.cyl(2.2, 3.0, (0, 4.0, 6.6), "#7c2d12", rot=(90, 0, 0), sides=24, rough=0.8)
    k.box((3.4, 3.2, 6.0), (0, 4.2, 3.4), "#fde68a", rough=0.9, emit=0.15, bevel=0.0)   # warm inside (actor stands here)
    k.box((5.6, 1.6, 1.6), (0, 6.0, 0.8), RED, rough=0.5, bevel=0.08)            # flower box
    for i, c in enumerate(("#a3e635", "#f9fafb", "#ec4899", "#a3e635", "#f9fafb", "#ec4899")):
        k.sphere(0.42, (-2.1 + i * 0.84, 6.0, 1.75), c, scale=(1, 1, 1.2))
    for s in (-1, 1):                                                              # green shutters
        k.box((1.0, 0.3, 3.2), (s * 3.4, 5.2, 5.0), "#16a34a", rot=(0, 0, -s * 15), bevel=0.06)


def phone_frame(k):                    # a big phone standing up, screen facing +y, 9 x 18 at scale 1, bottom at z 0;
    k.box((9.0, 0.6, 18.0), (0, 0, 9.0), "#111827", rough=0.3, bevel=0.6)         # "image" = what the screen shows
    k.box((8.2, 0.05, 17.0), (0, 0.31, 9.0), "#020617", rough=0.2, bevel=0.0)
    k.box((2.4, 0.05, 0.5), (0, 0.34, 17.0), "#020617", bevel=0.0)                 # notch


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "coffee_cup clapper_open clapper_shut script_page megaphone tennis_stick fishing_rod sandwich paint_roller "
    "film_camera light_stand road_case directors_chair dolly_track step_ladder rowboat lake_eye freezer_door "
    "freezer_door_frost soup_bowl present_blue present_purple present_yellow banner warning_sign chalkboard "
    "comment_card comment_card_b comment_card_c comment_card_d count_card pineapple_house phone_frame").split()}

# words on a prop: name -> (x, y, z, letter size, colour) of the text's centre, in the prop's own space
LABELS = {"clapper_open": (0.0, 0.09, 0.78, 0.3, "#f8fafc"), "clapper_shut": (0.0, 0.09, 0.78, 0.3, "#f8fafc"),
          "script_page": (0.08, 0.04, 1.0, 0.17, "#111827"), "banner": (0.0, 0.16, 1.3, 1.1, "#b91c1c"),
          "warning_sign": (0.0, 0.2, 1.8, 0.95, "#ffffff"),
          "comment_card": (-0.4, 0.12, 0.95, 0.55, "#111827"), "comment_card_b": (-0.4, 0.12, 0.95, 0.55, "#111827"),
          "comment_card_c": (-0.4, 0.12, 0.95, 0.55, "#111827"), "comment_card_d": (-0.4, 0.12, 0.95, 0.55, "#111827"),
          "count_card": (-0.6, 0.12, 0.95, 0.8, "#111827")}

# a picture on a prop: name -> (x, y, z, width, height, glow) of the picture panel, in the prop's own space
SCREENS = {"chalkboard": (0.0, 0.26, 4.05, 11.8, 7.3, 0.25), "phone_frame": (0.0, 0.36, 9.0, 8.2, 17.0, 1.2)}
