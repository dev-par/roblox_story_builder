"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


def _clear_m(color, alpha):
    key = ("clear", color, alpha)
    if key not in _MATS:
        m = S.mat("prop_clear_%s" % color.strip("#"), color, 0.05, 0.0, 0.6)
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
        _MATS[key] = m
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05, alpha=None, blink=None):
        """alpha (0-1): see-through (clear plastic, glass); None = solid.
        blink=(phase 0|1, hz): the part flashes (emit <-> off, phase 0 and 1 alternate, hz = swaps per second / 2);
        the renderer keys it over the whole scene (sets.prop -> _blink_parts) and gives it a small point light."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        ob = self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)
        if alpha is not None:
            ob.data.materials.clear()
            ob.data.materials.append(_clear_m(color, alpha))
            ob.visible_shadow = False
        if blink is not None:
            ob.data.materials[0] = ob.data.materials[0].copy()          # own material: its glow is keyed alone
            ob["blink"] = {"phase": float(blink[0]), "hz": float(blink[1]), "emit": float(emit), "color": color}
        return ob

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def slip(k):                          # a paper slip with a name on it (prop "text"; faces +y), card 1.8 x 1.0, bottom
    k.box((1.8, 0.05, 1.0), (0, 0, 0.5), "#fbf7ea", rough=0.7, bevel=0.01)      #   at z 0; held: "hold" item
    k.box((1.8, 0.055, 0.03), (0, 0, 0.5), "#e2dccb", bevel=0.0)                 #   "slip:BENJI" (arm raised)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def frying_pan(k):                    # held by the handle (origin = grip, handle runs +y), a pancake in the pan
    k.box((0.16, 1.6, 0.12), (0, 0.8, 0.0), "#3a2a20", bevel=0.04)
    k.cyl(0.95, 0.22, (0, 2.45, 0.0), "#2b2f36", sides=28, bevel=0.05)
    k.cyl(0.78, 0.05, (0, 2.45, 0.1), "#14161a", sides=28, bevel=0.0)
    k.cyl(0.62, 0.14, (0, 2.45, 0.2), "#d9a441", sides=24, bevel=0.05)           # the pancake


def pancake_stack(k):                 # a plate with a tall stack of pancakes and a pat of butter
    k.cyl(1.0, 0.08, (0, 0, 0.04), "#f1f5f9", sides=28, bevel=0.02)
    for i in range(5):
        k.cyl(0.7 - 0.01 * i, 0.16, (0, 0, 0.16 + i * 0.17), "#d9a441" if i % 2 == 0 else "#e8b95a", sides=24, bevel=0.05)
    k.box((0.22, 0.22, 0.1), (0.05, 0.0, 1.06), "#fde68a", bevel=0.03)


def stove(k):                         # a kitchen stove: a low counter with two burners, an oven door and knobs
    k.box((4.0, 2.4, 2.6), (0, 0, 1.3), "#e5e7eb", bevel=0.08)
    k.box((4.04, 2.44, 0.12), (0, 0, 2.64), "#374151", bevel=0.03)
    for x in (-0.95, 0.95):
        k.cyl(0.62, 0.06, (x, -0.1, 2.72), "#111827", sides=20, bevel=0.0)
        k.cyl(0.4, 0.04, (x, -0.1, 2.77), "#f97316", sides=20, bevel=0.0, emit=0.6)
    k.box((3.0, 0.1, 1.2), (0, 1.22, 1.2), "#9ca3af", bevel=0.05)
    for x in (-1.2, -0.4, 0.4, 1.2):
        k.cyl(0.12, 0.1, (x, 1.24, 2.25), "#111827", sides=12, bevel=0.0)


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def chair(k):                         # a sturdy wooden armchair (porch, park, living room), seat top at z 1.6
    wood, dark = "#8b5a2b", "#6b4220"
    for x in (-0.95, 0.95):
        k.box((0.24, 0.24, 1.5), (x, 0.8, 0.75), dark, bevel=0.05)                       # front legs
        k.box((0.24, 0.24, 3.9), (x, -0.85, 1.95), dark, rot=(-6, 0, 0), bevel=0.05)     # back legs up into the back
        k.box((0.22, 1.8, 0.2), (x, 0.0, 2.45), wood, bevel=0.06)                        # arm rests
        k.box((0.18, 0.18, 0.85), (x, 0.75, 2.0), dark, bevel=0.04)                      # arm posts
    k.box((2.1, 1.9, 0.26), (0, 0, 1.47), wood, bevel=0.07)                              # seat
    for z in (2.3, 2.95, 3.6):
        k.box((1.7, 0.16, 0.36), (0, -0.92 - (z - 2.3) * 0.08, z), wood, rot=(-6, 0, 0), bevel=0.05)   # back slats


def lawn_chair(k):                    # a folding lawn chair (picnics, crowds outdoors, ceremonies), seat top 1.4
    frame, web = "#d1d5db", "#2563eb"
    for x in (-0.95, 0.95):
        k.box((0.14, 0.14, 1.6), (x, 0.7, 0.7), frame, rot=(12, 0, 0), bevel=0.03)
        k.box((0.14, 0.14, 3.4), (x, -0.75, 1.6), frame, rot=(-12, 0, 0), bevel=0.03)
        k.box((0.14, 1.6, 0.14), (x, 0.0, 2.1), frame, bevel=0.03)
    k.box((1.9, 1.6, 0.12), (0, 0.05, 1.33), web, rough=0.9, bevel=0.02)
    k.box((1.9, 0.12, 1.5), (0, -0.95, 2.35), web, rot=(-12, 0, 0), rough=0.9, bevel=0.02)


def bed(k):                           # a single bed: head at -y (headboard), foot posts at +y; top of the mattress z 2.1
    frame, sheet, pillow, mat_ = "#1e2a44", "#3d6fa8", "#f4f6fb", "#e9ecef"
    for x in (-1.9, 1.9):
        k.box((0.3, 0.3, 4.4), (x, -3.55, 2.2), frame, bevel=0.06)                        # head posts
        k.box((0.3, 0.3, 3.0), (x, 3.55, 1.5), frame, bevel=0.06)                         # foot posts
        k.box((0.18, 7.1, 0.3), (x, 0.0, 1.0), frame, bevel=0.04)                         # side rails
    k.box((3.8, 0.18, 1.6), (0, -3.55, 3.2), frame, bevel=0.04)                           # headboard
    k.box((3.8, 0.18, 0.5), (0, 3.55, 2.5), frame, bevel=0.04)                            # foot rail
    k.box((3.6, 7.0, 0.7), (0, 0.0, 1.45), mat_, rough=0.8, bevel=0.1)                    # mattress
    k.box((3.75, 5.0, 0.3), (0, 1.0, 1.95), sheet, rough=0.85, bevel=0.1)                 # blanket
    k.box((2.6, 1.3, 0.45), (0, -2.6, 2.05), pillow, rough=0.85, bevel=0.18)


def bassinet(k):                      # a baby's hospital bassinet: a pale clear tub on four legs, a name card; tub floor z 3.0
    leg, tub, card = "#1e2a44", "#cfe3f2", "#ffffff"
    for (x, y) in ((-1.2, -0.9), (1.2, -0.9), (-1.2, 0.9), (1.2, 0.9)):
        k.cyl(0.09, 2.6, (x, y, 1.3), leg)
    k.box((3.0, 2.3, 0.25), (0, 0, 2.7), "#b7c9d6", rough=0.3, bevel=0.06)                # base tray
    for (sx, sy, x, y) in ((3.0, 0.12, 0, -1.1), (3.0, 0.12, 0, 1.1), (0.12, 2.3, -1.45, 0), (0.12, 2.3, 1.45, 0)):
        k.box((sx, sy, 1.1), (x, y, 3.35), tub, rough=0.08, bevel=0.03, alpha=0.28)       # clear sides
    k.box((2.6, 1.9, 0.35), (0, 0, 3.0), "#f8fafc", rough=0.9, bevel=0.1)                 # little mattress
    k.box((1.2, 0.06, 0.5), (0, 1.18, 3.3), card, bevel=0.02)                             # name card
    k.box((0.9, 0.03, 0.14), (0, 1.22, 3.3), "#2563eb", bevel=0.0)


def fire_helmet(k):                   # a red firefighter's helmet with a wide back brim and a gold badge (on a table)
    k.sphere(0.55, (0, 0, 0.35), "#d62828", scale=(1, 1.15, 0.8), rough=0.3)
    k.cyl(0.85, 0.08, (0, 0.15, 0.12), "#b91c1c", r2=0.8, rough=0.35)
    k.box((0.45, 0.06, 0.5), (0, -0.62, 0.45), "#facc15", rot=(-15, 0, 0), rough=0.3, bevel=0.03)


def toy_shelf(k):                     # a wall shelf with three wooden bear toys (nursery, kid's room); hang it at z ~5.5
    k.box((3.6, 0.7, 0.16), (0, 0, 0), "#e7e0d6", bevel=0.03)
    for (x, c) in ((-1.1, "#b9824d"), (0.0, "#d8b07a"), (1.1, "#e7a3a3")):
        k.sphere(0.34, (x, 0, 0.42), c, rough=0.6)
        k.sphere(0.26, (x, 0, 0.95), c, rough=0.6)
        for ex in (-0.16, 0.16):
            k.sphere(0.09, (x + ex, 0, 1.17), c, rough=0.6)


def bunting(k):                       # a string of pastel triangle flags, 8 wide (parties, nurseries, fairs); hang at z ~7
    k.box((8.2, 0.03, 0.03), (0, 0, 0), "#9ca3af", bevel=0.0)
    for i, c in enumerate(("#fbcfe8", "#bfdbfe", "#fde68a", "#bbf7d0", "#ddd6fe", "#fecaca", "#bae6fd", "#fef08a")):
        x = -3.6 + i * 1.03
        k.box((0.75, 0.04, 0.75), (x, 0, -0.42), c, rot=(0, 45, 0), bevel=0.0)


def stopwatch(k):                     # a big silver stopwatch standing on its edge, face toward +y (a red zone on the dial)
    k.cyl(0.62, 0.28, (0, 0, 0.7), "#cfd3da", rot=(90, 0, 0), rough=0.25)
    k.cyl(0.52, 0.30, (0, 0.01, 0.7), "#fbfbf6", rot=(90, 0, 0), rough=0.5)
    k.cyl(0.14, 0.2, (0, 0, 1.45), "#aab0ba", rough=0.25)                          # crown
    k.cyl(0.08, 0.16, (0.45, 0, 1.28), "#aab0ba", rot=(0, 40, 0), rough=0.25)      # side button
    for a_ in range(0, 360, 30):
        import math as _m
        k.box((0.04, 0.03, 0.09), (_m.sin(_m.radians(a_)) * 0.44, 0.17, 0.7 + _m.cos(_m.radians(a_)) * 0.44),
              "#222222", rot=(0, -a_, 0), bevel=0.0)
    for a_ in range(-60, 31, 12):                                                   # the red danger zone
        import math as _m
        k.box((0.05, 0.03, 0.1), (_m.sin(_m.radians(a_)) * 0.36, 0.175, 0.7 + _m.cos(_m.radians(a_)) * 0.36),
              "#d02020", rot=(0, -a_, 0), bevel=0.0)
    k.box((0.04, 0.03, 0.4), (0.02, 0.19, 0.86), "#d02020", rot=(0, 25, 0), bevel=0.0)   # running hand
    k.cyl(0.06, 0.05, (0, 0.2, 0.7), "#222222", rot=(90, 0, 0), bevel=0.0)
    k.cyl(0.4, 0.2, (0, 0, 0.25), "#9aa0aa", rough=0.3)                             # little stand


def alarm_clock(k):                   # a round alarm clock with two bells and legs, face toward +y; glows softly
    k.cyl(0.55, 0.45, (0, 0, 0.75), "#d94a3a", rot=(90, 0, 0), rough=0.35)
    k.cyl(0.46, 0.47, (0, 0.01, 0.75), "#fbfbf6", rot=(90, 0, 0), rough=0.5)
    for sx in (-1, 1):
        k.cyl(0.2, 0.1, (sx * 0.4, 0, 1.28), "#c9ced6", rot=(0, sx * 25, 0), r2=0.05, rough=0.25)
        k.cyl(0.07, 0.3, (sx * 0.3, 0, 0.12), "#2a2a2a", rot=(0, sx * 20, 0), bevel=0.0)
    k.box((0.05, 0.03, 0.34), (0, 0.25, 0.9), "#222222", bevel=0.0)
    k.box((0.3, 0.03, 0.05), (0.14, 0.25, 0.75), "#222222", bevel=0.0)


def pillow(k):                        # a plump white pillow lying flat
    k.box((2.2, 1.4, 0.55), (0, 0, 0.3), "#f6f5fa", rough=0.9, bevel=0.22)


def wall_clock(k):                    # a round wall clock (face toward +y); hang it on a wall
    k.cyl(0.8, 0.15, (0, 0, 0), "#1f2937", rot=(90, 0, 0))
    k.cyl(0.7, 0.17, (0, 0.01, 0), "#ffffff", rot=(90, 0, 0))
    k.box((0.07, 0.04, 0.5), (0, 0.11, 0.2), "#111827", bevel=0.0)
    k.box((0.4, 0.04, 0.07), (0.18, 0.11, 0), "#111827", bevel=0.0)


def notice_board(k):                  # a white sign board on two posts (face toward +y); words go on it with "text"
    for x in (-2.4, 2.4):
        k.box((0.3, 0.3, 6.6), (x, -0.1, 3.3), "#9ca3af", rough=0.4, bevel=0.04)
    k.box((6.2, 0.25, 3.4), (0, 0, 5.0), "#2563eb", rough=0.5, bevel=0.05)                # blue rim
    k.box((5.8, 0.3, 3.0), (0, 0.02, 5.0), "#ffffff", rough=0.6, bevel=0.03)


def billboard(k):                     # a big roadside billboard on steel legs (face toward +y), 16 x 8, bottom at z 8
    for x in (-5.0, 5.0):
        k.box((0.5, 0.5, 9.0), (x, -0.3, 4.5), "#4b5563", rough=0.5, bevel=0.05)
    k.box((16.4, 0.5, 8.4), (0, 0, 12.2), "#e5e7eb", rough=0.5, bevel=0.05)
    k.box((16.0, 0.4, 8.0), (0, 0.1, 12.2), "#fde68a", rough=0.6, bevel=0.03)
    k.box((16.4, 1.4, 0.2), (0, 0.6, 7.9), "#6b7280", rough=0.5, bevel=0.03)              # catwalk
    k.cyl(2.2, 0.15, (-4.0, 0.35, 12.6), "#f59e0b", rot=(90, 0, 0), emit=0.6)                # art: a smiling sun
    for i in range(10):
        a_ = 2 * math.pi * i / 10
        k.box((0.35, 0.1, 1.1), (-4.0 + 2.9 * math.cos(a_), 0.33, 12.6 + 2.9 * math.sin(a_)), "#fbbf24",
              rot=(0, -math.degrees(a_) + 90, 0), emit=0.6, bevel=0.0)
    for ex in (-0.7, 0.7):
        k.box((0.3, 0.1, 0.45), (-4.0 + ex, 0.45, 13.1), "#3f2a14", bevel=0.0)
    k.box((1.6, 0.1, 0.25), (-4.0, 0.45, 11.9), "#3f2a14", bevel=0.0)


def rock_golem(k):                    # a giant rock monster (villain, giant, golem): tumbled grey blocks with glowing
    import random                     # teal cracks; ~10 tall, faces +y. Fly it with a "path"; scale 1-3.
    r = random.Random(11)
    greys = ("#4b5563", "#596270", "#3f4652", "#6b7280")
    def chunk(cx, cy, cz, s_):
        k.box((s_ * r.uniform(0.8, 1.2), s_ * r.uniform(0.8, 1.2), s_ * r.uniform(0.8, 1.2)), (cx, cy, cz),
              r.choice(greys), rot=(r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(-25, 25)), rough=0.9, bevel=0.08)
    for i in range(14):                                                                  # body
        chunk(r.uniform(-1.6, 1.6), r.uniform(-1.0, 1.0), 4.0 + r.uniform(-1.8, 2.4), r.uniform(1.2, 2.0))
    for i in range(5):                                                                   # head
        chunk(r.uniform(-0.6, 0.6), r.uniform(-0.3, 0.5), 8.0 + r.uniform(-0.4, 0.6), r.uniform(0.8, 1.2))
    for sx in (-1, 1):                                                                   # arms and legs
        for j in range(4):
            chunk(sx * (2.6 + j * 0.25), r.uniform(-0.3, 0.3), 5.6 - j * 1.1, r.uniform(0.8, 1.2))
        for j in range(3):
            chunk(sx * 1.0, r.uniform(-0.3, 0.3), 1.8 - j * 0.9, r.uniform(0.8, 1.1))
    for i in range(7):                                                                   # glowing cracks
        k.box((0.12, 0.1, r.uniform(1.0, 2.2)), (r.uniform(-1.4, 1.4), 1.25, 3.5 + r.uniform(-1.5, 2.5)), "#2dd4bf",
              rot=(0, r.uniform(-30, 30), 0), emit=4.0, bevel=0.0)
    for ex in (-0.35, 0.35):
        k.box((0.25, 0.1, 0.18), (ex, 0.85, 8.2), "#5eead4", emit=6.0, bevel=0.0)


def birthday_cake(k):                 # a white two-tier birthday cake with lit candles (on a table, z = table top)
    k.cyl(1.0, 0.8, (0, 0, 0.4), "#fdf2f8", rough=0.6)
    k.cyl(0.7, 0.6, (0, 0, 1.1), "#ffffff", rough=0.6)
    k.torus(1.0, 0.08, (0, 0, 0.8), "#f9a8d4", rough=0.6)
    for i in range(5):
        a_ = 2 * math.pi * i / 5
        x, y = 0.4 * math.cos(a_), 0.4 * math.sin(a_)
        k.cyl(0.04, 0.45, (x, y, 1.62), "#93c5fd")
        k.sphere(0.07, (x, y, 1.9), "#fde68a", scale=(1, 1, 1.6), emit=6.0)


def party_table(k):                   # a long white party table with a bowl of snacks, cups and a wrapped gift; top z 3
    k.box((7.0, 3.0, 0.25), (0, 0, 2.9), "#f8fafc", rough=0.4, bevel=0.05)
    for (x, y) in ((-3.2, -1.2), (3.2, -1.2), (-3.2, 1.2), (3.2, 1.2)):
        k.box((0.35, 0.35, 2.8), (x, y, 1.4), "#9ca3af", rough=0.5, bevel=0.04)
    k.cyl(0.8, 0.45, (-0.6, 0.2, 3.25), "#ffffff", r2=0.95, rough=0.4)
    for i in range(6):
        k.sphere(0.22, (-0.6 + 0.35 * math.cos(i), 0.2 + 0.35 * math.sin(i), 3.5), "#e0a458", rough=0.8)
    k.box((1.0, 0.8, 0.8), (1.0, 0.0, 3.43), "#facc15", rot=(0, 0, 15), rough=0.5, bevel=0.05)
    for (x, y, c) in ((2.6, 0.6, "#86efac"), (-2.6, -0.5, "#c4b5fd"), (2.3, -0.8, "#fda4af")):
        k.cyl(0.25, 0.55, (x, y, 3.3), c, rough=0.5)
    for (x, y) in ((-2.0, 0.8), (0.4, -0.9), (2.0, 0.9)):
        k.cyl(0.45, 0.05, (x, y, 3.05), "#ffffff", rough=0.4)


def crate(k):                         # a sturdy wooden crate, 3 x 3 x 1.8 (a seat, a step, a stand); top z 1.8
    k.box((3.0, 3.0, 1.8), (0, 0, 0.9), "#a86b3c", rough=0.8, bevel=0.06)
    for z in (0.45, 1.35):
        k.box((3.05, 3.05, 0.12), (0, 0, z), "#8a5530", rough=0.8, bevel=0.02)


_BALLOON = [0]


def balloon(k):                       # a party balloon on a string; each one built takes the next colour; top ~z 9
    cols = ("#f9a8d4", "#93c5fd", "#c4b5fd", "#fde68a", "#86efac", "#fca5a5")
    _BALLOON[0] += 1
    k.sphere(0.55, (0, 0, 8.3), cols[_BALLOON[0] % len(cols)], scale=(1, 1, 1.2), rough=0.25)
    k.box((0.02, 0.02, 5.5), (0, 0, 4.9), "#e5e7eb", bevel=0.0)


def headstone(k):                     # a rounded grey headstone on a grass mound with flowers (face toward +y); text
    k.box((2.6, 0.6, 3.0), (0, 0, 1.6), "#9ca3af", rough=0.85, bevel=0.08)             #   = engraved name / dates
    k.cyl(1.3, 0.6, (0, 0, 3.1), "#9ca3af", rot=(90, 0, 0), rough=0.85)
    k.box((3.4, 1.4, 0.4), (0, 0.3, 0.2), "#8b929c", rough=0.9, bevel=0.06)
    k.sphere(1.6, (0, 1.8, 0.0), "#4d8f2f", scale=(1.1, 1.3, 0.25), rough=0.9)
    for (x, c) in ((-0.8, "#f472b6"), (0.0, "#fde047"), (0.8, "#f9fafb")):
        k.cyl(0.03, 0.6, (x, 0.9, 0.5), "#3f7d22")
        k.sphere(0.16, (x, 0.9, 0.85), c, rough=0.6)


def lantern(k):                       # a glowing lantern on a short pole, carried in one hand (held: "lantern")
    k.cyl(0.05, 1.6, (0, 0, 0.8), "#3f7d22")
    k.sphere(0.35, (0, 0, 1.75), "#fffbe6", emit=7.0)
    k.cyl(0.2, 0.08, (0, 0, 2.12), "#374151")


def cottage(k):                       # a small red-brick cottage with a dark roof and a white door (faces +y), ~8 tall;
    k.box((7.0, 6.0, 5.0), (0, 0, 2.5), "#8b2f24", rough=0.9, bevel=0.05)     #   floats nicely in dream shots
    for z in (1.0, 2.0, 3.0, 4.0):
        k.box((7.05, 6.05, 0.06), (0, 0, z), "#6e241c", rough=0.9, bevel=0.0)
    for sx in (-1, 1):
        k.box((4.6, 6.8, 0.35), (sx * 1.75, 0, 6.2), "#3b3f4a", rot=(0, sx * 38, 0), rough=0.8, bevel=0.03)
    k.box((1.4, 0.2, 2.6), (0.0, 3.05, 1.3), "#e5e7eb", rough=0.6, bevel=0.03)
    k.box((1.1, 0.2, 1.1), (-2.2, 3.05, 3.0), "#fde68a", emit=1.5, bevel=0.02)


def grocery_bag(k):                   # a brown paper grocery bag with a loaf and a milk carton sticking out (held)
    k.box((1.3, 0.9, 1.5), (0, 0, 0), "#b08350", rough=0.9, bevel=0.03)
    k.box((0.5, 0.5, 0.9), (0.3, 0.05, 0.9), "#f8fafc", rough=0.5, bevel=0.03)          # milk carton
    k.box((0.52, 0.52, 0.2), (0.3, 0.05, 1.42), "#60a5fa", rough=0.5, bevel=0.02)
    k.box((0.45, 0.8, 0.45), (-0.3, 0.0, 0.85), "#d9a55b", rot=(0, 0, 20), rough=0.8, bevel=0.15)  # bread


def tv_screen(k):                     # a big flat TV on a low stand (faces +y), screen 6.4 x 3.6 at z ~4.4, lit: shows a
    k.box((7.4, 1.6, 1.6), (0, 0, 0.8), "#3b2f2a", rough=0.6, bevel=0.05)               #   smiling sun; "text" = caption
    k.box((6.8, 0.3, 4.0), (0, 0, 4.0), "#111827", rough=0.3, bevel=0.04)
    k.box((6.4, 0.1, 3.6), (0, 0.16, 4.0), "#fde68a", emit=1.8, bevel=0.0)
    k.cyl(0.8, 0.05, (0, 0.24, 4.6), "#f59e0b", rot=(90, 0, 0), emit=2.5)
    for i in range(8):
        a_ = 2 * math.pi * i / 8
        k.box((0.12, 0.05, 0.45), (1.15 * math.cos(a_), 0.24, 4.6 + 1.15 * math.sin(a_)), "#fbbf24",
              rot=(0, -math.degrees(a_) + 90, 0), emit=2.5, bevel=0.0)
    k.box((6.4, 0.06, 0.8), (0, 0.22, 2.6), "#ffffff", emit=1.5, bevel=0.0)              # caption strip


def police_car(k):                    # a blocky police car, 9 long (x, front at +x) x 4.4 wide, 3.6 tall; the roof red and
    navy, white = "#0f1a3a", "#f1f5f9"                                                   #   blue lights FLASH (blink)
    k.box((9.0, 4.0, 1.5), (0, 0, 1.25), navy, rough=0.4, bevel=0.18)                    # lower body
    k.box((9.04, 4.04, 0.55), (0, 0, 1.3), white, rough=0.4, bevel=0.05)                 # white door stripe
    k.box((4.6, 3.6, 1.05), (-0.5, 0, 2.77), navy, rough=0.4, bevel=0.15)                # cabin
    k.box((4.65, 3.65, 0.2), (-0.5, 0, 3.2), white, rough=0.4, bevel=0.05)               # white roof
    k.box((3.6, 3.7, 0.7), (-0.5, 0, 2.75), "#7aa6d8", rough=0.05, bevel=0.04)           # side windows
    k.box((0.1, 3.3, 0.6), (1.8, 0, 2.75), "#7aa6d8", rough=0.05, bevel=0.02)            # windscreen
    k.box((0.1, 3.3, 0.6), (-2.8, 0, 2.75), "#4b6f9c", rough=0.05, bevel=0.02)           # rear window
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(0.85, 0.7, (sx * 2.9, sy * 2.15, 0.85), "#14161c", rot=(90, 0, 0), rough=0.8)
            k.cyl(0.4, 0.74, (sx * 2.9, sy * 2.15, 0.85), "#9ca3af", rot=(90, 0, 0), rough=0.4)
    for sy in (-1, 1):
        k.box((0.12, 0.9, 0.45), (4.5, sy * 1.35, 1.6), "#fff6c8", emit=6.0, bevel=0.02)  # headlights
        k.box((0.12, 0.8, 0.35), (-4.5, sy * 1.45, 1.6), "#b91c1c", emit=1.5, bevel=0.02) # tail lights
    k.box((9.1, 0.3, 0.5), (0, 0, 0.6), "#111827", bevel=0.05)                           # bumper strip
    k.box((1.3, 3.2, 0.12), (-0.5, 0, 3.36), "#0b0b10", bevel=0.02)                      # light bar base
    k.box((1.0, 1.4, 0.34), (-0.5, -0.8, 3.52), "#ef2b2b", emit=14.0, bevel=0.04, blink=(0, 4.0))   # red
    k.box((1.0, 1.4, 0.34), (-0.5, 0.8, 3.52), "#2b5bff", emit=14.0, bevel=0.04, blink=(1, 4.0))    # blue


def lab_chair(k):                     # a white padded lab chair on a pedestal with wires hanging from above (faces +y);
    k.cyl(0.7, 1.4, (0, 0, 0.7), "#9ca3af", rough=0.4)                                  #   seat z 2.0
    k.box((3.0, 3.0, 0.7), (0, 0, 1.75), "#f3f4f6", rough=0.5, bevel=0.25)
    k.box((3.0, 0.8, 4.2), (0, -1.3, 3.9), "#f3f4f6", rot=(-8, 0, 0), rough=0.5, bevel=0.25)
    for sx in (-1, 1):
        k.box((0.6, 2.6, 0.5), (sx * 1.6, 0.1, 2.75), "#e5e7eb", rough=0.5, bevel=0.15)
    k.cyl(2.2, 0.5, (0, -0.4, 12.0), "#e5e7eb", rough=0.4)                              # ring lamp above
    k.cyl(1.9, 0.1, (0, -0.4, 11.72), "#ffffff", emit=6.0)
    for i in range(10):                                                                  # wires down to the head
        a_ = 2 * math.pi * i / 10
        x, y = 1.2 * math.cos(a_), -0.4 + 1.2 * math.sin(a_)
        k.box((0.07, 0.07, 6.2), (x * 0.7, y * 0.7 - 0.1, 8.6), "#111827", rot=(-math.sin(a_) * 8, math.cos(a_) * 8, 0),
              bevel=0.0)


# where a picture goes when a plan gives a prop "image" (a png/jpg path): (x, y, z centre, width, height, glow), in the
# prop's own space, facing +y. The picture fills the area, cropped to fit (never stretched).
SCREENS = {"tv_screen": (0.0, 0.5, 4.0, 6.4, 3.6, 1.3), "billboard": (0.0, 0.7, 12.2, 16.0, 8.0, 1.5),
           "picture": (0.0, 0.13, 2.8, 4.0, 5.2, 0.7), "screen_panel": (0.0, 0.2, 4.8, 16.0, 9.0, 1.4),
           "cereal_box": (0.0, 0.42, 1.25, 1.9, 2.0, 0.8), "lunchbox": (0.0, 0.52, 0.85, 2.0, 1.4, 0.8)}


def screen_panel(k):                  # a flat screen / jumbotron / sign face (faces +y), 16 x 9, bottom at z 0: hang it on
    k.box((16.6, 0.3, 9.6), (0, 0, 4.8), "#111827", rough=0.5, bevel=0.05)  #   a building or over a billboard with
    k.box((16.0, 0.1, 9.0), (0, 0.12, 4.8), "#0b1020", emit=0.3, bevel=0.0)  #   pos z; "image" = what it shows


def cereal_box(k):                    # a tall cereal box (faces +y), 2.2 x 0.8 x 3.0; "image" = the front picture
    k.box((2.2, 0.8, 3.0), (0, 0, 1.5), "#f59e0b", rough=0.6, bevel=0.03)
    k.box((2.2, 0.82, 0.5), (0, 0, 2.75), "#dc2626", rough=0.6, bevel=0.02)                   # red band on top


def lunchbox(k):                      # a metal lunchbox with a handle (faces +y), 2.4 x 1.0 x 1.8; "image" on the front;
    k.box((2.4, 1.0, 1.8), (0, 0, 0.9), "#2563eb", rough=0.35, bevel=0.08)                  #   hold it with "hold"
    k.box((1.0, 0.2, 0.15), (0, 0, 2.15), "#1e3a8a", rough=0.4, bevel=0.04)
    for x in (-0.45, 0.45):
        k.box((0.12, 0.2, 0.4), (x, 0, 1.95), "#1e3a8a", rough=0.4, bevel=0.02)


def picture(k):                       # a framed poster / photo standing upright (faces +y), 4.4 x 5.6, bottom at z 0:
    k.box((4.4, 0.2, 5.6), (0, 0, 2.8), "#1f2937", rough=0.6, bevel=0.04)   # pin it to a wall with pos z; "image" = what's
    k.box((4.1, 0.05, 5.3), (0, 0.1, 2.8), "#f8fafc", bevel=0.0)              # on it (cropped to 4 x 5.2), "text" a caption


# where a prop's words go when a plan gives it "text": (x, y, z, letter size, colour), in the prop's own space
LABELS = {"slip": (0.0, 0.06, 0.5, 0.44, "#7f1d1d"), "tv_screen": (0.0, 0.3, 2.42, 0.42, "#1e3a8a"), "headstone": (0.0, 0.35, 2.5, 0.42, "#374151"), "notice_board": (0.0, 0.2, 5.0, 0.62, "#111827"), "billboard": (3.2, 0.35, 12.4, 1.25, "#9a3412"), "paper_list": (0.15, 0.08, 3.9, 0.4, "#1e3a8a"), "name_card": (0.0, 0.1, 0.62, 0.42, "#111827"), "picture": (0.0, 0.16, -0.7, 0.5, "#111827")}


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


def net(k):
    # butterfly net on a pole (held upright; front +y): pole, hoop, mesh of thin strings
    k.cyl(0.14, 4.2, (0, 0, 2.1), "#9a6a3a", sides=12, bevel=0.03)                      # pole
    k.torus(0.95, 0.06, (0, 0, 4.9), "#e5e7eb", seg=24, ring=6, rough=0.4)             # hoop
    for i in range(8):                                                                   # radial strings (a cone of mesh)
        a = i * math.pi / 4
        k.box((0.04, 0.04, 2.0), (0.48 * math.cos(a), 0.48 * math.sin(a), 3.95), "#d1d5db",
              rot=(-math.degrees(math.sin(a)) * 0.2, math.degrees(math.cos(a)) * 0.2, 0), bevel=0.0)
    for z, r in ((4.5, 0.75), (4.1, 0.55), (3.7, 0.33)):                                # rings of mesh
        k.torus(r, 0.03, (0, 0, z), "#d1d5db", seg=20, ring=5, rough=0.5)


def cage(k):
    # big bird cage: base, roof, bars all round, a front door
    bar, base = "#334155", "#1e293b"
    k.box((3.4, 3.4, 0.3), (0, 0, 0.15), base, bevel=0.06)
    k.box((3.4, 3.4, 0.3), (0, 0, 4.15), base, bevel=0.06)
    for i in range(9):
        t = -1.5 + i * 0.375
        for (x, y) in ((t, 1.6), (t, -1.6), (1.6, t), (-1.6, t)):
            k.cyl(0.07, 3.8, (x, y, 2.15), bar, sides=8, bevel=0.0)
    k.box((1.6, 0.14, 3.4), (0, 1.74, 2.15), "#ef4444", bevel=0.04)                       # red door panel frame
    k.box((1.2, 0.18, 3.0), (0, 1.76, 2.15), "#94a3b8", bevel=0.02)
    k.cyl(0.25, 0.5, (0, 0, 4.55), "#f59e0b", r2=0.1, sides=12)                         # carry ring


def bread(k):
    k.box((0.95, 0.55, 0.32), (0, 0, 0.18), "#e7b05a", bevel=0.12)                      # loaf
    k.box((0.85, 0.46, 0.14), (0, 0, 0.36), "#c47f2c", bevel=0.07)                      # crust top
    for i in (-1, 0, 1):
        k.box((0.06, 0.4, 0.04), (0.28 * i, 0, 0.44), "#e7b05a", rot=(0, 0, 25), bevel=0.0)


def console_tower(k):
    # "El Cinco": a generic white tower game console (two white fins round a black core, a glowing blue strip, a power
    # cord trailing behind). No logos or brand marks.
    k.box((1.0, 1.0, 3.0), (0, 0, 1.7), "#16181d", bevel=0.08)                          # black core
    for sx in (-1, 1):
        k.box((0.42, 1.5, 3.2), (sx * 0.62, 0, 1.75), "#f6f7fb", rot=(0, sx * 3, 0), bevel=0.16, rough=0.35)   # white fins
    k.box((1.5, 1.1, 0.22), (0, 0, 0.14), "#e5e7eb", bevel=0.07)                        # stand
    k.box((0.07, 0.1, 2.3), (0, 0.55, 1.75), "#38bdf8", emit=3.0, bevel=0.0)            # blue light strip
    k.box((0.1, 1.6, 0.1), (0.15, -1.5, 0.12), "#111111", rot=(0, 0, 8), bevel=0.0)      # cord
    k.box((0.1, 0.7, 0.1), (0.35, -2.2, 0.12), "#111111", rot=(0, 0, 25), bevel=0.0)


def teddy(k):
    brown, tan = "#a9713b", "#e7c08a"
    k.sphere(0.5, (0, 0, 0.62), brown, scale=(0.95, 0.8, 1.1))                          # tummy
    k.sphere(0.4, (0, 0.02, 1.32), brown)                                               # head
    k.sphere(0.2, (0, 0.28, 1.25), tan, scale=(1.1, 0.8, 0.8))                          # snout
    k.sphere(0.07, (0, 0.44, 1.31), "#111111")                                          # nose
    for sx in (-1, 1):
        k.sphere(0.16, (sx * 0.32, 0.0, 1.66), brown)                                   # ears
        k.sphere(0.06, (sx * 0.16, 0.34, 1.42), "#111111")                              # eyes
        k.sphere(0.18, (sx * 0.58, 0.05, 0.85), brown, scale=(0.8, 0.8, 1.2))           # arms
        k.sphere(0.2, (sx * 0.26, 0.15, 0.1), brown, scale=(0.9, 1.1, 0.8))             # feet
    k.box((0.42, 0.1, 0.16), (0, 0.38, 0.98), "#ef4444", bevel=0.03)                    # bow tie


def fireball(k):
    # a cartoon explosion ball: glowing orange shell, yellow-white core. Animate it with a path whose 7th value is the
    # scale (it grows fast, then the prop is hidden).
    k.sphere(1.0, (0, 0, 0.0), "#ff4d00", emit=2.2)      # red-orange outer shell (kept dim so the colour shows)
    k.sphere(0.78, (0, 0, 0.0), "#ff9a1a", emit=3.0)
    k.sphere(0.5, (0, 0, 0.0), "#ffd966", emit=3.8)
    k.sphere(0.25, (0, 0, 0.0), "#fff3c4", emit=4.6)


def ember(k):
    k.box((0.42, 0.42, 0.42), (0, 0, 0.21), "#ffb02e", rot=(25, 40, 15), emit=6.0, bevel=0.04)


def glove(k):                         # a big golden glove (fist with a thumb and a ribbed cuff), faintly glowing
    g, g2, G = "#f2b705", "#ffd84d", 1.7   # G: everything is drawn 1.7x so it reads when held in a hand

    def sc(v):
        return tuple(x * G for x in v)
    k.box(sc((0.78, 0.6, 0.75)), sc((0, 0, 0.62)), g, rough=0.25, emit=0.5, bevel=0.2)                      # the fist
    for x in (-0.27, -0.09, 0.09, 0.27):
        k.box(sc((0.17, 0.22, 0.34)), sc((x, 0.28, 0.95)), g2, rough=0.25, emit=0.6, bevel=0.07)           # fingers
    k.box(sc((0.26, 0.4, 0.42)), sc((0.46, 0.05, 0.72)), g, rot=(0, 28, 0), rough=0.25, emit=0.5, bevel=0.1)   # thumb
    k.box(sc((0.86, 0.7, 0.3)), sc((0, 0, 0.12)), "#a16207", rough=0.4, bevel=0.07)                         # cuff
    k.box(sc((0.2, 0.2, 0.2)), sc((0, 0.33, 0.7)), "#fff3b0", emit=2.0, bevel=0.05)                         # a jewel


def pie(k):                           # a whole pie in a tin
    k.cyl(0.95, 0.34, (0, 0, 0.17), "#e8b36a", sides=28, rough=0.7, bevel=0.06)
    k.cyl(0.78, 0.1, (0, 0, 0.36), "#b4531a", sides=28, rough=0.6, bevel=0.03)
    for a in (0, 60, 120):
        k.box((1.5, 0.12, 0.08), (0, 0, 0.44), "#e8b36a", rot=(0, 0, a), bevel=0.02)


def pie_half(k):                      # the same pie cut in half (a half disc)
    for i in range(0, 181, 10):
        a = math.radians(i)
        k.box((0.3, 0.95, 0.34), (math.cos(a) * 0.48, math.sin(a) * 0.48, 0.17), "#e8b36a", rot=(0, 0, i - 90), rough=0.7, bevel=0.02)
        k.box((0.26, 0.75, 0.1), (math.cos(a) * 0.4, math.sin(a) * 0.4, 0.37), "#b4531a", rot=(0, 0, i - 90), rough=0.6, bevel=0.01)


def door_shadow(k):                   # a dark figure on frosted glass: too tall, narrow head tilted, arms to the knees
    c = "#04060c"
    k.box((0.5, 0.05, 0.55), (0.04, 0, 4.2), c, rot=(0, 9, 0), bevel=0.0)                    # head, tilted
    k.box((0.38, 0.05, 0.4), (0.0, 0, 3.78), c, bevel=0.0)                                    # jaw
    k.box((0.2, 0.05, 0.7), (0, 0, 3.4), c, bevel=0.0)                                        # a long neck
    for sx in (-1, 1):
        k.box((1.15, 0.05, 0.34), (sx * 0.62, 0, 3.05), c, rot=(0, sx * 16, 0), bevel=0.0)    # sloped shoulders
        k.box((0.22, 0.05, 3.9), (sx * 1.12, 0, 1.15), c, bevel=0.0)                          # arms
        for j in (-1, 0, 1):
            k.box((0.07, 0.05, 0.75), (sx * 1.12 + j * 0.1, 0, -0.9), c, bevel=0.0)           # long fingers
    k.box((0.85, 0.05, 2.5), (0, 0, 1.85), c, bevel=0.0)                                      # torso


def door_feet(k):                     # two dark feet-shaped gaps in the strip of light under a door
    k.box((0.7, 0.04, 0.22), (-0.8, 0, 0.11), "#04060c", bevel=0.0)
    k.box((0.7, 0.04, 0.22), (0.8, 0, 0.11), "#04060c", bevel=0.0)


def pet_bowl(k):                      # a round pet food bowl full of kibble (blue by default), ~1.9 across
    k.cyl(0.95, 0.55, (0, 0, 0.28), "#2f8fd8", r2=0.75, sides=28, rough=0.35, bevel=0.06)
    k.cyl(0.72, 0.08, (0, 0, 0.5), "#7a4a2a", sides=24, bevel=0.0)
    for i in range(22):
        a, r = i * 2.4, 0.62 * math.sqrt((i + 0.5) / 22)
        k.sphere(0.13, (math.cos(a) * r, math.sin(a) * r, 0.58), ("#c26a2c", "#8f4a22", "#d9893c")[i % 3])


def cucumber(k):                      # a whole cucumber lying on the ground, ~2.4 long (along x)
    k.sphere(0.36, (0, 0, 0.34), "#2f7a32", scale=(3.4, 1.0, 1.0), rough=0.45)
    for i in range(9):
        k.sphere(0.06, (-0.9 + 0.22 * i, 0.3 * (1 if i % 2 else -1), 0.5), "#8cc66a")
    k.cyl(0.07, 0.25, (1.28, 0, 0.36), "#6b5a2a", rot=(0, 90, 0))


# monster story props (2026-12)
def fridge(k):                        # a tall white kitchen fridge (door toward +y), 3.2 wide, 6.6 tall
    k.box((3.2, 2.8, 6.6), (0, 0, 3.3), "#eef1f4", rough=0.35, bevel=0.15)
    k.box((3.1, 0.06, 0.06), (0, 1.42, 4.3), "#b8c0c8", bevel=0.0)                       # the freezer seam
    for z in (5.4, 2.9):
        k.box((0.18, 0.25, 1.4), (1.2, 1.5, z), "#9ca3af", rough=0.3, bevel=0.05)            # handles
    k.box((0.7, 0.04, 0.5), (-0.6, 1.42, 3.4), "#f59e0b", bevel=0.0)                       # a magnet and a drawing
    k.box((1.0, 0.03, 0.8), (0.2, 1.42, 3.2), "#fde68a", bevel=0.0)


def bookshelf(k):                     # a tall wooden bookshelf (front toward +y), 5 wide, 7 tall, 4 shelves
    wood = "#8a5a34"
    k.box((5.0, 1.4, 0.25), (0, 0, 7.0), wood, bevel=0.03)
    for x in (-2.4, 2.4):
        k.box((0.25, 1.4, 7.0), (x, 0, 3.5), wood, bevel=0.03)
    k.box((5.0, 0.15, 7.0), (0, -0.62, 3.5), "#6e4526", bevel=0.0)
    cols = ("#2563eb", "#dc2626", "#16a34a", "#f59e0b", "#7c3aed", "#0ea5e9", "#f97316")
    for i, z in enumerate((0.15, 1.85, 3.55, 5.25)):
        k.box((4.6, 1.3, 0.2), (0, 0, z), wood, bevel=0.02)
        x = -2.05
        j = i * 3
        while x < 2.0:
            w = 0.25 + (j * 7 % 5) * 0.06
            k.box((w, 0.95, 1.05 + (j * 3 % 4) * 0.12), (x + w / 2, 0.05, z + 0.65), cols[j % len(cols)], bevel=0.02)
            x += w + 0.04
            j += 1


def bookshelf_empty(k):               # the same bookshelf with nothing on it (an empty section)
    wood = "#8a5a34"
    k.box((5.0, 1.4, 0.25), (0, 0, 7.0), wood, bevel=0.03)
    for x in (-2.4, 2.4):
        k.box((0.25, 1.4, 7.0), (x, 0, 3.5), wood, bevel=0.03)
    k.box((5.0, 0.15, 7.0), (0, -0.62, 3.5), "#6e4526", bevel=0.0)
    for z in (0.15, 1.85, 3.55, 5.25):
        k.box((4.6, 1.3, 0.2), (0, 0, z), wood, bevel=0.02)


def chess_table(k):                   # a small square table with a chess board and pieces on it; top z 2.6
    k.box((2.2, 2.2, 0.2), (0, 0, 2.5), "#d8c3a0", bevel=0.05)
    k.box((0.3, 0.3, 2.4), (0, 0, 1.2), "#8a5a34", bevel=0.03)
    for i in range(8):
        for j in range(8):
            k.box((0.22, 0.22, 0.04), (-0.77 + i * 0.22, -0.77 + j * 0.22, 2.62), "#f5f5f4" if (i + j) % 2 else "#292524",
                  bevel=0.0)
    for n, (x, y) in enumerate(((-0.66, -0.66), (-0.22, -0.66), (0.22, -0.44), (0.66, -0.66), (-0.44, 0.66),
                                (0.0, 0.44), (0.44, 0.66), (0.66, 0.22))):
        c = "#fafaf9" if y < 0 else "#1c1917"
        k.cyl(0.07, 0.2, (x, y, 2.74), c, sides=10, bevel=0.0)
        k.sphere(0.07, (x, y, 2.9 + (0.08 if n % 3 == 0 else 0)), c)


def board_games(k):                   # a stack of four board game boxes (on a table); 2.2 x 1.8, 1.4 tall
    for i, c in enumerate(("#2563eb", "#facc15", "#dc2626", "#16a34a")):
        k.box((2.2 - i * 0.1, 1.8 - i * 0.08, 0.34), (0.04 * (i % 2), 0, 0.17 + i * 0.35), c, rot=(0, 0, (i * 7) % 11 - 5),
              bevel=0.03)


def name_card(k):                     # a white card standing up, leaning back a little (a name card on a pillow or a
    k.box((1.8, 0.06, 1.2), (0, 0, 0.62), "#fbf8f0", rough=0.7, bevel=0.01, rot=(-8, 0, 0))   # desk); words go on
    k.box((1.7, 0.02, 0.05), (0, 0.06, 1.1), "#c9a227", bevel=0.0, rot=(-8, 0, 0))            # it with "text"
    k.box((1.7, 0.02, 0.05), (0, -0.04, 0.16), "#c9a227", bevel=0.0, rot=(-8, 0, 0))
    k.box((1.2, 0.5, 0.05), (0, -0.3, 0.03), "#ece6d6", bevel=0.0)                            # its stand


def card(k):                          # a white card lying flat (an invitation on a pillow); words go on it with "text"
    k.box((1.6, 1.1, 0.05), (0, 0, 0.025), "#fbf8f0", rough=0.7, bevel=0.01)
    k.box((1.5, 0.04, 0.01), (0, -0.48, 0.05), "#c9a227", bevel=0.0)
    k.box((1.5, 0.04, 0.01), (0, 0.48, 0.05), "#c9a227", bevel=0.0)


def ribbon(k):                        # a long red finish ribbon held across the body (hand item; runs 3.2 to the left)
    k.cyl(0.22, 0.45, (0, 0, 0), "#dc2626", rot=(0, 90, 0), sides=14)
    for i in range(8):                                                                    # a sagging strip
        x = -0.2 - i * 0.4
        u = (i + 0.5) / 8
        k.box((0.42, 0.06, 0.55), (x, 0.0, -0.9 * 4 * u * (1 - u)), "#ef4444", rough=0.6, bevel=0.0)
    k.box((0.06, 0.06, 1.2), (-0.1, 0.0, -0.6), "#ef4444", bevel=0.0)                   # an end hanging down


def fridge_open(k):                   # an open fridge, big enough for a kid to hide inside (opening toward +y); 4.4 x 3.4,
    white, in_ = "#eef1f4", "#f8fafc"  #   7.4 tall; the door stands open to the +x side
    k.box((4.4, 0.3, 7.4), (0, -1.55, 3.7), white, rough=0.35, bevel=0.1)               # back
    for x in (-2.05, 2.05):
        k.box((0.3, 3.4, 7.4), (x, 0, 3.7), white, rough=0.35, bevel=0.1)               # sides
    k.box((4.4, 3.4, 0.3), (0, 0, 7.25), white, rough=0.35, bevel=0.1)                  # top
    k.box((4.4, 3.4, 0.2), (0, 0, 0.1), "#dfe5ea", rough=0.4, bevel=0.05)               # floor
    k.box((3.7, 2.9, 0.08), (0, -0.1, 6.3), "#cfe8f5", alpha=0.5)                       # a glass shelf above
    k.box((1.0, 0.8, 0.5), (-1.1, -0.9, 6.62), "#f59e0b", bevel=0.05)                   # food on it
    k.cyl(0.3, 0.8, (0.9, -0.9, 6.75), "#16a34a", sides=12)
    k.box((2.8, 0.06, 0.3), (0, -1.38, 6.95), "#fffbe6", emit=6.0, bevel=0.0)           # the fridge light
    k.box((0.3, 3.2, 7.2), (2.2 + 1.6 * 0.94, 1.7 + 1.6 * 0.34 - 0.2, 3.7), white, rot=(0, 0, 70), rough=0.35,
          bevel=0.1)                                                                     # the door, swung open
    k.box((0.2, 0.25, 1.6), (3.9, 2.9, 4.6), "#9ca3af", rot=(0, 0, 70), bevel=0.05)


def paper_list(k):                    # a big lined sheet of paper standing up (pin it to a wall; face toward +y), 5.2 x 7.6;
    k.box((5.2, 0.08, 7.6), (0, 0, 3.8), "#fdfcf7", rough=0.8, bevel=0.0)      # words go on it with "text"
    for i in range(16):
        k.box((5.0, 0.02, 0.03), (0, 0.05, 0.5 + i * 0.44), "#bfdbfe", bevel=0.0)
    k.box((0.04, 0.02, 7.4), (-2.0, 0.05, 3.8), "#fca5a5", bevel=0.0)
    k.cyl(0.14, 0.1, (0, 0.06, 7.35), "#dc2626", rot=(90, 0, 0), sides=12)            # a pin


def highlight(k):                     # a yellow marker bar, 8 x 0.6: put it just BEHIND a line of raised words (the
    k.box((8.0, 0.04, 0.6), (0, 0, 0.3), "#facc15", emit=0.25, bevel=0.0)   # letters stick out through it), scale it



def key_hook(k):                      # a wooden key rack on a wall (faces +y) with three hooks; Mom's keys (a ring, three
    k.box((2.6, 0.2, 0.9), (0, 0, 0.45), "#7a5232", rough=0.7, bevel=0.05)         # keys, a red fob) hang on the middle
    for x in (-0.8, 0.0, 0.8):                                                    # hook. Pin it at z ~5 by a door.
        k.cyl(0.07, 0.4, (x, 0.25, 0.35), "#c9a227", rot=(90, 0, 0), rough=0.3)
    k.torus(0.22, 0.04, (0.0, 0.42, 0.05), "#d4d4d8", rot=(0, 90, 0), rough=0.2)
    for i, (dx, c) in enumerate(((-0.12, "#d4d4d8"), (0.05, "#c9a227"), (0.18, "#d4d4d8"))):
        k.box((0.12, 0.05, 0.55), (dx, 0.42, -0.35 - 0.04 * i), c, rot=(0, 8 * (i - 1), 0), rough=0.25, bevel=0.01)
        k.cyl(0.11, 0.05, (dx, 0.42, -0.08 - 0.04 * i), c, rot=(90, 0, 0), rough=0.25)
    k.box((0.28, 0.12, 0.4), (-0.3, 0.42, -0.3), "#dc2626", rough=0.5, bevel=0.04)    # fob


def home_door(k):                    # Leo's front door (home_dark / house_window "door": "prop"): 5.2 x 8.0, dark wood,
    """frosted glass that glows cold, brass knob. Hinged at x = 0, the leaf runs to +x; open it with a path yaw
    (+95 swings it toward +y, -95 toward -y). Origin at the bottom of the hinge edge."""
    wood, panel, trim = "#4a3326", "#3d291e", "#6b5a4c"
    k.box((5.2, 0.24, 8.0), (2.6, 0, 4.0), wood, rough=0.5, bevel=0.04)
    for sy in (-1, 1):
        k.box((4.2, 0.08, 3.3), (2.6, sy * 0.14, 2.0), panel, rough=0.55, bevel=0.02)          # lower panel
        k.box((3.5, 0.1, 3.5), (2.6, sy * 0.14, 5.85), trim, rough=0.5, bevel=0.02)            # glass frame
        k.box((3.1, 0.06, 3.1), (2.6, sy * 0.18, 5.85), "#a9c1ff", emit=1.5, bevel=0.0)        # frosted glass, lit
        k.box((0.12, 0.05, 3.1), (2.6, sy * 0.22, 5.85), trim, bevel=0.0)
        k.box((3.1, 0.05, 0.12), (2.6, sy * 0.22, 5.85), trim, bevel=0.0)
        k.sphere(0.24, (4.5, sy * 0.3, 3.9), "#c9a64b", rough=0.3)                             # knob
        k.box((0.5, 0.16, 0.85), (4.5, sy * 0.2, 4.85), "#c9a64b", rough=0.3, bevel=0.02)      # deadbolt


def porch_door(k):                    # a neighbour's front door (elder_porch "door": "prop"): 4.2 x 8.0, green by
    """default, four panels, a little window and a brass knob. Hinged at x = 0, the leaf runs to +x; open with
    a path yaw (+95 swings into the house, toward -y... see the set). Origin at the bottom of the hinge edge."""
    col = getattr(k, "tint", None) or "#2f6a4a"
    k.box((4.2, 0.26, 8.0), (2.1, 0, 4.0), col, rough=0.6, bevel=0.04)
    for sy in (-1, 1):
        for (x, z) in ((1.15, 1.8), (3.05, 1.8), (1.15, 4.4)):
            k.box((1.5, 0.06, 2.0), (x, sy * 0.15, z), "#1f4a33", rough=0.65, bevel=0.02)
        k.box((1.5, 0.06, 2.0), (3.05, sy * 0.15, 4.4), "#1f4a33", rough=0.65, bevel=0.02)
        k.box((2.6, 0.05, 1.3), (2.1, sy * 0.15, 6.7), "#ffd48a", emit=1.2, bevel=0.0)         # little window
        k.sphere(0.22, (3.7, sy * 0.3, 3.8), "#c9a64b", rough=0.3)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket slip remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair chair lawn_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon net cage bread console_tower teddy fireball ember glove pie pie_half door_shadow door_feet bed bassinet fire_helmet toy_shelf bunting wall_clock stopwatch alarm_clock pillow notice_board billboard rock_golem birthday_cake party_table crate balloon headstone lantern cottage grocery_bag tv_screen lab_chair police_car pet_bowl cucumber fridge bookshelf bookshelf_empty chess_table board_games card name_card picture screen_panel cereal_box lunchbox ribbon fridge_open paper_list highlight frying_pan pancake_stack stove home_door porch_door key_hook").split()}

try:                                                 # food and coin props live in foodlib.py (carrot, steak, coins...)
    import foodlib as _foodlib
    BUILDERS.update(_foodlib.BUILDERS)
except ModuleNotFoundError as _e:
    if _e.name != "foodlib":
        raise

try:                                                 # film-set / studio props live in filmlib.py (clapperboard, film camera...)
    import filmlib as _filmlib
    BUILDERS.update(_filmlib.BUILDERS)
    LABELS.update(_filmlib.LABELS)
    SCREENS.update(_filmlib.SCREENS)
except ModuleNotFoundError as _e:
    if _e.name != "filmlib":
        raise

try:                                                 # mirror-story props live in mirrorlib.py (mirror stand / glass, hammer, nail...)
    import mirrorlib as _mirrorlib
    BUILDERS.update(_mirrorlib.BUILDERS)
    LABELS.update(_mirrorlib.LABELS)
    SCREENS.update(_mirrorlib.SCREENS)
except ModuleNotFoundError as _e:
    if _e.name != "mirrorlib":
        raise

for _lib in ("homelib", "bricklib", "xmaslib"):                # family-home props (doors, switch, wall letters); toy brick city
    try:
        _libmod = __import__(_lib)
        BUILDERS.update(_libmod.BUILDERS)
        LABELS.update(getattr(_libmod, "LABELS", {}))
        SCREENS.update(getattr(_libmod, "SCREENS", {}))
    except ModuleNotFoundError as _e:
        if _e.name != _lib:
            raise


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
