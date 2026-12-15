"""Toy-brick props (Blender side): a little brick city on a green base plate (whole and smashed), a heap of loose bricks,
single hand-held bricks and the silly crooked tower a six-year-old built to "fix" the city. Same rules as proplib.py:
1 unit = 1 stud, base at z = 0, centred on x/y, front +y. Sizes: core/brickinfo.py. Registered through proplib.

Everything is merged into ONE mesh per colour (a handful of objects per prop, no matter how many bricks).
City local frame: base plate x -5.5..5.5, y -4..4 (top z 0.2). Streets: V road x 0.4..1.4, H road y -2.7..-1.7, a river
y 2.6..3.4 with a bridge where the V road crosses it. Tallest tower (-2.5, -0.9) 5.0 high, second (3.4, -0.9) 3.8 high.
brick_city_smashed: buildings east of the V road (x > 1.5) are stumps / heaps, the 3.8 tower lies across the V road,
the kid's wobbly tower stands at (3, 1), loose bricks lie out to ~4 studs past the plate on +x and +y.
"""
import math
import random

import bmesh

RED, BLUE, YEL, GRN, ORA, WHT = "#d92b2b", "#2467d1", "#f6c91c", "#2fae4a", "#f08a1c", "#f2f2ee"
COLS = (RED, BLUE, YEL, GRN, ORA, WHT)
PLATE, ROAD, DASH, NAVY, LIT = "#4fb84a", "#5a5e66", "#f0e6a0", "#27385e", "#ffe7a0"
TRUNK, LEAF, LEAF2, RIVER, WHEEL, INK, PINK, STICK = "#7a4c2a", "#2e9a44", "#3fb455", "#3a8fe0", "#222428", "#1a1a1a", "#ff6fa8", "#8bd35a"
ROUGH = {NAVY: 0.15, LIT: 0.3, RIVER: 0.12}
LAYER = 0.5            # height of one brick course
STUD_R, STUD_H = 0.17, 0.09


