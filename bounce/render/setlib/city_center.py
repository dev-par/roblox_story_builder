"""city_center: the middle of a big city at night (saved set; metadata in city_center.json). For a superhero story:
a kid hides in a blackout, climbs the TV tower and turns every light in the city back on. Blocky, Roblox-like.

STREET (ground z 0): a main road along x (y -5..5) with sidewalks y 5..12 and y -12..-5 (kerbs at +-5), lamps on
both sidewalks, a crosswalk at x 16, a few parked cars. Actors' area x -14..14, y -10..10. Camera side is +y; keep
the camera at y < 26 (the far row of buildings starts at y 28, their fronts face the street) and it may look back
(az 180) at them. Behind the street (y -12) a wall of blocks with lit windows; an AVENUE gap x -14..14 leads back
to the tower plaza.
BILLBOARDS (flat panels on the building fronts, facing +y; panel front face at y -11.2, picture goes ~0.2 in
front, y -11.0; each is a bright white panel when lights are on, dark when off):
  1: centre (-23.5, -11.4, 24)  size 14 x 8   (picture w 14, h 8)
  2: centre ( 37.5, -11.4, 30)  size 20 x 11
  3: centre (-72.0, -11.4, 32)  size 18 x 10
THE TV TOWER: red and white lattice tower, base centre (0, -40), legs 15 wide at the ground narrowing to 3.2 at
z 56, a cabin at z 56.5..59.5, antenna mast to z 70 with a red light on top (z 70.5). A square stair spirals up the
outside (steps 2.4 wide, out to about 9 studs from the axis at the bottom; it arrives on the -x side of the
platform). PLATFORM: deck x -5..5, y -45..-35, TOP z 50.0, centre (0, -40, 50); thin railing 2.4 high all round (open
gap on the -x side where the stair arrives); the +y side is open lattice below and nothing stands in front of it.
A kid stands at about (0, -37.5, 50); camera from +y, any height, sees them against the lit city blocks behind.
ELEVATED TRAIN BRIDGE: concrete viaduct along y at x -40 (deck x -45..-35, underside z 7.0, top z 8.6, rails on
top), crossing the main road; pillars (x -42.5 and -37.5) every 24 studs at y = +-14, +-38, +-62 ... so the
kid-sized hiding spot under it is (-40, 0) (shadow, two warm lamps under the deck when lights are on); no pillar
between y -14 and 14. Camera no-go: inside buildings (anything with y < -12 except the avenue x -14..14 and the
rail corridor x -47..-33, or y > 28 except the avenue), and the tower/bridge steel.
BACKGROUND: city_lights_below out to the horizon (ground z -4, clear hole r 70): lit windows and glowing roads;
tall lit blocks behind the tower.
Look: "city_night". Look keys:
  "lights": true (default) | false = BLACKOUT: every window, billboard, street lamp, car light, tower light, bridge
            lamp and the far city goes dark; only blue moonlight (plus a soft moon fill) is left.
  "searchlights": false (default) | true = 4 pale see-through beams sweep up into the sky (work in both states).
"""
import math

import bmesh
import bpy
from mathutils import Vector

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane


def _on(lk):
    v = lk.get("lights", 1.0)
    return bool(v) and v is not False and float(v) > 0.0


