"""worldkit: building pieces for "someone watches every world" scenes. Used by setlib sets (not part of bounce/render, so
changing it only redraws shots on sets that use it). In a set file:

    sys.path.insert(0, os.path.join(HERE, "..", "..", "kits"))      # bounce_kits
    import worldkit as WK

    WK.screen(name, (x, y, z), w, h, tracks, yaw=0)   a monitor that plays moving pictures. tracks = [[t, path, start], ...]:
                                                  from t seconds on it shows `path`: a picture, or the first frame of a
                                                  numbered sequence (movies/fair/0001.jpg) which then PLAYS (and loops).
    WK.globe((x, y, z), r, color, image=...)      a glass ball with a world inside and an orbit line. kind="earth" = our world
    WK.portal((x, y, z), r, yaw)                  a standing gateway ring with a dark middle and a big soft halo
    WK.planet(...) / WK.halo(...)                 spotted planets and soft round glows for a space full of worlds
    WK.eye(...)                                   the watcher's eye emblem (glowing lines)
    WK.glow_parts()                               call once per set: avatar accessories whose id starts with "glow" light
                                                  up, and avatars listed in GLOW_FACES get a glowing face (the watcher)
Everything keyed with key_vis / key_scale uses seconds from the start of the beat."""
import glob
import math
import os

import bpy

import sets as S
from sets import Batch, emit_mat, mat

GLOW_FACES = ("watcher",)
_N = [0]


def fps():
    return bpy.context.scene.render.fps


def fr(t):
    return 1 + int(round(t * fps()))


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def empty(name, loc=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    return o


def key_vis(obs, spans):
    """obs are drawn only inside the [t0, t1) spans (seconds)."""
    for o in obs:
        o.hide_render = not any(a <= 0 < b for a, b in spans)
        o.keyframe_insert("hide_render", frame=0)
        for a, b in spans:
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=max(0, fr(a)))
            if b < 900:
                o.hide_render = True
                o.keyframe_insert("hide_render", frame=fr(b))


def key_scale(ob, keys, pop=True):
    """keys [(t, scale)]; pop adds a little overshoot when something appears (0 -> 1)."""
    last = None
    for t, s in keys:
        if pop and last is not None and s > last[1] and last[1] < 0.01 and fr(t - 0.1) > fr(last[0]):
            ob.scale = (s * 1.12,) * 3
            ob.keyframe_insert("scale", frame=fr(t - 0.1))
        ob.scale = (max(s, 0.0001),) * 3
        ob.keyframe_insert("scale", frame=fr(t))
        last = (t, s)


def key_loc(ob, keys):
    for t, p in keys:
        ob.location = p
        ob.keyframe_insert("location", frame=fr(t))


def spin(ob, axis=2, deg=30.0, secs=40.0):
    e = list(ob.rotation_euler)
    ob.keyframe_insert("rotation_euler", frame=1)
    e[axis] += math.radians(deg * secs)
    ob.rotation_euler = e
    ob.keyframe_insert("rotation_euler", frame=fr(secs))


# ------------------------------------------------------------------ pictures that move
def _image(nt, path, t0=0.0, start=0):
    tx = nt.nodes.new("ShaderNodeTexImage")
    seq = sorted(glob.glob(os.path.join(os.path.dirname(path), "[0-9][0-9][0-9][0-9]" + os.path.splitext(path)[1])))
    img = bpy.data.images.load(path, check_existing=False)
    tx.image = img
    tx.extension = "EXTEND"
    if len(seq) > 1:
        img.source = "SEQUENCE"
        u = tx.image_user
        u.frame_duration = len(seq)
        u.frame_start = fr(t0)
        u.frame_offset = int(start)
        u.use_cyclic = True
        u.use_auto_refresh = True
    return tx


