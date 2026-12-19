"""endless_globe: a town in a snow globe, whose square holds a snow globe with a town in it, forever (a seamless zoom).

    <blender> -b --python bounce/scenes/endless_globe.py -- <stub.json> <outdir> [--res] [--samples] [--frames | --stills]

Same loop idea as endless_town.py (its helpers, seasons, houses, people and cars are reused by running its first half). Here:
- Level L+1 = level L shrunk R times and standing in its square. FZ is the one height that maps to itself: the camera looks at it,
  levels only scale about it, so every level passes through exactly the same picture.
- Each globe has a painted sky on the INSIDE of its glass (front half see-through). Once the camera is through the glass that
  sky hides everything outside, so the outer town can be dropped unseen: nothing ever pops.
- Everything that moves inside a town repeats within N frames (walks, cars, flakes, camera sway), and town = L % 4.
Units: studs; a globe is 52 in radius, its ground z 0, its wooden base below.
"""
import os
import sys

_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "endless_town.py")).read()
_src = _src.split("# ------------------------------------------------------------------ levels")[0]
_src = _src.replace("GAIT = 20 ", "GAIT = 15 ").replace("SEASON_COLL = [season(i) for i in range(4)]", "")
exec(compile(_src, "endless_town.py", "exec"))

R, PERIOD, TOWNS = 4.0, int(opt("--period", 105)), 4
N = PERIOD * TOWNS
GR, GC = 52.0, 18.0                                  # glass radius, height of its centre above the ground
DISC = math.sqrt(GR * GR - GC * GC)
BASE_H, H_IN = 16.0, 6.5                             # wooden base; height of the inner town's ground
FZ = H_IN / (1 - 1 / R)
DIST, EL, FOV = 100.0, 17.0, 50.0
P0, P_MIN, P_MAX = -0.25, -5.5, 1.62
SKY = [("#ffd9ec", "#8fd0ff", "#4f9bf0"), ("#d4f7ff", "#37b6ff", "#0f6fe0"), ("#ffe08a", "#ff8a4c", "#b5407a"),
       ("#5b6fc4", "#27357f", "#10163f")]
FLAKE = [["#ff9ccb", "#ffd3e6", "#ffffff"], ["#fff6b0", "#ffffff", "#ffe25a"], ["#e5531d", "#f4b31b", "#c9301c"], ["#ffffff", "#eaf3ff"]]


def emp(c, name, parent=None, inst=None):
    e = empty(name, parent, inst)
    scene.collection.objects.unlink(e)
    c.objects.link(e)
    return e


def lathe(prof, m, seg=96, smooth=True):
    """Spin a (radius, z) outline round the z axis."""
    v = [(r * math.cos(TAU * i / seg), r * math.sin(TAU * i / seg), z) for i in range(seg) for r, z in prof]
    k, f = len(prof), []
    for i in range(seg):
        a, b = i * k, ((i + 1) % seg) * k
        f += [(a + j, b + j, b + j + 1, a + j + 1) for j in range(k - 1)]
    me = bpy.data.meshes.new("lathe")
    me.from_pydata(v, [], f)
    me.materials.append(m)
    if smooth:
        me.shade_smooth()
    return S._link(bpy.data.objects.new("lathe", me))


