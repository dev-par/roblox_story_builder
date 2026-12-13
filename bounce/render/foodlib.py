"""Food, coin and money-world props (Blender side). Same rules as proplib.py: base at z = 0, centred on x/y, front +y.
Sizes: core/foodinfo.py. Registered through proplib.BUILDERS.update(foodlib.BUILDERS). bpy/bmesh are imported lazily so
this module imports anywhere."""
import math
import random

GOLD = "#eaa200"
GOLD2 = "#c47400"
GOLD_HI = "#ffc21a"
GLOW = 0.15          # gold glow: hotter than this washes the colour out to cream


# ------------------------------------------------------------------ helpers

def _seg(k, p0, p1, r, color, r2=None, **kw):
    """A cylinder / cone from point p0 (radius r) to point p1 (radius r2)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    dz_n = max(-1.0, min(1.0, dz / L))
    th = math.degrees(math.acos(dz_n))
    psi = math.degrees(math.atan2(dx, -dy)) if (abs(dx) + abs(dy)) > 1e-6 else 0.0
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2)
    return k.cyl(r, L, mid, color, rot=(th, 0, psi), r2=r2, **kw)


def _prism(k, pts, h, color, loc=(0, 0, 0), rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.03):
    """A flat polygon (x, y) pts extruded up by h (local +z)."""
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    bm.faces.new(vs)
    ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.z = h
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return k._ob(bm, color, loc, rot, rough, emit, bevel, False)


def _glass(k, ob, color, alpha):
    """Make a part see-through."""
    import sets as S
    import bpy
    key = "food_clear_%s_%s" % (color.strip("#"), alpha)
    m = bpy.data.materials.get(key)
    if m is None:
        m = S.mat(key, color, 0.05, 0.0, 0.6)
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob


def _rot(ob, rx=0, ry=0, rz=0):
    ob.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    return ob


def _coin(k, loc, r=0.5, h=0.1, rot=(0, 0, 0), color=GOLD, emit=GLOW, sides=14):
    return k.cyl(r, h, loc, color, rot=rot, sides=sides, rough=0.25, emit=emit, bevel=0.02)


def _star(cx, cz, R, r, n=5):
    pts = []
    for i in range(n * 2):
        a = math.pi / 2 + i * math.pi / n
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
    return pts


# ------------------------------------------------------------------ hand props

def carrot(k):                        # lies along y: green top at -y (the fist end), tip toward +y
    o = "#f97316"
    pts = [(-0.62, 0.2), (-0.15, 0.185), (0.3, 0.12), (0.8, 0.02)]
    for a, b in zip(pts, pts[1:]):
        _seg(k, (0, a[0], 0.24), (0, b[0], 0.24), a[1], o, r2=b[1], sides=14, rough=0.55, bevel=0.0)
    for y, r in ((-0.3, 0.19), (0.0, 0.16), (0.3, 0.115)):                       # ridges
        k.torus(r, 0.022, (0, y, 0.24), "#c2410c", rot=(90, 0, 0), seg=14, ring=6)
    k.cyl(0.19, 0.05, (0, -0.64, 0.24), "#15803d", rot=(90, 0, 0), sides=14)
    for ang, tilt in ((0, 0), (120, 0), (240, 0)):                               # leafy top: three fanned leaves
        a = math.radians(ang + 90)
        dx, dz = math.cos(a) * 0.28, math.sin(a) * 0.28
        _seg(k, (0, -0.64, 0.24), (dx, -1.12, 0.24 + dz), 0.075, "#22c55e", r2=0.025, sides=6, bevel=0.0)
        k.sphere(0.08, (dx, -1.12, 0.24 + dz), "#4ade80", scale=(1.0, 1.7, 1.0))


def apple(k):
    k.sphere(0.36, (0, 0, 0.33), "#dc2626", scale=(1.0, 1.0, 0.92), rough=0.18)
    k.sphere(0.22, (0, 0, 0.08), "#b91c1c", scale=(1.0, 1.0, 0.7), rough=0.2)           # bottom taper
    k.sphere(0.13, (0.1, 0.24, 0.5), "#fecaca", scale=(0.7, 0.5, 1.2), emit=0.25, rough=0.1)   # shine
    k.cyl(0.07, 0.04, (0, 0, 0.62), "#7f1d1d", sides=10)                                  # dimple
    _seg(k, (0, 0, 0.6), (0.04, 0, 0.82), 0.035, "#78350f", sides=8, bevel=0.0)           # stem
    leaf = k.sphere(0.17, (0.17, 0, 0.78), "#22c55e", scale=(1.0, 0.45, 0.18), rough=0.4)
    _rot(leaf, 0, -25, 20)


def steak(k):                         # a thick T-bone lying flat, ~1.5 x 1.1 x 0.4
    def outline(sc):
        pts = []
        for i in range(24):
            t = i / 24 * math.pi * 2
            pts.append((0.74 * sc * math.cos(t), 0.52 * sc * math.sin(t) * (1.0 + 0.28 * math.cos(t))))
        return pts
    _prism(k, outline(1.0), 0.2, "#fde9c0", bevel=0.06, rough=0.6)                          # fat edge
    _prism(k, outline(0.93), 0.3, "#a8321f", loc=(0, 0, 0.04), bevel=0.07, rough=0.5)        # meat
    _prism(k, outline(0.8), 0.06, "#c8452d", loc=(0, 0, 0.32), bevel=0.03, rough=0.4)        # seared top
    for i in range(3):                                                                      # grill marks
        k.box((0.6, 0.05, 0.02), (0.1, -0.28 + i * 0.28, 0.39), "#4a1a10", rot=(0, 0, 25), bevel=0.0)
    k.box((0.13, 0.9, 0.12), (-0.12, 0.0, 0.4), "#fffaf0", bevel=0.05)                      # T bone: crossbar
    k.box((0.62, 0.13, 0.12), (0.22, 0.0, 0.4), "#fffaf0", bevel=0.05)                      # and stem


def banana(k):                        # stands upright, bowed in the x-z plane (front view): stem on top, brown tip below
    pts = []
    n = 6
    for i in range(n + 1):
        t = i / n
        pts.append((0.28 * math.sin(math.pi * t) - 0.14, 0.1 + 1.15 * t))
    rad = [0.1, 0.15, 0.19, 0.19, 0.17, 0.13, 0.08]
    for i in range(n):
        _seg(k, (pts[i][0], 0, pts[i][1]), (pts[i + 1][0], 0, pts[i + 1][1]), rad[i], "#ffd60a",
             r2=rad[i + 1], sides=8, rough=0.4, bevel=0.0)
        k.sphere(rad[i + 1] * 1.02, (pts[i + 1][0], 0, pts[i + 1][1]), "#ffd60a", rough=0.4)
    k.sphere(0.075, (pts[0][0], 0, 0.1), "#3b2314", rough=0.8)                              # brown tip
    _seg(k, (pts[-1][0], 0, pts[-1][1]), (pts[-1][0] - 0.05, 0, pts[-1][1] + 0.2), 0.055, "#854d0e", r2=0.05,
         sides=8, rough=0.8, bevel=0.0)                                                      # stem
    k.box((0.02, 0.02, 0.9), (0.07, 0.15, 0.7), "#fef9c3", rot=(0, 18, 0), bevel=0.0, emit=0.15)   # highlight line


def cheeseburger(k):
    bun, patty = "#e8a24a", "#5b3420"
    k.cyl(0.52, 0.16, (0, 0, 0.08), "#d4903c", sides=22, bevel=0.05)                      # bottom bun
    k.cyl(0.55, 0.16, (0, 0, 0.24), patty, sides=22, bevel=0.05, rough=0.8)               # patty
    k.cyl(0.56, 0.06, (0, 0, 0.35), "#4ade80", sides=22, bevel=0.0)                       # lettuce frill
    rng = random.Random(5)
    for i in range(9):
        a = i / 9 * math.pi * 2
        k.sphere(0.12, (0.55 * math.cos(a), 0.55 * math.sin(a), 0.35), "#22c55e", scale=(1, 1, 0.45))
    k.cyl(0.46, 0.08, (0, 0, 0.42), "#ef4444", sides=18, bevel=0.0)                        # tomato
    k.box((1.02, 1.02, 0.04), (0, 0, 0.5), "#fbbf24", rot=(0, 0, 45), bevel=0.0, rough=0.35)   # cheese slice
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):                                       # drooping corners
        k.box((0.3, 0.3, 0.04), (sx * 0.62 if sx else 0, sy * 0.62 if sy else 0, 0.43), "#fbbf24",
              rot=(0, 0, 45), bevel=0.0, rough=0.35)
    k.sphere(0.55, (0, 0, 0.5), bun, scale=(1.0, 1.0, 0.62), rough=0.45)                   # top bun
    for i in range(10):                                                                     # sesame seeds
        a = rng.uniform(0, math.pi * 2)
        rr = rng.uniform(0.0, 0.33)
        x, y = rr * math.cos(a), rr * math.sin(a)
        z = 0.5 + 0.34 * math.sqrt(max(0.0, 1 - (rr / 0.55) ** 2))
        k.box((0.1, 0.05, 0.04), (x, y, z + 0.0), "#fff7d6", rot=(0, 0, math.degrees(a)), bevel=0.0)


def golden_cheese(k):                 # a wedge lying flat: wide end (with holes) toward +y
    pts = [(0.0, -0.55), (0.62, 0.5), (-0.62, 0.5)]
    _prism(k, pts, 0.5, GOLD, rough=0.5, emit=0.22, bevel=0.04)
    k.box((1.0, 0.08, 0.18), (0, 0.5, 0.25), GOLD_HI, bevel=0.02, emit=0.22, rough=0.55)
    holes = ((-0.28, 0.3), (0.2, 0.18), (0.38, 0.33))
    for x, z in holes:                                                                  # holes in the wide end face
        k.cyl(0.11 if x > 0 else 0.09, 0.05, (x * 0.8, 0.51, z + 0.05), "#a16207", rot=(90, 0, 0), sides=10,
              emit=0.5, bevel=0.0)
    for x, y in ((0.0, 0.1), (0.14, 0.32), (-0.15, 0.28)):                              # and in the top
        k.cyl(0.07 if x else 0.09, 0.04, (x, y, 0.5), "#a16207", sides=10, emit=0.5, bevel=0.0)
    k.cyl(0.07, 0.05, (0.0, -0.1, 0.5), "#a16207", sides=10, emit=0.5, bevel=0.0)


def pizza_whole(k):                   # a round pepperoni pizza lying flat, 1.6 across
    k.cyl(0.8, 0.1, (0, 0, 0.05), "#d9892b", sides=32, bevel=0.03)                       # crust disc
    k.torus(0.72, 0.075, (0, 0, 0.1), "#e7a047", seg=32, ring=8)                          # puffed crust rim
    k.cyl(0.66, 0.04, (0, 0, 0.115), "#dc2626", sides=32, bevel=0.0)                      # sauce
    k.cyl(0.62, 0.04, (0, 0, 0.14), "#fbbf24", sides=32, bevel=0.0, rough=0.35)           # cheese
    rng = random.Random(8)
    spots = [(0, 0)] + [(0.34 * math.cos(i * math.pi / 3 + 0.3), 0.34 * math.sin(i * math.pi / 3 + 0.3))
                        for i in range(6)] + [(0.52 * math.cos(i * math.pi / 2 + 0.8), 0.52 * math.sin(i * math.pi / 2 + 0.8))
                                              for i in range(4)]
    for x, y in spots[:9]:
        k.cyl(0.11, 0.04, (x, y, 0.17), "#b91c1c", sides=12, bevel=0.0, rough=0.4)
        k.cyl(0.04, 0.045, (x + 0.02, y - 0.02, 0.175), "#7f1d1d", sides=6, bevel=0.0)


def coin(k):                          # one big gold coin standing up, face toward +y, ~0.9 wide
    k.cyl(0.46, 0.1, (0, 0, 0.5), GOLD2, rot=(90, 0, 0), sides=28, rough=0.25, emit=0.35, bevel=0.025)
    k.torus(0.42, 0.055, (0, 0.04, 0.5), GOLD_HI, rot=(90, 0, 0), seg=28, ring=8, rough=0.25, emit=0.4)   # raised rim
    k.cyl(0.36, 0.04, (0, 0.05, 0.5), GOLD, rot=(90, 0, 0), sides=28, rough=0.25, emit=0.25, bevel=0.0)
    _prism(k, _star(0, 0.5, 0.24, 0.1), 0.05, GOLD_HI, loc=(0, 0.1, 0.0), rot=(90, 0, 0), rough=0.25, emit=0.5, bevel=0.0)


# ------------------------------------------------------------------ floor props

def coin_pile(k):                     # ~8 x 8 x 3 mound of loose coins
    rng = random.Random(21)
    k.cyl(3.5, 2.5, (0, 0, 1.0), "#c88a00", r2=1.3, sides=20, rough=0.3, emit=0.35, bevel=0.0)
    k.cyl(1.4, 0.5, (0, 0, 2.3), "#c88a00", sides=14, rough=0.3, emit=GLOW, bevel=0.0)

    def surf(r):
        return 2.45 if r < 1.4 else 2.45 * max(0.0, (3.5 - r)) / (3.5 - 1.4)

    for i in range(125):
        r = 3.9 * math.sqrt(rng.random()) if i > 8 else rng.uniform(0, 1.2)
        a = rng.uniform(0, math.pi * 2)
        x, y = r * math.cos(a), r * math.sin(a)
        z = surf(min(r, 3.5)) + rng.uniform(0.05, 0.45) if r < 3.5 else 0.12 + rng.uniform(0, 0.2)
        tilt = rng.uniform(0, 70) if r < 3.4 else rng.uniform(0, 20)
        col = GOLD if rng.random() < 0.6 else (GOLD2 if rng.random() < 0.6 else GOLD_HI)
        _coin(k, (x, y, z), r=rng.uniform(0.5, 0.66), h=0.11, rot=(tilt, rng.uniform(-20, 20), rng.uniform(0, 360)),
              color=col, emit=GLOW)
    # a few coins standing on top
    for x, y, yaw in ((0.2, 0.1, 30), (-0.6, 0.5, 100), (0.8, -0.4, 160)):
        _coin(k, (x, y, 3.0 if (x, y) == (0.2, 0.1) else 2.75), r=0.6, h=0.11, rot=(90, 0, yaw), color=GOLD_HI, emit=0.45)


def coin_jar(k):                      # clear jar half full of coins, ~1.4 x 1.4 x 2
    rng = random.Random(4)
    k.cyl(0.58, 0.85, (0, 0, 0.5), GOLD2, sides=18, rough=0.5, emit=0.2, bevel=0.0)           # coin core
    for i in range(34):
        r = 0.5 * math.sqrt(rng.random())
        a = rng.uniform(0, math.pi * 2)
        _coin(k, (r * math.cos(a), r * math.sin(a), rng.uniform(0.1, 0.95)), r=0.26, h=0.07,
              rot=(rng.uniform(0, 80), rng.uniform(-20, 20), rng.uniform(0, 360)),
              color=GOLD if rng.random() < 0.6 else GOLD_HI, emit=GLOW, sides=10)
    jar = k.cyl(0.66, 1.65, (0, 0, 0.9), "#cfeefc", sides=24, rough=0.05)
    _glass(k, jar, "#cfeefc", 0.14)
    neck = k.cyl(0.5, 0.2, (0, 0, 1.8), "#cfeefc", sides=24, rough=0.05)
    _glass(k, neck, "#cfeefc", 0.2)
    k.cyl(0.56, 0.22, (0, 0, 1.97), "#dc2626", sides=24)                                       # lid
    k.cyl(0.18, 0.1, (0, 0, 2.12), "#b91c1c", sides=12)                                        # lid knob (top 2.17 -> keep ~2)
    k.box((0.55, 0.04, 0.3), (0, 0.62, 0.55), "#fef3c7", bevel=0.01)                           # label


def gold_pond(k):                     # round golden pond, rim of stones, floating coins; ~8.4 across
    rng = random.Random(12)
    k.cyl(4.25, 0.1, (0, 0, 0.05), "#6b7280", sides=36, bevel=0.0)
    n = 18
    for i in range(n):
        a = i / n * math.pi * 2
        k.box((rng.uniform(1.1, 1.5), rng.uniform(0.7, 0.95), rng.uniform(0.45, 0.65)),
              (3.85 * math.cos(a), 3.85 * math.sin(a), 0.3), rng.choice(("#9ca3af", "#b6bcc6", "#8b919c")),
              rot=(0, 0, math.degrees(a) + 90 + rng.uniform(-8, 8)), bevel=0.2, rough=0.8)
    k.cyl(3.6, 0.32, (0, 0, 0.2), "#f0a000", sides=36, rough=0.35, emit=0.2, bevel=0.0)       # golden liquid
    k.cyl(3.0, 0.02, (0, 0, 0.37), "#ffd21a", sides=36, rough=0.6, emit=0.45, bevel=0.0)      # brighter centre
    for i in range(16):
        r = 3.1 * math.sqrt(rng.random())
        a = rng.uniform(0, math.pi * 2)
        _coin(k, (r * math.cos(a), r * math.sin(a), 0.43), r=rng.uniform(0.38, 0.5), h=0.08,
              rot=(rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(0, 360)),
              color=rng.choice((GOLD, GOLD_HI, GOLD_HI)), emit=GLOW, sides=14)


def pull_up_bar(k):                   # two red posts, silver bar at z 7.2, concrete feet; 5.2 wide
    for sx in (-1, 1):
        k.box((1.0, 1.0, 0.35), (sx * 2.4, 0, 0.175), "#a8a29e", bevel=0.06, rough=0.9)
        k.cyl(0.2, 7.2, (sx * 2.4, 0, 3.8), "#dc2626", sides=14, rough=0.35)
        k.cyl(0.3, 0.3, (sx * 2.4, 0, 0.5), "#b91c1c", sides=14)                                # collar
        k.cyl(0.26, 0.28, (sx * 2.4, 0, 7.2), "#b91c1c", rot=(0, 90, 0), sides=14)               # bracket
        k.cyl(0.28, 0.1, (sx * 2.4, 0, 7.45), "#b91c1c", sides=14)                               # cap
    k.cyl(0.14, 5.0, (0, 0, 7.2), "#d4d8de", rot=(0, 90, 0), sides=14, rough=0.2)
    k.cyl(0.17, 1.4, (0, 0, 7.2), "#111827", rot=(0, 90, 0), sides=14, rough=0.7)               # grip tape


def cheese_pedestal(k):               # white round display pedestal, top at z 3.0, red/gold base, gold rope posts
    k.cyl(1.95, 0.3, (0, 0, 0.15), "#dc2626", sides=36, bevel=0.05)
    k.torus(1.85, 0.07, (0, 0, 0.32), GOLD, seg=36, ring=8, rough=0.25, emit=0.4)
    k.cyl(1.55, 0.14, (0, 0, 0.37), GOLD2, sides=36, rough=0.25, emit=0.3)
    k.cyl(1.0, 2.3, (0, 0, 1.6), "#f8fafc", sides=32, rough=0.3)                                  # column
    k.torus(1.02, 0.07, (0, 0, 0.55), GOLD, seg=32, ring=8, rough=0.25, emit=0.4)
    k.torus(1.02, 0.07, (0, 0, 2.6), GOLD, seg=32, ring=8, rough=0.25, emit=0.4)
    k.cyl(1.2, 0.2, (0, 0, 2.9), "#f8fafc", sides=32, rough=0.3)                                  # top plate, top = 3.0
    k.torus(1.2, 0.04, (0, 0, 2.8), GOLD, seg=32, ring=6, rough=0.25, emit=0.4)
    for sx in (-1, 1):
        px = sx * 2.9
        ys = (-1.5, 1.5)
        for y in ys:
            k.cyl(0.38, 0.1, (px, y, 0.05), GOLD2, sides=16, rough=0.25, emit=0.3)
            k.cyl(0.09, 1.7, (px, y, 0.95), GOLD, sides=10, rough=0.25, emit=0.3)
            k.cyl(0.14, 0.1, (px, y, 0.4), GOLD, sides=10, rough=0.25, emit=0.3)
            k.sphere(0.2, (px, y, 1.9), GOLD, rough=0.2, emit=0.5)
        pts = [(px, -1.5, 1.7), (px, -0.75, 1.42), (px, 0.0, 1.35), (px, 0.75, 1.42), (px, 1.5, 1.7)]
        for a, b in zip(pts, pts[1:]):
            _seg(k, a, b, 0.07, "#b91c1c", sides=8, rough=0.7, bevel=0.0)


def sun_lounger(k):                   # pool lounger ~2.2 x 6 x 3; back raised at -y, seat z 1.3
    yel, wht = "#facc15", "#f8fafc"
    # seat and leg rest
    k.box((1.9, 2.6, 0.16), (0, 0.8, 1.2), wht, bevel=0.06, rough=0.7)
    k.box((1.9, 1.3, 0.16), (0, 2.75, 1.2), wht, bevel=0.06, rough=0.7)
    # raised back
    ang = 33
    k.box((1.9, 3.0, 0.16), (0, -1.75, 2.1), wht, rot=(-ang, 0, 0), bevel=0.06, rough=0.7)
    k.box((2.0, 0.2, 0.22), (0, -0.5, 1.3), yel, bevel=0.06)                                       # hinge bar
    # yellow side rails
    for sx in (-1, 1):
        k.box((0.12, 3.4, 0.16), (sx * 1.0, 0.7, 1.28), yel, bevel=0.04)
        k.box((0.12, 3.0, 0.16), (sx * 1.0, -1.78, 2.12), yel, rot=(-ang, 0, 0), bevel=0.04)
        k.box((0.12, 1.4, 0.16), (sx * 1.0, 2.75, 1.28), yel, bevel=0.04)
    # cushion stripes
    for y in (0.0, 0.9, 1.8, 2.5, 3.1):
        k.box((1.92, 0.22, 0.04), (0, y, 1.3), yel, bevel=0.0)
    for t in (-1.0, -1.7, -2.4):
        k.box((1.92, 0.22, 0.04), (0, -0.55 + t * 0.84 * 0.0 + 0.0 + t * 0.0 - 0.0 + 0.0, 1.3), yel, bevel=0.0) if False else None
    # head pillow
    k.box((1.5, 0.7, 0.28), (0, -2.55, 2.88), yel, rot=(-ang, 0, 0), bevel=0.12, rough=0.8)
    # legs, brace and wheels
    for sx in (-1, 1):
        k.box((0.14, 0.14, 1.2), (sx * 1.0, 3.3, 0.6), "#d1d5db", bevel=0.03)
        k.box((0.14, 0.14, 1.2), (sx * 1.0, -0.4, 0.6), "#d1d5db", bevel=0.03)
        k.box((0.14, 2.7, 0.12), (sx * 1.0, -1.7, 0.2), "#d1d5db", rot=(-ang * 0.0, 0, 0), bevel=0.03) if False else None
        k.cyl(0.28, 0.14, (sx * 1.02, -3.0, 0.28), "#374151", rot=(0, 90, 0), sides=14)
        _seg(k, (sx * 1.0, -0.4, 0.8), (sx * 1.0, -2.5, 2.0), 0.07, "#d1d5db", sides=8, bevel=0.0)    # back prop


def beach_umbrella(k):                # ~8 tall, canopy 7 across; red and white wedges on a pole
    import bmesh
    k.cyl(1.05, 0.28, (0, 0, 0.14), "#9ca3af", sides=20, bevel=0.06, rough=0.8)
    k.cyl(0.22, 0.5, (0, 0, 0.5), "#6b7280", sides=12)
    k.cyl(0.11, 7.6, (0, 0, 4.0), "#f1f5f9", sides=12, rough=0.35)
    n, R, zr, za = 8, 3.5, 6.5, 8.0
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        bm = bmesh.new()
        top = [bm.verts.new((0, 0, za)),
               bm.verts.new((R * math.cos(a0), R * math.sin(a0), zr)),
               bm.verts.new((R * 1.03 * math.cos(am), R * 1.03 * math.sin(am), zr - 0.18)),    # scalloped middle
               bm.verts.new((R * math.cos(a1), R * math.sin(a1), zr))]
        bot = [bm.verts.new((v.co.x * 0.985, v.co.y * 0.985, v.co.z - 0.12)) for v in top]
        bm.faces.new(top)
        bm.faces.new(bot[::-1])
        for j in range(4):
            bm.faces.new((top[j], top[(j + 1) % 4], bot[(j + 1) % 4], bot[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        k._ob(bm, "#ef4444" if i % 2 == 0 else "#fafafa", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.0, False)
    k.sphere(0.2, (0, 0, 8.05), "#fbbf24")                                                       # finial


def distance_sign(k):                 # white sign board on a post, faces +y, board 2.4 x 1.2 centred at z 3.5
    k.box((0.28, 0.28, 3.0), (0, -0.08, 1.5), "#92400e", bevel=0.05, rough=0.8)                  # post
    k.box((0.55, 0.55, 0.12), (0, -0.08, 0.06), "#78716c", bevel=0.05, rough=0.9)
    k.box((2.6, 0.12, 1.4), (0, -0.03, 3.5), "#dc2626", bevel=0.06)                              # red frame
    k.box((2.4, 0.08, 1.2), (0, 0.04, 3.5), "#ffffff", bevel=0.02, rough=0.35)                   # white face
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.cyl(0.05, 0.04, (sx * 1.18, 0.1, 3.5 + sz * 0.55), "#9ca3af", rot=(90, 0, 0), sides=8, bevel=0.0)


def shop_counter(k):                  # ~6 x 2 x 3.2: wooden counter (top at 2.6) with a cash register; front +y
    k.box((6.0, 1.9, 2.4), (0, 0, 1.2), "#b45309", bevel=0.08, rough=0.7)
    for i in range(5):                                                                            # front panels
        k.box((1.0, 0.06, 1.7), (-2.4 + i * 1.2, 0.97, 1.2), "#92400e", bevel=0.04)
    k.box((6.0, 0.1, 0.2), (0, 0.97, 0.1), "#78350f", bevel=0.03)
    k.box((6.4, 2.3, 0.2), (0, 0.0, 2.5), "#fcd34d", bevel=0.08, rough=0.4)                      # top slab
    k.box((6.45, 0.12, 0.12), (0, 1.1, 2.37), "#f59e0b", bevel=0.03)
    # register at the right
    k.box((1.4, 1.0, 0.45), (1.8, 0.1, 2.83), "#e5e7eb", bevel=0.06)                              # body
    k.box((1.2, 0.7, 0.16), (1.8, 0.35, 3.15), "#9ca3af", rot=(-20, 0, 0), bevel=0.03)            # key deck
    for i in range(3):
        for j in range(2):
            k.box((0.22, 0.14, 0.05), (1.42 + i * 0.36, 0.28 + j * 0.2, 3.24 + j * 0.04), "#1f2937", rot=(-20, 0, 0), bevel=0.0)
    k.box((1.0, 0.1, 0.5), (1.8, -0.2, 3.45), "#064e3b", rot=(-10, 0, 0), bevel=0.03, emit=0.8)  # display
    k.box((0.8, 0.12, 0.18), (1.8, -0.2, 3.52), "#4ade80", rot=(-10, 0, 0), bevel=0.0, emit=0.7)
    k.box((1.3, 0.14, 0.22), (1.8, 0.63, 2.7), "#6b7280", bevel=0.03)                              # cash drawer
    # little bell and a coin stack
    k.cyl(0.3, 0.22, (-1.8, 0.3, 2.71), "#fbbf24", r2=0.1, sides=14, emit=0.4, rough=0.25)
    k.sphere(0.07, (-1.8, 0.3, 2.86), "#b45309")
    for i in range(4):
        _coin(k, (-0.6, 0.4, 2.65 + i * 0.07), r=0.28, h=0.07, emit=GLOW)


def mailbox(k):                       # blue US curbside mailbox on a wooden post; ~4 tall, door toward +y
    brown = "#92400e"
    k.box((0.34, 0.34, 3.0), (0, -0.1, 1.5), brown, bevel=0.05, rough=0.8)
    k.box((0.9, 1.7, 0.18), (0, 0.0, 3.0), "#78350f", bevel=0.04, rough=0.8)                    # shelf under the box
    k.box((1.0, 1.9, 0.5), (0, 0, 3.4), "#2563eb", bevel=0.08, rough=0.35)                        # lower body
    k.cyl(0.5, 1.9, (0, 0, 3.65), "#2563eb", rot=(90, 0, 0), sides=20, rough=0.35, bevel=0.0)      # arched top
    k.cyl(0.52, 0.06, (0, 0.96, 3.65), "#1d4ed8", rot=(90, 0, 0), sides=20, bevel=0.0)           # door rim
    k.box((1.04, 0.06, 0.4), (0, 0.96, 3.37), "#1d4ed8", bevel=0.0)
    k.sphere(0.07, (0, 1.02, 3.95), "#e5e7eb")                                                     # door knob
    k.box((0.08, 0.1, 0.25), (0, 1.02, 3.2), "#e5e7eb", bevel=0.01)
    k.box((0.06, 0.1, 1.0), (0.6, -0.3, 3.9), "#6b7280", bevel=0.0) if False else None
    k.box((0.05, 0.12, 0.5), (0.56, -0.45, 3.55), "#6b7280", bevel=0.0)                           # flag pivot
    k.box((0.07, 0.6, 0.28), (0.58, -0.2, 4.0), "#ef4444", bevel=0.03)                            # red flag, up
    k.box((0.07, 0.12, 0.7), (0.58, -0.5, 3.75), "#ef4444", bevel=0.03)
    k.box((0.7, 0.04, 0.4), (0, 0.97, 3.75), "#ffffff", rot=(0, 0, 0), bevel=0.0) if False else None


BUILDERS = {n: f for n, f in globals().items() if n in (
    "carrot apple steak banana cheeseburger golden_cheese pizza_whole coin coin_pile coin_jar gold_pond pull_up_bar "
    "cheese_pedestal sun_lounger beach_umbrella distance_sign shop_counter mailbox").split()}