def picture_mat(name, path, strength=1.0, t0=0.0, start=0, lines=0.0, h=1.0, round_=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m["no_haze"] = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, em = N("ShaderNodeOutputMaterial"), N("ShaderNodeEmission")
    tx = _image(nt, path, t0, start)
    em.inputs["Strength"].default_value = strength
    col = tx.outputs["Color"]
    if lines > 0:                                     # faint monitor scan lines
        tc, sep = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
        L(tc.outputs["UV"], sep.inputs[0])
        w = N("ShaderNodeMath")
        w.operation = "MULTIPLY"
        w.inputs[1].default_value = h * 9 * 2 * math.pi
        L(sep.outputs[1], w.inputs[0])
        s = N("ShaderNodeMath")
        s.operation = "SINE"
        L(w.outputs[0], s.inputs[0])
        k = N("ShaderNodeMath")
        k.operation = "MULTIPLY_ADD"
        k.inputs[1].default_value = lines * strength / 2
        k.inputs[2].default_value = strength * (1 - lines / 2)
        L(s.outputs[0], k.inputs[0])
        L(k.outputs[0], em.inputs["Strength"])
    L(col, em.inputs["Color"])
    L(em.outputs[0], out.inputs["Surface"])
    return m, nt, em, out


def quad(name, w, h, material, loc=(0, 0, 0), yaw=0.0, crop=None):
    """Upright panel facing +y (picture reads the right way round from +y). crop = picture's w/h ratio to crop from."""
    u0, u1, v0, v1 = 0.0, 1.0, 0.0, 1.0
    if crop:
        pa = w / float(h)
        if crop > pa:
            c = (1 - pa / crop) / 2
            u0, u1 = c, 1 - c
        else:
            c = (1 - crop / pa) / 2
            v0, v1 = c, 1 - c
    me = bpy.data.meshes.new(name)
    a, b = w / 2.0, h / 2.0
    me.from_pydata([(-a, 0, -b), (-a, 0, b), (a, 0, b), (a, 0, -b)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, c in enumerate(((u1, v0), (u1, v1), (u0, v1), (u0, v0))):
        uv.data[li].uv = c
    me.materials.append(material)
    ob = link(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    ob.visible_shadow = False
    return ob


_RATIO = {}


def ratio(path):
    """picture width / height, read from its own copy (a picture that plays as a sequence can report size 0)."""
    if path not in _RATIO:
        img = bpy.data.images.load(path, check_existing=False)
        _RATIO[path] = img.size[0] / float(img.size[1])
        bpy.data.images.remove(img)
    return _RATIO[path]


def screen(name, pos, w, h, tracks, yaw=0.0, strength=1.0, frame="#7df3f5", lines=0.12, edge=0.16, static=0.07):
    """A wall monitor: dark back, glowing thin frame, and one panel per track shown in its own time span."""
    ry = math.radians(yaw)
    n = (-math.sin(ry), math.cos(ry))

    def at(d):
        return (pos[0] + n[0] * d, pos[1] + n[1] * d, pos[2])
    back = quad(name + "_back", w + 0.5, h + 0.5, mat("wk_scrback", "#05070f", 0.3), at(0.0), yaw)
    fm = emit_mat("wk_frame_" + frame, frame, 1.0)
    fm["no_haze"] = True
    rx = (math.cos(ry), math.sin(ry))
    B = Batch(name + "_fr")
    for sx in (-1, 1):
        c = at(0.06)
        B.box((c[0] + rx[0] * sx * (w / 2 + edge / 2), c[1] + rx[1] * sx * (w / 2 + edge / 2), c[2]), (edge, 0.14, h + 2 * edge),
              fm, yaw=yaw)
    for sz in (-1, 1):
        c = at(0.06)
        B.box((c[0], c[1], c[2] + sz * (h / 2 + edge / 2)), (w, 0.14, edge), fm, yaw=yaw)
    B.build(shadows=False)
    obs = []
    tracks = sorted(tracks or [], key=lambda k: k[0])
    for i, k in enumerate(tracks):
        t0, t1 = max(0.0, float(k[0])), float(tracks[i + 1][0]) if i + 1 < len(tracks) else 999.0
        if not k[1] or k[1] == "off" or t1 <= t0:
            continue
        m, _, _, _ = picture_mat("%s_m%d" % (name, i), k[1], strength, t0, k[2] if len(k) > 2 else 0, lines, h)
        ob = quad("%s_p%d" % (name, i), w, h, m, at(0.08 + i * 0.004), yaw, ratio(k[1]))
        key_vis([ob], [(t0, t1)])
        obs.append(ob)
        if i and static:                              # a two-frame white-blue blink when the channel changes
            b = quad("%s_s%d" % (name, i), w, h, emit_mat("wk_blink", "#3f8fb0", 0.6), at(0.2), yaw)
            key_vis([b], [(t0, t0 + static)])
    return [back] + obs


# ------------------------------------------------------------------ glass worlds
def _sphere(name, r, material, seg=40):
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material)
    ob = link(bpy.data.objects.new(name, me))
    ob.visible_shadow = False
    return ob


def ring_mesh(name, r, thick, material, seg=64, flat=1.0):
    vs, fs = [], []
    k = 6
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(k):
            b = 2 * math.pi * j / k
            q = r + thick * math.cos(b)
            vs.append((q * math.cos(a), q * math.sin(a), thick * math.sin(b) * flat))
    for i in range(seg):
        for j in range(k):
            fs.append((i * k + j, i * k + (j + 1) % k, ((i + 1) % seg) * k + (j + 1) % k, ((i + 1) % seg) * k + j))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(material)
    ob = link(bpy.data.objects.new(name, me))
    ob.visible_shadow = False
    return ob


def _blended(m):
    m["no_haze"] = True
    try:
        m.surface_render_method = "BLENDED"
        m.use_backface_culling = True
        m.use_transparency_overlap = False
    except Exception:
        pass


def glass_mat(color, rim=1.3, body=0.06):
    """Clear in the middle, glowing toward the edge."""
    key = "wk_glass_%s_%.2f" % (color, rim)
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, em, tr, mx, lw = (N("ShaderNodeOutputMaterial"), N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"),
                           N("ShaderNodeMixShader"), N("ShaderNodeLayerWeight"))
    em.inputs["Color"].default_value = S.hexcol(color)
    em.inputs["Strength"].default_value = rim
    lw.inputs["Blend"].default_value = 0.5
    p = N("ShaderNodeMath")
    p.operation = "POWER"
    p.inputs[1].default_value = 3.2
    L(lw.outputs["Facing"], p.inputs[0])
    a = N("ShaderNodeMath")
    a.operation = "MULTIPLY_ADD"
    a.inputs[1].default_value = 0.95
    a.inputs[2].default_value = body
    a.use_clamp = True
    L(p.outputs[0], a.inputs[0])
    L(a.outputs[0], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs["Surface"])
    _blended(m)
    return m


def _world_mat(name, color, image, t0=0.0, start=0, strength=0.95):
    """The world inside: its picture fills the ball (seen from +y) and melts into the ball's colour at the edge."""
    m, nt, em, out = picture_mat(name, image, strength, t0, start)
    N, L = nt.nodes.new, nt.links.new
    tx = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    lw, mix = N("ShaderNodeLayerWeight"), N("ShaderNodeMix")
    lw.inputs["Blend"].default_value = 0.35
    mix.data_type = "RGBA"
    mix.inputs[7].default_value = S.hexcol(color)
    pw = N("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.6
    L(lw.outputs["Facing"], pw.inputs[0])
    L(pw.outputs[0], mix.inputs[0])
    L(tx.outputs["Color"], mix.inputs[6])
    L(mix.outputs[2], em.inputs["Color"])
    return m


def spotted_mat(name, c1, c2, scale=2.0, cut=0.55, emit=0.7, sharp=0.02, stretch=(1, 1, 1), c3=None):
    """Flat two-tone patches (planets, our world's land). c3 adds white-ish cloud streaks."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m["no_haze"] = True
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = N("ShaderNodeTexCoord")

    def patches(ca, cb_, sc, ct, st):
        mp, nz, rp, mix = N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeMix")
        mp.inputs["Scale"].default_value = st
        nz.inputs["Scale"].default_value = sc
        nz.inputs["Detail"].default_value = 1.0
        rp.color_ramp.elements[0].position = ct
        rp.color_ramp.elements[1].position = ct + sharp
        mix.data_type = "RGBA"
        L(tc.outputs["Object"], mp.inputs[0])
        L(mp.outputs[0], nz.inputs["Vector"])
        L(nz.outputs[0], rp.inputs[0])
        L(rp.outputs[0], mix.inputs[0])
        if isinstance(ca, str):
            mix.inputs[6].default_value = S.hexcol(ca)
        else:
            L(ca, mix.inputs[6])
        mix.inputs[7].default_value = S.hexcol(cb_)
        return mix.outputs[2]
    col = patches(c1, c2, scale, cut, stretch)
    if c3:
        col = patches(col, c3, scale * 1.7, 0.63, (1, 1, 3.5))
    L(col, bs.inputs["Base Color"])
    L(col, bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = emit
    bs.inputs["Roughness"].default_value = 0.7
    return m


def _project(me, r, ra):
    """lay the picture flat across the ball as seen from +y"""
    uv = me.uv_layers.new(name="uv") if not me.uv_layers else me.uv_layers[0]
    sx, sz = (1.0, ra) if ra < 1 else (1.0 / ra, 1.0)
    for l in me.loops:
        v = me.vertices[l.vertex_index].co
        uv.data[l.index].uv = (0.5 - sx * v.x / (2 * r), 0.5 + sz * v.z / (2 * r))


def globe(pos, r=2.0, color="#58e6e0", image=None, t0=0.0, start=0, kind="world", tilt=12.0, orbit=True, name=None):
    """-> the empty that carries the whole ball (key its scale / location to pop it in, grow it, move it)."""
    _N[0] += 1
    nm = name or "wk_globe%d" % _N[0]
    root = empty(nm, pos)
    if kind == "earth":
        e = _sphere(nm + "_earth", r * 0.94, spotted_mat("wk_earth", "#1f7fe0", "#6fe07a", 0.62 / max(r, 0.1) * 2, 0.56,
                                                         0.62, c3="#cfeaff"), 48)
        e.rotation_euler = (0.2, 0.1, 0.6)
        spin(e, 2, 14.0)
        inner = e
    elif image:
        inner = _sphere(nm + "_world", r * 0.95, _world_mat(nm + "_wm", color, image, t0, start))
        _project(inner.data, r * 0.95, ratio(image))
    else:
        inner = _sphere(nm + "_core", r * 0.95, spotted_mat("wk_core_" + color, color, color, 1.0, 0.5, 0.25))
    inner.parent = root
    g = _sphere(nm + "_glass", r, glass_mat(color))
    g.parent = root
    hl = _sphere(nm + "_shine", r * 0.13, emit_mat("wk_shine", "#ffffff", 1.2), 12)      # a highlight on the glass
    hl.location = (r * 0.46, r * 0.74, r * 0.5)
    hl.scale = (1.3, 0.2, 0.8)
    hl.parent = root
    if orbit:
        o = ring_mesh(nm + "_orbit", r * 1.12, r * 0.014, emit_mat("wk_orbit_" + color, color, 1.4))
        piv = empty(nm + "_piv")
        piv.rotation_euler = (math.radians(tilt), math.radians(tilt * 0.5), 0)
        piv.parent = root
        o.parent = piv
        dot = _sphere(nm + "_moon", r * 0.05, emit_mat("wk_dot", "#ffffff", 2.0), 10)
        dot.location = (r * 1.12, 0, 0)
        dot.parent = o
        spin(o, 2, 70.0)
    return root


def halo(pos, r, stops, yaw=0.0, name="wk_halo", strength=1.0):
    """A soft round glow facing +y. stops = [(0..1 radius, "#colour", alpha)]; the last one should have alpha 0."""
    key = "%s_%s" % (name, abs(hash(str(stops))) % 99999)
    m = bpy.data.materials.get(key)
    if m is None:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        N, L = nt.nodes.new, nt.links.new
        out, em, tr, mx = (N("ShaderNodeOutputMaterial"), N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"),
                           N("ShaderNodeMixShader"))
        tc, ln, rp = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeValToRGB")
        mp = N("ShaderNodeMapping")
        mp.inputs["Location"].default_value = (-1.0, -1.0, 0.0)
        mp.inputs["Scale"].default_value = (2.0, 2.0, 0.0)
        ln.operation = "LENGTH"
        L(tc.outputs["UV"], mp.inputs[0])
        L(mp.outputs[0], ln.inputs[0])
        L(ln.outputs["Value"], rp.inputs[0])
        cr = rp.color_ramp
        while len(cr.elements) > 1:
            cr.elements.remove(cr.elements[0])
        for i, (p, c, a) in enumerate(stops):
            e = cr.elements[0] if i == 0 else cr.elements.new(p)
            e.position = p
            e.color = S.hexcol(c)[:3] + (a,)
        em.inputs["Strength"].default_value = strength
        L(rp.outputs["Color"], em.inputs["Color"])
        L(rp.outputs["Alpha"], mx.inputs[0])
        L(tr.outputs[0], mx.inputs[1])
        L(em.outputs[0], mx.inputs[2])
        L(mx.outputs[0], out.inputs["Surface"])
        _blended(m)
        m.use_backface_culling = False
    return quad(name, 2 * r, 2 * r, m, pos, yaw)


def portal(pos, r=5.0, yaw=0.0, color="#b06bff", color2="#8ff5ee", name="wk_portal"):
    """A standing gateway. Someone walking through its plane disappears into the dark middle. pos = ring centre."""
    root = empty(name, pos)
    root.rotation_euler = (0, 0, math.radians(yaw))
    h = halo((0, -0.5, 0), r * 2.3, [(0.0, "#5a2bd0", 0.95), (0.44, "#7a3ff0", 0.95), (0.6, "#5a3be0", 0.75),
                                     (0.74, "#1f8f9f", 0.5), (1.0, "#06202c", 0.0)], strength=0.9)
    core = halo((0, -0.12, 0), r * 0.99, [(0.0, "#03020a", 1.0), (0.55, "#0c0620", 1.0), (0.86, "#5a2fae", 1.0),
                                          (0.97, "#e6a6ff", 1.0), (0.985, "#e6a6ff", 0.0), (1.0, "#e6a6ff", 0.0)], name="wk_core")
    h.parent = core.parent = root
    B = Batch(name + "_ring")
    ms = [emit_mat("wk_pr0", color2, 1.15), emit_mat("wk_pr1", "#d58bff", 1.15), emit_mat("wk_pr2", color, 1.15)]
    n = 30
    for k in range(n):
        a = 2 * math.pi * k / n
        m = ms[(k * 7 // 5) % 3]
        a1 = a + 2 * math.pi / n * 0.9
        r0, r1 = r * 0.93, r * (1.12 + 0.03 * (k % 2))
        P = [(r0 * math.cos(a), 0.25, r0 * math.sin(a)), (r1 * math.cos(a), 0.25, r1 * math.sin(a)),
             (r1 * math.cos(a1), 0.25, r1 * math.sin(a1)), (r0 * math.cos(a1), 0.25, r0 * math.sin(a1))]
        B.quad(P, m, thick=0.5)
    obs = B.build(shadows=False)
    sp = empty(name + "_spin")
    sp.parent = root
    for o in (obs if isinstance(obs, (list, tuple)) else [obs]):
        if o is not None:
            o.parent = sp
    spin(sp, 1, 16.0)
    out = ring_mesh(name + "_line", r * 1.24, 0.06, emit_mat("wk_pline", color, 2.0), 80)
    out.rotation_euler = (math.radians(90), 0, 0)
    out.parent = root
    return root


def planet(pos, r, mat_, ring=None, tilt=20.0):
    ob = _sphere("wk_planet", r, mat_, 24)
    ob.location = pos
    if ring:
        o = ring_mesh("wk_pring", r * 1.5, r * 0.035, ring, 40)
        o.rotation_euler = (math.radians(tilt), math.radians(tilt * 0.6), 0)
        o.parent = ob
    return ob


# ------------------------------------------------------------------ the watcher's mark
def eye_points(s=1.0, n=12):
    """Outline of the eye mark in (x, z): a pointed lens, width 2s, plus its pupil."""
    up = [(-s + 2 * s * i / n, 0.62 * s * math.sin(math.pi * i / n)) for i in range(n + 1)]
    lens = up + [(x, -z) for x, z in reversed(up[1:-1])]
    pup = [(0.27 * s * math.cos(2 * math.pi * i / 10), 0.27 * s * math.sin(2 * math.pi * i / 10)) for i in range(10)]
    return lens, pup


def eye(B, c, s, material, w=0.1, axis="y", yaw=0.0):
    """Draw the eye mark into a Batch. axis "y" = upright (facing +-y, turned by yaw), "z" = flat on the floor."""
    ry = math.radians(yaw)
    for loop in eye_points(s):
        for i in range(len(loop)):
            p, q = loop[i], loop[(i + 1) % len(loop)]
            if axis == "y":
                A = [(c[0] + x * math.cos(ry), c[1] + x * math.sin(ry), c[2] + z) for x, z in (p, q)]
            else:
                A = [(c[0] + x, c[1] + z, c[2]) for x, z in (p, q)]
            B.beam(A[0], A[1], w, material)


def glow_parts():
    """Light up avatar parts after the actors exist (sets are built first): accessories with id "glow...", and the
    faces of GLOW_FACES avatars (drawn eyes shine in the dark)."""
    done = []

    def fn(scn, *_):
        if done:
            return
        done.append(1)
        for m in bpy.data.materials:
            if not m.use_nodes:
                continue
            bs = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bs is None:
                continue
            if "_acc_glow" in m.name:
                bs.inputs["Emission Color"].default_value = bs.inputs["Base Color"].default_value
                bs.inputs["Emission Strength"].default_value = 1.3
                m["no_haze"] = True
            elif m.name.endswith("_head"):
                tx = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
                if tx is not None and any(g in (tx.image.filepath if tx.image else "") for g in GLOW_FACES):
                    L = m.node_tree.links.new
                    k = m.node_tree.nodes.new("ShaderNodeMath")
                    k.operation = "MULTIPLY"
                    k.inputs[1].default_value = 2.4
                    L(tx.outputs["Alpha"], k.inputs[0])
                    L(tx.outputs["Color"], bs.inputs["Emission Color"])
                    L(k.outputs[0], bs.inputs["Emission Strength"])
    bpy.app.handlers.frame_change_pre.append(fn)
