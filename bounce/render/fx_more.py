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

snow       soft white flakes drifting down and swaying sideways over an area, already in the air on the first frame.
           pos [x, y, z_ground] = centre of the area, area [w, d] (default [50, 40]), height=30 (top of the snow),
           n=1200, dur (s, the flakes keep falling for all of it), size=0.15 (flake radius), drift=0.6 (sideways sway,
           studs), wind [wx, wy] (default [0, 0], studs/s), fall=2.4 (studs/s), color="#f4f8ff", strength=1.4.
rain       thin pale streaks falling fast at a slight angle, pre-populated. Same pos / area / height / n / dur / wind
           (wind default [6, 0], n=1500); length=0.9, width=0.05, speed=36 (studs/s), color="#b4c4d6", alpha=0.75, strength=1.2.
leaves     wind-blown leaves (flat brown / orange / yellow leaf shapes) streaming across the area along `wind`
           (default [14, 0] studs/s), bobbing and tumbling, already in the air at frame 1. pos, area (default [50, 40]),
           height=9 (they spread over 0.8..height), n=320, dur, size=0.6 (leaf length), wind.
Weather needs the camera inside the area to read: make `area` cover what the shot sees (a medium shot on the stage
needs the area centred near the actors). Flakes / drops / leaves that land or leave the area are replaced by new
ones at the top / upwind edge (one object per pass), so the count in the air stays the same for the whole dur.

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


# ------------------------------------------------------------------ weather: snow, rain, leaves
def _wmat(name, make):
    import bpy
    m = bpy.data.materials.get(name)
    return m if m is not None else make()


def _wmesh(name, verts, faces):
    import bpy
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.update()
    return me


class _Linear:
    """New keyframes are linear inside this block (so a 2-key fall is a straight fall, not an ease)."""
    def __enter__(self):
        import bpy
        self.ed = bpy.context.preferences.edit
        self.old = self.ed.keyframe_new_interpolation_type
        self.ed.keyframe_new_interpolation_type = "LINEAR"

    def __exit__(self, *a):
        self.ed.keyframe_new_interpolation_type = self.old


def _wobj(name, me, f0, f1):
    import sets as S
    import bpy
    ob = S._link(bpy.data.objects.new(name, me))
    ob.visible_shadow = False
    S._key_life(ob, f0, f1)
    return ob


def _wcommon(e, fps, h_default, n_default):
    c = Vector(e["pos"])
    w, d = e.get("area", (50.0, 40.0))
    h = float(e.get("height", h_default))
    n = int(e.get("n", n_default))
    nf = max(2, int(round(e.get("dur", 3.0) * fps)))
    return c, w, d, h, n, nf


def fx_snow(e, f0, fps, rng):
    import sets as S
    c, w, d, h, n, nf = _wcommon(e, fps, 30.0, 1200)
    size, drift = e.get("size", 0.12), e.get("drift", 0.6)
    wx, wy = e.get("wind", (0.0, 0.0))
    fall = e.get("fall", 2.4)
    dur = nf / fps
    me = _wmesh("snow_flake", *_ico())
    if not me.materials:
        me.materials.append(_wmat("snow_m", lambda: S.emit_mat("snow_m", e.get("color", "#f4f8ff"), e.get("strength", 1.4))))
    zg = c.z
    with _Linear():
        for i in range(n):
            x0 = c.x + rng.uniform(-w / 2, w / 2) - wx * dur / 2
            y0 = c.y + rng.uniform(-d / 2, d / 2) - wy * dur / 2
            v = fall * rng.uniform(0.7, 1.3)
            r = size * rng.uniform(0.6, 1.4)
            ph, ph2 = rng.uniform(0, 6.3), rng.uniform(0, 6.3)
            om, om2 = rng.uniform(1.0, 2.2), rng.uniform(0.8, 1.8)
            z = zg + rng.uniform(0.0, h)
            t = 0.0
            first = True
            while t < dur - 1e-6:
                t_end = min(dur, t + (z - zg) / v)
                fa, fb = f0 + int(round(t * fps)), f0 + int(round(t_end * fps))
                if fb <= fa:
                    break
                ob = _wobj("snow", me, fa, fb)
                ob.scale = (r, r, r) if first else (0, 0, 0)
                ob.keyframe_insert("scale", frame=fa)
                if not first:
                    ob.scale = (r, r, r)
                    ob.keyframe_insert("scale", frame=fa + 3)
                zs, ts = z, t
                for f in sorted(set(list(range(fa, fb, 3)) + [fb])):
                    tt = (f - f0) / fps
                    ob.location = (x0 + wx * tt + drift * math.sin(om * tt + ph),
                                   y0 + wy * tt + drift * 0.7 * math.cos(om2 * tt + ph2),
                                   max(zg + 0.05, zs - v * (tt - ts)))
                    ob.keyframe_insert("location", frame=f)
                t, z, first = t_end, zg + h, False


