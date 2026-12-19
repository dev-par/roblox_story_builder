"""endless_town: a ring town whose middle park holds a smaller copy of itself, forever (a seamless endless zoom).

    <blender> -b --python bounce/scenes/endless_town.py -- <stub.json> <outdir> [--res 1080x1920] [--samples 8]
              [--frames 1-900 | --stills 1,40,75]        (stub.json = {"frames": []}, only there for fluid_limbs)
    Sound, captions, mp4 and the loop checks: bounce/tools/endless_post.py

How the endless effect works
- Level L is one ring town, R times smaller than level L-1 and turned SPIN degrees. Camera and sun never move: every
  level grows by R and turns by SPIN each PERIOD frames, so the picture repeats itself exactly (a Droste zoom).
- A level owns the ground from its own garden wall (r 100) in to the next level's wall (r 100/R). Grounds never overlap,
  and a change of season (palette + props) sits exactly on a wall, so nothing ever fades, cuts or pops.
- Levels appear at the centre smaller than a pixel and are dropped only when their inner edge is outside the picture.
- Season = L % 4, people / cars / kid = L % LEVELS, everything else a function of time SINCE the level's start: frame
  N + 1 is therefore frame 1 again and the file loops with no seam. Walk cycles divide PERIOD * LEVELS.
Units: studs at level scale 1 (a person is about 5.5 tall). Screen up = +y.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, "blender"), os.path.join(ROOT, "bounce", "render")]
bpy.ops.wm.read_factory_settings(use_empty=True)
import fluid_limbs as FL  # noqa: E402  (bending elbows and knees)
import sets as S  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[1])


def opt(n, d):
    return argv[argv.index(n) + 1] if n in argv else d


RES = [int(v) for v in opt("--res", "1080x1920").split("x")]
R, SPIN, PERIOD, LEVELS = 3.17, -45.0, int(opt("--period", 75)), 12      # frames per town (PERIOD * 12 must divide by GAIT)
N = PERIOD * LEVELS
P0 = 0.55                        # zoom phase of level 0 on frame 1
P_MIN, P_MAX = -6.4, 2.05        # a level is drawn while its phase (log size) is in here
P_PEOPLE = -3.4                  # people, cars: smaller than a pixel before this
DIST, EL, FOV = 300.0, 64.0, 39.0
GAIT = 20                        # frames per walk cycle (N / GAIT is whole)
RIN = 100.0 / R
TAU = 2 * math.pi

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.fps = 30
scene.eevee.taa_render_samples = int(opt("--samples", 8))
for k, v in dict(use_shadows=True, use_raytracing=False, shadow_ray_count=1, shadow_step_count=6).items():
    try:
        setattr(scene.eevee, k, v)
    except Exception:
        pass
scene.view_settings.view_transform = "Standard"
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.4
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.compression = 15

# ------------------------------------------------------------------ helpers
CUR = [scene.collection]
S._link = lambda ob: (CUR[0].objects.link(ob), ob)[1]        # every set helper now builds into the current collection


def coll(name):
    c = bpy.data.collections.new(name)
    CUR[0] = c
    return c


_M = {}


def M(c, rough=0.75, emit=0.0):
    k = (c, rough, emit)
    if k not in _M:
        _M[k] = S.mat("et%d" % len(_M), c, rough, emit=emit, spec=0.2)
    return _M[k]


def annulus(r0, r1, z, m, h=0.0, seg=180):
    """A flat ring from r0 to r1 with its top at z (and side walls h down)."""
    v, f = [], []
    for i in range(seg):
        a = TAU * i / seg
        c, s = math.cos(a), math.sin(a)
        v += [(r0 * c, r0 * s, z), (r1 * c, r1 * s, z), (r0 * c, r0 * s, z - h), (r1 * c, r1 * s, z - h)]
    for i in range(seg):
        a, b = 4 * i, 4 * ((i + 1) % seg)
        f.append((a, a + 1, b + 1, b))
        if h:
            f += [(a + 1, a + 3, b + 3, b + 1), (a, b, b + 2, a + 2)]
    me = bpy.data.meshes.new("ring")
    me.from_pydata(v, [], f)
    me.materials.append(m)
    return S._link(bpy.data.objects.new("ring", me))


def pol(r, deg):
    return r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))


def fcurves(id_):
    act = id_.animation_data.action
    return [fc for la in act.layers for st in la.strips for cb in st.channelbags for fc in cb.fcurves]


def linear(id_, cyc=False):
    for fc in fcurves(id_):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        if cyc:
            fc.modifiers.new("CYCLES")


def empty(name, parent=None, inst=None):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.parent = parent
    if inst:
        e.instance_type, e.instance_collection = "COLLECTION", inst
    return e


# ------------------------------------------------------------------ the four seasons
SEASONS = [
    dict(name="spring", grass="#86d95a", lawn="#9be86f", wall="#c9763f", cap="#e39a5c", walk="#f3e6d8", road="#b9b4cf",
         line="#fff3b0", roofs=["#ff7eb6", "#a78bfa", "#4fd1c5", "#ffd166", "#6cb8ff", "#ff9a76"],
         walls=["#fff6ec", "#ffeef5", "#eef7ff"], leaf=["#ff9ccb", "#ffb9dc", "#ff86bd"], leaf2=["#4fbf4a", "#63cf57"],
         bush=["#43b649", "#ff9ccb"], water="#48b9f5", rim="#f2dfb8"),
    dict(name="summer", grass="#35b44a", lawn="#49c95a", wall="#e2552f", cap="#ff7d4d", walk="#ffe9b8", road="#8f9bb3",
         line="#ffd21f", roofs=["#ff3b3b", "#ff9f0a", "#00b8d9", "#ffd60a", "#ff4fa0", "#2f6bff"],
         walls=["#ffffff", "#fff4cf", "#e6fbff"], leaf=["#15863a", "#1f9d46", "#117a33"], leaf2=["#2bb04f", "#1f9d46"],
         bush=["#14803a", "#1f9d46"], water="#12c4ee", rim="#ffffff"),
    dict(name="autumn", grass="#e3a233", lawn="#eeb44a", wall="#7a3b22", cap="#9c5230", walk="#ecd3ac", road="#85726b",
         line="#ffe08a", roofs=["#b3261e", "#2f6f73", "#d9661f", "#7b3f8c", "#e8b21c", "#4a5d9e"],
         walls=["#fff1da", "#f7e0c0", "#f2e9dc"], leaf=["#e5531d", "#f07a1a", "#c9301c"], leaf2=["#f4b31b", "#e5531d"],
         bush=["#c8461d", "#d98a1c"], water="#2c8fa8", rim="#c79a5b"),
    dict(name="winter", grass="#d3e2f5", lawn="#dfeafa", wall="#4d6fa8", cap="#e9f2ff", walk="#b9c9e2", road="#7f90b5",
         line="#eaf2ff", roofs=["#d62839", "#1f5fbf", "#0f8a5f", "#7a3fc0", "#e07a1f", "#1497b8"],
         walls=["#ffe9cf", "#f6dcc0", "#e6ecf7"], leaf=["#1f7a55", "#2a8c63", "#186848"], leaf2=["#1f7a55", "#2a8c63"],
         bush=["#e4eefc", "#cfe0f6"], water="#9fdcf7", rim="#f0f6ff"),
]
SNOW = "#e6effc"


def house(B, P, rng, r, deg, outward, roof, w, d, h):
    """A hip-roofed toy house; windows and doors on both sides, so no blank wall ever faces the camera."""
    x, y = pol(r, deg)
    yaw = deg - 90 if outward else deg + 90
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def bx(lx, ly, z, size, m):
        B.box((x + lx * c - ly * s, y + lx * s + ly * c, z), size, m, yaw=yaw)
    winter = P["name"] == "winter"
    wall, trim = M(rng.choice(P["walls"])), M("#ffffff")
    glass = M("#ffd36b", 0.4, 1.1) if winter else M("#6fc6f2", 0.25)
    bx(0, 0, h / 2, (w, d, h), wall)
    rh, rot = 4.6, math.radians(yaw + 45)
    half = (w / 2 + 0.9) * math.sqrt(2)
    B.cone((x, y, h - 0.2), half, 0.0, rh, M(roof, 0.55), 4, rot)
    if winter:                                              # snow on the roof, the colour still showing at the eaves
        B.cone((x, y, h - 0.2 + rh * 0.26 + 0.22), half * 0.78, 0.0, rh * 0.78, M(SNOW), 4, rot)
    for side in (1, -1):
        f = side * (d / 2 + 0.08)
        bx(0.0, f, 1.9, (1.9, 0.25, 3.8), M("#8a4b25" if side > 0 else roof))
        for sx in (-1, 1):
            bx(sx * w * 0.31, f, 3.9, (2.3, 0.22, 2.3), trim)
            bx(sx * w * 0.31, f + side * 0.08, 3.9, (1.8, 0.22, 1.8), glass)
    bx(0, d / 2 + 0.9, 0.12, (2.6, 1.8, 0.24), trim)        # front step
    bx(w * 0.24, -d * 0.16, h + rh * 0.62, (1.1, 1.1, 2.4), M(SNOW if winter else "#b5563c"))


def tree(B, P, rng, x, y, s, fruit=False):
    if P["name"] == "winter":
        B.cone((x, y, 0), 0.6 * s, 0.5 * s, 2 * s, M("#6b4226"), 7)
        for k, (z, rr) in enumerate(((1.4, 3.0), (3.6, 2.4), (5.6, 1.7))):
            B.cone((x, y, z * s), rr * s, 0.0, 3.6 * s, M(P["leaf"][k]), 9, rng.random())
            B.cone((x, y, (z + 1.75) * s), rr * 0.56 * s, 0.0, 2.1 * s, M(SNOW), 9, rng.random())
        return
    leaves = P["leaf"] if rng.random() < 0.65 else P["leaf2"]
    B.cone((x, y, 0), 0.62 * s, 0.45 * s, 3.6 * s, M("#8a4f2a"), 7)
    B.blob((x, y, 5.6 * s), 2.9 * s, M(leaves[0]), rng, 0.05)
    for k in range(3):
        a = TAU * k / 3 + rng.random()
        B.blob((x + 1.5 * s * math.cos(a), y + 1.5 * s * math.sin(a), rng.uniform(4.6, 6.8) * s), rng.uniform(1.6, 2.1) * s,
               M(rng.choice(leaves)), rng, 0.05)
    if fruit:
        for k in range(7):
            a, z = rng.uniform(0, TAU), rng.uniform(4.5, 7)
            B.blob((x + 2.9 * s * math.cos(a), y + 2.9 * s * math.sin(a), z * s), 0.33 * s, M("#ff3b30"))


def disc(B, x, y, r, z, m, sides=28, h=0.12):
    B.cone((x, y, z - h), r, r, h, m, sides)


def snowman(B, x, y, s=1.0):
    for z, r in ((1.3, 1.6), (3.5, 1.2), (5.2, 0.9)):
        B.blob((x, y, z * s), r * s, M("#f2f7ff"))
    B.cone((x, y, 5.9 * s), 1.1 * s, 1.1 * s, 0.18 * s, M("#20242e"), 12)
    B.cone((x, y, 6.0 * s), 0.7 * s, 0.7 * s, 1.1 * s, M("#20242e"), 12)
    B.cone((x, y, 4.25 * s), 1.1 * s, 1.0 * s, 0.4 * s, M("#d62839"), 12)


SLOTS_IN, SLOTS_OUT = 20, 28
R_IN, R_OUT, R_KID = 44.5, 71.5, 44.5


def season(i):
    P, rng = SEASONS[i], random.Random(40 + i)
    c = coll("season_" + P["name"])
    nm = P["name"]
    annulus(RIN, 97.5, 0.0, M(P["grass"], 0.95))
    annulus(RIN, 39.2, 0.16, M(P["walk"], 0.9), 0.16)
    annulus(39.2, 49.4, 0.05, M(P["lawn"], 0.95), 0.05)
    annulus(49.4, 52.6, 0.2, M(P["walk"], 0.9), 0.2)
    annulus(52.6, 62.0, 0.06, M(P["road"], 0.9), 0.06)
    annulus(62.0, 65.6, 0.2, M(P["walk"], 0.9), 0.2)
    annulus(97.0, 100.0, 3.2, M(P["wall"]), 3.2, 240)          # the garden wall: the only border between two seasons
    annulus(96.6, 100.0, 3.7, M(P["cap"]), 0.5, 240)
    B = S.Batch(nm)
    for k in range(40):                                        # dashes down the middle of the road
        x, y = pol(57.4, k * 9)
        B.box((x, y, 0.09), (0.45, 4.6, 0.06), M(P["line"]), yaw=k * 9)
    for k in range(SLOTS_IN):
        deg = 360 * k / SLOTS_IN
        if k not in (0, 3, 17):                                # open gardens: 0 the kid, 3 / 17 the sign and some bushes
            house(B, P, rng, R_IN, deg, True, P["roofs"][(k * 5 + i) % 6], 8.6, 7.2, rng.uniform(6.2, 7.4))
        x, y = pol(R_IN - 0.5, deg + 180 / SLOTS_IN)
        if k % 2:
            tree(B, P, rng, x, y, rng.uniform(0.62, 0.78), nm == "summer")
        else:
            B.blob((x, y, 1.0), 1.5, M(rng.choice(P["bush"])), rng, 0.06)
    for k in range(SLOTS_OUT):
        deg = 360 * k / SLOTS_OUT
        house(B, P, rng, R_OUT, deg, False, P["roofs"][(k * 5 + 3 + i) % 6], 9.6, 7.8, rng.uniform(6.6, 8.2))
        x, y = pol(rng.uniform(77.5, 81.5), deg + 180 / SLOTS_OUT + rng.uniform(-2, 2))
        tree(B, P, rng, x, y, rng.uniform(0.75, 1.1), nm == "summer" and k % 2 == 0)
        if k % 2 == 0:                                         # lamp post at the kerb
            x, y = pol(66.5, deg + 180 / SLOTS_OUT)
            B.cone((x, y, 0), 0.22, 0.16, 8.2, M("#2b2f45"), 6)
            B.blob((x, y, 8.5), 0.75, M("#fff0b8", 0.4, 0.9))
    for k in range(10):                                        # benches against the inner wall, bushes between them
        S.park_bench(B, *pol(33.0, k * 36 + 9), k * 36 + 9 - 90, M("#c2703a"), M("#33384d"), 5.0)
        x, y = pol(33.2, k * 36 + 27)
        B.blob((x, y, 0.8), 1.15, M(rng.choice(P["bush"])), rng, 0.06)
    # the park between the outer houses and the wall: ponds, beds and season things on eight even spots
    for k in range(8):
        deg = k * 45 + 11
        x, y = pol(89, deg)
        yaw = deg
        if k % 2 == 0:
            disc(B, x, y, 4.9, 0.16, M(P["rim"]))
            disc(B, x, y, 4.2, 0.24, M(P["water"], 0.15))
            if nm == "spring":
                for a in (20, 140, 260):
                    disc(B, x + 2 * math.cos(a), y + 2 * math.sin(a), 0.7, 0.3, M("#3fae4c"), 10)
            if nm == "summer":                                 # beach umbrellas and a rubber ring
                for j, a in enumerate((35, 215)):
                    ux, uy = x + 7.2 * math.cos(math.radians(a)), y + 7.2 * math.sin(math.radians(a))
                    B.cone((ux, uy, 0), 0.15, 0.15, 5.0, M("#ffffff"), 6)
                    B.cone((ux, uy, 4.4), 3.1, 0.0, 1.5, M(("#ff3b3b", "#2f6bff")[j]), 8)
                    B.cone((ux, uy, 5.15), 1.6, 0.0, 0.85, M("#ffffff"), 8)
                    B.box((ux + 2.2, uy - 1.5, 0.12), (1.8, 3.8, 0.15), M(("#ffd60a", "#ff4fa0")[j]), yaw=yaw)
        elif nm in ("spring", "summer"):                       # striped flower beds
            cols = ["#ff4f9a", "#ffd21f", "#ffffff", "#a855f7"] if nm == "spring" else ["#ffd60a", "#ff7a1a", "#ffd60a"]
            c_, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            B.box((x, y, 0.15), (len(cols) * 1.7 + 1, 9.4, 0.3), M("#8a5a35"), yaw=yaw)
            for j, col in enumerate(cols):
                for q in range(6):
                    lx, ly = (j - (len(cols) - 1) / 2) * 1.7, (q - 2.5) * 1.5
                    B.blob((x + lx * c_ - ly * s_, y + lx * s_ + ly * c_, 0.8), 0.62, M(col))
        elif nm == "autumn":                                   # pumpkin patch and a leaf pile
            for j in range(7):
                px, py = x + rng.uniform(-4.5, 4.5), y + rng.uniform(-4.5, 4.5)
                B.blob((px, py, 0.8), rng.uniform(0.9, 1.3), M("#ff7a12"), rng, 0.03, 0.8)
                B.box((px, py, 1.9), (0.3, 0.3, 0.7), M("#4a7a2a"))
        else:
            snowman(B, x, y, 1.15)
            for j in range(3):
                B.blob((x + rng.uniform(-6, 6), y + rng.uniform(-5, 5), 0.2), rng.uniform(1.4, 2.4), M(SNOW), rng, 0.05, 0.5)
        tx, ty = pol(rng.uniform(86, 92), deg + 22.5)
        tree(B, P, rng, tx, ty, rng.uniform(0.6, 0.85))
    if nm == "autumn":                                         # fallen leaves everywhere
        for k in range(420):
            x, y = pol(rng.choice((rng.uniform(75, 96), rng.uniform(32, 39), rng.uniform(76, 96))), rng.uniform(0, 360))
            B.box((x, y, 0.22), (0.6, 0.42, 0.05), M(rng.choice(P["leaf"] + P["leaf2"])), yaw=rng.uniform(0, 180))
    if nm == "spring":                                         # petals and daisies
        for k in range(260):
            x, y = pol(rng.uniform(75, 96), rng.uniform(0, 360))
            B.box((x, y, 0.1), (0.5, 0.5, 0.12), M(rng.choice(("#ffffff", "#ffb9dc", "#fff07a"))), yaw=rng.uniform(0, 90))
    B.build()
    return c


SEASON_COLL = [season(i) for i in range(4)]

# ------------------------------------------------------------------ people (shared walk loops, instanced everywhere)
LIMBS = ("Left Arm", "Right Arm", "Left Leg", "Right Leg")


def person(avatar, tag, pose, into=None):
    """Import an avatar and loop pose(u) (u 0..1 over GAIT frames) -> {joint: (x, y, z) deg, "bend": {}, "lift": studs}"""
    rig = FL._orig(os.path.join(ROOT, "assets", "avatars_classic", avatar), tag)
    c = rig["collection"]
    scene.collection.children.unlink(c)
    angs = {}
    for part in LIMBS:
        ob = rig["parts"][part]
        FL._slice(ob)
        md = ob.modifiers.new("Bend", "NODES")
        md.node_group, angs[part] = FL._group("b_%s_%s" % (tag, part))
    tj = rig["joints"]["Torso"]
    z0 = tj.location.z
    for f in range(0, GAIT + 1):
        st = pose(f / GAIT)
        for j, e in rig["joints"].items():
            e.rotation_euler = [math.radians(v) for v in st.get(j, (0, 0, 0))]
            e.keyframe_insert("rotation_euler", frame=f)
        tj.location.z = z0 + st.get("lift", 0.0)
        tj.keyframe_insert("location", index=2, frame=f)
        for part in LIMBS:
            angs[part].default_value = math.radians(st.get("bend", {}).get(part, 0.0)) * (1 if "Arm" in part else -1)
            angs[part].keyframe_insert("default_value", frame=f)
    for e in rig["joints"].values():
        linear(e, True)
    for part in LIMBS:
        linear(angs[part].id_data, True)
    return c, rig


def walk(u):
    s, c = math.sin(TAU * u), math.cos(TAU * u)
    return {"Left Arm": (-34 * s, 0, 0), "Right Arm": (34 * s, 0, 0), "Left Leg": (33 * s, 0, 0), "Right Leg": (-33 * s, 0, 0),
            "Torso": (-4, 0, 5 * s), "Head": (3, 0, -5 * s), "lift": 0.12 * abs(c) - 0.1,
            "bend": {"Left Arm": 24 - 10 * s, "Right Arm": 24 + 10 * s,
                     "Left Leg": 8 + 34 * max(0, c), "Right Leg": 8 + 34 * max(0, -c)}}


WALKERS = {0: ["zoe", "red", "lily", "milo", "grandma", "remy", "nora", "theo"],
           1: ["jax", "skye", "ben", "zoe", "dad", "rosa", "milo", "ivy"],
           2: ["tess", "theo", "mom", "remy", "nora", "fogg", "dad", "lily"],
           3: ["santa", "holly", "ivy", "dad", "mrsclaus", "red", "skye", "jax"]}
PEOPLE = {a: person(a, "w_" + a, walk)[0] for a in sorted({a for v in WALKERS.values() for a in v})}
WALK_SPEED = 6.0


def car(i, body):
    c = coll("car%d" % i)
    b, g, k = M(body, 0.35), M("#bfe6ff", 0.2), M("#20242e")
    S.box("body", (0, 0, 1.25), (3.7, 7.4, 1.5), b, bevel=0.35)
    S.box("cab", (0, -0.4, 2.45), (3.1, 3.9, 1.4), g, bevel=0.3)
    S.box("top", (0, -0.4, 3.2), (3.0, 3.3, 0.35), b, bevel=0.12)
    B = S.Batch("bits")
    for sx in (-1, 1):
        for sy in (-2.3, 2.3):
            B.box((sx * 1.75, sy, 0.75), (0.5, 1.5, 1.5), k)
        B.box((sx * 1.2, 3.7, 1.4), (0.8, 0.15, 0.5), M("#fff6c9", 0.4, 0.8))
        B.box((sx * 1.2, -3.7, 1.4), (0.8, 0.15, 0.4), M("#ff2d2d", 0.4, 0.5))
    B.build()
    return c


CARS = [car(i, h) for i, h in enumerate(("#ff3b3b", "#ffb703", "#2f6bff", "#ff5fa8", "#22c1a1", "#8b5cf6", "#ffffff"))]

# ------------------------------------------------------------------ the hidden kid: one small scene per season
KID = "raincoat_kid"


def kid_coll(i):
    nm = SEASONS[i]["name"]
    J = lambda u: max(0.0, math.sin(TAU * u))                  # a hop: up for half the loop, down for the other half

    def hop(u):
        h, sq = J(u), max(0.0, -math.sin(TAU * u))
        return {"lift": 2.6 * h - 0.35 * sq, "Left Arm": (16, 28 + 112 * h, 0), "Right Arm": (16, -28 - 112 * h, 0),
                "Left Leg": (14 * h + 12 * sq, 12 * h, 0), "Right Leg": (14 * h + 12 * sq, -12 * h, 0), "Head": (24, 0, 0),
                "bend": {"Left Leg": 45 * h + 28 * sq, "Right Leg": 45 * h + 28 * sq, "Left Arm": 18, "Right Arm": 18}}

    def sit(u):
        s = math.sin(TAU * u)
        return {"lift": -0.9, "Torso": (6, 0, 0), "Left Leg": (78 + 10 * s, 0, 0), "Right Leg": (78 - 10 * s, 0, 0),
                "Left Arm": (-24, 16, 0), "Right Arm": (-24, -16, 0), "Head": (20 + 4 * s, 0, 14 * s),
                "bend": {"Left Leg": 55 + 24 * s, "Right Leg": 55 - 24 * s, "Left Arm": 8, "Right Arm": 8}}

    def pat(u):
        s = math.sin(TAU * u)
        return {"Torso": (-12 + 3 * s, 0, 0), "Left Arm": (78 + 16 * s, -8, 0), "Right Arm": (78 - 16 * s, 8, 0),
                "Left Leg": (14, 0, 0), "Right Leg": (-8, 0, 0), "Head": (6, 0, 6 * s),
                "bend": {"Left Arm": 26, "Right Arm": 26, "Left Leg": 16, "Right Leg": 10}}
    pose = {"spring": hop, "summer": sit, "autumn": hop, "winter": pat}[nm]
    body, rig = person(KID, "kid_" + nm, pose)
    c = coll("kid_" + nm)
    rng = random.Random(9 + i)
    B = S.Batch("kidset")
    k = empty("kid_body_" + nm, None, body)
    scene.collection.objects.unlink(k)
    c.objects.link(k)
    k.scale = (1.12,) * 3
    bits = []                                                  # things that jump with the kid
    if nm == "spring":
        disc(B, 0, 0, 3.7, 0.13, M("#cdeeff"))
        disc(B, 0, 0, 3.3, 0.18, M("#48b9f5", 0.12))
        bits = [(M("#d8f3ff", 0.2), 0.42, 3.4, 2.4)] * 12
    elif nm == "summer":
        disc(B, 0, 2.7, 3.0, 0.5, M("#ffffff"), h=0.5)
        disc(B, 0, 2.7, 2.4, 0.56, M("#12c4ee", 0.12))
        B.blob((1.2, 3.6, 0.9), 0.6, M("#ffd60a"))             # rubber duck
        B.blob((1.2, 3.1, 1.5), 0.38, M("#ffd60a"))
        k.location = (0, -0.5, 0.0)
    elif nm == "autumn":
        for q in range(46):
            a, rr = rng.uniform(0, TAU), 3.1 * math.sqrt(rng.random())
            B.blob((rr * math.cos(a), rr * math.sin(a), 0.15 + 0.9 * (1 - rr / 3.1)), rng.uniform(0.5, 0.85),
                   M(rng.choice(("#e5531d", "#f07a1a", "#c9301c", "#f4b31b"))), rng, 0.2, 0.6)
        bits = [(M(h), 0.5, 3.6, 3.4) for h in ("#e5531d", "#f07a1a", "#c9301c", "#f4b31b") * 4]
    else:
        snowman(B, 0.0, 2.9, 0.9)
        B.blob((-3.0, 1.0, 0.6), 0.9, M("#f2f7ff"))
        k.location = (0, -0.2, 0)
    B.build()
    for q, (m, sz, reach, high) in enumerate(bits):            # splash / leaf burst when the feet land (u 0.5)
        b = S.Batch("bit")
        b.blob((0, 0, 0), sz, m, rng, 0.15, 0.7)
        ob = b.build()[0]
        a = TAU * q / len(bits) + rng.uniform(-0.2, 0.2)
        rr, hh = reach * rng.uniform(0.75, 1.1), high * rng.uniform(0.7, 1.2)
        for f in range(GAIT + 1):
            u = (f / GAIT - 0.5) % 1.0                         # 0 = landing
            w = min(1.0, u / 0.7)
            ob.location = (rr * w * math.cos(a), rr * w * math.sin(a), 0.2 + hh * 4 * w * (1 - w))
            sc = max(0.001, math.sin(math.pi * w)) ** 0.5 if w < 1 else 0.001
            ob.scale = (sc,) * 3
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        linear(ob, True)
    return c


KIDS = [kid_coll(i) for i in range(4)]
# where on the screen the kid is when their town passes by (degrees, 90 = top, 270 = bottom), per town
KID_AT = [78, 108, 60, 252, 120, 84, 290, 66, 100, 246, 72, 114]


def sign():
    c = coll("sign")
    B = S.Batch("post")
    B.box((0, 0, 1.6), (0.6, 0.6, 3.2), M("#7a4526"))
    B.build()
    board = S.Batch("board")                                   # built flat (x right, y up, z = its face), then leaned back
    board.box((0, 2.6, 0), (10.4, 5.6, 0.4), M("#7a4526"))
    board.box((0, 2.6, 0.2), (9.7, 4.9, 0.3), M("#ffc928"))
    board.box((0, 1.75, 0.36), (0.8, 1.3, 0.12), M("#d62839"))
    board.quad([(-1.1, 1.35, 0.42), (0.0, 0.35, 0.42), (0.0, 0.35, 0.42), (1.1, 1.35, 0.42)], M("#d62839"))
    parts = board.build()
    font = bpy.data.fonts.load(os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"))
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.font, cu.size, cu.align_x, cu.align_y = "THIS TOWN", font, 1.55, "CENTER", "CENTER"
    cu.materials.append(M("#2a1a10"))
    t = S._link(bpy.data.objects.new("txt", cu))
    t.location = (0, 3.7, 0.4)
    face = bpy.data.objects.new("face", None)
    c.objects.link(face)
    for o in parts + [t]:
        o.parent = face
    face.location, face.rotation_euler = (0, 0.3, 2.6), (math.radians(42), 0, math.pi)
    return c


SIGN = sign()


def garden(i):
    c = coll("garden%d" % i)
    B, rng = S.Batch("garden"), random.Random(70 + i)
    tree(B, SEASONS[i], rng, 0.5, 0, 0.8, i == 1)
    for x, y in ((-2.5, 2.6), (-2.0, -2.8)):
        B.blob((x, y, 0.9), 1.3, M(SEASONS[i]["bush"][0]), rng, 0.06)
    B.build()
    return c


GARDENS = [garden(i) for i in range(4)]

# ------------------------------------------------------------------ levels
phase = lambda f, L: (f - 1) / PERIOD + P0 - L
F0, F1 = 0, N + 2
L_LO = math.floor(phase(F0, 0) - P_MAX)
L_HI = math.ceil(phase(F1, 0) - P_MIN)


def window(ob, L, lo):
    """Key visibility: on while the level's phase is in (lo, P_MAX)."""
    a = math.ceil(1 + PERIOD * (lo - P0 + L))
    b = math.floor(1 + PERIOD * (P_MAX - P0 + L))
    for f, h in ((F0 - 1, not (a <= F0 - 1 < b)), (a, False), (b, True)):
        if F0 - 1 <= f <= F1:
            ob.hide_render = h
            ob.keyframe_insert("hide_render", frame=f)
    return a, b