def _dark_city(rng, z, r, cell=24.0):
    """The far city with every light out: moonlit blocks, no windows."""
    B = Batch("cc_farcity")
    walls = [mat("cc_far%d" % i, c, 0.8) for i, c in enumerate(("#2a3658", "#313f66", "#26304e", "#3a496f"))]
    B.box((0, 0, z - 1.0), (r[1] * 2.4, r[1] * 2.4, 2.0), mat("cc_farground", "#141c36", 0.9))
    k_max = int(r[1] // cell) + 1
    for gx in range(-k_max, k_max + 1):
        for gy in range(-k_max, k_max + 1):
            x, y = gx * cell, gy * cell
            rr = math.hypot(x, y)
            if rr < r[0] or rr > r[1]:
                continue
            h = rng.uniform(5, 26) * (1.9 if rr < 140 else 1.25 if rr < 260 else 1.0)
            B.box((x, y, z + h / 2), (rng.uniform(cell * 0.45, cell * 0.72), rng.uniform(cell * 0.45, cell * 0.72), h),
                  rng.choice(walls))
    B.build(shadows=False)


def _block(B, x0, x1, y0, y1, h, wall, wins, faces, rng, on):
    """A building x0..x1, y0..y1, height h; windows on the listed faces ('+y','-y','+x','-x')."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    B.box((cx, cy, h / 2), (x1 - x0, y1 - y0, h), wall)
    B.box((cx, cy, h + 0.4), (x1 - x0 + 0.8, y1 - y0 + 0.8, 0.8), wins["trim"])       # roof edge
    if h > 30:
        B.box((cx + rng.uniform(-3, 3), cy + rng.uniform(-3, 3), h + 2.2), (3.5, 3.0, 3.0), wins["trim"])
    z = 3.0
    while z < h - 2.5:
        for f in faces:
            if f in ("+y", "-y"):
                yy = y1 + 0.1 if f == "+y" else y0 - 0.1
                n = int((x1 - x0) // 4.0)
                for k in range(n):
                    x = x0 + (x1 - x0 - (n - 1) * 4.0) / 2 + k * 4.0
                    B.box((x, yy, z), (2.4, 0.25, 2.2), wins["pick"](rng) if on else wins["off"])
            else:
                xx = x1 + 0.1 if f == "+x" else x0 - 0.1
                n = int((y1 - y0) // 4.0)
                for k in range(n):
                    y = y0 + (y1 - y0 - (n - 1) * 4.0) / 2 + k * 4.0
                    B.box((xx, y, z), (0.25, 2.4, 2.2), wins["pick"](rng) if on else wins["off"])
        z += 4.0


def _car(B, x, y, yaw, body, glass, dark, head, tail):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, lz)
    B.box(P(0, 0, 1.05), (4.8, 2.2, 1.1), body, yaw)
    B.box(P(-0.2, 0, 2.0), (2.6, 2.0, 0.9), glass, yaw)
    for lx in (-1.5, 1.5):
        for ly in (-1.1, 1.1):
            B.box(P(lx, ly, 0.5), (1.0, 0.4, 1.0), dark, yaw)
    for ly in (-0.8, 0.8):
        B.box(P(2.42, ly, 1.2), (0.12, 0.5, 0.35), head, yaw)
        B.box(P(-2.42, ly, 1.2), (0.12, 0.5, 0.35), tail, yaw)


def _tower(lk, on):
    ox, oy = 0.0, -40.0
    red, white = mat("cc_t_red", "#d02a2a", 0.55), mat("cc_t_white", "#f0f0f2", 0.55)
    steel = mat("cc_t_steel", "#4a4f5c", 0.5)
    conc = mat("cc_t_conc", "#5c6070", 0.9)
    lamp_red = emit_mat("cc_t_lamp", "#ff2a22", 9.0) if on else mat("cc_t_lamp_off", "#4a1816", 0.5)
    lamp_wh = emit_mat("cc_t_lampw", "#fff6dc", 7.0) if on else mat("cc_t_lampw_off", "#9aa0b0", 0.5)
    T = Batch("cc_tower")

    def hw(z):
        return 7.5 - 5.9 * z / 56.0
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for k in range(8):
        z0, z1 = k * 7.0, (k + 1) * 7.0
        m = red if k % 2 == 0 else white
        h0, h1 = hw(z0), hw(z1)
        for (sx, sy) in corners:
            T.beam((ox + sx * h0, oy + sy * h0, z0), (ox + sx * h1, oy + sy * h1, z1), 0.95, m, 0.9)
        for i in range(4):
            (ax, ay), (bx, by) = corners[i], corners[(i + 1) % 4]
            A0 = (ox + ax * h0, oy + ay * h0, z0)
            B0 = (ox + bx * h0, oy + by * h0, z0)
            A1 = (ox + ax * h1, oy + ay * h1, z1)
            B1 = (ox + bx * h1, oy + by * h1, z1)
            T.beam(A0, B1, 0.42, m)
            T.beam(B0, A1, 0.42, m)
            T.beam(A0, B0, 0.5, m)
        if k in (2, 4, 6):                                             # white strobe lamps on the front legs
            for sx in (-1, 1):
                T.box((ox + sx * (h1 + 0.5), oy + hw(z1) + 0.5, z1), (0.7, 0.7, 0.7), lamp_wh)
    for (sx, sy) in corners:                                           # footings
        T.box((ox + sx * 7.5, oy + sy * 7.5, 0.5), (2.6, 2.6, 1.0), conc)
    for sx in (-1, 1):
        for sy in (-1, 1):
            T.box((ox + sx * 3.0, oy + sy * 3.0, 28.0), (0.9, 0.9, 0.9), steel)
    # cabin, mast, red light
    T.box((ox, oy, 58.0), (2.4, 2.4, 3.0), red)
    T.box((ox, oy, 59.65), (3.0, 3.0, 0.3), white)
    T.beam((ox, oy, 59.5), (ox, oy, 70.0), 0.9, red, 0.3)
    T.box((ox, oy, 62.5), (2.6, 0.3, 0.3), white)
    T.box((ox, oy, 66.0), (1.8, 0.3, 0.3), white)
    T.box((ox, oy, 70.3), (0.9, 0.9, 0.9), lamp_red)
    for sx in (-1, 1):
        T.box((ox + sx * 1.0, oy, 58.0), (0.4, 0.4, 0.4), lamp_red)
    # platform: deck x -5..5, y -45..-35, top z 50
    deck = mat("cc_t_deck", "#3b4150", 0.6)
    T.box((ox, oy, 49.75), (10.0, 10.0, 0.5), deck)
    T.box((ox, oy, 49.55), (10.4, 10.4, 0.25), white)
    for sx in (-1, 1):
        for sy in (-1, 1):
            T.beam((ox + sx * h_(44), oy + sy * h_(44), 44.0), (ox + sx * 4.6, oy + sy * 4.6, 49.5), 0.5, steel)
    for sx in (-1, 1):
        T.beam((ox + sx * h_(44), oy, 44.0), (ox + sx * 4.8, oy, 49.5), 0.5, steel)
    T.beam((ox, oy + h_(44), 44.0), (ox, oy + 4.8, 49.5), 0.5, steel)
    T.beam((ox, oy - h_(44), 44.0), (ox, oy - 4.8, 49.5), 0.5, steel)
    # railing, gap on the -x side (y -42..-38) where the stair arrives
    post = 2.4
    pts = []
    for t in (-4.8, -2.4, 0.0, 2.4, 4.8):
        pts += [(t, 4.8), (t, -4.8), (4.8, t), (-4.8, t)]
    for (px, py) in set(pts):
        if px == -4.8 and abs(py) < 2.0:
            continue
        T.box((ox + px, oy + py, 50.0 + post / 2), (0.25, 0.25, post), red)
    for z_ in (50.0 + post, 50.0 + post / 2):
        T.box((ox, oy + 4.8, z_), (9.8, 0.2, 0.2), white)
        T.box((ox, oy - 4.8, z_), (9.8, 0.2, 0.2), white)
        T.box((ox + 4.8, oy, z_), (0.2, 9.8, 0.2), white)
        T.box((ox - 4.8, oy + 3.4, z_), (0.2, 3.0, 0.2), white)
        T.box((ox - 4.8, oy - 3.4, z_), (0.2, 3.0, 0.2), white)
    for sx in (-4.8, 4.8):                                             # lamps on the platform corners
        T.box((ox + sx, oy + 4.8, 50.0 + post + 0.4), (0.5, 0.5, 0.5), lamp_wh)
    # the stair: a square spiral outside the lattice, rising 0.55 per stud, ending on the -x face at z 50
    step_m = mat("cc_t_step", "#c8ccd6", 0.5)
    rail_m = mat("cc_t_srail", "#e8e8ee", 0.5)
    q = -2.0                                                             # start of the -y face
    z = 0.4
    n = 0
    while z < 49.6:
        zz = min(z, 49.6)
        R = hw(zz) + 1.9
        face = int(math.floor(q)) % 4
        u = q - math.floor(q)
        # faces ccw: +y (x +R -> -R), -x (y +R -> -R), -y (x -R -> +R), +x (y -R -> +R)
        if face == 0:
            px, py, yw = R - 2 * R * u, R, 0.0
        elif face == 1:
            px, py, yw = -R, R - 2 * R * u, 90.0
        elif face == 2:
            px, py, yw = -R + 2 * R * u, -R, 0.0
        else:
            px, py, yw = R, -R + 2 * R * u, 90.0
        T.box((ox + px, oy + py, zz - 0.15), (1.1, 2.4, 0.3) if yw else (2.4, 1.1, 0.3), step_m, 0.0)
        if n % 3 == 0:                                                   # post + outer handrail
            ex, ey = (px + math.copysign(1.1, px) if yw else px), (py if yw else py + math.copysign(1.1, py))
            T.box((ox + ex, oy + ey, zz + 0.9), (0.18, 0.18, 1.9), rail_m)
            T.box((ox + ex, oy + ey, zz + 1.8), (0.9, 0.9, 0.16), rail_m) if False else None
        if n % 6 == 0:                                                   # strut back to the lattice
            sx_ = math.copysign(1.0, px) if yw else 0.0
            sy_ = 0.0 if yw else math.copysign(1.0, py)
            T.box((ox + px - sx_ * 1.3, oy + py - sy_ * 1.3, zz - 0.5), (0.35, 2.0, 0.35) if yw else (2.0, 0.35, 0.35),
                  steel)
        q += 1.0 / (2 * R)
        z += 0.55
        n += 1
    T.build()
    if on:
        S.point((ox, oy + 9.0, 54.0), "#fff0d0", 500.0, 2.0)               # light on the platform
        S.point((ox, oy, 71.5), "#ff4a3a", 700.0, 1.0)
        S.point((ox, oy + 14.0, 6.0), "#ffd9a0", 600.0, 2.0)


def h_(z):
    return 7.5 - 5.9 * z / 56.0


def _bridge(on):
    X0, X1 = -45.0, -35.0
    conc = S.concrete_mat("cc_b_conc", "#8c90a0")
    dark = mat("cc_b_dark", "#2c2f3a", 0.9)
    steel = mat("cc_b_steel", "#9aa0ae", 0.4)
    B = Batch("cc_bridge")
    cx = (X0 + X1) / 2
    B.box((cx, 18.0, 7.8), (10.0, 164.0, 1.6), conc)                       # deck, y -64..100, underside z 7.0
    for sx in (X0 + 0.3, X1 - 0.3):
        B.box((sx, 18.0, 9.2), (0.6, 164.0, 1.2), conc)                    # parapet walls
    B.box((cx, 18.0, 8.75), (7.6, 164.0, 0.3), dark)                       # ballast
    for y in [-62.0 + k * 1.1 for k in range(int(162 / 1.1))]:
        B.box((cx, y, 9.0), (3.0, 0.45, 0.2), mat("cc_b_sleeper", "#4a3a30", 0.9))
    for dx in (-0.72, 0.72):
        B.box((cx + dx, 18.0, 9.25), (0.22, 164.0, 0.3), steel)
    for y in range(-62, 101, 24):                                          # bents: y = -62, -38, -14, 10?  keep clear
        pass
    for y in (-62.0, -38.0, -14.0, 14.0, 38.0, 62.0, 86.0):
        for dx in (-2.5, 2.5):
            B.box((cx + dx, y, 3.5), (1.8, 1.8, 7.0), conc)
        B.box((cx, y, 6.2), (9.0, 2.4, 1.6), conc)                         # crossbeam under the deck
    B.build()
    lamp = emit_mat("cc_b_lamp", "#ffc880", 8.0) if on else mat("cc_b_lamp_off", "#605a50", 0.5)
    L = Batch("cc_blamp")
    for y in (-9.0, 9.0):
        L.box((cx, y, 6.8), (1.2, 1.2, 0.2), lamp)
    L.build(shadows=False)
    if on:
        for y in (-9.0, 9.0):
            S.point((cx, y, 5.6), "#ffc07a", 320.0, 0.8)


def _beam_mat(name, alpha=0.2, top=190.0):
    """Pale see-through light: emission over a transparent mix. Opacity is strongest in the middle of the beam
    (soft edges: 1 - layer-weight facing, squared) and fades to nothing toward the tip (world z / top)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out = N("ShaderNodeOutputMaterial")
    em = N("ShaderNodeEmission")
    em.inputs["Color"].default_value = S.hexcol("#cfe2ff")
    em.inputs["Strength"].default_value = 3.0
    tr = N("ShaderNodeBsdfTransparent")
    mix = N("ShaderNodeMixShader")
    lw = N("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = N("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    sq = N("ShaderNodeMath")
    sq.operation = "POWER"
    sq.inputs[1].default_value = 2.0
    nt.links.new(inv.outputs[0], sq.inputs[0])
    geo = N("ShaderNodeNewGeometry")
    sep = N("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    fade = N("ShaderNodeMapRange")                      # world z 0..top -> 1..0
    fade.clamp = True
    fade.inputs["From Min"].default_value = 0.0
    fade.inputs["From Max"].default_value = top
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], fade.inputs["Value"])
    m1 = N("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(sq.outputs[0], m1.inputs[0])
    nt.links.new(fade.outputs[0], m1.inputs[1])
    m2 = N("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m2.inputs[1].default_value = alpha
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(m2.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    m.use_backface_culling = False
    m["no_haze"] = True
    return m


def _beam(name, p0, p1, r0, r1, material):
    """A round cone of light from p0 to p1 (radius r0 -> r1), no shadows."""
    d = Vector(p1) - Vector(p0)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=20, radius1=r0, radius2=r1, depth=d.length)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (Vector(p0) + Vector(p1)) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    ob.visible_shadow = False
    return ob


def _searchlights():
    m = _beam_mat("cc_beam", 0.28)
    base = emit_mat("cc_beam_base", "#f0f6ff", 6.0)
    G = Batch("cc_beambase")
    for i, (x, y, dx, dy) in enumerate(((-62.0, 24.0, 40.0, -14.0), (58.0, 18.0, -34.0, -20.0),
                                        (22.0, -66.0, 26.0, 30.0), (-18.0, -70.0, -30.0, 24.0))):
        _beam("cc_beam%d" % i, (x, y, 0.5), (x + dx, y + dy, 190.0), 1.4, 11.0, m)
        G.box((x, y, 0.8), (2.4, 2.4, 1.6), base)
    G.build(shadows=False)


def build(rng, lk):
    on = _on(lk)
    # ---- ground
    plane("cc_road", -130, -130, 130, 130, 0.0, S.asphalt_mat("cc_asphalt"))
    walk = S.concrete_mat("cc_walk", "#575c70")
    plane("cc_walk_f", -130, 5.0, 130, 12.0, 0.04, walk)
    plane("cc_walk_b", -130, -12.0, 130, -5.0, 0.04, walk)
    plane("cc_plaza", -14.0, -62.0, 14.0, -12.0, 0.04, walk)
    plane("cc_corridor", -47.0, -66.0, -33.0, 105.0, 0.03, mat("cc_gravel", "#3e4048", 0.95))
    plane("cc_corridor_road", -47.0, -5.0, -33.0, 5.0, 0.05, S.asphalt_mat("cc_asphalt2"))
    G = Batch("cc_street")
    curb = mat("cc_curb", "#aeb2c0", 0.8)
    for y in (5.1, -5.1):
        G.box((0, y, 0.14), (260.0, 0.3, 0.28), curb)
    paint = mat("cc_paint", "#e6e0c6", 0.7)
    for x in range(-126, 127, 6):
        if -48 < x < -32:
            continue
        G.box((x, 0.0, 0.05), (3.0, 0.3, 0.04), paint)
    for k in range(9):                                                     # crosswalk at x 16
        G.box((16.0, -4.0 + k * 1.0, 0.05), (3.4, 0.55, 0.04), paint)
    G.build(shadows=False)

    # ---- window materials
    wins = {"trim": mat("cc_trim", "#232a40", 0.8), "off": mat("cc_win_off", "#222c48", 0.15, spec=0.6)}
    if on:
        wm = [emit_mat("cc_win_a", "#ffd9a0", 1.5), emit_mat("cc_win_b", "#ffe9c4", 1.7), emit_mat("cc_win_c", "#cfe3ff", 1.5),
              wins["off"]]

        def pick(r):
            v = r.random()
            return wm[0] if v < 0.4 else wm[1] if v < 0.62 else wm[2] if v < 0.78 else wm[3]
        wins["pick"] = pick
    else:
        wins["pick"] = lambda r: wins["off"]
    walls = [mat("cc_wall%d" % i, c, 0.85) for i, c in enumerate(
        ("#3d4868", "#4b4562", "#4f5870", "#5d4a4c", "#3a5560", "#454b66"))]

    # ---- buildings (x0, x1, y0, y1, h, faces)
    W = Batch("cc_blocks")
    blocks = [
        (-100, -47, -34, -12, 52, ("+y", "+x")),
        (-33, -15, -56, -12, 38, ("+y", "+x")),
        (15, 62, -56, -12, 46, ("+y", "-x")),
        (64, 104, -34, -12, 34, ("+y", "-x")),
        (-60, -26, -92, -66, 62, ("+y",)),               # behind the tower and the bridge end
        (-24, -4, -92, -62, 78, ("+y",)),
        (-2, 22, -92, -64, 52, ("+y",)),
        (24, 60, -92, -62, 70, ("+y",)),
        (-100, -47, 28, 52, 40, ("-y", "+x")),           # across the street, fronts face -y
        (-33, -15, 28, 56, 30, ("-y",)),
        (15, 46, 28, 54, 44, ("-y",)),
        (48, 90, 28, 52, 36, ("-y", "-x")),
    ]
    for (x0, x1, y0, y1, h, faces) in blocks:
        _block(W, x0, x1, y0, y1, h, rng.choice(walls), wins, faces, rng, on)
    W.build()

    # ---- billboards
    bb_on = emit_mat("cc_bb_panel", "#fff4e2", 1.4) if on else mat("cc_bb_off", "#2a3148", 0.5)
    frame = mat("cc_bb_frame", "#1c2030", 0.6)
    lampbar = emit_mat("cc_bb_lamp", "#fff0c8", 3.5) if on else mat("cc_bb_lamp_off", "#6a6f80", 0.5)
    BB = Batch("cc_billboards")
    for (cx, cz, w, h) in ((-23.5, 24.0, 14.0, 8.0), (37.5, 30.0, 20.0, 11.0), (-72.0, 32.0, 18.0, 10.0)):
        BB.box((cx, -11.85, cz), (w + 1.4, 0.5, h + 1.4), frame)
        BB.box((cx, -11.4, cz), (w, 0.4, h), bb_on)
        for k in range(5):                                                 # lamp bar along the top
            BB.box((cx - w / 2 + (k + 0.5) * w / 5, -11.2, cz + h / 2 + 1.1), (1.2, 0.5, 0.35), lampbar)
        BB.box((cx, -11.9, cz - h / 2 - 3.0), (1.0, 0.8, 4.2), frame)       # catwalk bracket
    BB.build()

    # ---- street lamps
    iron = mat("cc_iron", "#1d1e26", 0.5)
    head = emit_mat("cc_lamp", "#ffd9a0", 5.0) if on else mat("cc_lamp_off", "#7a7a84", 0.5)
    LB = Batch("cc_lamps")
    lamps = [(x, 6.0, -1) for x in (-30.0, -18.0, -9.0, 9.0, 18.0, 30.0)] + [(x, -6.0, 1) for x in (-24.0, -12.0, 12.0, 24.0)]
    for (x, y, d) in lamps:
        LB.cone((x, y, 0.0), 0.55, 0.3, 8.2, iron, sides=6)
        LB.box((x, y + d * 1.2, 8.1), (0.3, 2.6, 0.3), iron)
        LB.box((x, y + d * 2.4, 7.8), (1.3, 0.8, 0.35), head)
    LB.build()
    if on:
        for (x, y, d) in lamps:
            if abs(x) <= 14.0:
                S.point((x, y + d * 2.4, 7.2), "#ffcf8a", 700.0, 1.2)

    # ---- parked cars
    C = Batch("cc_cars")
    bodies = [mat("cc_car%d" % i, c, 0.45) for i, c in enumerate(("#b8352f", "#2f5fa8", "#d6c24a", "#3c8a5a", "#9a9aa6"))]
    cglass = mat("cc_cglass", "#1b2338", 0.1)
    cdark = mat("cc_cdark", "#101218", 0.8)
    chead = emit_mat("cc_chead", "#fff2c8", 3.0) if on else mat("cc_chead_off", "#8a8e9a", 0.4)
    ctail = emit_mat("cc_ctail", "#ff3a2a", 5.0) if on else mat("cc_ctail_off", "#4a1c1a", 0.5)
    for i, (x, y, yaw) in enumerate(((-24.0, 3.6, 0.0), (-9.0, 3.6, 0.0), (20.0, 3.6, 0.0), (-17.0, -3.6, 180.0),
                                      (11.0, -3.6, 180.0), (26.0, -3.6, 180.0), (-60.0, 3.6, 0.0))):
        _car(C, x, y, yaw, bodies[i % len(bodies)], cglass, cdark, chead, ctail)
    C.build()

    # ---- the tower, bridge, far city
    _tower(lk, on)
    _bridge(on)
    if on:
        S.city_lights_below(rng, z=-4.0, r=(70, 430), n=1100, name="cc_city")
    else:
        _dark_city(rng, -4.0, (70, 430))
    if lk.get("searchlights"):
        _searchlights()

    # ---- light: moon fill (stronger in the blackout so shapes stay readable), warm glow when lit
    if on:
        K.area_light((0, 8, 24), (40.0, 24.0), 900.0, "#a9bbff")
        K.area_light((0, 6, 12), (20.0, 8.0), 500.0, "#ffd9a0", rot=(math.radians(60), 0, 0))
    else:
        K.area_light((0, 6, 26), (60.0, 36.0), 2600.0, "#8fa8ff")
        K.area_light((0, 28, 14), (40.0, 14.0), 1200.0, "#9db4ff", rot=(math.radians(60), 0, 0))
        K.area_light((-40, 6, 10), (14.0, 14.0), 900.0, "#8fa8ff")
        K.area_light((0, -22, 56), (20.0, 20.0), 1400.0, "#9db4ff")