class G:
    """Geometry accumulator: colour -> (verts, faces); flushed to one object per colour."""

    def __init__(self):
        self.d = {}

    def part(self, c):
        return self.d.setdefault(c, ([], []))

    def block(self, c, cen, size, rot=(0.0, 0.0, 0.0), studs=False, stud_c=None, stud_r=STUD_R, grid=None):
        """Box centred on cen (euler degrees x, y, z); studs: a grid of little cylinders on its top face."""
        R = _rot(rot)
        vs, fs = self.part(c)
        o = len(vs)
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        for (x, y, z) in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
            vs.append(_ap(R, cen, (x * hx, y * hy, z * hz)))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fs.append(tuple(o + i for i in f))
        if studs:
            nx, ny = grid or (max(1, round(size[0] / 0.55)), max(1, round(size[1] / 0.55)))
            sv, sf = self.part(stud_c or c)
            for i in range(nx):
                for j in range(ny):
                    lx = (i - (nx - 1) / 2) * 0.55 * (1 if nx > 1 else 0)
                    ly = (j - (ny - 1) / 2) * 0.55 * (1 if ny > 1 else 0)
                    self._stud(sv, sf, R, cen, lx, ly, hz, stud_r)

    @staticmethod
    def _stud(sv, sf, R, cen, lx, ly, z0, r, h=STUD_H, sides=8):
        o = len(sv)
        for t, rr in ((0.0, r), (h, r * 0.92)):
            for k in range(sides):
                a = 2 * math.pi * k / sides
                sv.append(_ap(R, cen, (lx + rr * math.cos(a), ly + rr * math.sin(a), z0 + t - 0.01)))
        for k in range(sides):
            k2 = (k + 1) % sides
            sf.append((o + k, o + k2, o + sides + k2, o + sides + k))
        sf.append(tuple(o + sides + k for k in range(sides)))

    def cyl(self, c, cen, r, h, sides=8):                 # upright cylinder (bottom centre cen)
        vs, fs = self.part(c)
        o = len(vs)
        for t in (0.0, h):
            for k in range(sides):
                a = 2 * math.pi * k / sides
                vs.append((cen[0] + r * math.cos(a), cen[1] + r * math.sin(a), cen[2] + t))
        for k in range(sides):
            k2 = (k + 1) % sides
            fs.append((o + k, o + k2, o + sides + k2, o + sides + k))
        fs.append(tuple(o + sides + k for k in range(sides)))
        fs.append(tuple(o + k for k in reversed(range(sides))))

    def pyramid(self, c, cen, w, d, h, ridge=False, yaw=0.0):
        """Roof: pyramid (ridge False) or a gable (ridge along local x) standing on cen = base centre."""
        vs, fs = self.part(c)
        o = len(vs)
        R = _rot((0, 0, yaw))
        pts = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0)]
        if ridge:
            pts += [(-w / 2, 0, h), (w / 2, 0, h)]
            fc = [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
        else:
            pts += [(0, 0, h)]
            fc = [(0, 3, 2, 1), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
        for p in pts:
            vs.append(_ap(R, cen, p))
        for f in fc:
            fs.append(tuple(o + i for i in f))

    def flush(self, k, bevel=0.028):
        for c, (vs, fs) in self.d.items():
            if not fs:
                continue
            bm = bmesh.new()
            bv = [bm.verts.new(v) for v in vs]
            for f in fs:
                try:
                    bm.faces.new([bv[i] for i in f])
                except ValueError:
                    pass
            bm.normal_update()
            k._ob(bm, c, (0, 0, 0), (0, 0, 0), ROUGH.get(c, 0.38), 0.0, 0.0 if c in (NAVY, LIT, DASH, WHEEL, INK) else bevel, False)

    def stats(self):
        return len(self.d), sum(len(v[0]) for v in self.d.values())


def _rot(r):
    rx, ry, rz = (math.radians(a) for a in r)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return (cx, sx, cy, sy, cz, sz)


def _ap(R, cen, p):
    cx, sx, cy, sy, cz, sz = R
    x, y, z = p
    y, z = y * cx - z * sx, y * sx + z * cx
    x, z = x * cy + z * sy, -x * sy + z * cy
    x, y = x * cz - y * sz, x * sz + y * cz
    return (cen[0] + x, cen[1] + y, cen[2] + z)


def _zext(rot, size):
    """Half height of a rotated box (to rest it on the ground)."""
    cx, sx, cy, sy, cz, sz = _rot(rot)
    # third row of Rz Ry Rx = (-sy, cy sx, cy cx)
    return (abs(-sy) * size[0] + abs(cy * sx) * size[1] + abs(cy * cx) * size[2]) / 2


def lying(g, c, x, y, ground, size, rot, studs=True):
    """A box with its lowest point on `ground`."""
    g.block(c, (x, y, ground + _zext(rot, size)), size, rot, studs=studs)


# ------------------------------------------------------------------ the city layout

# (x, y, w, d, h, kind) kind: f flat roof, g gable roof, s stepped top, c clock tower
BUILD = [
    (-4.9, -3.4, 1.1, 1.0, 1.8, "g"), (-3.6, -3.4, 1.3, 1.0, 2.4, "f"), (-2.2, -3.4, 1.1, 1.0, 1.4, "g"), (-0.9, -3.4, 1.3, 1.0, 2.8, "s"),
    (-2.5, -0.9, 1.2, 1.2, 5.0, "s"),                                                   # 4: the tallest tower
    (-4.7, -0.8, 1.4, 1.3, 3.0, "f"), (-0.9, -0.9, 1.0, 1.0, 2.2, "g"), (-4.6, 0.9, 1.4, 1.2, 2.0, "g"),
    (-3.0, 1.0, 1.2, 1.2, 2.6, "s"), (-1.5, 1.1, 1.0, 1.4, 1.8, "f"), (-4.3, 2.0, 0.8, 0.8, 3.4, "c"),
    (-2.7, 2.0, 0.9, 0.7, 1.4, "g"), (-0.45, 2.0, 0.8, 0.8, 1.2, "f"),
    (-4.8, 3.75, 1.0, 0.7, 1.2, "g"), (-3.4, 3.75, 1.2, 0.7, 1.6, "f"), (-2.0, 3.75, 1.0, 0.7, 1.0, "g"), (-0.7, 3.75, 1.2, 0.7, 1.8, "f"),
    (2.2, -3.4, 1.1, 1.0, 1.8, "g"), (3.5, -3.4, 1.2, 1.0, 2.4, "f"), (4.9, -3.4, 1.0, 1.0, 1.6, "g"),
    (3.4, -0.9, 1.1, 1.1, 3.8, "s"),                                                    # 20: the second tower
    (2.2, -0.8, 1.0, 1.0, 2.4, "g"), (4.8, -0.9, 1.2, 1.2, 2.8, "f"), (2.3, 0.8, 1.1, 1.1, 2.0, "g"),
    (4.7, 1.0, 1.3, 1.2, 3.2, "s"), (3.5, 1.9, 0.8, 0.8, 1.6, "f"), (3.4, 0.3, 0.9, 0.9, 1.0, "g"),
    (2.1, 3.75, 1.0, 0.7, 1.2, "g"), (3.4, 3.75, 1.2, 0.7, 1.8, "f"), (4.8, 3.75, 1.0, 0.7, 1.4, "g"),
]
TREES = [(-5.1, 1.9, 0), (-3.4, 2.0, 1), (0.05, -3.4, 1), (2.0, 2.0, 0), (5.0, 2.1, 1), (-1.9, 0.0, 0)]
CARS = [(-3.2, -2.2, 0, RED), (0.9, -0.2, 90, YEL), (3.4, -2.2, 0, BLUE)]
SPLIT_X = 1.5            # buildings east of this are wrecked in the smashed city


def _layer_cols(idx, n):
    r = random.Random(1000 + idx)
    out, prev = [], None
    for _ in range(n):
        c = r.choice([c for c in COLS if c != prev])
        out.append(c)
        prev = c
    return out


def _windows(g, x, y, w, d, n, idx, lo=0):
    r = random.Random(2000 + idx)
    for face in range(4):
        fw = w if face % 2 == 0 else d
        cols = max(1, int(fw / 0.45))
        for l in range(lo + 1, n - 1, 2):
            if l >= n:
                break
            z = (l + 0.5) * LAYER + 0.2
            for i in range(cols):
                u = (i - (cols - 1) / 2) * (fw / cols)
                col = LIT if r.random() < 0.28 else NAVY
                if face == 0:
                    g.block(col, (x + u, y + d / 2 + 0.008, z), (0.2, 0.02, 0.27))
                elif face == 1:
                    g.block(col, (x + u * 0, y - d / 2 - 0.008, z), (0.2, 0.02, 0.27)) if cols == 1 else g.block(col, (x + u, y - d / 2 - 0.008, z), (0.2, 0.02, 0.27))
                elif face == 2:
                    g.block(col, (x + w / 2 + 0.008, y + u, z), (0.02, 0.2, 0.27))
                else:
                    g.block(col, (x - w / 2 - 0.008, y + u, z), (0.02, 0.2, 0.27))


def _door(g, x, y, w, d, idx):
    r = random.Random(3000 + idx)
    c = r.choice((RED, BLUE, YEL, ORA, GRN))
    g.block(c, (x + (0.2 if idx % 2 else -0.2) * min(1, w), y + d / 2 + 0.01, 0.2 + 0.28), (0.26, 0.03, 0.5))


def building(g, idx, spec, damage=None):
    x, y, w, d, h, kind = spec
    z0 = 0.2
    n = max(2, round((h - 0.2) / LAYER))
    cols = _layer_cols(idx, n)
    r = random.Random(4000 + idx)
    top = n
    if damage and damage[0] == "stump":
        top = damage[1]
    for l in range(top):
        s = 0.995 if damage is None else 1.0
        sh = (r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05)) if damage else (0, 0)
        yaw = r.uniform(-9, 9) if damage and l >= 1 else 0.0
        size = (w * s, d * s, LAYER)
        stepped = kind == "s" and l >= n - 2 and not damage
        if stepped:
            size = (w * 0.7, d * 0.7, LAYER)
        g.block(cols[l], (x + sh[0], y + sh[1], z0 + (l + 0.5) * LAYER), size, (0, 0, yaw),
                studs=(l == top - 1 and (kind in ("f", "s")) or (l == top - 1 and damage is not None)))
    if damage is None:
        if kind == "g":
            g.pyramid(RED if idx % 2 else ORA, (x, y, z0 + n * LAYER), w * 1.04, d * 1.04, 0.45, ridge=True, yaw=(0 if w >= d else 90) if False else 0)
        elif kind == "c":
            g.block(WHT, (x, y + d / 2 + 0.012, z0 + (n - 1.5) * LAYER), (0.52, 0.03, 0.52))
            g.cyl(INK, (x, y + d / 2 + 0.03, z0 + (n - 1.5) * LAYER), 0.0, 0.0) if False else None
            g.block(INK, (x, y + d / 2 + 0.032, z0 + (n - 1.5) * LAYER + 0.08), (0.04, 0.02, 0.2))
            g.block(INK, (x + 0.07, y + d / 2 + 0.032, z0 + (n - 1.5) * LAYER), (0.16, 0.02, 0.04))
            g.pyramid(RED, (x, y, z0 + n * LAYER), w * 1.1, d * 1.1, 0.8)
            g.block(YEL, (x, y, z0 + n * LAYER + 0.85), (0.08, 0.08, 0.3))
        _windows(g, x, y, w, d, n, idx, lo=0)
        _door(g, x, y, w, d, idx)


def tree(g, x, y, kind, fallen=False, rot=0.0):
    r = random.Random(int(abs(x * 100) + abs(y * 10)))
    z = 0.2
    if fallen:
        lying(g, TRUNK, x, y, 0.2, (0.22, 0.5, 0.22), (0, 0, rot), studs=False)
        lying(g, LEAF, x + 0.3, y + 0.2, 0.2, (0.7, 0.7, 0.5), (0, 0, rot + 20), studs=True)
        return
    g.block(TRUNK, (x, y, z + 0.25), (0.22, 0.22, 0.5))
    if kind == 0:
        g.block(LEAF, (x, y, z + 0.75), (0.85, 0.85, 0.5), (0, 0, r.uniform(0, 30)))
        g.block(LEAF2, (x, y, z + 1.25), (0.6, 0.6, 0.5), (0, 0, r.uniform(0, 30)), studs=True)
    else:
        g.block(LEAF, (x, y, z + 0.7), (0.95, 0.95, 0.4))
        g.block(LEAF2, (x, y, z + 1.1), (0.7, 0.7, 0.4))
        g.block(LEAF, (x, y, z + 1.5), (0.45, 0.45, 0.4), studs=True, grid=(1, 1))


def car(g, x, y, yaw, col, flipped=False):
    if flipped:
        g.block(col, (x, y, 0.26 + 0.18), (0.7, 0.36, 0.2), (180, 0, yaw + 25))
        g.block(WHEEL, (x + 0.15, y - 0.1, 0.26 + 0.07), (0.14, 0.06, 0.14), (0, 0, yaw))
        return
    a = math.radians(yaw)
    ca, sa = math.cos(a), math.sin(a)

    def P(u, v, z):
        return (x + u * ca - v * sa, y + u * sa + v * ca, z)
    g.block(col, P(0, 0, 0.26 + 0.17), (0.72, 0.36, 0.14), (0, 0, yaw))
    g.block(WHT, P(-0.06, 0, 0.26 + 0.29), (0.36, 0.3, 0.12), (0, 0, yaw), studs=False)
    g.block(NAVY, P(0.12, 0, 0.26 + 0.29), (0.02, 0.27, 0.09), (0, 0, yaw))
    for (u, v) in ((0.22, 0.2), (-0.22, 0.2), (0.22, -0.2), (-0.22, -0.2)):
        g.block(WHEEL, P(u, v, 0.26 + 0.07), (0.15, 0.06, 0.15), (0, 0, yaw))
    for v in (-0.11, 0.11):
        g.block(LIT, P(0.37, v, 0.26 + 0.18), (0.02, 0.07, 0.05), (0, 0, yaw))


def base(g, smashed=False):
    g.block(PLATE, (0, 0, 0.1), (11.0, 8.0, 0.2))
    # roads (z 0.2..0.26), river (0.2..0.235), bridge over the river on the V road
    g.block(ROAD, (0.9, 0.0, 0.23), (1.0, 8.0, 0.06))
    g.block(ROAD, (0.0, -2.2, 0.23), (11.0, 1.0, 0.06))
    g.block(RIVER, (0.0, 3.0, 0.218), (11.0, 0.8, 0.036))
    for yy in (3.45, 2.55):
        pass
    # bridge: deck + approach steps + side rails + two piers
    g.block(ROAD, (0.9, 3.0, 0.4), (1.0, 1.3, 0.1))
    g.block(ROAD, (0.9, 2.2, 0.31), (1.0, 0.4, 0.1))
    g.block(ROAD, (0.9, 3.8, 0.31), (1.0, 0.4, 0.1))
    for sx in (0.45, 1.35):
        g.block(RED, (sx, 3.0, 0.58), (0.1, 1.3, 0.26), studs=True, grid=(1, 3))
    for sy in (2.45, 3.55):
        for sx in (0.5, 1.3):
            g.block(WHT, (sx, sy, 0.31), (0.2, 0.2, 0.22))
    # dashed centre lines
    for i in range(-3, 4):
        if abs(i * 1.1 - 3.0 + 0.0) > 0.01:
            pass
    yy = -3.7
    while yy < 3.8:
        if not (2.2 < yy < 3.8 or -2.8 < yy < -1.6):
            g.block(DASH, (0.9, yy, 0.264), (0.06, 0.4, 0.008))
        yy += 0.75
    xx = -5.3
    while xx < 5.4:
        if not (0.3 < xx < 1.6):
            g.block(DASH, (xx, -2.2, 0.264), (0.4, 0.06, 0.008))
        xx += 0.75
    for i in range(5):                                                         # zebra crossing
        g.block(WHT, (0.55 + i * 0.2, -3.05 if False else -1.4, 0.264), (0.1, 0.3, 0.008)) if False else None
    for i in range(5):
        g.block(WHT, (-0.4 - 0.0, -2.5 + i * 0.2, 0.264), (0.35, 0.1, 0.008))


def studs_on_plate(g, buildings_boxes):
    sv, sf = g.part(PLATE)
    R = _rot((0, 0, 0))
    for i in range(22):
        for j in range(16):
            x, y = -5.25 + i * 0.5, -3.75 + j * 0.5
            if 0.35 < x < 1.45 or -2.8 < y < -1.6 or 2.5 < y < 3.5:
                continue
            if any(abs(x - bx) < bw / 2 + 0.2 and abs(y - by) < bd / 2 + 0.2 for (bx, by, bw, bd) in buildings_boxes):
                continue
            g._stud(sv, sf, R, (x, y, 0.2), 0, 0, 0, 0.13, h=0.06)


# ------------------------------------------------------------------ smashed parts

def loose_brick(g, r, x, y, ground, col=None, big=False):
    col = col or r.choice(COLS)
    size = r.choice(((1.0, 1.0, 0.5), (1.3, 0.8, 0.6), (0.8, 0.8, 0.5), (1.0, 0.6, 0.5), (1.6, 0.8, 0.5))) if big else r.choice(((1.0, 1.0, 0.5), (1.3, 0.8, 0.6), (0.8, 0.8, 0.5)))
    mode = r.random()
    if mode < 0.55:
        rot = (0, 0, r.uniform(0, 180))
    elif mode < 0.8:
        rot = (r.choice((90, -90)), 0, r.uniform(0, 180))                          # on its side
    else:
        rot = (r.uniform(-30, 30), r.uniform(-30, 30), r.uniform(0, 180))          # tilted on a neighbour
    lying(g, col, x, y, ground, size, rot, studs=True)


def heap(g, r, x, y, w, d, ground, n, cols=None):
    for i in range(n):
        px, py = x + r.uniform(-w / 2, w / 2), y + r.uniform(-d / 2, d / 2)
        if (px - 3.0) ** 2 + (py - 1.0) ** 2 < 1.6:               # keep the kid's tower clear
            continue
        z = ground + (0.35 * (i % 3) if i < n * 0.6 else 0.0)
        loose_brick(g, r, px, py, z, col=r.choice(cols or COLS))


def wobbly(g, cx, cy, z0, seed=11, lean=1.0):
    """The silly tower: mismatched bricks of all sizes, each shoved off-centre, with a smiley flag and a paper flower."""
    r = random.Random(seed)
    z = z0
    cols = [RED, BLUE, YEL, GRN, ORA, WHT, BLUE]
    n = len(cols)
    mid = []
    for i in range(n):
        w, d, h = r.uniform(0.85, 1.25), r.uniform(0.7, 1.1), r.uniform(0.38, 0.46)
        ox = math.sin(i * 0.9) * 0.2 * lean + r.uniform(-0.06, 0.06)
        oy = math.cos(i * 0.7) * 0.15 * lean + r.uniform(-0.06, 0.06)
        yaw = r.uniform(-24, 24)
        tilt = (r.uniform(-3, 3), r.uniform(-3, 3), yaw)
        g.block(cols[i], (cx + ox, cy + oy, z + h / 2), (w, d, h), tilt, studs=(i == n - 1 or r.random() < 0.3))
        mid.append((ox, oy, z + h))
        z += h * 0.97
    ox, oy, ztop = mid[-1]
    # paper flower on a straw: stem, 6 petals, yellow centre
    top = (cx + ox, cy + oy)
    g.block(STICK, (top[0], top[1], ztop + 0.25), (0.05, 0.05, 0.5), (4, -3, 0))
    fz = ztop + 0.52
    for k in range(6):
        a = k * 60
        px, py = top[0] + math.cos(math.radians(a)) * 0.3, top[1] + math.sin(math.radians(a)) * 0.3
        g.block(PINK, (px, py, fz), (0.3, 0.18, 0.03), (0, 0, a))
    g.block(YEL, (top[0], top[1], fz + 0.03), (0.2, 0.2, 0.06))
    g.block(STICK, (top[0] + 0.1, top[1], ztop + 0.3), (0.12, 0.02, 0.03), (0, 0, 30)) if False else None
    # smiley flag stuck in a mid-level brick
    fx, fy, fzz = cx + mid[4][0] + 0.45, cy + mid[4][1] + 0.1, mid[4][2]
    g.block(TRUNK, (fx, fy, fzz + 0.35), (0.04, 0.04, 0.7))
    g.block(YEL, (fx + 0.22, fy, fzz + 0.6), (0.44, 0.02, 0.32), (0, 0, 6))
    g.block(INK, (fx + 0.12, fy + 0.012, fzz + 0.67), (0.05, 0.015, 0.06), (0, 0, 6))
    g.block(INK, (fx + 0.3, fy + 0.012, fzz + 0.67), (0.05, 0.015, 0.06), (0, 0, 6))
    g.block(INK, (fx + 0.21, fy + 0.012, fzz + 0.5), (0.2, 0.015, 0.035), (0, 0, 6))
    g.block(INK, (fx + 0.1, fy + 0.012, fzz + 0.53), (0.04, 0.015, 0.04), (0, 0, 6))
    g.block(INK, (fx + 0.32, fy + 0.012, fzz + 0.53), (0.04, 0.015, 0.04), (0, 0, 6))


# ------------------------------------------------------------------ the props

def _city(k, smashed):
    g = G()
    base(g, smashed)
    boxes = []
    for i, spec in enumerate(BUILD):
        x, y, w, d, h, kind = spec
        if smashed and x > SPLIT_X:
            continue
        boxes.append((x, y, w, d))
    studs_on_plate(g, boxes)
    r = random.Random(77)
    for i, spec in enumerate(BUILD):
        x, y, w, d, h, kind = spec
        if not smashed or x < SPLIT_X:
            building(g, i, spec)
    for (x, y, kind) in TREES:
        if not smashed or x < SPLIT_X:
            tree(g, x, y, kind)
    for (x, y, yaw, col) in CARS:
        if not smashed or x < SPLIT_X:
            car(g, x, y, yaw, col)
    if smashed:
        _wreck(g, r)
    g.flush(k)
    return g


def _wreck(g, r):
    # stumps and heaps where the east side buildings were
    plan = {17: ("stump", 3), 18: None, 19: ("stump", 2), 20: ("stump", 2), 21: ("stump", 3), 22: None, 23: ("stump", 3),
            24: ("stump", 4), 25: None, 26: None, 27: ("stump", 1), 28: ("stump", 2), 29: None}
    for idx, dmg in plan.items():
        x, y, w, d, h, kind = BUILD[idx]
        if idx in (23, 26):
            heap(g, r, x, y, w * 1.2, d * 1.2, 0.2, 3)
        elif dmg:
            building(g, idx, BUILD[idx], damage=dmg)
            heap(g, r, x, y, w * 1.4, d * 1.4, 0.2, 5)
        else:
            heap(g, r, x, y, w * 1.3, d * 1.3, 0.2, 9)
    # the second tower (3.4, -0.9) lies across the V road, toward -x: 8 courses, crooked and broken in two
    cols = _layer_cols(20, 8)
    for i in range(8):
        px = 2.85 - i * 0.52 - (0.35 if i > 4 else 0.0)
        py = -0.9 + (i * 0.04) + (0.25 if i > 4 else 0.0)
        lying(g, cols[i], px, py, 0.26, (0.5, 1.1, 1.1), (0, 0, r.uniform(-14, 14)) if i else (0, 0, 0), studs=False)
        g.block(cols[i], (px, py - 0.0, 0.26 + 1.1 + 0.03), (0.2, 0.2, 0.06), (0, 0, 0)) if False else None
    for i in range(8):                                                            # studs along the lying tower's top
        pass
    # the kid's wobbly "repair"
    wobbly(g, 3.0, 1.0, 0.2, lean=1.0)
    # flipped car, a fallen tree, bricks in the river and over the edge
    car(g, 3.4, -2.2, 0, BLUE, flipped=True)
    tree(g, 5.0, 2.1, 1, fallen=True, rot=40)
    tree(g, 2.0, 2.0, 0, fallen=True, rot=-30)
    for _ in range(22):                                                           # rubble over the plate, +x half
        x, y = r.uniform(1.6, 5.3), r.uniform(-3.8, 3.8)
        if (x - 3.0) ** 2 + (y - 1.0) ** 2 < 2.2:
            continue
        loose_brick(g, r, x, y, 0.26 if (-2.8 < y < -1.6) else 0.2)
    # scatter on the floor: out to ~4 studs beyond the plate on +x and +y (z about rug level)
    n = 0
    while n < 62:
        x, y = r.uniform(5.7, 9.6), r.uniform(-4.2, 8.2)
        if r.random() < 0.4:
            x, y = r.uniform(-1.0, 9.0), r.uniform(4.3, 8.2)
        if x > 5.5 + 4 * 0.0 + 4.0 * (1 - max(0.0, (y - 4.0) / 4.0)) + 0.01 and y < 4.0:
            continue
        # thin out with distance
        dist = max(x - 5.5, y - 4.0, 0.0)
        if r.random() < dist / 5.5 * 0.6:
            continue
        loose_brick(g, r, x, y, -0.02, big=True)
        n += 1


def brick_city(k):
    _city(k, False)


def brick_city_smashed(k):
    _city(k, True)


def brick_pile(k):
    g = G()
    r = random.Random(21)
    cols = list(COLS)
    placed = []
    for i in range(46):
        a = r.uniform(0, 2 * math.pi)
        rad = abs(r.gauss(0, 0.65)) ** 1.0
        rad = min(rad, 1.15)
        x, y = math.cos(a) * rad, math.sin(a) * rad
        z = max(0.0, 0.62 * (1.15 - rad) / 1.15 * r.uniform(0.3, 1.0))
        col = r.choice(cols)
        size = r.choice(((0.9, 0.55, 0.38), (1.1, 0.7, 0.4), (0.7, 0.7, 0.38)))
        rot = (r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 180)) if r.random() < 0.7 else (0, 0, r.uniform(0, 180))
        lying(g, col, x, y, z, size, rot, studs=True)
    g.flush(k, 0.025)


def _hand_brick(k, col):
    g = G()
    g.block(col, (0, 0, 0.255), (1.3, 0.8, 0.51), studs=True, stud_r=0.2, grid=(2, 1))
    g.flush(k, 0.04)


def brick_red(k):
    _hand_brick(k, RED)


def brick_blue(k):
    _hand_brick(k, BLUE)


def brick_yellow(k):
    _hand_brick(k, YEL)


def brick_tower_wobbly(k):
    g = G()
    wobbly(g, 0.0, 0.0, 0.0, lean=0.55)
    g.flush(k, 0.03)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "brick_city brick_city_smashed brick_pile brick_red brick_blue brick_yellow brick_tower_wobbly").split()}

LABELS = {}
SCREENS = {}