for L in range(L_LO, L_HI + 1):
    i, v = L % 4, L % LEVELS
    rng = random.Random(1000 + v)
    turn = KID_AT[v] - SPIN * 0.9                              # kid (slot 0) is at KID_AT when the phase is 0.9
    lev = empty("level_%d" % L, None, SEASON_COLL[i])
    a, b = window(lev, L, P_MIN)
    lev.rotation_euler = (0, 0, 0)
    for f in range(max(F0 - 1, a - 1), min(F1, b + 1) + 1):
        p = phase(f, L)
        lev.scale = (R ** p,) * 3
        lev.rotation_euler.z = math.radians(turn + SPIN * p)
        lev.keyframe_insert("scale", frame=f)
        lev.keyframe_insert("rotation_euler", index=2, frame=f)
    if lev.animation_data:
        linear(lev)
    start = 1 + PERIOD * (L - P0)                              # this level's own time zero (phase 0)

    def mover(inst, r, deg, speed, z, yaw, scale=1.0):
        """Something going round the town at radius r, speed studs/s (negative = clockwise)."""
        sp = empty("spin", lev)
        w = speed / r / 30.0
        for f in (F0 - 1, F1):
            sp.rotation_euler.z = math.radians(deg) + w * (f - start)
            sp.keyframe_insert("rotation_euler", index=2, frame=f)
        linear(sp)
        o = empty("go", sp, inst)
        o.location, o.rotation_euler = (r, 0, z), (0, 0, math.radians(yaw + (180 if speed < 0 else 0)))
        window(o, L, P_PEOPLE)
        o.scale = (scale,) * 3
        return o
    who = WALKERS[i][:]
    rng.shuffle(who)
    n = 0
    for r, sgn, cnt, z in ((36.6, 1, 6, 0.16), (51.0, -1, 5, 0.2), (63.8, 1, 6, 0.2)):
        off = rng.uniform(0, 360)
        for k in range(cnt):
            mover(PEOPLE[who[n % len(who)]], r, off + 360 * k / cnt + rng.uniform(-22, 22), sgn * WALK_SPEED * 0.9, z, 0, 0.9)
            n += 1
    cols = CARS[:]
    rng.shuffle(cols)
    for lane, (r, sgn) in enumerate(((55.1, 1), (59.7, -1))):
        off = rng.uniform(0, 360)
        for k in range(3):
            mover(cols[lane * 3 + k], r, off + 120 * k + rng.uniform(-28, 28), sgn * 12.0, 0.06, 0)
    kx = empty("kid", lev, KIDS[i])
    kx.location = (R_KID, 0, 0.05)
    kx.rotation_euler.z = math.radians(180 - (turn + SPIN * 0.9) + rng.uniform(-25, 25) + (150 if i == 3 else 0))
    window(kx, L, P_PEOPLE)
    sg = empty("sign", lev, SIGN)                              # reads toward the camera as its town goes by, away from the kid
    side, other = sorted((54, -54), key=lambda d: abs(math.cos(math.radians(KID_AT[v] + d))))
    sg.location = (*pol(42.5, side), 0.05)
    sg.rotation_euler.z = math.radians(180 - (turn + SPIN * 0.9))
    gd = empty("garden", lev, GARDENS[i])
    gd.location, gd.rotation_euler.z = (*pol(R_IN, other), 0.05), math.radians(other)
    window(gd, L, P_PEOPLE - 1.5)
    window(sg, L, P_PEOPLE)