def sky_mat(cols):
    m = bpy.data.materials.new("sky")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, sx, mr, rp, em, out = (nt.nodes.new("ShaderNode" + n) for n in (
        "TexCoord", "SeparateXYZ", "MapRange", "ValToRGB", "Emission", "OutputMaterial"))
    L = nt.links.new
    L(tc.outputs["Object"], sx.inputs[0])
    L(sx.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, GC + GR
    L(mr.outputs["Result"], rp.inputs[0])
    cr = rp.color_ramp
    cr.elements[0].color, cr.elements[1].color = S.hexcol(cols[0]), S.hexcol(cols[2])
    cr.elements[1].position = 0.95
    cr.elements.new(0.42).color = S.hexcol(cols[1])
    L(rp.outputs[0], em.inputs[0])
    L(em.outputs[0], out.inputs[0])
    m.use_backface_culling = True
    return m


def glass_mat():
    """White at the rim, clear in the middle, and gone close to the lens (so going through it never flashes)."""
    m = bpy.data.materials.new("glass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    lw, pw, cd, mr, mu, em, tr, mx, out = (nt.nodes.new("ShaderNode" + n) for n in (
        "LayerWeight", "Math", "CameraData", "MapRange", "Math", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
    lw.inputs["Blend"].default_value = 0.5
    pw.operation, mu.operation = "POWER", "MULTIPLY"
    L(lw.outputs["Facing"], pw.inputs[0])
    pw.inputs[1].default_value = 3.2
    L(cd.outputs["View Distance"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 12.0, 60.0
    mr.inputs["To Max"].default_value = 0.75
    L(pw.outputs[0], mu.inputs[0])
    L(mr.outputs["Result"], mu.inputs[1])
    em.inputs[0].default_value = S.hexcol("#f2fbff")
    L(mu.outputs[0], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    return m


GLASS = glass_mat()
SHINE = S.emit_mat("shine", "#ffffff", 1.0, 0.45)


def sphere_patch(az0, az1, el0, el1, m, r=GR + 0.3, n=14):
    """A curved patch on the glass (a window's reflection). az 0 = toward the camera, + = screen right."""
    v, f = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            a, e_ = math.radians(az0 + (az1 - az0) * i / n), math.radians(el0 + (el1 - el0) * j / n)
            v.append((r * math.sin(a) * math.cos(e_), -r * math.cos(a) * math.cos(e_), GC + r * math.sin(e_)))
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            f.append((a, a + n + 1, a + n + 2, a + 1))
    me = bpy.data.meshes.new("patch")
    me.from_pydata(v, [], f)
    me.materials.append(m)
    ob = S._link(bpy.data.objects.new("patch", me))
    ob.visible_shadow = False
    return ob


def town(i):
    P, nm, rng = SEASONS[i], SEASONS[i]["name"], random.Random(500 + i)
    c = coll("town_" + nm)
    # ---- the globe: painted sky, glass, plain wooden base (no name plate: the user found it corny)
    n = 40
    e0 = math.asin(-GC / GR)
    prof = [(max(0.001, GR * math.cos(e0 + (math.pi / 2 - e0) * k / n)), GC + GR * math.sin(e0 + (math.pi / 2 - e0) * k / n))
            for k in range(n + 1)]
    sky = lathe(prof, sky_mat(SKY[i]))
    sky.data.flip_normals()
    glass = lathe([(r * 1.004, GC + (z - GC) * 1.004) for r, z in prof], GLASS)
    sky.visible_shadow = glass.visible_shadow = False
    sphere_patch(-58, -38, 18, 50, SHINE)
    sphere_patch(-35, -30, 24, 50, SHINE)
    wood, dark, gold = M("#8a4a26", 0.45), M("#6a361a", 0.5), M("#f5c542", 0.3)
    lathe([(DISC - 1.5, 0.35), (DISC + 2.2, 0.35), (DISC + 2.2, -1.6), (DISC + 0.6, -2.2)], gold)
    lathe([(DISC + 0.6, -1.8), (DISC + 1.5, -5), (DISC + 4.5, -11.5), (DISC + 5.5, -12.5)], wood)
    lathe([(DISC + 5.5, -12.5), (DISC + 6.5, -12.8), (DISC + 6.5, -BASE_H), (0.01, -BASE_H)], dark)
    # ---- ground, square, roundabout, the avenue toward us
    annulus(0.01, DISC, 0.0, M(P["grass"], 0.95))
    annulus(0.01, 20.0, 0.22, M(P["walk"], 0.9), 0.22)
    annulus(20.0, 27.6, 0.1, M(P["road"], 0.9), 0.1)
    annulus(27.6, 30.2, 0.22, M(P["walk"], 0.9), 0.22)
    lathe([(0.01, H_IN - BASE_H / R), (14.6, H_IN - BASE_H / R), (14.6, 1.2), (15.6, 1.2), (15.6, 0.2)], M("#e9e4ee"), 64, False)
    B = S.Batch(nm)
    B.box((0, -38.0, 0.17), (9.4, 19.5, 0.34), M(P["road"], 0.9))
    for k in range(5):
        B.box((0, -30.6 - k * 4, 0.37), (0.5, 2.3, 0.05), M(P["line"]))
    for k in range(24):
        x, y = pol(23.8, k * 15)
        B.box((x, y, 0.13), (0.4, 3.0, 0.05), M(P["line"]), yaw=k * 15)
    hill = S.Batch("hill")
    roof = lambda q: P["roofs"][(q * 5 + i) % 6]
    for q, deg in enumerate((-48, -24, 0, 24, 48, 72, 96, 120, 144, 168, 192, 216, 240 - 12)[:13]):     # front row: round the square
        if -125 < deg - (360 if deg > 235 else 0) < -55:
            continue
        house(B, P, rng, 35.0, deg, False, roof(q), 9.4, 7.4, rng.choice((7.5, 9.5, 12.5)))
        x, y = pol(34.5, deg + 12)
        if not 228 <= deg:
            tree(B, P, rng, x, y, rng.uniform(0.55, 0.75), nm == "summer")
    for q, deg in enumerate(range(14, 170, 19)):              # back row, up on a hill (the clock tower stands at 112)
        if 100 < deg < 125:
            continue
        house(hill, P, rng, 42.3, deg, False, roof(q + 3), 9.0, 6.6, rng.choice((8, 11)))
        x, y = pol(43.2, deg + 9.5)
        tree(hill, P, rng, x, y, rng.uniform(0.6, 0.85), nm == "summer")
    for o in hill.build():
        o.location.z = 5.0
    hl = lathe([(38.2, -0.1), (39.0, 5.0), (DISC - 0.6, 5.05), (DISC - 0.2, -0.1)], M(P["lawn"], 0.95), 96, False)
    for v in hl.data.vertices:                                 # only behind the square: it sinks away toward the front
        k = min(1.0, max(0.0, (math.sin(math.atan2(v.co.y, v.co.x)) + 0.12) / 0.3))
        v.co.z = -0.1 + (v.co.z + 0.1) * k * k * (3 - 2 * k)
    # a clock tower, a landmark behind the square
    tx, ty = -15.5, 37.5
    B.box((tx, ty, 17), (7.4, 7.4, 34), M(P["walls"][0]))
    B.box((tx, ty, 34.3), (8.8, 8.8, 1.2), M(P["cap"]))
    B.cone((tx, ty, 34.8), 6.2, 0.0, 11, M(P["roofs"][0], 0.5), 4, math.pi / 4)
    B.cone((tx, ty, 45.2), 0.25, 0.2, 2.4, gold, 6)
    for a, ln in ((35, 2.3), (-60, 1.6)):                      # clock face and hands
        ex, ez = math.sin(math.radians(a)) * ln, math.cos(math.radians(a)) * ln
        B.beam((tx, ty - 4.15, 28.5), (tx + ex, ty - 4.15, 28.5 + ez), 0.4, M("#2b2f45"))
    B.box((tx, ty - 3.75, 28.5), (6.2, 0.3, 6.2), M(P["wall"]))
    B.box((tx, ty - 3.9, 28.5), (5.4, 0.3, 5.4), M("#fffdf2", 0.5, 0.4))
    for deg in (-118, -62, 20, 160, 70, 110):                  # lamps and benches
        x, y = pol(29.0, deg)
        B.cone((x, y, 0), 0.22, 0.16, 8.2, M("#2b2f45"), 6)
        B.blob((x, y, 8.5), 0.8, M("#fff0b8", 0.4, 1.0))
    for sx in (-1, 1):                                         # bushes and trees along the avenue
        for k in range(3):
            B.blob((sx * 6.6, -33.5 - k * 4.4, 0.9), 1.4, M(rng.choice(P["bush"])), rng, 0.06)
        if nm == "autumn":
            for k in range(5):
                B.blob((sx * rng.uniform(9, 15), rng.uniform(-40, -33), 0.8), rng.uniform(0.9, 1.4), M("#ff7a12"), rng, 0.03, 0.8)
    if nm == "winter":
        snowman(B, -13.0, -39.0, 1.15)
    if nm in ("spring", "summer"):
        for k in range(26):
            x, y = rng.uniform(8.5, 17) * rng.choice((-1, 1)), rng.uniform(-42, -32)
            if math.hypot(x, y) < DISC - 2 and math.hypot(x + 9.4, y + 31.2) > 3.2 and not (x > 0 and y > -40):
                B.blob((x, y, 0.6), 0.6, M(rng.choice(("#ff4f9a", "#ffd21f", "#ffffff") if nm == "spring" else ("#ffd60a", "#ff7a1a"))))
    B.build()
    # ---- sky things: clouds, a sun or moon, a hot-air balloon
    A = S.Batch("air")
    cl = S.emit_mat("cloud" + nm, ["#ffffff", "#ffffff", "#ffd9b8", "#8493d6"][i], 1.0)
    for cx, cy, cz in ((20, 33, 47), (-27, 30, 40), (6, 30, 53), (33, 22, 33)):
        for k in range(4):
            A.blob((cx + (k - 1.5) * 2.7, cy, cz + (0.9 if k in (1, 2) else 0)), 2.5 if k in (1, 2) else 1.8, cl, rng, 0.03, 0.8)
    orb = S.emit_mat("orb" + nm, ["#fff3b0", "#fff08a", "#ffd24a", "#fdf6d8"][i], 1.0)
    ball = lathe([(max(0.001, 3.6 * math.sin(math.pi * k / 24)), -3.6 * math.cos(math.pi * k / 24)) for k in range(25)], orb, 48)
    ball.location, ball.visible_shadow = (-5, 33, 49), False
    if nm == "winter":
        star = S.emit_mat("star", "#ffffff", 1.0)
        for k in range(70):
            a, e_ = rng.uniform(0, 180), rng.uniform(8, 80)
            rr = GR - 1.2
            A.blob((rr * math.cos(math.radians(a)) * math.cos(math.radians(e_)), rr * math.sin(math.radians(a)) * math.cos(math.radians(e_)),
                    GC + rr * math.sin(math.radians(e_))), rng.uniform(0.15, 0.32), star)
    for o in A.build():
        o.visible_shadow = False
    bal = emp(c, "balloon")
    BB = S.Batch("balloon")
    cols = [M(P["roofs"][(0, 1, 1, 1)[i]], 0.5), M("#ffffff", 0.5)]
    for k in range(12):                                        # striped envelope
        a0, a1 = TAU * k / 12, TAU * (k + 1) / 12
        for j in range(8):
            e1, e2 = -math.pi / 2 + math.pi * (j + 0.6) / 8.6, -math.pi / 2 + math.pi * (j + 1.6) / 8.6
            r1, r2 = 4.4 * math.cos(e1), 4.4 * max(0.0, math.cos(e2))
            BB.quad([(r1 * math.cos(a0), r1 * math.sin(a0), 5 * math.sin(e1)), (r1 * math.cos(a1), r1 * math.sin(a1), 5 * math.sin(e1)),
                     (r2 * math.cos(a1), r2 * math.sin(a1), 5 * math.sin(e2)), (r2 * math.cos(a0), r2 * math.sin(a0), 5 * math.sin(e2))], cols[k % 2])
    BB.box((0, 0, -7.6), (2.0, 2.0, 1.7), M("#8a4f2a"))
    for sx in (-1, 1):
        for sy in (-1, 1):
            BB.beam((sx * 0.9, sy * 0.9, -6.8), (sx * 1.6, sy * 1.6, -4.0), 0.14, M("#5a3a20"))
    for o in BB.build():
        o.parent, o.visible_shadow = bal, False
    for f in range(0, N + 1, 5):
        u = TAU * f / N
        bal.location = (14 + 3 * math.sin(u), 24, 40 + 2.4 * math.sin(2 * u))
        bal.keyframe_insert("location", frame=f)
    linear(bal, True)
    # ---- people, cars: whole laps per loop
    who = WALKERS[i][:]
    rng.shuffle(who)

    def lap(inst, r, deg, sgn, z, scale=1.0):
        sp = emp(c, "spin")
        for f, k in ((0, 0), (N, 1)):
            sp.rotation_euler.z = math.radians(deg) + sgn * TAU * k
            sp.keyframe_insert("rotation_euler", index=2, frame=f)
        linear(sp, True)
        o = emp(c, "go", sp, inst)
        o.location, o.rotation_euler.z, o.scale = (r, 0, z), 0 if sgn > 0 else math.pi, (scale,) * 3
    for k in range(5):
        lap(PEOPLE[who[k]], 17.8, 72 * k + rng.uniform(-14, 14), 1, 0.22, 0.85)
    cs = rng.sample(CARS, 3)
    for k in range(3):
        lap(cs[k], 23.8, 120 * k + rng.uniform(-20, 20), -1, 0.1, 0.85)
    for x, y, a in ((-9.4, -31.2, -160),):                     # a neighbour waving by the avenue
        o = emp(c, "wave", None, WAVERS[(i * 2 + (x > 0)) % len(WAVERS)])
        o.location, o.rotation_euler.z = (x, y, 0.2), math.radians(a)
    kd = emp(c, "kid", None, KIDS[i])
    kd.location, kd.rotation_euler.z = (13.5, -33.8, 0.05), math.radians(180 - 18 + (150 if i == 3 else 0))
    # ---- what swirls in the globe
    for q in range(95):
        a, rr = rng.uniform(0, TAU), 45 * math.sqrt(rng.uniform(0.13, 1))
        x, y = rr * math.cos(a), rr * math.sin(a)
        if y < 2 and abs(x) < 7:
            x += math.copysign(8, x)
        top = GC + math.sqrt(max(1, (GR - 3) ** 2 - x * x - y * y))
        b = S.Batch("flake")
        col = S.emit_mat("fl", rng.choice(FLAKE[i]), 1.0) if i in (1, 3) else M(rng.choice(FLAKE[i]))
        sz = rng.uniform(0.28, 0.5)
        (b.blob((0, 0, 0), sz * 0.8, col) if i in (1, 3) else b.box((0, 0, 0), (sz * 2, sz * 1.5, 0.12), col))
        ob = b.build()[0]
        ob.visible_shadow = False
        T, ph, sw = N // 2, rng.randrange(42) * 5, rng.uniform(0, TAU)
        for f in range(0, T + 1, 5):
            u = ((f + ph) % T) / T
            ob.location = (x + 1.8 * math.sin(TAU * 2 * u + sw), y + 1.2 * math.cos(TAU * u + sw), top + (0.6 - top) * u)
            ob.scale = (max(0.0, min(1.0, 10 * u - 0.1, 10 * (1 - u) - 0.4)),) * 3
            ob.rotation_euler = (0 if i in (1, 3) else 2.2 * math.sin(TAU * 2 * u + sw), 0, sw + 3 * math.sin(TAU * u))
            for ch in ("location", "scale", "rotation_euler"):
                ob.keyframe_insert(ch, frame=f)
        linear(ob, True)
    return c


def wave(u):
    s = math.sin(TAU * u)
    return {"Right Arm": (10, -150 + 16 * s, 0), "Left Arm": (6, 10, 0), "Left Leg": (3, 3, 0), "Right Leg": (-3, -3, 0), "Torso": (0, 2 * s, 0),
            "Head": (12, 4 * s, 0), "lift": 0.0, "bend": {"Right Arm": 16 + 12 * s, "Left Arm": 14, "Left Leg": 6, "Right Leg": 4}}


WAVERS = [person(a, "v_" + a, wave)[0] for a in ("lily", "theo", "tess", "ben", "grandma", "dad", "holly", "nora")]
TOWN = [town(i) for i in range(TOWNS)]
phase = lambda f, L: (f - 1) / PERIOD + P0 - L
F1 = N + 2
for L in range(math.floor(phase(0, 0) - P_MAX), math.ceil(phase(F1, 0) - P_MIN) + 1):
    lev = empty("level_%d" % L, None, TOWN[L % TOWNS])
    a, b = math.ceil(1 + PERIOD * (P_MIN - P0 + L)), math.floor(1 + PERIOD * (P_MAX - P0 + L))
    for f, h in ((-1, not (a <= -1 < b)), (a, False), (b, True)):
        if -1 <= f <= F1:
            lev.hide_render = h
            lev.keyframe_insert("hide_render", frame=f)
    for f in range(max(-1, a - 1), min(F1, b + 1) + 1):
        s = R ** phase(f, L)
        lev.scale, lev.location = (s,) * 3, (0, 0, -FZ * s)
        lev.keyframe_insert("scale", frame=f)
        lev.keyframe_insert("location", index=2, frame=f)
    if lev.animation_data:
        linear(lev)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
aim = empty("aim")
cam.parent = aim
cam.location, cam.rotation_euler = (0, -DIST, 0), (math.pi / 2, 0, 0)
cam.data.sensor_fit, cam.data.angle = "VERTICAL", math.radians(FOV)
cam.data.clip_start, cam.data.clip_end = 1.0, 4000
for f in range(-1, F1 + 1):                                    # a slow sway: the towns turn a little, like a globe in your hand
    u = TAU * (f - 1) / N
    aim.rotation_euler = (math.radians(-EL), 0, math.radians(7 * math.sin(u)))
    aim.keyframe_insert("rotation_euler", frame=f)
linear(aim)
CUR[0] = scene.collection
S.sun(2.5, 48, 152, "#fff3df", 1.5)
w = bpy.data.worlds.new("w")
scene.world = w
w.use_nodes = True
bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
bg.inputs[0].default_value, bg.inputs[1].default_value = S.hexcol("#dcdcf6"), 0.66

os.makedirs(OUT, exist_ok=True)
if "--stills" in argv:
    todo = [int(x) for x in opt("--stills", "1").split(",")]
else:
    a, b = opt("--frames", "1-%d" % (N + 1)).split("-")
    todo = range(int(a), int(b) + 1)
for f in todo:
    scene.frame_set(f)
    scene.render.filepath = os.path.join(OUT, "%04d.png" % f)
    bpy.ops.render.render(write_still=True)
print("endless_globe: %d pictures" % len(todo))