def _ico():
    # a low-poly ball (radius 1)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    vs = [tuple(v.co) for v in bm.verts]
    fs = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return vs, fs


def fx_rain(e, f0, fps, rng):
    import sets as S
    c, w, d, h, n, nf = _wcommon(e, fps, 30.0, 1500)
    wx, wy = e.get("wind", (6.0, 0.0))
    ln, wd = e.get("length", 0.9), e.get("width", 0.05)
    sp = e.get("speed", 36.0)
    dur = nf / fps
    vs = [(sx * 0.5, sy * 0.5, sz * 0.5) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = _wmesh("rain_drop", vs, fs)
    if not me.materials:
        me.materials.append(_wmat("rain_m", lambda: S.emit_mat("rain_m", e.get("color", "#b4c4d6"),
                                                               e.get("strength", 1.2), alpha=e.get("alpha", 0.75))))
    zg = c.z
    with _Linear():
        for i in range(n):
            x0 = c.x + rng.uniform(-w / 2, w / 2) - wx * dur / 2
            y0 = c.y + rng.uniform(-d / 2, d / 2) - wy * dur / 2
            v = sp * rng.uniform(0.85, 1.15)
            vel = Vector((wx, wy, -v))
            rot = vel.to_track_quat("Z", "Y").to_euler()
            z = zg + rng.uniform(0.0, h)
            t = 0.0
            L = ln * rng.uniform(0.8, 1.2)
            while t < dur - 1e-6:
                t_end = min(dur, t + (z - zg) / v)
                fa, fb = f0 + int(round(t * fps)), f0 + int(round(t_end * fps))
                if fb <= fa:
                    t, z = t_end, zg + h
                    continue
                ob = _wobj("rain", me, fa, fb)
                ob.scale = (wd, wd, L)
                ob.rotation_euler = rot
                for f, tt in ((fa, t), (fb, t_end)):
                    ob.location = (x0 + wx * (tt), y0 + wy * tt, z - v * (tt - t))
                    ob.keyframe_insert("location", frame=f)
                t, z = t_end, zg + h


_LEAF_COLS = ("#8a4b1f", "#b5651d", "#d9822b", "#e3a72f", "#a33b1c", "#6f4a1e")


def fx_leaves(e, f0, fps, rng):
    import sets as S
    c, w, d, h, n, nf = _wcommon(e, fps, 9.0, 320)
    size = e.get("size", 0.6)
    wx, wy = e.get("wind", (14.0, 0.0))
    spd = math.hypot(wx, wy) or 1.0
    ux, uy = wx / spd, wy / spd                       # along the wind
    px, py = -uy, ux                                  # across it
    Ls = abs(ux) * w + abs(uy) * d                    # area length along the wind
    Lw = abs(px) * w + abs(py) * d                    # ... and across
    dur = nf / fps
    leaf = [(1.0, 0.0), (0.6, 0.38), (0.0, 0.5), (-0.6, 0.34), (-1.0, 0.0), (-0.6, -0.34), (0.0, -0.5), (0.6, -0.38)]
    mes = []
    for k, col in enumerate(_LEAF_COLS):
        me = _wmesh("leaf_%d" % k, [(x * 0.5, y * 0.5, 0.0) for x, y in leaf], [tuple(range(8))])
        if not me.materials:
            me.materials.append(_wmat("leaf_m%d" % k, lambda col=col, k=k: S.mat("leaf_m%d" % k, col, 0.7, emit=0.3)))
        mes.append(me)
    with _Linear():
        for i in range(n):
            me = mes[rng.randrange(len(mes))]
            sf = rng.uniform(0.75, 1.2)               # leaves ride the wind at different speeds
            s_ = size * rng.uniform(0.7, 1.3)
            s = rng.uniform(-Ls / 2, Ls / 2)
            ab, fb_, ph = rng.uniform(0.3, 0.9), rng.uniform(1.5, 3.5), rng.uniform(0, 6.3)
            lat_a, lat_f = rng.uniform(0.3, 1.2), rng.uniform(0.8, 2.0)
            tum = [rng.uniform(-9, 9) for _ in range(3)]
            rot0 = [rng.uniform(0, 6.3) for _ in range(3)]
            t = 0.0
            first = True
            while t < dur - 1e-6:
                u = rng.uniform(-Lw / 2, Lw / 2)
                z0 = c.z + rng.uniform(0.8, max(1.0, h))
                t_end = min(dur, t + (Ls / 2 - s) / (spd * sf))
                fa, fb = f0 + int(round(t * fps)), f0 + int(round(t_end * fps))
                if fb > fa:
                    ob = _wobj("leaf", me, fa, fb)
                    ob.scale = (s_, s_, s_) if first else (0, 0, 0)
                    ob.keyframe_insert("scale", frame=fa)
                    if not first:
                        ob.scale = (s_, s_, s_)
                        ob.keyframe_insert("scale", frame=fa + 3)
                    ts, ss = t, s
                    for f in sorted(set(list(range(fa, fb, 2)) + [fb])):
                        tt = (f - f0) / fps
                        ss_ = ss + spd * sf * (tt - ts)
                        lat = u + lat_a * math.sin(lat_f * tt + ph)
                        ob.location = (c.x + ux * ss_ + px * lat, c.y + uy * ss_ + py * lat,
                                       max(c.z + 0.3, z0 + ab * math.sin(fb_ * tt + ph)))
                        ob.rotation_euler = tuple(rot0[j] + tum[j] * tt for j in range(3))
                        ob.keyframe_insert("location", frame=f)
                        ob.keyframe_insert("rotation_euler", frame=f)
                t, s, first = t_end, -Ls / 2, False


def fx_lights(e, f0, fps, rng):
    """A light switch: every set light (and its glowing bulb) whose name starts with "group" goes off or on at t and stays
    that way. t, group (default "" = all set lights), on=False, dur=0.04 (s; longer = a fade). Build the set with the
    light ON; "on": true starts it off before t. Name lights and emissive materials with the same prefix in the set
    (family_upstairs: hall_lamp, door_gap, desk_lamp, kid_lamp, star_glow)."""
    import bpy
    g, on = e.get("group", ""), bool(e.get("on", False))
    # an unlit bulb is dim, not black: "floor" = the share of its glow that stays; "fade_to": "#hex" = it melts into that colour
    floor, to = float(e.get("floor", 0.05)), e.get("fade_to")
    f1 = f0 + max(1, int(round(e.get("dur", 0.04) * fps)))

    def key(sock, attr, base, low=0.0):
        for f, v in ((f0, low if on else base), (f1, base if on else low)):
            setattr(sock, attr, v)
            sock.keyframe_insert(attr, frame=f)
    for ob in list(bpy.data.objects):
        if ob.type == "LIGHT" and not ob.name.startswith(("fx_", "fxl_")) and ob.name.startswith(g) and (g or ob.data.type != "SUN"):
            key(ob.data, "energy", ob.data.energy)
    if g:
        for m in bpy.data.materials:
            if m.name.startswith(g) and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "EMISSION":
                        st = n.inputs["Strength"]
                        key(st, "default_value", st.default_value, 1.0 if to else st.default_value * floor)
                        if to:
                            import sets
                            c = n.inputs["Color"]
                            key(c, "default_value", tuple(c.default_value), tuple(sets.hexcol(to)[:3]) + (1.0,))


FX = dict(lights=fx_lights, coin_pop=fx_coin_pop, coin_rain=fx_coin_rain, glint=fx_glint, snow=fx_snow, rain=fx_rain, leaves=fx_leaves)
