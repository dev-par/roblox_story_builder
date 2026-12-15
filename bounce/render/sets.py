"""Sets, looks, props and effects for the bounce renderer (Blender side).

Looks (LOOKS, chosen per set in SET_LOOK, overridable from bake.json "look" or --look):
    day       Roblox Future daylight: warm sun (2 deg penumbra), blue-violet ambient, bloom 0.3, sat 1.1x,
              pale-cyan distance haze from 60 studs, light DOF on mediums/close-ups.
    night     moonlit baseplate: same strong key (the floor stays lime), dark navy ambient, bloom 0.6,
              sat 1.5x + contrast, dark blue haze, heavy DOF.
    interior  pastel high key: +0.7 EV, soft key, sat 0.85, warm-pink lift, bloom on highlights.
Sets
    baseplate        Roblox 2022 baseplate (lime, inset rounded squares) under a cloud sky, voxel pines,
                     stepped grey/lavender pillars, pastel blocks far away.
    baseplate_night  the Forsaken-slap look: same floor, navy sky with grey 4-point stars, lavender stepped
                     pillars, dark voxel pines, a few neon glows.
    driveway         suburban: brick house with a white garage door, concrete driveway, lawn, mulch + bushes,
                     road with double yellow, houses across the street and far rows, low-poly pines, clouds.
Props: dict(kind="box", pos=(x,y,z_bottom), size=(sx,sy,sz), color="#rrggbb", yaw=deg)
Effects (keyed per frame at build time, see build_effects):
    dust     t, pos, n=7, size=0.55, spread=2.0, dur=0.45
    sparkle  t, pos, size=0.8, hold=3 (frames), n=1, area=0 (studs), every=4.5 (frames between stars)
    impact   t, pos, radius=1.6, n=7, style="burst" (radial strokes facing camera) | "ground" (arcs on floor), frames=2
    flash    handled in tools/post.py (t, color="#ffffff", half=3 frames, peak=1.0)
  power / magic (any "color", optional "light" = watts of coloured light; full arguments in each fx_ function):
    streaks  glowing bars rain down around pos (area, n, height, dur, length, speed)
    ring     spinning spiral ring spreads on the ground and fades (radius, dur, arms, turns, spin)
    arcs     jagged electric bolts crackle around pos, new every 2 frames (radius, n, dur, jag, ground)
    bubble   see-through glowing sphere swells, pulses, pops into sparks (radius, grow, dur, pop)
    sparks   glowing bits burst out, fall and fade (n, speed, dur, size, up)
    soundwave  rings burst out of pos facing the camera, one after another (a shout, a loud meow, an alarm):
             radius=6, n=4, gap=0.12 s, dur=0.8, width=0.08 (fraction of the radius), color="#ffffff"
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# ------------------------------------------------------------------ looks

LOOKS = {
    "day": dict(
        exposure=0.0, sat=1.1, contrast=0.04, lift=(0.0, 0.0, 0.0),
        bloom=0.3, bloom_threshold=0.9, bloom_size=0.55,
        haze=dict(color="#cfe6f4", start=60.0, scale=160.0, max=0.72),
        dof=((18.0, 0.0), (10.0, 3.0), (5.5, 6.0)),           # (framed height studs, background blur px @540)
        sun=dict(energy=2.75, elev=52.0, az=-38.0, color="#fff1dc", angle=2.0),
        ambient=dict(color="#a7aef0", strength=0.62),
    ),
    "night": dict(
        # measured on slap f10/f45: floor (88,196,72) = the plain baseplate colour fully lit, sky (3,12,22),
        # pillars (92,87,140), far pines (15,32,39) = sunk into a dark teal haze. The "1.4-1.6x saturation" is
        # saturated albedos against near-black, not a heavy grade: keep the grade mild.
        exposure=0.0, sat=1.12, contrast=0.1, lift=(0.0, 0.0, 0.0),
        bloom=0.6, bloom_threshold=0.9, bloom_size=0.6,
        haze=dict(color="#0f2029", start=30.0, scale=50.0, max=0.85),
        dof=((18.0, 1.5), (10.0, 6.5), (5.5, 10.0)),
        sun=dict(energy=4.5, elev=50.0, az=35.0, color="#eef0ff", angle=2.0),
        ambient=dict(color="#565cb0", strength=0.36),
    ),
    "interior": dict(
        exposure=0.7, sat=0.85, contrast=-0.06, lift=(0.035, 0.012, 0.02),
        bloom=0.4, bloom_threshold=0.85, bloom_size=0.5,
        haze=None,
        dof=((16.0, 0.0), (10.0, 2.0), (5.5, 4.0)),
        sun=dict(energy=1.8, elev=60.0, az=-20.0, color="#fff4ec", angle=6.0),
        ambient=dict(color="#f2e4ec", strength=0.9),
    ),
}
LOOKS["hall"] = dict(          # school interiors: bright even fluorescent key, clean whites, colour from the props
    exposure=0.05, sat=1.05, contrast=0.04, lift=(0.0, 0.0, 0.0),
    bloom=0.35, bloom_threshold=0.92, bloom_size=0.5, haze=None,
    dof=((16.0, 0.0), (10.0, 2.5), (5.5, 5.0)),
    sun=dict(energy=0.0, elev=70.0, az=-30.0, color="#fff6ea", angle=8.0, shadow=False),
    ambient=dict(color="#eef0ff", strength=0.55), lights=1.0)
LOOKS["hall_night"] = dict(    # same rooms after hours: lights off, moonlight through the windows, exit signs
    exposure=0.0, sat=1.1, contrast=0.08, lift=(0.0, 0.0, 0.0),
    bloom=0.6, bloom_threshold=0.85, bloom_size=0.6, haze=None,
    dof=((16.0, 1.5), (10.0, 5.0), (5.5, 8.0)),
    sun=dict(energy=0.0, elev=40.0, az=40.0, color="#9fb4ff", angle=4.0, shadow=False),
    ambient=dict(color="#5a6cc0", strength=0.9), lights=0.4, night=True)
LOOKS["dark_home"] = dict(     # a house at night: one warm lamp, cold light through the door glass and window, deep shadows
    # 2026-12-08: ambient was a strong navy (#4a5a9c) that soaked every shadow (HSV sat ~200 vs the references' ~95);
    # now a cool blue-grey, a touch brighter, with the saturation pulled under 1.
    exposure=0.45, sat=0.85, contrast=0.1, lift=(0.0, 0.003, 0.008),
    bloom=0.75, bloom_threshold=0.8, bloom_size=0.65, haze=None,
    dof=((16.0, 1.5), (10.0, 5.0), (5.5, 9.0)),
    sun=dict(energy=0.0, elev=40.0, az=40.0, color="#9fb4ff", angle=4.0, shadow=False),
    ambient=dict(color="#5d6680", strength=0.85), lights=1.0, night=True)
LOOKS["room"] = dict(          # bedroom: warm lamp + window daylight
    exposure=0.3, sat=1.05, contrast=0.04, lift=(0.01, 0.0, 0.0),
    bloom=0.4, bloom_threshold=0.9, bloom_size=0.5, haze=None,
    dof=((16.0, 0.0), (10.0, 3.0), (5.5, 5.5)),
    sun=dict(energy=0.0, elev=40.0, az=-30.0, color="#fff1dc", angle=4.0, shadow=False),
    ambient=dict(color="#f6ecf0", strength=0.6), lights=1.0)
LOOKS["room_night"] = dict(    # a bedroom at night: cool blue moonlight through the window, soft fill, warm small lamps
    exposure=0.25, sat=1.0, contrast=0.06, lift=(0.0, 0.004, 0.012),
    bloom=0.6, bloom_threshold=0.85, bloom_size=0.6, haze=None,
    dof=((16.0, 0.0), (10.0, 3.0), (5.5, 5.5)),
    sun=dict(energy=0.0, elev=40.0, az=-30.0, color="#b9c8ff", angle=4.0, shadow=False),
    ambient=dict(color="#7d8fb8", strength=0.55), lights=1.0, night=True)
LOOKS["dream"] = dict(         # memories / dreams at night: everything washed in soft purple-pink, glowy
    exposure=0.45, sat=1.15, contrast=0.02, lift=(0.012, 0.0, 0.03),
    bloom=0.9, bloom_threshold=0.7, bloom_size=0.75, haze=None,
    dof=((16.0, 0.0), (10.0, 3.0), (5.5, 5.5)),
    sun=dict(energy=0.6, elev=45.0, az=-30.0, color="#d9c2ff", angle=6.0, shadow=False),
    ambient=dict(color="#a68ae6", strength=0.85), lights=1.0, night=True)
LOOKS["twilight"] = dict(      # blue hour just after sunset: deep blue sky, cool soft light, warm street lamps on
    exposure=0.35, sat=1.05, contrast=0.05, lift=(0.0, 0.004, 0.016),
    bloom=0.6, bloom_threshold=0.85, bloom_size=0.6, haze=None,
    night_sky=[(0.0, "#6d8fd6"), (0.08, "#3f5fae"), (0.3, "#1d3170"), (1.0, "#0b1538")],
    dof=((18.0, 0.5), (10.0, 4.0), (5.5, 7.0)),
    sun=dict(energy=1.2, elev=35.0, az=-30.0, color="#b6c6ff", angle=4.0),
    ambient=dict(color="#6f83c4", strength=0.75), lights=1.0, night=True)
LOOKS["dusk"] = dict(          # sunset: orange-pink sky, low warm sun, long shadows (the maze gates closing)
    exposure=0.05, sat=1.15, contrast=0.06, lift=(0.01, 0.0, 0.0),
    bloom=0.45, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#f2a37a", start=50.0, scale=140.0, max=0.7),
    dof=((18.0, 0.0), (10.0, 3.0), (5.5, 6.0)),
    sun=dict(energy=3.2, elev=14.0, az=-70.0, color="#ffb070", angle=2.5),
    ambient=dict(color="#b48ad8", strength=0.55),
    sky=[(0.0, "#ffcf8a"), (0.05, "#ff9a62"), (0.2, "#e2607a"), (0.55, "#6a4aa8"), (1.0, "#2d2a6e")],
    clouds=[(0.5, "#d9879a"), (0.75, "#ffd2a8")])
LOOKS["city_night"] = dict(    # outdoors at night in a city (streets, rail yards, rooftops, parking lots): dim blue moonlight,
    # dark blue-grey shadows, the set's own lamps make warm pools; lit windows and signs carry the background
    exposure=0.2, sat=0.95, contrast=0.1, lift=(0.0, 0.004, 0.012),
    bloom=0.7, bloom_threshold=0.8, bloom_size=0.65,
    haze=dict(color="#141d2e", start=60.0, scale=120.0, max=0.6),
    dof=((18.0, 1.5), (10.0, 6.0), (5.5, 9.0)),
    sun=dict(energy=0.9, elev=48.0, az=35.0, color="#b9c8ff", angle=2.0),
    ambient=dict(color="#4f5a78", strength=0.45), lights=1.0, night=True)
LOOKS["sepia"] = dict(         # an old memory in daylight: washed-out brown-gold film, soft dusty haze (2026-12)
    exposure=0.25, sat=0.3, contrast=0.02, lift=(0.04, 0.022, 0.0),
    bloom=0.5, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#c8b08a", start=30.0, scale=110.0, max=0.8),
    dof=((18.0, 0.5), (10.0, 3.5), (5.5, 6.0)),
    sun=dict(energy=2.2, elev=40.0, az=-38.0, color="#ffe2b0", angle=3.0),
    ambient=dict(color="#d8c2a0", strength=0.7),
    sky=[(0.0, "#e8d6b0"), (0.4, "#d4bd94"), (1.0, "#b49d78")])
LOOKS["aerial"] = dict(LOOKS["day"], haze=None,
                       dof=((18.0, 0.0), (10.0, 0.0), (5.5, 0.0)))     # high aerials: no haze wash, no blur
# Every look starts from these (2026-12-08, from the reference-video teardown: the references never clip to white and
# sit at calm saturation, and their close-ups always have a lit face). "view": "Standard" + "face_fill": 0 in a look
# (or a plan's "look" override) gives the old Standard-transform render back.
LOOK_DEFAULTS = dict(view="AgX", view_look="AgX - Medium High Contrast", face_fill=150.0)
SET_LOOK = {"baseplate": "day", "baseplate_night": "night", "driveway": "day", "interior": "interior",
            "school_hall": "hall", "school_hall_night": "hall_night", "cafeteria": "hall", "bedroom": "room",
            "park": "day", "school_front": "day"}


def look_for(set_name, override=None):
    """Look dict for a set; override: a look name or a dict of keys to replace (from bake.json "look")."""
    base = SET_LOOK.get(set_name, "night" if str(set_name).endswith("night") else "day")
    jp = os.path.join(HERE, "setlib", str(set_name) + ".json")          # saved sets declare their look
    if set_name not in SET_LOOK and os.path.exists(jp):
        import json
        base = json.load(open(jp, encoding="utf8")).get("look", base)
    if isinstance(override, str):
        base, override = override, None
    elif isinstance(override, dict) and override.get("base"):      # {"base": "day", "clock": "7:01"}: a look + set options
        override = dict(override)
        base = override.pop("base")
    lk = dict(LOOK_DEFAULTS)
    lk.update({k: (dict(v) if isinstance(v, dict) else v) for k, v in LOOKS[base].items()})
    lk["name"] = base
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(lk.get(k), dict):
            lk[k].update(v)
        else:
            lk[k] = v
    return lk


# ------------------------------------------------------------------ basics


def hexcol(h, a=1.0):
    if not isinstance(h, str):
        return tuple(h) if len(h) == 4 else (h[0], h[1], h[2], a)
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c]
    return (c[0], c[1], c[2], a)


def mat(name, color, rough=0.6, emit=0.0, spec=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexcol(color)
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = spec
    except KeyError:
        pass
    if emit:
        b.inputs["Emission Color"].default_value = hexcol(color)
        b.inputs["Emission Strength"].default_value = emit
    return m


def emit_mat(name, color, strength=1.0, alpha=1.0):
    """Pure emission (effects, glows, stars): no shading, no haze, optional alpha."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexcol(color)
    em.inputs["Strength"].default_value = strength
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    m["no_haze"] = True
    return m


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def box(name, loc, size, material, yaw=0.0, bevel=0.06):
    me = bpy.data.meshes.new(name)
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f)
    me.materials.append(material)
    ob = _link(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    if bevel:
        md = ob.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
    return ob


class Batch:
    """Many boxes / prisms merged into one mesh per material (hundreds of set pieces at the cost of a few objects)."""

    def __init__(self, name):
        self.name = name
        self.parts = {}     # material -> (verts, faces)

    def box(self, center, size, material, yaw=0.0):
        cx, cy, cz = center
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        vs, fs = self.parts.setdefault(material, ([], []))
        o = len(vs)
        for (x, y, z) in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
                          (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
            vs.append((cx + x * c - y * s, cy + x * s + y * c, cz + z))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fs.append(tuple(o + i for i in f))

    def cone(self, center, r0, r1, h, material, sides=7, rot=0.0):
        """Frustum (r1=0: cone) standing on center (bottom centre)."""
        cx, cy, cz = center
        vs, fs = self.parts.setdefault(material, ([], []))
        o = len(vs)
        for k in range(sides):
            a = rot + 2 * math.pi * k / sides
            vs.append((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cz))
        top = []
        if r1 > 1e-4:
            for k in range(sides):
                a = rot + 2 * math.pi * k / sides
                vs.append((cx + r1 * math.cos(a), cy + r1 * math.sin(a), cz + h))
            for k in range(sides):
                k2 = (k + 1) % sides
                fs.append((o + k, o + k2, o + sides + k2, o + sides + k))
            fs.append(tuple(o + sides + k for k in range(sides)))
        else:
            vs.append((cx, cy, cz + h))
            for k in range(sides):
                fs.append((o + k, o + (k + 1) % sides, o + sides))
        fs.append(tuple(o + k for k in reversed(range(sides))))

    def quad(self, pts, material, thick=0.0):
        """A flat face through 4 corner points (any slope: roofs, ramps, sloped ceilings). thick > 0 makes it a slab
        that thick, pushed back along the face's normal."""
        vs, fs = self.parts.setdefault(material, ([], []))
        o = len(vs)
        vs.extend(tuple(p) for p in pts)
        fs.append((o, o + 1, o + 2, o + 3))
        if thick > 0:
            ax, ay, az = (pts[1][i] - pts[0][i] for i in range(3))
            bx, by, bz = (pts[3][i] - pts[0][i] for i in range(3))
            nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            n = (-nx / ln * thick, -ny / ln * thick, -nz / ln * thick)
            vs.extend(tuple(p[i] + n[i] for i in range(3)) for p in pts)
            fs.append((o + 7, o + 6, o + 5, o + 4))
            for k in range(4):
                k2 = (k + 1) % 4
                fs.append((o + k2, o + k, o + 4 + k, o + 4 + k2))

    def beam(self, p0, p1, w, material, w1=None):
        """A square-section bar from p0 to p1 (any slope: branches, sloped railings, rafters). w = its width at p0,
        w1 = its width at p1 (default w: a taper makes a branch)."""
        w1 = w if w1 is None else w1
        d = [p1[i] - p0[i] for i in range(3)]
        ln = math.sqrt(sum(c * c for c in d)) or 1.0
        d = [c / ln for c in d]
        ref = (0.0, 0.0, 1.0) if abs(d[2]) < 0.95 else (1.0, 0.0, 0.0)
        u = (d[1] * ref[2] - d[2] * ref[1], d[2] * ref[0] - d[0] * ref[2], d[0] * ref[1] - d[1] * ref[0])
        un = math.sqrt(sum(c * c for c in u)) or 1.0
        u = [c / un for c in u]
        v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        vs, fs = self.parts.setdefault(material, ([], []))
        o = len(vs)
        for (p, ww) in ((p0, w), (p1, w1)):
            for (su, sv) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                vs.append(tuple(p[i] + (su * u[i] + sv * v[i]) * ww / 2 for i in range(3)))
        for f_ in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fs.append(tuple(o + i for i in f_))

    def blob(self, center, r, material, rng=None, jitter=0.12, squash=1.0):
        """A lumpy ball (subdivided icosahedron, verts pushed in and out): leaf clumps, bushes, rocks, clouds."""
        cx, cy, cz = center
        t = (1 + 5 ** 0.5) / 2
        v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
             (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
        f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
             (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
             (8, 6, 7), (9, 8, 1)]
        mid = {}

        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                mid[k] = len(v)
                v.append(tuple((p + q) / 2 for p, q in zip(v[a], v[b])))
            return mid[k]
        f2 = []
        for (a, b, c) in f:
            ab, bc, ca = m(a, b), m(b, c), m(c, a)
            f2 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        vs, fs = self.parts.setdefault(material, ([], []))
        o = len(vs)
        for p in v:
            n = math.sqrt(sum(q * q for q in p))
            k = r * (1 + (rng.uniform(-jitter, jitter) if rng else 0.0)) / n
            vs.append((cx + p[0] * k, cy + p[1] * k, cz + p[2] * k * squash))
        for tri in f2:
            fs.append(tuple(o + i for i in tri))

    def build(self, shadows=True):
        obs = []
        for m, (vs, fs) in self.parts.items():
            me = bpy.data.meshes.new(self.name)
            me.from_pydata(vs, [], fs)
            me.materials.append(m)
            me.update()
            ob = _link(bpy.data.objects.new(self.name, me))
            if not shadows:
                ob.visible_shadow = False
            obs.append(ob)
        return obs


def city_skyline(rng, night, n=110, r=(150, 280), tall_side=-1, name="city"):
    """Towers in a ring round the set, each with a grid of windows on the face toward the origin: a city skyline for
    any outdoor set (lit windows at night). tall_side -1: the tallest towers stand toward -y (behind the actors,
    in the shot); +1 toward +y; 0 all round."""
    B = Batch(name)
    tones = (("#262f40", "#222a38", "#2c3446") if night else ("#7f8c9e", "#9aa3ad", "#a79f92", "#6f7d90"))
    glasses = [mat(name + "_glass%d" % i, c, 0.5) for i, c in enumerate(tones)]
    if night:
        lit, dim = emit_mat(name + "_win", "#ffe2a8", 1.6), emit_mat(name + "_win2", "#9ec5ff", 1.1)
    else:                                                # daytime: glass that reflects the sky
        lit, dim = mat(name + "_win", "#5f7896", 0.15, spec=0.8), mat(name + "_win2", "#7a93b0", 0.15, spec=0.8)
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.02, 0.02)
        tall = tall_side == 0 or math.sin(a) * tall_side > 0.3
        rr = rng.uniform(r[0] + 20, r[1]) if tall else rng.uniform(*r)
        x, y = math.cos(a) * rr, math.sin(a) * rr
        w, d = rng.uniform(12, 24), rng.uniform(12, 24)
        h = rng.uniform(40, 140) if tall else rng.uniform(18, 70)
        yaw = math.degrees(a) + 90                       # local +y faces the origin
        B.box((x, y, h / 2), (w, d, h), rng.choice(glasses), yaw=yaw)
        fx, fy = -math.cos(a), -math.sin(a)
        cx, cy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        rows, cols = int(h / 4.5), max(2, int(w / 3.2))
        for row in range(rows):
            for c in range(cols):
                if rng.random() < 0.72:
                    continue
                u = -w / 2 + (c + 0.5) * w / cols
                B.box((x + fx * (d / 2 + 0.15) + cx * u, y + fy * (d / 2 + 0.15) + cy * u, 3.0 + row * 4.5),
                      (w / cols * 0.55, 0.2, 2.0), lit if rng.random() < 0.7 else dim, yaw=yaw)
    return B.build(shadows=False)


def city_lights_below(rng, z=-90.0, r=(30, 420), n=900, name="citybelow", glow=6.0, cell=24.0):
    """A night city seen from high up (rooftops, aerials, flying): a street grid of blue-grey blocks whose walls
    are banded with lit windows, glowing roads between them and lights on the roofs, spread over a wide disc
    whose ground is at z (below the set). Taller towers near the middle. Leaves a clear hole of radius r[0] under
    the set. n caps the number of blocks."""
    B = Batch(name)
    walls = [mat(name + "_blk%d" % i, c, 0.75) for i, c in enumerate(("#34446e", "#3b4b78", "#2c3a60", "#46557f"))]
    lw, lc = emit_mat(name + "_w", "#e9f1ff", glow), emit_mat(name + "_c", "#ffd9a0", glow * 0.8)
    road = emit_mat(name + "_road", "#ffc978", glow * 0.45)
    B.box((0, 0, z - 1.0), (r[1] * 2.4, r[1] * 2.4, 2.0), mat(name + "_ground", "#141c33", 0.9))
    k_max = int(r[1] // cell) + 1
    count = 0
    for gx in range(-k_max, k_max + 1):
        for gy in range(-k_max, k_max + 1):
            x, y = gx * cell, gy * cell
            rr = math.hypot(x, y)
            if rr < r[0] or rr > r[1] or count >= max(n, 1200):
                continue
            count += 1
            w, d = rng.uniform(cell * 0.45, cell * 0.72), rng.uniform(cell * 0.45, cell * 0.72)
            h = rng.uniform(5, 26) * (1.9 if rr < 140 else 1.25 if rr < 260 else 1.0)
            B.box((x, y, z + h / 2), (w, d, h), rng.choice(walls))
            lit = rng.random() < 0.85                              # most buildings have their lights on
            for fz in range(3, int(h) - 1, 4):                     # a band of windows every floor on all 4 sides
                if not lit or rng.random() < 0.25:
                    continue
                m = lw if rng.random() < 0.6 else lc
                for (ox, oy, sx, sy) in ((0, d / 2, w * 0.84, 0.2), (0, -d / 2, w * 0.84, 0.2),
                                         (w / 2, 0, 0.2, d * 0.84), (-w / 2, 0, 0.2, d * 0.84)):
                    B.box((x + ox, y + oy, z + fz), (sx, sy, 1.0), m)
            for k in range(rng.randint(1, 4)):                     # roof lights
                B.box((x + rng.uniform(-w / 3, w / 3), y + rng.uniform(-d / 3, d / 3), z + h + 0.2),
                      (1.2, 1.2, 0.4), lw if rng.random() < 0.6 else lc)
    for g in range(-k_max, k_max + 1):                             # glowing roads along every grid line
        u = (g + 0.5) * cell
        half = math.sqrt(max(0.0, r[1] ** 2 - u ** 2))
        if half < 1:
            continue
        B.box((u, 0, z + 0.15), (1.1, half * 2, 0.3), road)
        B.box((0, u, z + 0.15), (half * 2, 1.1, 0.3), road)
    return B.build(shadows=False)


def backdrop(axis_pos, side="x", night=True, span=700.0, name="backdrop", rng=None, hills=True, glow=2.4):
    """A painted sky wall far outside a window: a bright band at the horizon fading up to deep blue (night) or pale
    blue (day), with soft blue hills along the bottom. Put it beyond the skyline ring (city_skyline r up to 280):
    side "x" = a wall at x = axis_pos facing the origin, "y" = at y = axis_pos. Rooms need it because the real sky
    seen through a small window reads black at night."""
    cols = (("#5d7fc0", 0.0, 25.0), ("#3f62a8", 25.0, 60.0), ("#2a4683", 60.0, 110.0), ("#1b2d5c", 110.0, 260.0)) \
        if night else (("#d8ecff", 0.0, 30.0), ("#a9d2ff", 30.0, 90.0), ("#7fbaf5", 90.0, 260.0))
    B = Batch(name)
    sgn = -1 if axis_pos > 0 else 1
    for (c, z0, z1) in cols:
        m = emit_mat(name + c, c, glow * (1.0 if night else 1.4))
        if side == "x":
            B.box((axis_pos, 0, (z0 + z1) / 2), (2.0, span, z1 - z0), m)
        else:
            B.box((0, axis_pos, (z0 + z1) / 2), (span, 2.0, z1 - z0), m)
    if hills:
        r = rng or random.Random(5)
        hm = emit_mat(name + "_hills", "#33508f" if night else "#8fb2d8", glow * 0.8)
        for k in range(14):
            u = -span / 2 + span * k / 13 + r.uniform(-8, 8)
            c = (axis_pos + sgn * 4, u, 0) if side == "x" else (u, axis_pos + sgn * 4, 0)
            B.blob(c, r.uniform(18, 34), hm, r, jitter=0.08, squash=0.45)
    return B.build(shadows=False)


def leafy_tree(B, x, y, s, rng, leaves, trunk):
    """A full, round-topped leafy tree (oak / park tree): a trunk with two branches and a canopy of 9-13 lumpy leaf
    clumps in mixed greens. s=1 is about 12 studs tall. leaves: a list of leaf materials (2-3 greens)."""
    B.cone((x, y, 0), 0.75 * s, 0.5 * s, 6.5 * s, trunk, 7)
    for side in (-1, 1):
        B.box((x + side * 1.0 * s, y, 5.8 * s), (2.6 * s, 0.6 * s, 0.6 * s), trunk, yaw=rng.uniform(-30, 30))
    n = rng.randint(9, 13)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
        rr = rng.uniform(1.6, 3.4) * s
        z = rng.uniform(7.0, 10.5) * s
        B.blob((x + math.cos(a) * rr, y + math.sin(a) * rr, z), rng.uniform(2.0, 2.9) * s, rng.choice(leaves), rng, squash=0.85)
    B.blob((x, y, 10.5 * s), 3.0 * s, rng.choice(leaves), rng, squash=0.85)


def park_bench(B, x, y, yaw, wood, iron, length=6.0):
    """A park bench (slatted wooden seat and back on black iron ends), facing +y at yaw 0. Seat top at z 1.6,
    the height people sit at."""
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def put(lx, ly, z, size, m):
        B.box((x + lx * c - ly * s_, y + lx * s_ + ly * c, z), size, m, yaw=yaw)

    for k in range(3):                                            # seat slats
        put(0, 0.45 - k * 0.45, 1.5, (length, 0.38, 0.18), wood)
    for k in range(3):                                            # back slats, leaning back a little
        put(0, -0.75 - k * 0.04, 2.2 + k * 0.5, (length, 0.14, 0.36), wood)
    for sx in (-1, 1):
        ex = sx * (length / 2 - 0.35)
        put(ex, 0.35, 0.75, (0.22, 0.22, 1.5), iron)              # front leg
        put(ex, -0.7, 1.6, (0.22, 0.22, 3.2), iron)               # back leg up into the back rest
        put(ex, -0.1, 2.25, (0.2, 1.2, 0.18), iron)               # arm rest
        put(ex, -0.15, 1.38, (0.2, 1.3, 0.14), iron)              # seat bearer


def tower_block(x, y, w=14.0, d=14.0, h=90.0, yaw=0.0, night=False, color="#a9b1bb", name="tower"):
    """One tall concrete tower (an office block, a tall landmark looming over a park or a street). A grey slab
    with pale columns at the corners, rows of dark windows on all four faces (lit at night), and a roof crown.
    Stands on (x, y); yaw turns it."""
    B = Batch(name)
    wall = mat(name + "_wall", color, 0.8)
    trim = mat(name + "_trim", "#d5dae0", 0.7)
    win = emit_mat(name + "_win", "#ffe2a8", 1.4) if night else mat(name + "_win", "#4d5d72", 0.2, spec=0.7)
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def put(lx, ly, z, size, m):
        B.box((x + lx * c - ly * s_, y + lx * s_ + ly * c, z), size, m, yaw=yaw)

    put(0, 0, h / 2, (w, d, h), wall)
    for sx in (-1, 1):
        for sy in (-1, 1):
            put(sx * (w / 2 - 0.4), sy * (d / 2 - 0.4), h / 2, (1.2, 1.2, h + 0.4), trim)      # corner columns
    put(0, 0, h + 1.2, (w * 0.7, d * 0.7, 2.4), trim)                                          # roof crown
    put(0, 0, h + 4.0, (0.4, 0.4, 6.0), trim)                                                  # mast
    rows = int((h - 6) / 3.6)
    for face, (fw, n_x, n_y) in enumerate(((w, 0, 1), (w, 0, -1), (d, 1, 0), (d, -1, 0))):
        cols = max(2, int(fw / 2.6))
        for r in range(rows):
            z = 5.0 + r * 3.6
            for k in range(cols):
                u = -fw / 2 + 1.6 + (k + 0.5) * (fw - 3.2) / cols
                if night and (hash((face, r, k, name)) % 10) < 6:
                    continue
                if n_y:
                    put(u, n_y * (d / 2 + 0.06), z, (0.8, 0.12, 2.2), win)
                else:
                    put(n_x * (w / 2 + 0.06), u, z, (0.12, 0.8, 2.2), win)
    return B.build()


# ------------------------------------------------------------------ village pieces (2026-12: cobble_lane, night_meadow)

def cobble_mat(name="cobbles", colors=("#8b8f96", "#a3a7a0", "#7d8a8f", "#98a38a", "#b2a894", "#8a93a8", "#a99c8a"),
               mortar="#5d5a55", scale=0.9, bump=0.9, rough=0.8):
    """Rounded cobblestones in mixed muted colours (one random colour per stone), dark gaps between them and a domed
    bump. scale = stones per stud (0.9 = stones about 1.1 studs across). For a flat ground plane (Object coords)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale * 1.15, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    v1 = nt.nodes.new("ShaderNodeTexVoronoi")
    v1.voronoi_dimensions = "2D"
    v1.inputs["Randomness"].default_value = 0.75
    nt.links.new(mp.outputs["Vector"], v1.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(v1.outputs["Color"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, hexcol(colors[0])
    els[1].position, els[1].color = 1.0 / len(colors), hexcol(colors[1 % len(colors)])
    for i, c in enumerate(colors[2:], start=2):
        e = els.new(i / len(colors))
        e.color = hexcol(c)
    nt.links.new(sep.outputs[0], ramp.inputs[0])
    v2 = nt.nodes.new("ShaderNodeTexVoronoi")
    v2.voronoi_dimensions = "2D"
    v2.feature = "DISTANCE_TO_EDGE"
    v2.inputs["Randomness"].default_value = 0.75
    nt.links.new(mp.outputs["Vector"], v2.inputs["Vector"])
    edge = nt.nodes.new("ShaderNodeMapRange")                   # 0 in the gap -> 1 on the stone's crown
    edge.inputs["From Min"].default_value = 0.04
    edge.inputs["From Max"].default_value = 0.32
    nt.links.new(v2.outputs["Distance"], edge.inputs["Value"])
    dome = nt.nodes.new("ShaderNodeMath")                       # round the profile: sqrt
    dome.operation = "SQRT"
    nt.links.new(edge.outputs["Result"], dome.inputs[0])
    gap = nt.nodes.new("ShaderNodeMapRange")
    gap.inputs["From Min"].default_value = 0.03
    gap.inputs["From Max"].default_value = 0.07
    nt.links.new(v2.outputs["Distance"], gap.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(gap.outputs["Result"], mix.inputs[0])
    mix.inputs[6].default_value = hexcol(mortar)
    nt.links.new(ramp.outputs[0], mix.inputs[7])
    nz = nt.nodes.new("ShaderNodeTexNoise")                     # a little grime so stones aren't flat colour
    nz.inputs["Scale"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 0.25
    nt.links.new(mix.outputs[2], mul.inputs[6])
    nt.links.new(nz.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.25
    nt.links.new(dome.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def lit_look(lk):
    """True when a set's windows and lamps should glow (dusk, twilight and every night look)."""
    return bool(lk.get("night")) or lk.get("name") in ("dusk", "twilight", "night", "city_night")


def cottage(B, x, y, yaw, w, d, h, rng, wall, roof, trim, glass, door, shutters=None, flowers=None,
            floors=2, chimney=False, lantern=None, roof_h=None, door_at=0.0):
    """A storybook village house (stone/plaster walls, pitched roof, arched door, shuttered windows with flower
    boxes). (x, y) = the middle of its FRONT wall at street level; the front faces yaw (0 = toward +y, like props).
    w x d x h = width, depth, wall height. Sized for cats: door 5 x 10, windows 4 x 5, storeys h/floors.
    wall/roof/trim/glass/door: materials (glass: emit it at night); shutters/flowers: lists of materials;
    lantern: an emit material for a wall lamp beside the door; door_at: door offset along the front (-0.5..0.5 of w).
    Returns the roof ridge height."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def W(lx, ly, lz):                                          # local (x along the front, y out of it) -> world
        return (x + lx * c - ly * s, y + lx * s + ly * c, lz)

    def bx(lx, ly, lz, sx, sy, sz, m):
        B.box(W(lx, ly, lz), (sx, sy, sz), m, yaw=yaw)
    rh = roof_h if roof_h is not None else d * 0.42
    bx(0, -d / 2, h / 2, w, d, h, wall)
    bx(0, -d / 2 + 0.15, 0.7, w + 0.3, d + 0.3, 1.4, trim)      # stone plinth
    for sx in (-1, 1):                                          # corner stones
        for k in range(int(h / 2.2)):
            bx(sx * (w / 2 - 0.5), 0.12, 1.6 + k * 2.2, 1.3 if k % 2 else 0.9, 0.3, 1.0, trim)
    ov = 1.2                                                    # roof: two slopes, ridge parallel to the front
    for side in (-1, 1):
        ey = 1.0 if side > 0 else -d - 1.0
        B.quad([W(-w / 2 - ov, ey, h - 0.3), W(w / 2 + ov, ey, h - 0.3), W(w / 2 + ov, -d / 2, h + rh),
                W(-w / 2 - ov, -d / 2, h + rh)][::side], roof, thick=0.6)
    for sx in (-1, 1):                                          # gable ends
        B.quad([W(sx * w / 2, 0.0, h), W(sx * w / 2, -d, h), W(sx * w / 2, -d / 2 - 0.01, h + rh - 0.1),
                W(sx * w / 2, -d / 2 + 0.01, h + rh - 0.1)][::sx], wall, thick=0.3)
    bx(0, -d / 2, h + rh + 0.15, w + 2 * ov, 0.9, 0.5, trim)    # ridge cap
    if chimney:
        bx(w * 0.28, -d * 0.35, h + rh + 1.0, 2.4, 2.4, rh * 1.2 + 3.0, trim)
        bx(w * 0.28, -d * 0.35, h + rh * 0.55 + 3.4 + 0.3, 3.0, 3.0, 0.6, trim)
    fh = h / floors
    dx = door_at * (w - 8)
    bx(dx, 0.1, 5.0, 5.0, 0.4, 10.0, door)                      # door with an arched stone surround
    for k in range(6):
        a = math.pi * k / 5
        bx(dx + 3.0 * math.cos(a), 0.2, 10.0 + 1.6 * math.sin(a), 1.2, 0.5, 1.0, trim)
    bx(dx - 3.0, 0.2, 5.0, 1.0, 0.5, 10.0, trim)
    bx(dx + 3.0, 0.2, 5.0, 1.0, 0.5, 10.0, trim)
    bx(dx, 0.4, 0.15, 6.5, 1.4, 0.3, trim)                      # step
    bx(dx + 1.6, 0.4, 5.0, 0.4, 0.3, 0.4, trim)                 # knob
    if lantern is not None:
        bx(dx - 4.6, 0.6, 9.0, 0.9, 0.9, 1.4, lantern)
        bx(dx - 4.6, 0.6, 9.9, 1.2, 1.2, 0.3, trim)
    n = max(1, int((w - 4) // 8))
    for fl in range(floors):
        z0 = fl * fh + (4.5 if fl == 0 else 3.0)
        for i in range(n):
            wx = -w / 2 + w * (i + 0.5) / n
            if fl == 0 and abs(wx - dx) < 6.0:
                continue
            bx(wx, 0.05, z0 + 2.5, 4.0, 0.3, 5.0, glass)
            bx(wx, 0.15, z0 + 2.5, 0.35, 0.35, 5.0, trim)         # glazing bars
            bx(wx, 0.15, z0 + 2.5, 4.0, 0.35, 0.35, trim)
            bx(wx, 0.2, z0 + 5.2, 4.8, 0.5, 0.5, trim)            # lintel
            bx(wx, 0.4, z0 - 0.2, 5.0, 0.9, 0.4, trim)            # sill
            if shutters:
                sm = rng.choice(shutters)
                for sx in (-1, 1):
                    bx(wx + sx * 3.0, 0.3, z0 + 2.5, 1.8, 0.25, 5.2, sm)
            if flowers and rng.random() < 0.7:
                bx(wx, 0.9, z0 - 0.75, 4.4, 1.1, 0.9, trim)
                for k in range(7):
                    B.blob(W(wx - 1.8 + 0.6 * k, 0.9 + rng.uniform(-0.2, 0.2), z0 - 0.1 + rng.uniform(0, 0.3)),
                           rng.uniform(0.45, 0.6), rng.choice(flowers), rng)
    return h + rh


def townhouse(B, x, y, yaw, w, d, h, rng, wall, roof, trim, glass, door, floors=2, porch=0.0, chimney=False,
              shutters=None, door_at=0.0):
    """A neat suburban house sized for kids (door 3.4 x 6.8, windows 2.8 x 3.8, storeys about 7.5): clapboard wall,
    white trim, pitched roof, a chimney, and an optional front porch. (x, y) = the middle of its FRONT wall at
    ground level; the front faces yaw (0 = toward +y). w x d x h = width, depth, wall height. porch > 0 adds a
    covered porch that deep (white posts, railing, a step) with the door at door_at (-0.5..0.5 of w).
    glass: material for the windows (emit it at night). Returns the roof ridge height."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def W(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, lz)

    def bx(lx, ly, lz, sx, sy, sz, m):
        B.box(W(lx, ly, lz), (sx, sy, sz), m, yaw=yaw)
    rh = d * 0.38
    bx(0, -d / 2, h / 2, w, d, h, wall)
    bx(0, -d / 2 + 0.1, 0.5, w + 0.3, d + 0.3, 1.0, trim)                  # foundation band
    for side in (-1, 1):                                                   # roof
        ey = 1.2 if side > 0 else -d - 1.2
        B.quad([W(-w / 2 - 1.0, ey, h - 0.4), W(w / 2 + 1.0, ey, h - 0.4), W(w / 2 + 1.0, -d / 2, h + rh),
                W(-w / 2 - 1.0, -d / 2, h + rh)][::side], roof, thick=0.5)
    for sx in (-1, 1):                                                     # gable ends
        B.quad([W(sx * w / 2, 0.0, h), W(sx * w / 2, -d, h), W(sx * w / 2, -d / 2 - 0.01, h + rh - 0.1),
                W(sx * w / 2, -d / 2 + 0.01, h + rh - 0.1)][::sx], wall, thick=0.3)
    bx(0, -d / 2, h + rh + 0.1, w + 2.0, 0.6, 0.4, trim)                   # ridge cap
    for sx in (-1, 1):
        bx(sx * (w / 2 - 0.15), 0.1, h / 2, 0.4, 0.3, h, trim)             # corner boards
    bx(0, 0.1, h - 0.2, w, 0.3, 0.4, trim)                                 # eave board
    if chimney:
        bx(w * 0.3, -d * 0.4, h + rh * 0.9 + 1.2, 1.8, 1.8, rh * 0.8 + 3.4, mat("th_chim", "#7b4a3d", 0.9))
    fh = h / floors
    dx = door_at * (w - 5.0)
    bx(dx, 0.15, 3.4, 3.4, 0.4, 6.8, door)                                 # front door, white frame
    bx(dx - 1.9, 0.25, 3.5, 0.4, 0.4, 7.0, trim)
    bx(dx + 1.9, 0.25, 3.5, 0.4, 0.4, 7.0, trim)
    bx(dx, 0.25, 7.0, 4.2, 0.4, 0.5, trim)
    bx(dx + 1.0, 0.45, 3.2, 0.25, 0.25, 0.25, mat("th_knob", "#d9b45a", 0.3))
    n = max(1, int((w - 2.0) // 6.0))
    for fl in range(floors):
        z0 = fl * fh + (2.4 if fl == 0 else 1.8)
        for i in range(n):
            wx = -w / 2 + w * (i + 0.5) / n
            if fl == 0 and abs(wx - dx) < 3.4:
                continue
            bx(wx, 0.05, z0 + 1.9, 2.8, 0.3, 3.8, glass)
            for (ox, oy, sx_, sz_) in ((0, 0, 0.25, 3.8), (0, 0, 2.8, 0.25)):
                bx(wx + ox, 0.2, z0 + 1.9 + oy, sx_, 0.3, sz_, trim)       # cross bars
            for (ox, oz, sx_, sz_) in ((-1.5, 0, 0.3, 4.3), (1.5, 0, 0.3, 4.3), (0, 2.1, 3.3, 0.3), (0, -2.1, 3.5, 0.4)):
                bx(wx + ox, 0.25, z0 + 1.9 + oz, sx_, 0.4, sz_, trim)      # frame and sill
            if shutters:
                sm = rng.choice(shutters)
                for sx in (-1, 1):
                    bx(wx + sx * 2.1, 0.3, z0 + 1.9, 1.0, 0.25, 4.0, sm)
    if porch > 0:                                                          # covered porch with railing and a step
        pw = min(w - 1.0, 9.0)
        bx(dx, porch / 2, 0.45, pw, porch, 0.9, trim)
        for sx in (-1, 1):
            bx(dx + sx * (pw / 2 - 0.3), porch - 0.3, 4.5, 0.5, 0.5, 8.0, trim)
        bx(dx, porch - 0.3, 9.0, pw + 0.6, 0.8, 0.5, trim)
        B.quad([W(dx - pw / 2 - 0.5, porch + 0.6, 8.8), W(dx + pw / 2 + 0.5, porch + 0.6, 8.8),
                W(dx + pw / 2 + 0.5, 0.0, 10.4), W(dx - pw / 2 - 0.5, 0.0, 10.4)][::-1], roof, thick=0.3)
        for sx in (-1, 1):
            bx(dx + sx * (pw / 2 - 0.3), porch - 0.3, 1.9, 0.2, 0.2, 2.0, trim)
        bx(dx, porch - 0.3, 2.9, pw, 0.2, 0.2, trim)
        bx(dx, porch + 0.7, 0.2, 3.4, 1.0, 0.4, trim)
    return h + rh


def bare_tree(B, x, y, s, rng, bark, spread=1.0):
    """A leafless tree about 14 studs at s 1: a tapering trunk and three levels of forked branches (a spooky
    street tree). spread widens the branches."""
    h = 6.5 * s
    B.beam((x, y, 0.0), (x + rng.uniform(-0.3, 0.3) * s, y, h), 1.5 * s, bark, w1=0.9 * s)
    top = (x, y, h)
    for lvl in range(3):
        z = h * (0.7 + 0.15 * lvl)
        n = 4 - lvl
        for k in range(n):
            a = 2 * math.pi * (k / n) + rng.uniform(0, 1.2) + lvl
            L = (5.0 - 1.2 * lvl) * s * spread
            tip = (x + math.cos(a) * L, y + math.sin(a) * L, z + (3.0 - lvl * 0.5) * s)
            B.beam((x, y, z), tip, 0.7 * s, bark, w1=0.2 * s)
            mid = ((x + tip[0]) / 2, (y + tip[1]) / 2, (z + tip[2]) / 2 + 0.2 * s)
            a2 = a + rng.uniform(-0.8, 0.8)
            B.beam(mid, (mid[0] + math.cos(a2) * 2.4 * s, mid[1] + math.sin(a2) * 2.4 * s, mid[2] + 2.0 * s),
                   0.3 * s, bark, w1=0.1 * s)
    B.beam((x, y, h * 0.95), (x + rng.uniform(-1, 1) * s, y + rng.uniform(-1, 1) * s, h + 4.0 * s), 0.6 * s, bark,
           w1=0.1 * s)
    return top


def string_lights(B, a, b, rng, bulb, cord, flags=None, sag=2.5, n=14):
    """A sagging cord of glowing bulbs (and optional bunting flags) between two points a and b (x, y, z).
    bulb: an emit material; flags: a list of materials for small pennants hanging between the bulbs."""
    ax, ay, az = a
    bx_, by, bz = b
    pts = []
    for k in range(n * 2 + 1):
        u = k / (n * 2)
        pts.append((ax + (bx_ - ax) * u, ay + (by - ay) * u, az + (bz - az) * u - sag * 4 * u * (1 - u)))
    yaw = math.degrees(math.atan2(by - ay, bx_ - ax))
    for p, q in zip(pts, pts[1:]):
        L = math.dist(p, q)
        B.box(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2), (L, 0.08, 0.08), cord, yaw=yaw)
    for k, p in enumerate(pts):
        if k % 2 == 0 and 0 < k < len(pts) - 1:
            B.blob((p[0], p[1], p[2] - 0.35), 0.32, bulb, None)
        elif k % 2 == 1 and flags:
            fm = rng.choice(flags)
            B.cone((p[0], p[1], p[2] - 1.3), 0.02, 0.55, 1.2, fm, sides=3, rot=math.radians(yaw))


def clock_face(pos, r=3.0, hhmm="10:10", yaw=0.0, name="clock", lit=False):
    """A round clock (white face, 12 ticks, black hands showing hhmm "H:MM") standing upright at pos, its face
    toward yaw (0 = +y). lit: the face glows softly (a tower clock at night)."""
    hh, _, mm = str(hhmm).partition(":")
    hh, mm = int(hh or 0) % 12, int(mm or 0)
    B = Batch(name)
    rim, black = mat(name + "_rim", "#2b2a2e", 0.5), mat(name + "_hand", "#16161a", 0.4)
    face = mat(name + "_face", "#f6f1e4", 0.6, emit=0.6 if lit else 0.0)
    B.cone((0, 0, -0.3), r * 1.12, r * 1.12, 0.3, rim, sides=40)
    B.cone((0, 0, 0), r, r, 0.12, face, sides=40)
    for k in range(12):
        a = 2 * math.pi * k / 12
        L = 0.22 * r if k % 3 == 0 else 0.12 * r
        B.box((-math.sin(a) * (r - L / 2 - 0.08 * r), math.cos(a) * (r - L / 2 - 0.08 * r), 0.16),
              (0.06 * r, L, 0.06), black, yaw=math.degrees(a))
    for (frac, L, wdt) in ((((hh + mm / 60.0) / 12.0), 0.5 * r, 0.09 * r), ((mm / 60.0), 0.78 * r, 0.06 * r)):
        a = 2 * math.pi * frac                                  # clockwise as seen from the front
        B.box((-math.sin(-a) * L / 2, math.cos(-a) * L / 2, 0.22), (wdt, L, 0.08), black, yaw=math.degrees(-a))
    B.cone((0, 0, 0.2), 0.08 * r, 0.08 * r, 0.1, black, sides=12)
    for ob in B.build():
        ob.location = pos
        ob.rotation_euler = (math.radians(90), 0, math.radians(yaw + 180))     # local x = viewer's right, y = up
    return B


def moon(pos, r=14.0, glow=6.0, halo=True, name="moon"):
    """A big full moon (a glowing disc with soft grey craters and a faint halo) at pos, facing the origin."""
    x, y, z = pos
    yaw = math.degrees(math.atan2(-x, y)) if (x or y) else 0.0
    B = Batch(name)
    B.cone((0, 0, 0), r, r, 0.5, emit_mat(name + "_disc", "#fff6dc", glow), sides=40)
    cm = emit_mat(name + "_crater", "#e6dcc0", glow * 0.85)
    rng = random.Random(3)
    for k in range(7):
        a, rr = rng.uniform(0, 2 * math.pi), rng.uniform(0.2, 0.65) * r
        B.cone((math.cos(a) * rr, math.sin(a) * rr, 0.52), r * rng.uniform(0.08, 0.18), r * 0.1, 0.05, cm, sides=14)
    if halo:
        B.cone((0, 0, -0.5), r * 2.2, r * 2.2, 0.1, emit_mat(name + "_halo", "#9fb6ff", 0.5, alpha=0.18), sides=40)
    for ob in B.build(shadows=False):
        ob.location = pos
        ob.rotation_euler = (math.radians(90), 0, math.radians(yaw))
    return B


def plane(name, x0, y0, x1, y1, z, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    me.materials.append(material)
    return _link(bpy.data.objects.new(name, me))


# ------------------------------------------------------------------ baseplate texture

STUD_PITCH = 1.36  # studs between square centres: slap f10 floor rows give pitch/camera-height 0.38 with h 3.6


def _stud_images(px=256):
    """Colour + height for one tile of the Roblox 2022 baseplate: a lime plate with one inset rounded square
    (48 % of the pitch, corner radius 30 % of its half size), a dark-green groove ring around it, the square
    floor a touch lighter. Measured from slap f10/f45: plate (82,184,72), square (90,199,72), groove ~#2e8f2c."""
    import numpy as np
    y, x = np.mgrid[0:px, 0:px].astype(np.float32) / px
    cx, cy = x - 0.5, y - 0.5
    half, rad = 0.235, 0.075
    qx, qy = np.abs(cx) - (half - rad), np.abs(cy) - (half - rad)
    d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - rad
    plate = np.array(hexcol("#58bb47")[:3], np.float32)
    floor = np.array(hexcol("#5fc44c")[:3], np.float32)
    groove = np.array(hexcol("#17681a")[:3], np.float32)
    inside = np.clip(0.5 - d / 0.006, 0, 1)[..., None]
    col = floor * inside + plate * (1 - inside)
    ring = np.exp(-((d + 0.011) / 0.019) ** 2)[..., None]          # groove just inside the edge
    col = col * (1 - ring) + groove * ring
    halo = (np.exp(-np.maximum(d, 0) / 0.03) * (d > 0))[..., None]  # soft shade on the plate around the edge
    col = col * (1 - 0.12 * halo)
    # height: plate 1, recess 0 with a short rounded wall
    h = np.clip((d + 0.012) / 0.024, 0, 1)
    h = h * h * (3 - 2 * h)
    rgba = np.concatenate([col, np.ones_like(col[..., :1])], -1)
    img = bpy.data.images.new("stud_col", px, px, alpha=False, float_buffer=True)
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    himg = bpy.data.images.new("stud_h", px, px, alpha=False, float_buffer=True)
    hh = np.repeat(h[..., None], 3, -1)
    himg.pixels.foreach_set(np.concatenate([hh, np.ones_like(hh[..., :1])], -1).astype(np.float32).ravel())
    try:
        himg.colorspace_settings.name = "Non-Color"
    except Exception:
        pass
    img.update()
    himg.update()
    return img, himg


def baseplate(size=1600.0, pitch=STUD_PITCH):
    ob = plane("baseplate", -size / 2, -size / 2, size / 2, size / 2, 0, bpy.data.materials.new("baseplate"))
    m = ob.data.materials[0]
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.62
    try:
        b.inputs["Specular IOR Level"].default_value = 0.3
    except KeyError:
        pass
    col, hgt = _stud_images()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / pitch, 1 / pitch, 1)
    mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = col
    tx.interpolation = "Smart"
    th = nt.nodes.new("ShaderNodeTexImage")
    th.image = hgt
    th.interpolation = "Smart"
    for t in (tx, th):
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.05
    nt.links.new(th.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    return ob


# ------------------------------------------------------------------ procedural ground materials


def _noise_mat(name, c1, c2, scale=40.0, rough=0.85, speck=None, speck_scale=260.0, bump=0.0, detail=4.0):
    """Two-colour noise material (concrete, asphalt, lawn, mulch); optional dark speckles and bump."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale / 100.0
    nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = hexcol(c1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = hexcol(c2)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0])
    col = ramp.outputs[0]
    if speck:
        vz = nt.nodes.new("ShaderNodeTexNoise")
        vz.inputs["Scale"].default_value = speck_scale / 100.0 * 10
        vz.inputs["Detail"].default_value = 2.0
        nt.links.new(tc.outputs["Object"], vz.inputs["Vector"])
        r2 = nt.nodes.new("ShaderNodeValToRGB")
        r2.color_ramp.elements[0].position = 0.3
        r2.color_ramp.elements[0].color = (1, 1, 1, 1)
        r2.color_ramp.elements[1].position = 0.36
        r2.color_ramp.elements[1].color = (0, 0, 0, 1)
        nt.links.new(vz.outputs["Fac"], r2.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(r2.outputs[0], mix.inputs[0])
        nt.links.new(col, mix.inputs[6])
        mix.inputs[7].default_value = hexcol(speck)
        col = mix.outputs[2]
    nt.links.new(col, b.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


TEX = os.path.join(ROOT, "assets", "textures")


def tex_mat(name, kind, tile=10.0, tint="#ffffff", tint_mix=0.0, bright=1.0, rough=0.85, normal=0.6):
    """Image-textured ground (assets/textures/<kind>_col.jpg + _nrm.jpg, CC0), tiled every `tile` studs in object
    space (planes/batches sit at the origin, so this is world space), optionally tinted toward a Roblox colour."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / tile, 1.0 / tile, 1.0 / tile)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    col = nt.nodes.new("ShaderNodeTexImage")
    col.image = bpy.data.images.load(os.path.join(TEX, kind + "_col.jpg"), check_existing=True)
    nt.links.new(mp.outputs["Vector"], col.inputs["Vector"])
    out = col.outputs["Color"]
    if tint_mix > 0:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "COLOR"
        mix.inputs[0].default_value = tint_mix
        nt.links.new(out, mix.inputs[6])
        mix.inputs[7].default_value = hexcol(tint)
        out = mix.outputs[2]
    if abs(bright - 1.0) > 1e-3:
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = bright - 1.0
        nt.links.new(out, bc.inputs["Color"])
        out = bc.outputs["Color"]
    nt.links.new(out, b.inputs["Base Color"])
    np_ = os.path.join(TEX, kind + "_nrm.jpg")
    if normal and os.path.exists(np_):
        nm = nt.nodes.new("ShaderNodeTexImage")
        nm.image = bpy.data.images.load(np_, check_existing=True)
        nm.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], nm.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal
        nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    return m


def plank_mat(name, c1="#9aa8c0", c2="#8292ad", width=1.0, length=8.0, axis="xy", angle=0.0, gap="#5d6478",
              rough=0.7, grain=0.35):
    """Wooden planks (procedural, no image): boards `width` studs wide and `length` long, two tones with a little
    grain and dark gaps. axis = the plane they lie in, in world space ("xy" floor/ceiling, "xz" a wall facing y,
    "yz" a wall facing x); angle turns the boards within that plane (45 = diagonal wall boards). Batch objects sit at
    the origin, so object space is world space."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.2
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    rx = {"xy": 0.0, "xz": -math.pi / 2, "yz": 0.0}[axis]
    ry = {"xy": 0.0, "xz": 0.0, "yz": math.pi / 2}[axis]
    mp.inputs["Rotation"].default_value = (rx, ry, 0.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    mp2 = nt.nodes.new("ShaderNodeMapping")                 # in-plane turn, after the plane is chosen
    mp2.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(angle))
    nt.links.new(mp.outputs["Vector"], mp2.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = hexcol(c1)
    br.inputs["Color2"].default_value = hexcol(c2)
    br.inputs["Mortar"].default_value = hexcol(gap)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Brick Width"].default_value = length
    br.inputs["Row Height"].default_value = width
    br.offset = 0.37
    br.squash = 1.0
    nt.links.new(mp2.outputs["Vector"], br.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeTexNoise")                 # grain: stretched noise along the boards
    gr.inputs["Scale"].default_value = 3.0
    gr.inputs["Detail"].default_value = 6.0
    sc = nt.nodes.new("ShaderNodeMapping")
    sc.inputs["Scale"].default_value = (0.15, 4.0, 1.0)
    nt.links.new(mp2.outputs["Vector"], sc.inputs["Vector"])
    nt.links.new(sc.outputs["Vector"], gr.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "OVERLAY"
    mix.inputs[0].default_value = grain
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(gr.outputs["Fac"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def grass_mat(name="grass"):
    # 2026-12-08: the old bright=1.28 ADDS 0.28 to every channel, which washed the lawn out to grey (in Standard and
    # AgX alike). Keep bright near 1 and get the green from the tint. GRASS_TINT / GRASS_BRIGHT (env) try others.
    tint = os.environ.get("GRASS_TINT", "#4caf1f")
    bright = float(os.environ.get("GRASS_BRIGHT", "1.05"))
    return tex_mat(name, "grass", tile=9.0, tint=tint, tint_mix=0.72, bright=bright, rough=0.95, normal=0.8)


def concrete_mat(name="concrete", tint="#c9c5cf"):
    return tex_mat(name, "concrete", tile=12.0, tint=tint, tint_mix=0.25, bright=1.0, rough=0.9, normal=0.5)


def asphalt_mat(name="asphalt"):
    return tex_mat(name, "asphalt", tile=10.0, tint="#44444c", tint_mix=0.2, bright=1.0, rough=0.85, normal=0.5)


def _brick_mat(name="brick", c1="#a66a5c", c2="#97604f", mortar="#d4c6c0", scale=1.7):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    # bricks on vertical faces: use (x + y, z) so walls facing either axis get bricks
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    nt.links.new(add.outputs[0], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = hexcol(c1)
    br.inputs["Color2"].default_value = hexcol(c2)
    br.inputs["Mortar"].default_value = hexcol(mortar)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Brick Width"].default_value = 1.1
    br.inputs["Row Height"].default_value = 0.42
    br.offset = 0.5
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.03
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ sky / lights


def sky(scene, kind, lk):
    """World: the camera sees a painted skybox (gradient + clouds, or navy + 4-point stars); everything else is lit
    by a flat ambient colour (blue-violet: that is what tints the shadows)."""
    w = bpy.data.worlds.new("sky")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nrm = nt.nodes.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    L(tc.outputs["Generated"], nrm.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L(nrm.outputs[0], sep.inputs[0])

    def math(op, a, b=None, v=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[0]

    def ramp(fac, stops):
        r = nt.nodes.new("ShaderNodeValToRGB")
        els = r.color_ramp.elements
        while len(els) < len(stops):
            els.new(0.5)
        for e, (p, c) in zip(els, stops):
            e.position = p
            e.color = hexcol(c)
        L(fac, r.inputs[0])
        return r.outputs[0]

    def mixc(fac, a, b, blend="MIX"):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = blend
        for i, x in ((0, fac), (6, a), (7, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            elif isinstance(x, tuple):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[2]

    z = sep.outputs["Z"]
    # dome projection for clouds / stars: p = xy / (z + 0.12)
    zc = math("ADD", z, 0.12)
    zc = math("MAXIMUM", zc, 0.02)
    px = math("DIVIDE", sep.outputs["X"], zc)
    py = math("DIVIDE", sep.outputs["Y"], zc)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    L(px, comb.inputs["X"])
    L(py, comb.inputs["Y"])
    dome = comb.outputs[0]
    if kind == "night":
        col = ramp(z, lk.get("night_sky") or [(0.0, "#0f2029"), (0.06, "#08141f"), (0.3, "#040c16"), (1.0, "#02060c")])
        # (a look's "night_sky" gradient stops recolour it, e.g. twilight's deep blue) big sparse grey 4-point stars + a few small dots
        rot = nt.nodes.new("ShaderNodeVectorRotate")
        rot.rotation_type = "Z_AXIS"
        rot.inputs["Angle"].default_value = math_rad(17)
        L(dome, rot.inputs["Vector"])
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.voronoi_dimensions = "2D"
        vor.inputs["Scale"].default_value = 1.5
        vor.inputs["Randomness"].default_value = 0.7
        L(rot.outputs[0], vor.inputs["Vector"])
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "SUBTRACT"
        L(rot.outputs[0], d.inputs[0])
        L(vor.outputs["Position"], d.inputs[1])
        ds = nt.nodes.new("ShaderNodeSeparateXYZ")
        L(d.outputs[0], ds.inputs[0])
        ax = math("POWER", math("ABSOLUTE", ds.outputs["X"]), 0.5)
        ay = math("POWER", math("ABSOLUTE", ds.outputs["Y"]), 0.5)
        astro = math("ADD", ax, ay)                     # astroid-like: small along the axes -> 4 points
        star = math("SUBTRACT", 1.0, math("DIVIDE", astro, 0.42))
        star = math("MAXIMUM", star, 0.0)
        star = math("POWER", star, 1.6)
        # keep only ~35 % of cells, random brightness
        cs = nt.nodes.new("ShaderNodeSeparateColor")
        L(vor.outputs["Color"], cs.inputs[0])
        keep = math("GREATER_THAN", cs.outputs[0], 0.78)
        star = math("MULTIPLY", star, keep)
        star = math("MULTIPLY", star, math("ADD", 0.45, math("MULTIPLY", cs.outputs[1], 0.5)))
        above = math("GREATER_THAN", z, 0.06)
        star = math("MULTIPLY", star, above)
        col = mixc(star, col, hexcol("#8a90b8"))
        # tiny dots
        vor2 = nt.nodes.new("ShaderNodeTexVoronoi")
        vor2.voronoi_dimensions = "2D"
        vor2.inputs["Scale"].default_value = 14.0
        L(dome, vor2.inputs["Vector"])
        dot = math("LESS_THAN", vor2.outputs["Distance"], 0.035)
        cs2 = nt.nodes.new("ShaderNodeSeparateColor")
        L(vor2.outputs["Color"], cs2.inputs[0])
        dot = math("MULTIPLY", dot, math("GREATER_THAN", cs2.outputs[0], 0.7))
        dot = math("MULTIPLY", dot, math("MULTIPLY", above, 0.0))
        col = mixc(dot, col, hexcol("#9aa0c8"))
    else:
        col = ramp(z, lk.get("sky") or [(0.0, "#cfe9f6"), (0.06, "#a9d6f6"), (0.25, "#5aa6f2"), (0.7, "#2a78e6")])
        # cumulus: fbm noise on the dome, thresholded, with a slightly grey-blue underside
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.noise_dimensions = "3D"
        nz.inputs["Scale"].default_value = 0.9
        nz.inputs["Detail"].default_value = 7.0
        nz.inputs["Roughness"].default_value = 0.58
        L(dome, nz.inputs["Vector"])
        cov = ramp(nz.outputs["Fac"], [(0.48, "#000000"), (0.62, "#ffffff")])
        cs = nt.nodes.new("ShaderNodeSeparateColor")
        L(cov, cs.inputs[0])
        cloud = cs.outputs[0]
        fade = math("MULTIPLY", math("SUBTRACT", z, 0.015), 9.0)
        fade = math("MINIMUM", math("MAXIMUM", fade, 0.0), 1.0)
        cloud = math("MULTIPLY", cloud, fade)
        shade = ramp(nz.outputs["Fac"], lk.get("clouds") or [(0.5, "#c8d6ea"), (0.75, "#ffffff")])
        col = mixc(math("MULTIPLY", cloud, 0.95), col, shade)
    cam_bg = nt.nodes.new("ShaderNodeBackground")
    cam_bg.inputs["Strength"].default_value = 1.0
    L(col, cam_bg.inputs["Color"])
    amb = lk["ambient"]
    light_bg = nt.nodes.new("ShaderNodeBackground")
    light_bg.inputs["Color"].default_value = hexcol(amb["color"])
    light_bg.inputs["Strength"].default_value = amb["strength"]
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    L(lp.outputs["Is Camera Ray"], mix.inputs[0])
    L(light_bg.outputs[0], mix.inputs[1])
    L(cam_bg.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    return w


def math_rad(d):
    return math.radians(d)


def sun(energy=2.75, elev=52, az=-38, color="#fff1dc", angle=2.0, shadow=True):
    """az in camera terms: 0 = behind the default camera (+y side), negative = screen-left (+x)."""
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy = energy
    s.data.angle = math.radians(angle)
    s.data.color = hexcol(color)[:3]
    s.data.use_shadow = shadow
    a, e = math.radians(az), math.radians(elev)
    d = Vector((-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    s.rotation_mode = "QUATERNION"
    s.rotation_quaternion = d.to_track_quat("Z", "Y")
    try:
        s.data.shadow_maximum_resolution = 0.02
    except Exception:
        pass
    _link(s)
    return s


def point(loc, color, energy=300.0, radius=0.5):
    L = bpy.data.lights.new("glow", "POINT")
    L.energy = energy
    L.color = hexcol(color)[:3]
    L.shadow_soft_size = radius
    ob = _link(bpy.data.objects.new("glow", L))
    ob.location = loc
    return ob


# ------------------------------------------------------------------ haze


def apply_haze(lk):
    """Distance haze baked into every set material (not actors, not effects): mix toward the haze colour by
    view distance, f = max * (1 - exp(-(d - start) / scale)). Cheap, anti-aliased, leaves the skybox alone."""
    hz = lk.get("haze")
    if not hz:
        return
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.get("no_haze") or m.get("hazed"):
            continue
        nt = m.node_tree
        outs = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
        if not outs or not outs[0].inputs["Surface"].is_linked:
            continue
        o = outs[0]
        src = o.inputs["Surface"].links[0].from_socket
        cam = nt.nodes.new("ShaderNodeCameraData")
        n1 = nt.nodes.new("ShaderNodeMath")
        n1.operation = "SUBTRACT"
        nt.links.new(cam.outputs["View Distance"], n1.inputs[0])
        n1.inputs[1].default_value = hz["start"]
        n2 = nt.nodes.new("ShaderNodeMath")
        n2.operation = "MULTIPLY"
        nt.links.new(n1.outputs[0], n2.inputs[0])
        n2.inputs[1].default_value = -1.0 / hz["scale"]
        n3 = nt.nodes.new("ShaderNodeMath")
        n3.operation = "MINIMUM"
        nt.links.new(n2.outputs[0], n3.inputs[0])
        n3.inputs[1].default_value = 0.0
        n4 = nt.nodes.new("ShaderNodeMath")
        n4.operation = "EXPONENT"
        nt.links.new(n3.outputs[0], n4.inputs[0])
        n5 = nt.nodes.new("ShaderNodeMath")
        n5.operation = "MULTIPLY_ADD"     # (exp * -max) + max
        nt.links.new(n4.outputs[0], n5.inputs[0])
        n5.inputs[1].default_value = -hz["max"]
        n5.inputs[2].default_value = hz["max"]
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = hexcol(hz["color"])
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(n5.outputs[0], mix.inputs[0])
        nt.links.new(src, mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], o.inputs["Surface"])
        m["hazed"] = True


# ------------------------------------------------------------------ dressing


def voxel_pine(B, x, y, s, leaf, trunk, steps=5, rot=0.0):
    """Blocky stepped pine (slap video): a square trunk and 5 stacked square slabs getting narrower."""
    B.box((x, y, 2.0 * s), (1.6 * s, 1.6 * s, 4.0 * s), trunk, rot)
    w0, hstep = 9.0, 2.2
    for i in range(steps):
        w = w0 * (1 - i / (steps + 0.6))
        B.box((x, y, (3.2 + hstep * (i + 0.5)) * s), (w * s, w * s, hstep * s), leaf, rot)
    B.box((x, y, (3.2 + hstep * steps + 0.8) * s), (1.4 * s, 1.4 * s, 1.6 * s), leaf, rot)


def lowpoly_pine(B, x, y, s, leaf, trunk, rot=0.0):
    """Low-poly suburban pine (groceries video): 3 stacked 7-sided cones on a short trunk."""
    B.cone((x, y, 0), 0.45 * s, 0.38 * s, 2.0 * s, trunk, 6, rot)
    for i, (r, z0, h) in enumerate(((2.9, 1.6, 4.2), (2.3, 3.8, 3.8), (1.6, 5.9, 3.6))):
        B.cone((x, y, z0 * s), r * s, 0.0, h * s, leaf, 7, rot + i * 0.4)


def stepped_wall(B, x0, y, length, base_h, material, depth=4.0, yaw=0.0, rng=None, w=(2.5, 4.5)):
    """Row of tall blocks of varying height side by side (the lavender pillars in the slap video)."""
    rng = rng or random.Random(1)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    u = 0.0
    while u < length:
        bw = rng.uniform(*w)
        h = base_h * rng.uniform(0.55, 1.25)
        cx, cy = x0 + c * (u + bw / 2), y + s * (u + bw / 2)
        B.box((cx, cy, h / 2), (bw, depth * rng.uniform(0.8, 1.2), h), material, yaw)
        u += bw


def ring(rng, r0, r1, n, fn, a0=0.0, a1=2 * math.pi):
    for i in range(n):
        a = rng.uniform(a0, a1)
        r = rng.uniform(r0, r1)
        fn(math.cos(a) * r, math.sin(a) * r, i)


def _clear(x, y, r=14.0):
    """Keep the acting area (origin) free."""
    return math.hypot(x, y) > r


def _behind_ok(x, y):
    """Near dressing must not stand between the default camera (+y, up to ~40 studs out) and the actors."""
    return _lane_ok(x, y, 16.0, 22.0)


def _lane_ok(x, y, half=9.0, r0=22.0):
    """Outside the action radius and outside a lane toward the default camera (+y, az 0)."""
    if math.hypot(x, y) < r0:
        return False
    return not (y > 0 and abs(x) < half + 0.15 * y)


def _midground(B, rng, night):
    """Small Roblox builds between the action and the tree wall: little block houses with pyramid roofs, crate
    stacks, low walls, lamp posts, a spawn pad."""
    if night:
        wallc = [mat("mg_wall%d" % i, c, 0.7) for i, c in enumerate(("#8e88c4", "#7a76a8", "#a69ee0"))]
        roofc = [mat("mg_roof%d" % i, c, 0.7) for i, c in enumerate(("#5a3a6a", "#3a4a6a"))]
    else:
        wallc = [mat("mg_wall%d" % i, c, 0.7) for i, c in enumerate(("#f5f0e6", "#f2c14e", "#7cc3e8", "#e8a0b4",
                                                                      "#b9b5d9"))]
        roofc = [mat("mg_roof%d" % i, c, 0.7) for i, c in enumerate(("#c4473a", "#3b6fb6", "#6b4630"))]
    crate = mat("mg_crate", "#a8743e" if not night else "#7a5a3e", 0.8)
    stone = mat("mg_stone", "#a3a2a5" if not night else "#6e6c88", 0.75)
    lamp = emit_mat("mg_lamp", "#ffe2a0" if not night else "#ff9ae8", 4.0)
    placed = []

    def spot(r0, r1, pad):
        for _ in range(60):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(r0, r1)
            x, y = math.cos(a) * r, math.sin(a) * r
            if not _lane_ok(x, y):
                continue
            if 0 < x < 50 and -40 < y < -22:
                continue
            if all(math.hypot(x - px, y - py) > pad + pp for px, py, pp in placed):
                placed.append((x, y, pad))
                return x, y
        return None

    for i in range(7):                      # block houses
        p = spot(28, 58, 7)
        if not p:
            continue
        x, y = p
        w, d, h = rng.uniform(7, 11), rng.uniform(7, 10), rng.uniform(5, 7)
        yaw = rng.choice((0, 15, 30, 45, 60, 90))
        B.box((x, y, h / 2), (w, d, h), rng.choice(wallc), yaw)
        B.cone((x, y, h), max(w, d) * 0.78, 0.0, rng.uniform(3, 4.5), rng.choice(roofc), 4,
               math.radians(yaw + 45))
        B.box((x, y, 1.6), (1.8, d + 0.1, 3.2), stone, yaw)          # door strip
    for i in range(8):                      # crate stacks
        p = spot(23, 50, 3)
        if not p:
            continue
        x, y = p
        for k in range(rng.randint(2, 4)):
            B.box((x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), 1.0 + 2.0 * (k // 2)), (2, 2, 2), crate,
                  rng.uniform(0, 90))
    for i in range(6):                      # low walls
        p = spot(24, 55, 5)
        if not p:
            continue
        x, y = p
        B.box((x, y, 1.0), (rng.uniform(7, 12), 1.0, 2.0), stone, rng.uniform(0, 180))
    for i in range(8):                      # lamp posts
        p = spot(23, 55, 2)
        if not p:
            continue
        x, y = p
        B.box((x, y, 4.0), (0.45, 0.45, 8.0), stone)
        B.box((x, y, 8.4), (1.0, 1.0, 1.0), lamp)
    p = spot(24, 40, 5)                     # spawn pad
    if p:
        B.box((p[0], p[1], 0.2), (6, 6, 0.4), stone)


def _models():
    sys.path.insert(0, os.path.join(ROOT, "blender"))
    import props as rbx_props   # blender/props.py: converted Roblox models (reused, not modified)
    return rbx_props


# ------------------------------------------------------------------ sets


def _baseplate_set(rng, night):
    bp = baseplate()
    if night:
        bp.data.materials[0]["no_haze"] = True     # slap: the lime floor stays bright to the horizon
    B = Batch("set")
    if night:
        leaf, trunk = mat("leaf", "#2c3e37", 0.85), mat("trunk", "#6a1c24", 0.8)
        pillar, pillar2 = mat("pillar", "#a69ee0", 0.7), mat("pillar2", "#8e88c4", 0.7)
    else:
        leaf, trunk = mat("leaf", "#3f9c3c", 0.8), mat("trunk", "#6b4630", 0.8)
        pillar, pillar2 = mat("pillar", "#b9b5d9", 0.7), mat("pillar2", "#a3a2a5", 0.7)
    # a wall of stepped pillars on screen-left (+x) and behind-left, like the slap arena
    stepped_wall(B, 9.0, -30.0, 34.0, 16.0, pillar, depth=6.0, yaw=0, rng=rng, w=(4.0, 8.0))
    stepped_wall(B, 44.0, -30.0, 40.0, 18.0, pillar2, depth=6.0, yaw=90, rng=rng, w=(4.0, 8.0))
    stepped_wall(B, -40.0, 60.0, 50.0, 18.0, pillar, depth=6.0, yaw=-60, rng=rng, w=(4.0, 8.0))
    stepped_wall(B, -70.0, -50.0, 40.0, 22.0, pillar2, depth=6.0, yaw=20, rng=rng, w=(4.0, 8.0))
    # mid-ground 24-60 studs (clear 22-stud radius around the action, a narrow lane toward the default camera):
    # voxel pines + small Roblox builds, so wides and cameras 30-45 studs out never see bare floor
    for i in range(46):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(26, 60) if i < 30 else rng.uniform(60, 92)
        x, y = math.cos(a) * r, math.sin(a) * r
        if 0 < x < 50 and -40 < y < -6:
            continue            # leave the pillar wall readable (screen-left of the default camera)
        if not _lane_ok(x, y, 11.0):
            continue
        voxel_pine(B, x, y, rng.uniform(1.1, 1.9), leaf, trunk, rot=rng.uniform(-0.3, 0.3))
    _midground(B, rng, night)
    for i in range(90):         # far ring (hazed): fills the horizon everywhere
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(95, 220)
        voxel_pine(B, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.0, 3.6), leaf, trunk)
    if not night:
        cols = ["#f2c14e", "#e86a5c", "#7cc3e8", "#b58be0", "#f5f0e6", "#8fd18b"]
        cm = [mat("bldg%d" % i, c, 0.7) for i, c in enumerate(cols)]
        for i in range(26):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(140, 260)
            B.box((math.cos(a) * r, math.sin(a) * r, 0), (rng.uniform(12, 26), rng.uniform(12, 26),
                                                          2 * rng.uniform(14, 40)), rng.choice(cm), rng.uniform(0, 90))
    B.build()
    if night:
        # neon glows: a pink gem + magenta lamps that tint the floor (Future-style local lights)
        gem = emit_mat("gem", "#ff4fd8", 6.0)
        for (x, y) in ((-14.0, -16.0), (18.0, 22.0), (-26.0, 10.0)):
            g = box("gem", (x, y, 1.4), (0.9, 0.9, 1.3), gem, yaw=45, bevel=0)
            g.rotation_euler[0] = math.radians(45)
            g.visible_shadow = False
            point((x, y, 1.6), "#ff5ae0", 900.0, 0.3)


def _driveway_set(rng):
    """Suburban driveway. Actors around the origin on the driveway, facing +y (camera side). The house is behind
    them (-y), the street in front (+y)."""
    Bm = Batch("ground")
    lawn = grass_mat("lawn")
    concrete = concrete_mat("concrete", "#bdb6c0")
    asphalt = asphalt_mat("asphalt")
    sidewalk = concrete_mat("sidewalk", "#d0cdd4")
    mulch = _noise_mat("mulch", "#6a3626", "#7d4430", scale=90.0, rough=0.95, bump=0.4)
    yellow = mat("yline", "#f2c230", 0.6)
    white = mat("white", "#f4f4f2", 0.55)
    plane("lawn", -900, -900, 900, 900, 0.0, lawn)
    # driveway: from the garage (y=-26) to the road (y=26), x -8..8
    Bm.box((0.0, 0.0, 0.04), (17.0, 54.0, 0.08), concrete)
    # walk to the front door
    Bm.box((16.0, -18.0, 0.04), (3.0, 12.0, 0.08), concrete)
    # sidewalk, curb, road (double yellow), far sidewalk
    Bm.box((0.0, 24.0, 0.06), (900.0, 5.0, 0.12), sidewalk)
    Bm.box((0.0, 37.0, 0.03), (900.0, 21.0, 0.06), asphalt)
    Bm.box((0.0, 36.75, 0.07), (900.0, 0.25, 0.02), yellow)
    Bm.box((0.0, 37.25, 0.07), (900.0, 0.25, 0.02), yellow)
    Bm.box((0.0, 26.75, 0.07), (900.0, 0.3, 0.02), white)
    Bm.box((0.0, 47.25, 0.07), (900.0, 0.3, 0.02), white)
    Bm.box((0.0, 50.0, 0.06), (900.0, 5.0, 0.12), sidewalk)
    # mulch beds along the house front
    Bm.box((25.5, -27.5, 0.05), (30.0, 3.0, 0.1), mulch)
    Bm.box((-14.0, -30.0, 0.05), (6.0, 8.0, 0.1), mulch)
    Bm.build()
    # ---- the house: a garage block with a front-facing brick gable (groceries f91) + a living wing on screen-left
    brick = _brick_mat()
    trim = mat("trim", "#f2f0ec", 0.6)
    roofm = _noise_mat("roof", "#4f4a52", "#5d5860", scale=120.0, rough=0.9, bump=0.3)
    door = mat("door", "#7a3a2a", 0.6)
    glass = mat("glass", "#9cc8e8", 0.12, emit=0.15, spec=0.8)
    y0 = -26.0
    H = Batch("house")
    gw, gd, gh, pitch = 21.0, 26.0, 11.0, math.radians(32)
    H.box((0.0, y0 - gd / 2, gh / 2), (gw, gd, gh), brick)
    ww, wd, wh = 30.0, 22.0, 10.0                     # wing: x 10.5 .. 40.5, set back 3 studs
    H.box((gw / 2 + ww / 2, y0 - 3 - wd / 2, wh / 2), (ww, wd, wh), brick)
    H.build()
    # garage gable (front + back) and its roof (ridge along y)
    rise = gw / 2 * math.tan(pitch)
    for yy in (y0 + 0.01, y0 - gd - 0.01):
        me = bpy.data.meshes.new("gable")
        me.from_pydata([(gw / 2, yy, gh), (-gw / 2, yy, gh), (0.0, yy, gh + rise)], [], [(0, 1, 2)])
        me.materials.append(brick)
        _link(bpy.data.objects.new("gable", me))
    slab = gw / 2 / math.cos(pitch) + 1.0
    for side in (-1, 1):
        r = box("roof", (side * (gw / 4 + 0.25), y0 - gd / 2, gh + rise / 2 + 0.45), (slab, gd + 1.6, 0.6), roofm, bevel=0)
        r.rotation_euler[1] = side * pitch
    # wing roof (ridge along x, slopes front/back)
    wrise = wd / 2 * math.tan(math.radians(26))
    wslab = wd / 2 / math.cos(math.radians(26)) + 1.0
    for side in (-1, 1):
        r = box("roof", (gw / 2 + ww / 2 + 0.5, y0 - 3 - wd / 2 + side * (wd / 4 + 0.2), wh + wrise / 2 + 0.4),
                (ww + 1.0, wslab, 0.6), roofm, bevel=0)
        r.rotation_euler[0] = -side * math.radians(26)
    for xx in (gw / 2 + ww + 0.01,):
        me = bpy.data.meshes.new("gable")
        me.from_pydata([(xx, y0 - 3, wh), (xx, y0 - 3 - wd, wh), (xx, y0 - 3 - wd / 2, wh + wrise)], [], [(0, 1, 2)])
        me.materials.append(brick)
        _link(bpy.data.objects.new("gable", me))
    # garage door: white panels in a trim frame, a row of small windows, white fascia along the gable
    G = Batch("garage")
    G.box((0.0, y0 + 0.15, 4.45), (17.2, 0.3, 8.9), trim)
    gdoor = mat("garage_door", "#ececea", 0.45)
    for k in range(4):
        G.box((0.0, y0 + 0.35, 0.95 + k * 2.05), (16.0, 0.25, 1.85), gdoor)
    for k in range(4):
        G.box((-5.7 + k * 3.8, y0 + 0.5, 7.0), (3.0, 0.12, 0.85), glass)
    G.box((0.0, y0 + 0.2, gh + 0.2), (gw + 0.4, 0.4, 0.4), trim)
    # wing: front door, two windows with sills
    wy = y0 - 3 + 0.01
    G.box((16.0, wy + 0.2, 3.6), (4.2, 0.3, 7.4), trim)
    G.box((16.0, wy + 0.35, 3.4), (3.4, 0.3, 6.8), door)
    for wx in (24.0, 34.0):
        G.box((wx, wy + 0.2, 5.6), (6.4, 0.3, 4.8), trim)
        G.box((wx, wy + 0.4, 5.6), (5.6, 0.25, 4.0), glass)
        G.box((wx, wy + 0.55, 5.6), (0.3, 0.12, 4.0), trim)
        G.box((wx, wy + 0.3, 3.0), (7.0, 0.8, 0.4), trim)
    G.build()
    # ---- models: bushes on the mulch, houses next door / across the street / far rows, lamps
    P = _models()
    BUSH, BUSH2, LAMP = "1353190583", "5003870763", "15077974482"
    HOUSES = ["8881398029", "9870718323", "8990504731"]
    for bx in (20, 29, 38):
        P.place(BUSH if bx % 2 else BUSH2, (bx, -27.5, 0.1), yaw=bx * 17, scale=0.42)
    P.place(BUSH2, (-14.0, -29.0, 0.1), yaw=40, scale=0.5)

    def house_row(y, yaw, xs, scale=1.0, cheap=False):
        for i, x in enumerate(xs):
            mid = HOUSES[(i + int(abs(y))) % len(HOUSES)]
            r = P.place(mid, (x, y, 0), yaw=yaw, scale=scale)
            if cheap:
                for o in [r] + list(r.children_recursive):
                    try:
                        o.visible_shadow = False
                    except Exception:
                        pass

    house_row(-46.0, 0, (-75.0, 70.0, -130.0, 125.0))                       # next door (beside our house)
    house_row(78.0, 180, (-60.0, -10.0, 40.0, 90.0, -110.0, 140.0))          # across the street
    house_row(-120.0, 0, (-160.0, -100.0, -40.0, 20.0, 80.0, 140.0, 200.0), 1.1, cheap=True)
    house_row(170.0, 180, (-170.0, -100.0, -30.0, 40.0, 110.0, 180.0), 1.1, cheap=True)
    for lx in (-40.0, 30.0, 95.0, -105.0):
        P.place(LAMP, (lx, 22.0, 0.12), yaw=180, scale=0.9)
    for lx in (-70.0, 0.0, 65.0):
        P.place(LAMP, (lx, 52.0, 0.12), yaw=0, scale=0.9)
    # ---- pines: yard edges, behind the houses, far rings (all hazed with distance)
    T = Batch("pines")
    leaf, trunk = mat("pine", "#2f6b48", 0.85), mat("pine_trunk", "#5a3a28", 0.9)
    for (x, y, s) in ((-40.0, -12.0, 1.6), (38.0, -8.0, 1.5), (-52.0, 14.0, 1.3), (46.0, 12.0, 1.4),
                      (-8.0, 64.0, 1.5), (34.0, 62.0, 1.3), (-48.0, 63.0, 1.6), (-20.0, -66.0, 2.2),
                      (24.0, -70.0, 2.4), (60.0, -64.0, 2.0), (-60.0, -70.0, 2.3)):
        lowpoly_pine(T, x, y, s, leaf, trunk, rot=rng.uniform(0, 1))
    for i in range(120):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(110, 320)
        lowpoly_pine(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.0, 3.6), leaf, trunk, rot=rng.uniform(0, 1))
    T.build()


SCHOOL_SETS = ("school_hall", "cafeteria", "bedroom", "park", "school_front")


def build(name, scene, look=None):
    rng = random.Random(7)
    lk = look or look_for(name)
    night = lk["name"] == "night" or bool(lk.get("night"))
    sky(scene, "night" if night else "day", lk)
    s = lk["sun"]
    if s["energy"] > 0:
        sun(s["energy"], s["elev"], s["az"], s["color"], s["angle"], s.get("shadow", True))
    base = name[:-6] if name.endswith("_night") and name != "baseplate_night" else name
    if base == "driveway":
        _driveway_set(rng)
    elif base in SCHOOL_SETS:
        import sets_school
        sets_school.build(base, rng, lk)
    elif os.path.exists(os.path.join(HERE, "setlib", base + ".py")):
        # saved sets: render/setlib/<name>.py with build(rng, lk) (+ <name>.json metadata for core/setinfo.py)
        import importlib.util
        spec = importlib.util.spec_from_file_location("setlib_" + base, os.path.join(HERE, "setlib", base + ".py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.build(rng, lk)
    else:
        _baseplate_set(rng, night)
    return dict(night=night, look=lk)


def finish(lk):
    """Call after the set and the scene props exist (before actors): haze on everything built so far."""
    apply_haze(lk)


# ------------------------------------------------------------------ cutaways (indoor sets)
# A wall group is hidden on every frame the camera is behind it (outside the room), like a sitcom set, so any
# shot angle works indoors. Register: cutaway(objs, point_on_wall, inward_normal).
CUTAWAYS = []


def cutaway(objs, p, n, margin=0.25):
    CUTAWAYS.append(dict(objs=[o for o in objs if o is not None], p=p, n=n, m=margin))


def _all_children(ob):
    out = [ob]
    for c in ob.children:
        out += _all_children(c)
    return out


OCCLUDERS = []


def occluder(objs, pad=0.15):
    """Free-standing props (tables, benches, lamps, bins): hidden on frames where they stand between the camera
    and the shot's subject (segment camera -> target crosses their box), so a prop never blocks the hero."""
    objs = [o for o in objs if o is not None]
    bpy.context.view_layer.update()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for o in objs:
        for oo in _all_children(o):
            if oo.type != "MESH":
                continue
            for c in oo.bound_box:
                w = oo.matrix_world @ Vector(c)
                for i in range(3):
                    lo[i], hi[i] = min(lo[i], w[i] - pad), max(hi[i], w[i] + pad)
    if lo[0] < hi[0]:
        OCCLUDERS.append(dict(objs=objs, lo=lo, hi=hi))


def _seg_hits_box(a, b, lo, hi):
    t0, t1 = 0.0, 1.0
    for i in range(3):
        d = b[i] - a[i]
        if abs(d) < 1e-9:
            if a[i] < lo[i] or a[i] > hi[i]:
                return False
            continue
        u0, u1 = (lo[i] - a[i]) / d, (hi[i] - a[i]) / d
        if u0 > u1:
            u0, u1 = u1, u0
        t0, t1 = max(t0, u0), min(t1, u1)
        if t0 > t1:
            return False
    return True


MOVERS = []      # animated props (turkeys, vehicles): dict(objs, keys [(t, x, y, z)], half=(hx, hy, hz))


def _mover_pos(keys, t):
    if t <= keys[0][0]:
        return keys[0][1:4]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return keys[-1][1:4]


def update_movers(t, cam_pos, target):
    if not MOVERS or target is None:
        return
    d = [target[i] - cam_pos[i] for i in range(3)]
    n = max(1e-6, sum(v * v for v in d) ** 0.5)
    end = [target[i] - d[i] / n * 2.4 for i in range(3)]
    for m in MOVERS:
        x, y, z = _mover_pos(m["keys"], t)
        hx, hy, hz = m["half"]
        lo, hi = (x - hx, y - hy, z), (x + hx, y + hy, z + 2 * hz)
        if ((x - target[0]) ** 2 + (y - target[1]) ** 2) ** 0.5 < 3.0:
            m["blocked"] = False                  # it IS the shot's subject: always visible
            continue
        near = sum((cam_pos[i] - (x, y, z + hz)[i]) ** 2 for i in range(3)) ** 0.5 < 5.0
        block = near or _seg_hits_box(cam_pos, end, lo, hi)
        if block:
            for o in m["objs"]:
                o.hide_render = True
        m["blocked"] = block


def occluder_blocks(g, cam_pos, target):
    d = [target[i] - cam_pos[i] for i in range(3)]
    n = max(1e-6, sum(v * v for v in d) ** 0.5)
    end = [target[i] - d[i] / n * 1.2 for i in range(3)]
    return _seg_hits_box(cam_pos, end, g["lo"], g["hi"])


def mover_blocks(m, t, cam_pos, target):
    x, y, z = _mover_pos(m["keys"], t)
    if ((x - target[0]) ** 2 + (y - target[1]) ** 2) ** 0.5 < 3.0:
        return False
    hx, hy, hz = m["half"]
    if sum((cam_pos[i] - (x, y, z + hz)[i]) ** 2 for i in range(3)) ** 0.5 < 5.0:
        return True
    d = [target[i] - cam_pos[i] for i in range(3)]
    n = max(1e-6, sum(v * v for v in d) ** 0.5)
    end = [target[i] - d[i] / n * 2.4 for i in range(3)]
    return _seg_hits_box(cam_pos, end, (x - hx, y - hy, z), (x + hx, y + hy, z + 2 * hz))


SHOT_HIDE = {}   # ("occ"|"mov", index, cut) -> True: precomputed per shot by precompute_shot_hides()


def precompute_shot_hides(frames, fps):
    SHOT_HIDE.clear()
    for i, fr in enumerate(frames):
        cam, cut = fr["cam"], fr.get("cut", 0)
        tg = cam.get("target")
        if tg is None:
            continue
        for gi, g in enumerate(OCCLUDERS):
            if ("occ", gi, cut) not in SHOT_HIDE and occluder_blocks(g, cam["pos"], tg):
                SHOT_HIDE[("occ", gi, cut)] = True
        for mi, m in enumerate(MOVERS):
            if ("mov", mi, cut) not in SHOT_HIDE and mover_blocks(m, i / fps, cam["pos"], tg):
                SHOT_HIDE[("mov", mi, cut)] = True


RIGS = []        # acting creatures (creatures.kitty): parts animated per frame by update_rigs


def _register_rig(r, p, mover_index):
    """p["rig"]: {"head": [[t, turn, nod]], "face": [[t, name]], "dots": [[t, n]]} (times in seconds)."""
    obs = _all_children(r)
    by = {o.name.split(".")[0]: o for o in obs if o.name.startswith("kitty_")}
    faces = {}
    for o in obs:
        if o.name.startswith("kitty_face_"):
            faces[o.name.split(".")[0][len("kitty_face_"):]] = _all_children(o)
    rig = p.get("rig") or {}
    RIGS.append(dict(root=r, mover=mover_index, blink=0.4 + (len(RIGS) * 1.37) % 2.6, head=by.get("kitty_head"), tail=by.get("kitty_tail"),
                     legs=[o for n, o in by.items() if n.startswith("kitty_leg_")], faces=faces,
                     dots=[(_all_children(by["kitty_dot%d_on" % i]), _all_children(by["kitty_dot%d_off" % i]))
                           for i in range(3) if "kitty_dot%d_on" % i in by],
                     path=p.get("path") or [], head_keys=sorted(rig.get("head", [])),
                     face_keys=sorted(rig.get("face", []), key=lambda k: k[0]),
                     dot_keys=sorted(rig.get("dots", []), key=lambda k: k[0]),
                     body=[o for o in obs if not o.name.startswith(("kitty_face_", "kitty_dot"))
                           and not any(par.name.startswith("kitty_face_") for par in _parents(o))]))


def _parents(o):
    out = []
    while o.parent is not None:
        o = o.parent
        out.append(o)
    return out


def _lerp_keys(keys, t, n):
    if not keys:
        return [0.0] * n
    if t <= keys[0][0]:
        return list(keys[0][1:1 + n])
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            u = u * u * (3 - 2 * u)                                  # ease in and out
            return [a[1 + i] + (b[1 + i] - a[1 + i]) * u for i in range(n)]
    return list(keys[-1][1:1 + n])


def _step_key(keys, t, default):
    v = default
    for k in keys:
        if t + 1e-6 >= k[0]:
            v = k[1]
    return v


def _path_pos(path, t):
    if not path:
        return None
    for a, b in zip(path, path[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            return (a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
    k = path[0] if t < path[0][0] else path[-1]
    return (k[1], k[2])


JOINT_RIGS = []  # creatures with named joints (pivots called rig_<joint>, e.g. creatures.grinner)


def _register_joint_rig(r, p):
    """p["rig"]: {"joints": {"<joint>": [[t, rx, ry, rz], ...]}, "scale": {"<joint>": [[t, sx, sy, sz], ...]}}
    (degrees, seconds, eased between keys). Joints named rig_leg_* swing while the creature walks its path."""
    joints = {}
    for o in _all_children(r):
        nm = o.name.split(".")[0]
        if nm.startswith("rig_"):
            joints[nm[4:]] = o
    rig = p.get("rig") or {}
    JOINT_RIGS.append(dict(joints=joints, rot={j: sorted(k) for j, k in (rig.get("joints") or {}).items()},
                           scl={j: sorted(k) for j, k in (rig.get("scale") or {}).items()},
                           path=p.get("path") or [], phase=len(JOINT_RIGS) * 0.9))


def _update_joint_rigs(t):
    for g in JOINT_RIGS:
        p0, p1 = _path_pos(g["path"], t), _path_pos(g["path"], t + 0.06)
        moving = p0 is not None and math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 0.06 > 0.6
        for name, ob in g["joints"].items():
            if name in g["rot"]:
                rx, ry, rz = _lerp_keys(g["rot"][name], t, 3)
            else:
                rx = ry = rz = 0.0
            if name == "spine":                                       # breathing, so it is never frozen
                rx += 1.2 * math.sin(t * 1.6 + g["phase"])
            if name.startswith("leg_") and moving:
                rx += 28 * math.sin(t * 9 + math.pi * ob.get("phase", 0))
            if name.startswith("arm_") and moving:                    # arms swing against the legs
                rx -= 14 * math.sin(t * 9 + (math.pi if name.endswith("L") else 0))
            ob.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
            if name in g["scl"]:
                ob.scale = tuple(_lerp_keys(g["scl"][name], t, 3))


def update_rigs(t):
    """Per frame, after apply_shot_hides: pose the head, legs and tail; show one face and the meow dots."""
    _update_joint_rigs(t)
    for g in RIGS:
        hidden = g["body"][0].hide_render if g["body"] else False
        if g["head"] is not None:
            turn, nod = _lerp_keys(g["head_keys"], t, 2)
            g["head"].rotation_euler = (math.radians(-nod + 2 * math.sin(t * 2.1)), math.radians(3 * math.sin(t * 1.3)),
                                        math.radians(turn))
        if g["tail"] is not None:
            g["tail"].rotation_euler = (math.radians(6 * math.sin(t * 1.7)), 0, math.radians(18 * math.sin(t * 2.3)))
        p0, p1 = _path_pos(g["path"], t), _path_pos(g["path"], t + 0.06)
        moving = p0 is not None and math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 0.06 > 0.6
        for leg in g["legs"]:
            sw = 32 * math.sin(t * 15 + math.pi * leg.get("phase", 0)) if moving else 0.0
            leg.rotation_euler = (math.radians(sw), 0, 0)
        face = _step_key(g["face_keys"], t, "neutral")
        if face in ("neutral", "happy") and ((t + g["blink"]) % 3.3) < 0.11:     # blink now and then
            face = "closed"
        for name, objs in g["faces"].items():
            for o in objs:
                o.hide_render = hidden or name != face
        n = _step_key(g["dot_keys"], t, None)
        for i, (on, off) in enumerate(g["dots"]):
            for o in on:
                o.hide_render = hidden or n is None or i >= n
            for o in off:
                o.hide_render = hidden or n is None or i < n


def apply_shot_hides(cut, t):
    for gi, g in enumerate(OCCLUDERS):
        hide = SHOT_HIDE.get(("occ", gi, cut), False)
        for o in g["objs"]:
            for oo in _all_children(o):
                oo.hide_render = hide
    for mi, m in enumerate(MOVERS):
        vis = True
        for tv, v in (m.get("vis") or []):
            if t + 1e-6 >= tv:
                vis = v
        hide = (not vis) or SHOT_HIDE.get(("mov", mi, cut), False)
        for o in m["objs"]:
            o.hide_render = hide


def update_cutaways(cam_pos, target=None):
    if target is not None and OCCLUDERS and not SHOT_HIDE and False:
        d = [target[i] - cam_pos[i] for i in range(3)]
        n = max(1e-6, sum(v * v for v in d) ** 0.5)
        end = [target[i] - d[i] / n * 1.2 for i in range(3)]       # stop short of the subject itself
        for g in OCCLUDERS:
            hide = _seg_hits_box(cam_pos, end, g["lo"], g["hi"])
            for o in g["objs"]:
                for oo in _all_children(o):
                    oo.hide_render = hide
    for g in CUTAWAYS:
        d = sum((cam_pos[i] - g["p"][i]) * g["n"][i] for i in range(3))
        hide = d < g["m"]
        for o in g["objs"]:
            for oo in _all_children(o):
                oo.hide_render = hide


def image_panel(path, w, h, glow=1.0, name="picture"):
    """An upright w x h panel (faces +y, centred on its origin) showing a png/jpg: a screen, billboard or poster.
    The image is cropped to the panel's shape (never stretched) and lit by itself (glow 1 = as bright as the
    picture; less for a poster in a dim room), so it reads at night too."""
    img = bpy.data.images.load(path, check_existing=True)
    iw, ih = img.size if img.size[0] else (1, 1)
    ia, pa = iw / float(ih), w / float(h)
    u0, u1, v0, v1 = 0.0, 1.0, 0.0, 1.0
    if ia > pa:                                     # image wider than the panel: crop the sides
        c = (1.0 - pa / ia) / 2.0
        u0, u1 = c, 1.0 - c
    else:                                           # taller: crop top and bottom
        c = (1.0 - ia / pa) / 2.0
        v0, v1 = c, 1.0 - c
    me = bpy.data.meshes.new(name)
    a, b = w / 2.0, h / 2.0
    me.from_pydata([(-a, 0, -b), (-a, 0, b), (a, 0, b), (a, 0, -b)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, (u, v) in enumerate(((u1, v0), (u1, v1), (u0, v1), (u0, v0))):   # seen from +y: picture's left at +x
        uv.data[li].uv = (u, v)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new(name + "_img")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = glow
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    me.materials.append(m)
    return ob


def _sign(p, fps):
    """Floating sign (plan "signs"): bold text on a dark rounded panel, facing the +y camera side, pops in."""
    import sets_school
    x, y, z = p["pos"]
    sz = p.get("size", 1.0)
    root = bpy.data.objects.new("sign", None)
    bpy.context.scene.collection.objects.link(root)
    txt = str(p["text"])
    w = max(2.0, 0.85 * len(txt) * sz + 1.0)
    pan = box("sign_panel", (0, 0, 0), (w, 0.25, 1.7 * sz), emit_mat("sign_panel", "#111827", 1.0), bevel=0.35)
    pan.parent = root
    rim = box("sign_rim", (0, -0.03, 0), (w + 0.3, 0.2, 1.7 * sz + 0.3), emit_mat("sign_rim", p.get("color", "#facc15"), 1.5),
              bevel=0.4)
    rim.parent = root
    t = sets_school.text(txt, (0, 0.2, 0.0), 1.15 * sz, "#ffffff", emit=2.5)   # align_y CENTER already centres it
    t.parent = root
    root.location = (x, y, z)
    root.rotation_euler = (0.0, 0.0, math.radians(p.get("yaw", 0.0)))   # yaw 0 faces +y; yaw 180 faces -y
    s0 = p.get("show", 0.0)
    for (tt, sc) in ((max(0.0, s0 - 0.01), 0.001), (s0, 0.2), (s0 + 0.12, 1.2), (s0 + 0.22, 1.0)):
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=int(round(tt * fps)) + 1)
    return root


def _blink_parts(r, fps):
    """Flashing parts (proplib Kit.box blink=(phase, hz)): key the glow of each over the whole scene, phase 0 and 1
    alternate hz times a second, and give each a small point light that flashes with it."""
    f_end = bpy.context.scene.frame_end
    for ob in _all_children(r):
        if "blink" not in ob.keys():
            continue
        b_ = ob["blink"]
        phase, hz, emit, color = b_["phase"], b_["hz"], b_["emit"], b_["color"]
        bsdf = next(n for n in ob.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        sock = bsdf.inputs["Emission Strength"]
        ld = bpy.data.lights.new("blink_light", "POINT")
        ld.color = hexcol(color)[:3]
        ld.shadow_soft_size = 0.6
        lo = _link(bpy.data.objects.new("blink_light", ld))
        lo.parent = ob
        lo.location = (0, 0, 0.6)
        for f in range(1, f_end + 2):
            on = int(((f - 1) / fps) * hz * 2) % 2 == int(phase)
            sock.default_value = emit if on else 0.0
            sock.keyframe_insert("default_value", frame=f)
            ld.energy = 900.0 if on else 0.0
            ld.keyframe_insert("energy", frame=f)


def prop(p, fps=24):
    if p.get("kind") == "sign":
        r = _sign(p, fps)
        obs = _all_children(r)
        for o in obs:
            o.hide_render = not p["vis"][0][1]
            o.keyframe_insert("hide_render", frame=0)
            for t, v in p["vis"]:
                o.hide_render = not v
                o.keyframe_insert("hide_render", frame=int(round(t * fps)) + 1)
        return r
    if p.get("kind") in ("model", "bus", "turkey", "lib"):
        x, y, z = p.get("pos", (0, 0, 0))
        if p.get("kind") == "lib":                    # prop library (render/proplib.py, core/propinfo.py)
            import proplib
            r = proplib.build(p["prop"])
            r.location = (x, y, z)
            r.rotation_euler = (0, 0, math.radians(p.get("yaw", 0)))
            sc = p.get("scale", 1.0)
            r.scale = (sc, sc, sc)
            if p.get("text") and p["prop"] in getattr(proplib, "LABELS", {}):
                import sets_school
                lx, ly, lz, lsz, lcol = proplib.LABELS[p["prop"]]
                t_ = sets_school.text(str(p["text"]), (lx, ly, lz), lsz, p.get("text_color") or lcol, extrude=0.03)
                t_.parent = r
            if p.get("image") and p["prop"] in getattr(proplib, "SCREENS", {}):
                sx_, sy_, sz_, sw_, sh_, glow_ = proplib.SCREENS[p["prop"]]
                pic = image_panel(p["image"], sw_, sh_, p.get("image_glow", glow_))
                pic.location = (sx_, sy_, sz_)
                pic.parent = r
            _blink_parts(r, fps)
        elif p.get("kind") == "bus":
            import sets_school
            r = sets_school.school_bus((x, y, z), p.get("yaw", 0))
        elif p.get("kind") == "turkey":
            import creatures
            if creatures.is_bug(p.get("style", "turkey")):        # cooties bugs (render/creatures.py)
                r = creatures.build(p["style"], (x, y, z), p.get("yaw", 0), p.get("scale", 1.0))
            else:
                import sets_school
                r = sets_school.turkey((x, y, z), p.get("yaw", 0), p.get("scale", 1.0), p.get("style", "turkey"))
        else:
            r = _models().place(p["id"], (x, y, z), yaw=p.get("yaw", 0), scale=p.get("scale", 1.0),
                                shadows=p.get("shadows", True))
        for key in p.get("path", []):         # animated prop: keys (t, x, y, yaw[, z, pitch]), linear between
            t, px, py, pyaw = key[:4]
            pz = key[4] if len(key) > 4 else z
            pitch = key[5] if len(key) > 5 else 0.0
            r.location = (px, py, pz)
            r.rotation_euler = (math.radians(pitch), 0, math.radians(pyaw))
            f = int(round(t * fps)) + 1
            r.keyframe_insert("location", frame=f)
            r.keyframe_insert("rotation_euler", frame=f)
            if len(key) > 6:                  # 7th value: scale (creatures that grow / shrink)
                r.scale = (key[6],) * 3
                r.keyframe_insert("scale", frame=f)
        wings = [o for o in _all_children(r) if o.name.startswith("bugwing")]
        if wings and p.get("path"):           # buzzing wings: flap on every frame of the path
            t_end = p["path"][-1][0]
            rate = p.get("flap", 7.0)
            for i in range(int(t_end * fps) + 2):
                for w in wings:
                    sx = w.get("side", 1)
                    w.rotation_euler = (0, math.radians(-sx * (30 + 25 * math.sin(i / fps * 2 * math.pi * rate))),
                                        math.radians(sx * 10))           # V-shaped, beating around 30 deg up
                    w.keyframe_insert("rotation_euler", frame=i + 1)
        if p.get("kind") == "turkey" and any(o.name.startswith("kitty_") for o in _all_children(r)):
            _register_rig(r, p, len(MOVERS))            # acting cat: head, legs, tail, face, meow dots per frame
        elif p.get("kind") == "turkey" and any(o.name.startswith("rig_") for o in _all_children(r)):
            _register_joint_rig(r, p)                   # a creature with named joints (grinner): poses per frame
        if p.get("kind") == "turkey" and p.get("path"):
            sc = p.get("scale", 1.0) * (p.get("size_mult", 1.0))
            MOVERS.append(dict(objs=_all_children(r), keys=[(k[0], k[1], k[2], k[4] if len(k) > 4 else z)
                                                             for k in p["path"]], half=(1.6 * sc, 1.6 * sc, 1.9 * sc),
                               vis=p.get("vis")))
        if p.get("vis") and p.get("kind") != "turkey":   # timed visibility keys (turkeys: per-frame, see MOVERS)
            obs = _all_children(r)
            for o in obs:
                o.hide_render = not p["vis"][0][1]
                o.keyframe_insert("hide_render", frame=0)
                for t, v in p["vis"]:
                    o.hide_render = not v
                    o.keyframe_insert("hide_render", frame=int(round(t * fps)) + 1)
                pass                           # constant interpolation is set by blender_render's final pass
        return r
    if p.get("kind", "box") == "box":
        sx, sy, sz = p["size"]
        x, y, z = p["pos"]
        return box(p.get("name") or "prop", (x, y, z + sz / 2), (sx, sy, sz), mat("prop", p.get("color", "#a3a2a5")),
                   p.get("yaw", 0), bevel=p.get("bevel", 0.05))


# ------------------------------------------------------------------ effects
# Every effect is keyed on every frame it lives (no interpolation surprises), hidden outside its life.


def _key_life(ob, f0, f1):
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=max(0, f0 - 1))
    ob.hide_render = False
    ob.keyframe_insert("hide_render", frame=f0)
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=f1 + 1)


def _star_mesh(name, inner=0.16):
    """Flat 4-point star in XY (points at +-1), facing +Z."""
    v = [(0, 0, 0)]
    for k in range(8):
        a = math.pi / 2 * (k / 2)
        r = 1.0 if k % 2 == 0 else inner
        a = math.pi / 4 * k
        v.append((r * math.cos(a), r * math.sin(a), 0))
    f = [(0, 1 + k, 1 + (k + 1) % 8) for k in range(8)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    return me


def _billboard(ob):
    cam = bpy.context.scene.camera
    if cam is None:
        return
    c = ob.constraints.new("TRACK_TO")
    c.target = cam
    c.track_axis = "TRACK_Z"
    c.up_axis = "UP_Y"


def _ease_out(u):
    return 1 - (1 - u) ** 3


def build_effects(data):
    fps = data["fps"]
    rng = random.Random(3)
    puff = mat("puff", "#eeeae6", rough=1.0, emit=0.35, spec=0.1)
    puff["no_haze"] = True
    spark = emit_mat("sparkle", "#ffffff", 9.0)
    arcs = emit_mat("impact", "#ffffff", 2.2, alpha=0.85)
    star_me = None
    k = fps / 30.0            # effect timings are in 30-fps frames
    for e in data.get("effects", []):
        kind = e["kind"]
        f0 = int(round(e["t"] * fps)) + 1
        if kind == "dust":
            n, size = e.get("n", 7), e.get("size", 0.55)
            spread = e.get("spread", 2.0)
            dur = max(4, int(round(e.get("dur", 0.45) * fps)))
            for i in range(n):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
                ob = bpy.context.object
                bpy.ops.object.shade_smooth()
                ob.data.materials.append(puff)
                ob.visible_shadow = False
                a = 2 * math.pi * i / n + rng.uniform(-0.35, 0.35)
                dirv = Vector((math.cos(a), math.sin(a), 0))
                p0 = Vector(e["pos"]) + dirv * 0.45 + Vector((0, 0, 0.25))
                p1 = p0 + dirv * spread * rng.uniform(0.75, 1.15) + Vector((0, 0, rng.uniform(0.35, 0.8)))
                sz = size * rng.uniform(0.75, 1.2)
                _key_life(ob, f0, f0 + dur)
                for f in range(f0, f0 + dur + 1):
                    u = (f - f0) / dur
                    ob.location = p0.lerp(p1, _ease_out(u))
                    grow = min(1.0, 0.45 + u / 0.25 * 0.55)
                    shrink = 1.0 if u < 0.45 else max(0.0, 1 - (u - 0.45) / 0.55) ** 1.5
                    s = sz * grow * shrink
                    ob.scale = (s, s, s * 0.8)
                    ob.keyframe_insert("location", frame=f)
                    ob.keyframe_insert("scale", frame=f)
        elif kind == "sparkle":
            n = e.get("n", 1)
            area = e.get("area", 0.0)
            hold = max(1, int(round(e.get("hold", 3) * k)))
            every = e.get("every", 4.5) * k
            if star_me is None:
                star_me = _star_mesh("star")
                star_me.materials.append(spark)
            for i in range(n):
                fs = f0 + int(round(i * every + (rng.uniform(-1, 1) * k if i else 0)))
                ob = _link(bpy.data.objects.new("sparkle", star_me))
                ob.visible_shadow = False
                _billboard(ob)
                off = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * area if i else Vector()
                ob.location = Vector(e["pos"]) + off
                sz = e.get("size", 0.8) * (rng.uniform(0.6, 1.1) if i else 1.0)
                # pop in at full size, hold, shrink out over 2 frames
                seq = [1.0] * hold + [0.55, 0.22]
                _key_life(ob, fs, fs + len(seq) - 1)
                for j, sc in enumerate(seq):
                    ob.scale = (sz * sc, sz * sc, sz * sc)
                    ob.keyframe_insert("scale", frame=fs + j)
        elif kind == "confetti":                       # paper bits burst up, flutter and fall
            n = e.get("n", 24)
            dur = max(6, int(round(e.get("dur", 1.1) * fps)))
            cols = ("#ef4444", "#facc15", "#22c55e", "#3b82f6", "#ec4899", "#f97316")
            cm = [emit_mat("conf%d" % i, c, 2.2) for i, c in enumerate(cols)]
            for i in range(n):
                bpy.ops.mesh.primitive_cube_add(size=1)
                ob = bpy.context.object
                ob.data.materials.append(cm[i % len(cm)])
                ob.visible_shadow = False
                a = rng.uniform(0, 2 * math.pi)
                sp = rng.uniform(1.2, 3.4)
                v = Vector((math.cos(a) * sp, math.sin(a) * sp, rng.uniform(2.5, 6.0)))
                p0 = Vector(e["pos"])
                spin = rng.uniform(-9, 9)
                s0 = rng.uniform(0.45, 0.8)
                _key_life(ob, f0, f0 + dur)
                for f in range(f0, f0 + dur + 1):
                    u = (f - f0) / fps
                    ob.location = p0 + v * u * (1.0 - 0.35 * min(1.0, u)) + Vector((0, 0, -4.0 * u * u))
                    ob.location.z = max(0.1, ob.location.z)
                    ob.rotation_euler = (spin * u, spin * 0.7 * u, spin * 0.4 * u)
                    fade = 1.0 if (f - f0) < dur * 0.7 else max(0.0, 1 - ((f - f0) - dur * 0.7) / (dur * 0.3))
                    ob.scale = (s0 * fade, s0 * 0.6 * fade, 0.03)
                    ob.keyframe_insert("location", frame=f)
                    ob.keyframe_insert("rotation_euler", frame=f)
                    ob.keyframe_insert("scale", frame=f)
        elif kind == "impact":
            nlines = e.get("n", 7)
            rad = e.get("radius", 1.6)
            frames = max(1, int(round(e.get("frames", 2) * k)))
            style = e.get("style", "burst")
            pos = Vector(e["pos"])
            for i in range(nlines):
                a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / nlines
                span = math.radians(rng.uniform(18, 30))
                me = bpy.data.meshes.new("impact")
                if style == "ground":
                    # thin curved arc lying on the floor
                    seg = 5
                    vs, fs_ = [], []
                    for j in range(seg + 1):
                        t = a - span / 2 + span * j / seg
                        w = 0.07 * math.sin(math.pi * j / seg) + 0.01
                        for rr in (1 - w / 2, 1 + w / 2):
                            vs.append((math.cos(t) * rr, math.sin(t) * rr, 0.0))
                    for j in range(seg):
                        fs_.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
                    me.from_pydata(vs, [], fs_)
                else:
                    # radial streak in the camera plane (billboarded group)
                    r0, r1, w = 0.75, 1.35, 0.045
                    c, s = math.cos(a), math.sin(a)
                    vs = [(c * r0, s * r0, 0), (c * r1 - s * w, s * r1 + c * w, 0), (c * r1 + s * w, s * r1 - c * w, 0)]
                    me.from_pydata(vs, [], [(0, 1, 2)])
                me.materials.append(arcs)
                ob = _link(bpy.data.objects.new("impact", me))
                ob.visible_shadow = False
                ob.location = pos + Vector((0, 0, 0.06 if style == "ground" else 0))
                if style != "ground":
                    _billboard(ob)
                _key_life(ob, f0, f0 + frames - 1)
                for j in range(frames):
                    sc = rad * (1.0 + 0.45 * j / max(1, frames - 1))
                    ob.scale = (sc, sc, sc)
                    ob.keyframe_insert("scale", frame=f0 + j)
        elif kind in POWER_FX:
            POWER_FX[kind](e, f0, fps, rng)


# ------------------------------------------------------------------ power / magic effects
# All take a "color" (any hex), a "pos" [x, y, z] and a start time, so any story can use them: a superpower, a
# spell, a ghost leaving a body, a portal, a shield, a short circuit. Brightness follows the look (bloom makes them
# glow). Optional "light": watts of a coloured point light that lights the people and ground around the effect.


def _ground_z(x, y, z=0.0):
    """Height of the floor under (x, y) (sets have raised paths, stages, grass), so ground effects sit on it."""
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    ok, loc, _n, _i, _ob, _m = sc.ray_cast(dg, (x, y, z + 3.0), (0, 0, -1), distance=6.0)
    return loc[2] if ok else z


def _fx_mat(name, color, strength):
    """Own emission material whose strength can be keyed (fades)."""
    m = emit_mat(name, color, strength)
    em = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
    return m, em.inputs["Strength"]


def _key_strength(sock, frames_vals):
    for f, v in frames_vals:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)


def _fx_light(e, pos, f0, f1, flicker=False, rng=None):
    watts = e.get("light", 0)
    if not watts:
        return
    ld = bpy.data.lights.new("fx_light", "POINT")
    ld.color = hexcol(e.get("color", "#ffffff"))[:3]
    ld.shadow_soft_size = 1.0
    ob = _link(bpy.data.objects.new("fx_light", ld))
    ob.location = Vector(pos) + Vector((0, 0, e.get("light_z", 1.0)))
    fade = max(1, (f1 - f0) // 4)
    keys = [(f0 - 1, 0.0), (f0 + 2, watts), (f1 - fade, watts), (f1 + 1, 0.0)]
    if flicker:
        keys = [(f0 - 1, 0.0)] + [(f, watts * rng.uniform(0.35, 1.0)) for f in range(f0, f1 + 1, 2)] + [(f1 + 1, 0.0)]
    for f, v in keys:
        ld.energy = v
        ld.keyframe_insert("energy", frame=f)


def fx_streaks(e, f0, fps, rng):
    """Light rain: thin glowing bars fall from the sky around pos (a power raining down, magic, meteors).
    t, pos, color, n=30, area=6 (radius, studs), height=16, dur=1.5 (s), length=2.4, width=0.12, speed=28 (studs/s)."""
    n, area, h = e.get("n", 30), e.get("area", 6.0), e.get("height", 16.0)
    dur = max(2, int(round(e.get("dur", 1.5) * fps)))
    ln, w, sp = e.get("length", 2.4), e.get("width", 0.16), e.get("speed", 28.0)
    m = emit_mat("streak", e.get("color", "#ff8fd0"), e.get("strength", 4.0))
    pos = Vector(e["pos"])
    fall = max(2, int(round((h / sp) * fps)))
    for i in range(n):
        fs = f0 + int(rng.uniform(0, max(1, dur - fall)))
        a, r = rng.uniform(0, 2 * math.pi), area * math.sqrt(rng.random())
        x, y = pos.x + math.cos(a) * r, pos.y + math.sin(a) * r
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.object
        ob.data.materials.append(m)
        ob.visible_shadow = False
        ob.scale = (w, w, ln)
        _key_life(ob, fs, fs + fall)
        for f in range(fs, fs + fall + 1):                  # every frame: a straight, even fall
            u = (f - fs) / fall
            ob.location = (x, y, pos.z + h * (1 - u) + ln / 2)
            ob.keyframe_insert("location", frame=f)
        # a short ground glint where it lands
        bpy.ops.mesh.primitive_circle_add(vertices=12, radius=1, fill_type="NGON")
        g = bpy.context.object
        g.data.materials.append(m)
        g.visible_shadow = False
        g.location = (x, y, _ground_z(x, y, pos.z) + 0.04)
        _key_life(g, fs + fall, fs + fall + 3)
        for j, sc in enumerate((0.5, 0.35, 0.2, 0.08)):
            g.scale = (sc, sc, 1)
            g.keyframe_insert("scale", frame=fs + fall + j)
    _fx_light(e, pos + Vector((0, 0, 2)), f0, f0 + dur)


def fx_ring(e, f0, fps, rng):
    """Swirl ring on the ground: spiral arms that spin and spread out, then fade (a landing, a summoning, a portal).
    t, pos, color, radius=3, dur=0.9, arms=3, turns=0.6, width=0.18, spin=1.5 (turns over dur), light=0."""
    rad, arms, turns, wid = e.get("radius", 3.0), e.get("arms", 3), e.get("turns", 0.6), e.get("width", 0.3)
    dur = max(4, int(round(e.get("dur", 0.9) * fps)))
    m, sock = _fx_mat("ring", e.get("color", "#ff8fd0"), e.get("strength", 5.0))
    vs, fs_ = [], []
    seg = 24
    for k in range(arms):
        base = len(vs)
        for j in range(seg + 1):
            u = j / seg
            th = 2 * math.pi * (k / arms + turns * u)
            rr = 0.25 + 0.75 * u
            ww = wid * math.sin(math.pi * min(1.0, u * 1.15)) + 0.01
            for d in (-ww / 2, ww / 2):
                vs.append((math.cos(th) * (rr + d), math.sin(th) * (rr + d), 0.0))
        for j in range(seg):
            a0 = base + 2 * j
            fs_.append((a0, a0 + 1, a0 + 3, a0 + 2))
    base = len(vs)                                  # the thin outer circle
    for j in range(64 + 1):
        th = 2 * math.pi * j / 64
        for rr in (0.97, 1.0):
            vs.append((math.cos(th) * rr, math.sin(th) * rr, 0.0))
    for j in range(64):
        a0 = base + 2 * j
        fs_.append((a0, a0 + 1, a0 + 3, a0 + 2))
    me = bpy.data.meshes.new("ring")
    me.from_pydata(vs, [], fs_)
    me.materials.append(m)
    ob = _link(bpy.data.objects.new("ring", me))
    ob.visible_shadow = False
    pos = Vector(e["pos"])
    ob.location = (pos.x, pos.y, _ground_z(pos.x, pos.y, pos.z) + 0.05)
    _key_life(ob, f0, f0 + dur)
    spin = e.get("spin", 1.5) * 2 * math.pi
    for f in range(f0, f0 + dur + 1):
        u = (f - f0) / dur
        sc = rad * (0.2 + 0.8 * _ease_out(min(1.0, u / 0.6)) + 0.15 * max(0.0, u - 0.6))
        ob.scale = (sc, sc, 1)
        ob.rotation_euler = (0, 0, spin * _ease_out(u))
        ob.keyframe_insert("scale", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)
    st = e.get("strength", 5.0)
    _key_strength(sock, [(f0, st), (f0 + int(dur * 0.55), st), (f0 + dur, 0.0)])
    _fx_light(e, pos, f0, f0 + dur)


def fx_soundwave(e, f0, fps, rng):
    """Sound made visible: n thin glowing rings burst out of pos one after another, always facing the camera,
    growing to radius and fading (a very loud shout or meow). t, pos, color, radius=6, n=4, gap=0.12, dur=0.8,
    width=0.08, strength=4."""
    rad, n, wid = e.get("radius", 6.0), int(e.get("n", 4)), e.get("width", 0.08)
    dur = max(4, int(round(e.get("dur", 0.8) * fps)))
    gap = max(1, int(round(e.get("gap", 0.12) * fps)))
    st = e.get("strength", 4.0)
    pos = Vector(e["pos"])
    for k in range(n):
        m, sock = _fx_mat("soundwave", e.get("color", "#ffffff"), st)
        vs, fs_ = [], []
        seg = 64
        for j in range(seg + 1):
            th = 2 * math.pi * j / seg
            for rr in (1.0 - wid, 1.0):
                vs.append((math.cos(th) * rr, math.sin(th) * rr, 0.0))
        for j in range(seg):
            a0 = 2 * j
            fs_.append((a0, a0 + 1, a0 + 3, a0 + 2))
        me = bpy.data.meshes.new("soundwave")
        me.from_pydata(vs, [], fs_)
        me.materials.append(m)
        ob = _link(bpy.data.objects.new("soundwave", me))
        ob.visible_shadow = False
        ob.location = pos
        _billboard(ob)
        s0 = f0 + k * gap
        _key_life(ob, s0, s0 + dur)
        for f in range(s0, s0 + dur + 1):
            u = (f - s0) / dur
            sc = rad * (0.12 + 0.88 * _ease_out(u))
            ob.scale = (sc, sc, sc)
            ob.keyframe_insert("scale", frame=f)
        _key_strength(sock, [(s0, st), (s0 + int(dur * 0.4), st * 0.8), (s0 + dur, 0.0)])
    _fx_light(e, pos, f0, f0 + dur + gap * n)


def _bolt(name, a, b, rng, jag, depth, mat_):
    """A jagged glowing line from a to b (a lightning bolt), as a curve with a round bevel."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = depth
    cu.bevel_resolution = 1
    pts = [a]
    n = 10
    d = (b - a)
    side = d.orthogonal().normalized()
    up = d.cross(side).normalized()
    for k in range(1, n):
        u = k / n
        zig = 1 if k % 2 else -1                     # alternate sides: sharp zigzag, not a smooth worm
        off = (side * zig * rng.uniform(0.4, 1) + up * rng.uniform(-0.6, 0.6)) * jag * d.length * min(1.0, 2.5 * math.sin(math.pi * u))
        pts.append(a + d * u + off)
    pts.append(b)
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q.x, q.y, q.z, 1)
    cu.materials.append(mat_)
    ob = _link(bpy.data.objects.new(name, cu))
    ob.visible_shadow = False
    return ob


def fx_arcs(e, f0, fps, rng):
    """Electric arcs crackling around pos: new jagged bolts every 2 frames (a power surging, a short circuit, a
    villain's aura). t, pos, color, radius=3, n=4 (bolts at once), dur=1.2, jag=0.16, thick=0.03, light=0.
    "ground": true makes bolts jump from the body to the floor."""
    rad, n = e.get("radius", 3.0), e.get("n", 4)
    dur = max(2, int(round(e.get("dur", 1.2) * fps)))
    m = emit_mat("arc", e.get("color", "#b46bff"), e.get("strength", 7.0))
    core = emit_mat("arc_core", e.get("core", "#f4e8ff"), 2.5)
    pos = Vector(e["pos"])
    step = e.get("every", 2)
    for f in range(f0, f0 + dur, step):
        for i in range(n):
            a = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 1))).normalized()
            b = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 1))).normalized()
            p0 = pos + a * rad * rng.uniform(0.15, 0.45)
            p1 = pos + b * rad * rng.uniform(0.8, 1.1)
            if e.get("ground") and i == 0:
                p1 = Vector((p0.x + rng.uniform(-rad, rad), p0.y + rng.uniform(-rad, rad), pos.z - e.get("ground_drop", 0.0)))
            for mt, th in ((m, e.get("thick", 0.03) * 2.2), (core, e.get("thick", 0.03) * 0.7)):
                ob = _bolt("arc", p0, p1, random.Random(f * 97 + i), e.get("jag", 0.16), th, mt)
                _key_life(ob, f, f + step - 1)
    _fx_light(e, pos, f0, f0 + dur, flicker=True, rng=rng)


def fx_bubble(e, f0, fps, rng):
    """A glowing see-through bubble that swells around pos, pulses, then pops (a shield, a power charging, a
    force field). t, pos, color, radius=2.5, grow=0.35 (s), dur=1.5 (s, total), pulse=0.05, pop=true, light=0."""
    rad = e.get("radius", 2.5)
    dur = max(4, int(round(e.get("dur", 1.5) * fps)))
    grow = max(2, int(round(e.get("grow", 0.35) * fps)))
    col = hexcol(e.get("color", "#b46bff"))
    m = bpy.data.materials.new("bubble")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    rim = nt.nodes.new("ShaderNodeMath")
    rim.operation = "MULTIPLY_ADD"
    rim.inputs[1].default_value = 1.0
    rim.inputs[2].default_value = 0.03               # a faint film over the middle, a bright edge
    nt.links.new(lw.outputs["Facing"], rim.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = col
    st = e.get("strength", 3.0)
    em.inputs["Strength"].default_value = st
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(rim.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
        m.use_transparency_overlap = False
    except Exception:
        pass
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1)
    ob = bpy.context.object
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(m)
    ob.visible_shadow = False
    pos = Vector(e["pos"])
    ob.location = pos
    pop = e.get("pop", True)
    end = f0 + dur
    _key_life(ob, f0, end)
    pulse = e.get("pulse", 0.05)
    for f in range(f0, end + 1):
        j = f - f0
        if j < grow:
            u = j / grow
            sc = rad * (1 + 0.12 * math.sin(math.pi * u)) * _ease_out(u)        # overshoot a little
        elif pop and f > end - 3:
            sc = rad * (1.0 + 0.12 * (f - (end - 3)))
        else:
            sc = rad * (1 + pulse * math.sin(2 * math.pi * 3.0 * j / fps))
        ob.scale = (sc, sc, sc)
        ob.keyframe_insert("scale", frame=f)
    sock = em.inputs["Strength"]
    _key_strength(sock, [(f0, st * 1.6), (f0 + grow, st), (end - 3, st), (end, 0.0 if pop else st * 0.5)])
    _fx_light(e, pos, f0, end)
    if pop and e.get("sparks", True):
        fx_sparks(dict(e, n=e.get("pop_sparks", 16), speed=rad * 3.0, pos=tuple(pos)), end - 2, fps, rng)


def fx_flicker(e, f0, fps, rng):
    """Every light the set built stutters (power surges, a ghost, a villain nearby): for dur seconds each light
    drops to 5-40% on random frames, then comes back. t, dur=1.0 (s), rate=0.5 (share of frames that dip). No pos."""
    dur = max(2, int(round(e.get("dur", 1.0) * fps)))
    rate = e.get("rate", 0.5)
    for ob in list(bpy.data.objects):
        if ob.type != "LIGHT" or ob.name.startswith("fx_"):
            continue
        ld = ob.data
        base = ld.energy
        ld.keyframe_insert("energy", frame=f0 - 1)
        for f in range(f0, f0 + dur, 2):
            ld.energy = base * (rng.uniform(0.05, 0.4) if rng.random() < rate else 1.0)
            ld.keyframe_insert("energy", frame=f)
        ld.energy = base
        ld.keyframe_insert("energy", frame=f0 + dur)
        if ld.animation_data and ld.animation_data.action:
            for fc in getattr(ld.animation_data.action, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def fx_lamp(e, f0, fps, rng):
    """A lamp clicks on and stays on (someone switches on a light): a warm point light at pos that is off before t
    and on from t (2-frame rise) for dur seconds (default: the rest of the shot). light = watts (default 600),
    color (default warm), radius (soft shadow size, default 1.0). Put a "lamp" prop at the same spot."""
    ld = bpy.data.lights.new("fxl_lamp", "POINT")
    ld.color = hexcol(e.get("color", "#ffd9a0"))[:3]
    ld.shadow_soft_size = e.get("radius", 1.0)
    ob = _link(bpy.data.objects.new("fxl_lamp", ld))
    ob.location = Vector(e["pos"])
    w = e.get("light", 600.0)
    f1 = f0 + int(round(e.get("dur", 600.0) * fps))
    for f, v in ((f0 - 1, 0.0), (f0 + 1, w), (f1, w), (f1 + 1, 0.0)):
        ld.energy = v
        ld.keyframe_insert("energy", frame=f)


def fx_portal(e, f0, fps, rng):
    """A swirling portal hole stands open in the air (a villain's power, a summoning, a way to another place).
    t, pos (its centre), color, yaw (deg; 0 = faces +y), radius=2.2, open=0.3 (s), dur=1.6 (s), arms=5, light=0;
    beam_to=[x,y,z] (+ beam_at s after t, beam_dur) shoots a beam from it into someone."""
    rad = e.get("radius", 2.2)
    dur = max(6, int(round(e.get("dur", 1.6) * fps)))
    opn = max(2, int(round(e.get("open", 0.3) * fps)))
    end = f0 + dur
    pos = Vector(e["pos"])
    root = _link(bpy.data.objects.new("portal", None))
    root.location = pos
    root.rotation_euler = (math.radians(90), 0, math.radians(e.get("yaw", 0.0)))
    core_m = mat("portal_core", e.get("core", "#0b0614"), 0.9)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type="NGON")
    core = bpy.context.object
    core.data.materials.append(core_m)
    core.parent = root
    rim_m, rim_s = _fx_mat("portal_rim", e.get("color", "#b46bff"), e.get("strength", 6.0))
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.07, major_segments=48, minor_segments=8)
    rim = bpy.context.object
    rim.data.materials.append(rim_m)
    rim.parent = root
    swirl = []
    sw_m, sw_s = _fx_mat("portal_swirl", e.get("color", "#b46bff"), e.get("strength", 6.0) * 0.6)
    for k in range(e.get("arms", 5)):                       # glowing spiral arms on the face
        cu = bpy.data.curves.new("portal_arm", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.035
        sp = cu.splines.new("POLY")
        pts = 14
        sp.points.add(pts - 1)
        a0 = 2 * math.pi * k / e.get("arms", 5)
        for j in range(pts):
            u = j / (pts - 1)
            a = a0 + u * 2.4
            r = 0.25 + 0.72 * u
            sp.points[j].co = (r * math.cos(a), r * math.sin(a), 0.02, 1)
        ob = _link(bpy.data.objects.new("portal_arm", cu))
        ob.data.materials.append(sw_m)
        ob.parent = root
        swirl.append(ob)
    for ob in [core, rim] + swirl:
        ob.visible_shadow = False
        _key_life(ob, f0, end)
    for f in range(f0, end + 1):
        j = f - f0
        if j < opn:
            sc = rad * _ease_out(j / opn) * (1 + 0.1 * math.sin(math.pi * j / opn))
        elif f > end - 4:
            sc = rad * max(0.02, (end - f) / 4)
        else:
            sc = rad * (1 + 0.03 * math.sin(2 * math.pi * 2.0 * j / fps))
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=f)
        for i, ob in enumerate(swirl):                      # the arms spin
            ob.rotation_euler = (0, 0, -j * 0.35)
            ob.keyframe_insert("rotation_euler", frame=f)
    _fx_light(e, pos, f0, end)
    if e.get("beam_to"):
        b0 = f0 + int(round(e.get("beam_at", 0.4) * fps))
        fx_beam(dict(color=e.get("color", "#b46bff"), pos=tuple(pos), to=e["beam_to"], dur=e.get("beam_dur", 0.8),
                     width=e.get("beam_width", 0.45), light=e.get("beam_light", 0)), b0, fps, rng)


def fx_beam(e, f0, fps, rng):
    """A thick glowing beam from pos to `to` (a power being fired into someone, a laser, a tractor beam): it shoots
    out over 3 frames, wobbles, then thins away. t, pos, to=[x,y,z], color, width=0.45, dur=0.8 (s), light=0."""
    a, b = Vector(e["pos"]), Vector(e["to"])
    d = b - a
    ln = d.length
    dur = max(4, int(round(e.get("dur", 0.8) * fps)))
    w = e.get("width", 0.45)
    m_out, s_out = _fx_mat("beam", e.get("color", "#b46bff"), e.get("strength", 5.0))
    m_in, s_in = _fx_mat("beam_core", e.get("core", "#f4e8ff"), 3.0)
    obs = []
    for (mm, ww) in ((m_out, w), (m_in, w * 0.4)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.0, depth=1.0)
        ob = bpy.context.object
        ob.data.materials.append(mm)
        ob.visible_shadow = False
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = d.to_track_quat("Z", "Y")
        _key_life(ob, f0, f0 + dur)
        for f in range(f0, f0 + dur + 1):
            j = f - f0
            grow = min(1.0, (j + 1) / 3)
            thin = 1.0 if j < dur - 4 else max(0.05, (f0 + dur - f) / 4)
            wob = 1 + 0.15 * math.sin(j * 1.9)
            ob.scale = (ww * thin * wob, ww * thin * wob, ln * grow)
            ob.location = a + d * (grow / 2)
            ob.keyframe_insert("scale", frame=f)
            ob.keyframe_insert("location", frame=f)
        obs.append(ob)
    _fx_light(dict(e, light=e.get("light", 0)), b, f0, f0 + dur)


def fx_sparks(e, f0, fps, rng):
    """Glowing sparks burst out of pos, fall and fade (a hit, a short circuit, a power's leftover).
    t, pos, color, n=24, speed=7 (studs/s), dur=0.8, size=0.16, up=0.6 (how much they go up), gravity=14."""
    n = e.get("n", 24)
    dur = max(3, int(round(e.get("dur", 0.8) * fps)))
    m = emit_mat("spark", e.get("color", "#ffd27a"), e.get("strength", 6.0))
    pos = Vector(e["pos"])
    sp, size, up, gr = e.get("speed", 7.0), e.get("size", 0.16), e.get("up", 0.6), e.get("gravity", 14.0)
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
        ob = bpy.context.object
        ob.data.materials.append(m)
        ob.visible_shadow = False
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 1) * up + up * 0.5)).normalized()
        v = d * sp * rng.uniform(0.5, 1.2)
        life = int(dur * rng.uniform(0.6, 1.0))
        _key_life(ob, f0, f0 + life)
        for f in range(f0, f0 + life + 1):
            u = (f - f0) / fps
            p = pos + v * u + Vector((0, 0, -0.5 * gr * u * u))
            p.z = max(pos.z - 50, p.z)
            ob.location = p
            sc = size * (1 - (f - f0) / (life + 1)) ** 0.7
            ob.scale = (sc, sc, sc)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)


POWER_FX = dict(streaks=fx_streaks, ring=fx_ring, arcs=fx_arcs, bubble=fx_bubble, sparks=fx_sparks, portal=fx_portal, beam=fx_beam,
                flicker=fx_flicker, soundwave=fx_soundwave, lamp=fx_lamp)
try:                                                 # more effects in fx_more.py (coin pops, coin rain, ...)
    import fx_more as _fx_more
    POWER_FX.update(_fx_more.FX)
except ModuleNotFoundError as _e:
    if _e.name != "fx_more":
        raise


def update_effects(frame, data, fr):
    pass