# ------------------------------------------------------------------ camera and light: nailed down
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
e = math.radians(EL)
cam.location = (0, -DIST * math.cos(e), DIST * math.sin(e))
cam.rotation_euler = (math.pi / 2 - e, 0, 0)
cam.data.sensor_fit, cam.data.angle = "VERTICAL", math.radians(FOV)
cam.data.clip_start, cam.data.clip_end = 1.0, 3000
CUR[0] = scene.collection
S.sun(2.6, 46, 155, "#fff3df", 1.5)
w = bpy.data.worlds.new("w")
scene.world = w
w.use_nodes = True
bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
bg.inputs[0].default_value, bg.inputs[1].default_value = S.hexcol("#dcdcf6"), 0.62

os.makedirs(OUT, exist_ok=True)
if "--stills" in argv:
    todo = [int(x) for x in opt("--stills", "1").split(",")]
else:
    a, b = opt("--frames", "1-%d" % N).split("-")
    todo = range(int(a), int(b) + 1)
for f in todo:
    if "--keep" in argv and os.path.exists(os.path.join(OUT, "%04d.png" % f)):
        continue
    scene.frame_set(f)
    scene.render.filepath = os.path.join(OUT, "%04d.png" % f)
    bpy.ops.render.render(write_still=True)
print("endless_town: %d pictures" % len(todo))
