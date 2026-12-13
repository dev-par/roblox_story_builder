"""More effects, plugged into sets.POWER_FX (so a plan beat's "fx" list can use them by "kind").

coin_pop   gold coins jump out of something and fall (animals that make money, a jackpot).
           pos [x, y, z] (where they pop from, e.g. an animal's back), n=3, up=5.0 (studs/s up), spread=1.6,
           size=0.55 (coin radius), dur=1.1, label="+1" (a floating gold "+1" that rises and fades; "" = none),
           label_size=1.0, gravity=14.
coin_rain  coins rain down over an area (a jackpot, a dragon's gift).
           pos [x, y, z_ground] = centre of the area, area [w, d] (default [30, 30]), height=26 (start height),
           n=60, dur=2.5 (seconds during which new coins start), fall=1.4 (seconds a coin takes to fall),
           size=0.6, spin=10 (rad/s).
glint      one big soft glow ball that swells and fades (a flash of light on a treasure, a magic food):
           pos, color="#ffd34d", size=2.0, dur=0.6, strength=6.

All coins are flat gold discs with a rim, tumbling as they move; they glow a little so they read on any look.
"""
import math

from mathutils import Vector


def _coin_mesh(name="coin_fx"):
    import bpy
    import bmesh
    me = bpy.data.meshes.get(name)
    if me is not None:
        return me
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=18, radius1=1.0, radius2=1.0, depth=0.18)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _gold():
    import sets as S
    import bpy
    m = bpy.data.materials.get("coin_gold")
    if m is None:
        m = S.mat("coin_gold", "#e9a10a", rough=0.3, emit=0.18, spec=0.9)
        m["no_haze"] = True
    return m


def _coin(f0, f1):
    import sets as S
    import bpy
    me = _coin_mesh()
    if not me.materials:
        me.materials.append(_gold())
    ob = S._link(bpy.data.objects.new("coin", me))
    ob.visible_shadow = False
    S._key_life(ob, f0, f1)
    return ob


def _label(e, f0, fps):
    """A gold "+1" that pops, rises and fades (billboarded to the camera)."""
    import sets as S
    import bpy
    txt = e.get("label", "+1")
    if not txt:
        return
    cu = bpy.data.curves.new("coin_label", "FONT")
    cu.body = txt
    cu.align_x = "CENTER"
    cu.extrude = 0.06
    try:
        import os
        fp = os.path.join(os.path.dirname(os.path.abspath(S.__file__)), "..", "..", "assets", "fonts")
        for fn in sorted(os.listdir(fp)):
            if fn.lower().endswith((".ttf", ".otf")):
                cu.font = bpy.data.fonts.load(os.path.join(fp, fn), check_existing=True)
                break
    except Exception:
        pass
    ob = S._link(bpy.data.objects.new("coin_label", cu))
    ob.data.materials.append(S.emit_mat("coin_label_m", "#ffb300", 1.1))
    ob.visible_shadow = False
    S._billboard(ob)
    dur = max(6, int(round(e.get("dur", 1.1) * fps)))
    S._key_life(ob, f0, f0 + dur)
    base = Vector(e["pos"]) + Vector((0.6, 0, 1.4))
    s0 = e.get("label_size", 1.0)
    for f in range(f0, f0 + dur + 1):
        u = (f - f0) / dur
        ob.location = base + Vector((0, 0, 1.6 * (1 - (1 - u) ** 2)))
        pop = min(1.0, u / 0.15)
        sc = s0 * (0.6 + 0.4 * pop) * (1.0 if u < 0.7 else max(0.0, 1 - (u - 0.7) / 0.3))
        ob.scale = (sc, sc, sc)
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("scale", frame=f)


def fx_coin_pop(e, f0, fps, rng):
    n = e.get("n", 3)
    dur = max(6, int(round(e.get("dur", 1.1) * fps)))
    up, spread, size, gr = e.get("up", 5.0), e.get("spread", 1.6), e.get("size", 0.55), e.get("gravity", 14.0)
    p0 = Vector(e["pos"])
    for i in range(n):
        fs = f0 + int(i * 0.08 * fps)
        ob = _coin(fs, fs + dur)
        a = rng.uniform(0, 2 * math.pi)
        v = Vector((math.cos(a) * spread * rng.uniform(0.3, 1.0), math.sin(a) * spread * rng.uniform(0.3, 1.0),
                    up * rng.uniform(0.85, 1.15)))
        spin = rng.uniform(6, 12)
        for f in range(fs, fs + dur + 1):
            u = (f - fs) / fps
            p = p0 + v * u + Vector((0, 0, -0.5 * gr * u * u))
            ob.location = p
            ob.rotation_euler = (math.pi / 2, 0, spin * u)
            k = (f - fs) / dur
            grow = min(1.0, k / 0.12)
            fade = 1.0 if k < 0.75 else max(0.0, 1 - (k - 0.75) / 0.25)
            s = size * grow * fade
            ob.scale = (s, s, s)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)
    _label(e, f0, fps)


def fx_coin_rain(e, f0, fps, rng):
    n = e.get("n", 60)
    w, d = e.get("area", (30.0, 30.0))
    h = e.get("height", 26.0)
    span = e.get("dur", 2.5)
    fall = max(0.3, e.get("fall", 1.4))
    size, spin = e.get("size", 0.6), e.get("spin", 10.0)
    c = Vector(e["pos"])
    nf = int(round(fall * fps))
    for i in range(n):
        fs = f0 + int(rng.uniform(0, span) * fps)
        ob = _coin(fs, fs + nf)
        x, y = c.x + rng.uniform(-w / 2, w / 2), c.y + rng.uniform(-d / 2, d / 2)
        z0 = c.z + h * rng.uniform(0.8, 1.2)
        ax, ay = rng.uniform(0, 6.3), rng.uniform(0, 6.3)
        s = size * rng.uniform(0.75, 1.25)
        for f in range(fs, fs + nf + 1):
            u = (f - fs) / nf
            ob.location = (x, y, c.z + 0.1 + (z0 - c.z) * (1 - u * u))
            ob.rotation_euler = (ax + spin * u * fall, ay + spin * 0.6 * u * fall, 0)
            ob.scale = (s, s, s)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
        ob.keyframe_insert("scale", frame=fs)


def fx_glint(e, f0, fps, rng):
    import sets as S
    import bpy
    dur = max(4, int(round(e.get("dur", 0.6) * fps)))
    m = S.emit_mat("glint_%d" % f0, e.get("color", "#ffd34d"), e.get("strength", 6.0), alpha=0.6)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    ob = bpy.context.object
    ob.data.materials.append(m)
    ob.visible_shadow = False
    ob.location = Vector(e["pos"])
    S._key_life(ob, f0, f0 + dur)
    sz = e.get("size", 2.0)
    for f in range(f0, f0 + dur + 1):
        u = (f - f0) / dur
        s = sz * math.sin(math.pi * u) ** 0.6
        ob.scale = (s, s, s)
        ob.keyframe_insert("scale", frame=f)


FX = dict(coin_pop=fx_coin_pop, coin_rain=fx_coin_rain, glint=fx_glint)
