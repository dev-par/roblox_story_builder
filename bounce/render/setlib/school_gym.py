"""school_gym: an indoor school gym set up for an assembly (saved set; metadata in school_gym.json). Look "hall".

A blocky, bright gym: honey plank floor with painted court lines (court along x: x -13.5..13.5, y -10.5..8.5, centre
circle at (0, -1)). The actors' area is the open floor around the origin (x -14..14, y -12..10); the camera side is
+y. The room runs x -28..28, y -26..28, ceiling z 28 (every wall and the ceiling are cutaways: any camera angle works).
Pieces to stage with:
- the STAGE at the back: x -10..10, y -24..-16, top z 2.5, with front steps at the middle (x -3..3: step tops z 0.8
  at y -15.2..-14.4 and z 1.6 at y -16..-15.2), a dark red CURTAIN behind (y -25.3, z 0..12, with side legs) and a big
  BANNER above it: x -9.5..9.5, z 13.6..18.4, y -25.5 (banner text = look key "banner", default "HERO DAY");
- BLEACHERS along both side walls, 5 solid rows stepping up and away from the court, each a flat standing step that
  runs y -14..14. Stand kids on them with a "raised" height. Row r (0 = lowest, nearest the court) on the RIGHT side:
      row 0: x 16..18, top z 1.4     row 1: x 18..20, top z 2.8     row 2: x 20..22, top z 4.2
      row 3: x 22..24, top z 5.6     row 4: x 24..26, top z 7.0
  The LEFT side is the mirror image (x -18..-16 ... -26..-24), same tops. Rows face the court (the row front is the
  court-side edge); a 2-stud aisle runs between the top row and the wall. Do not put the camera inside the
  bleachers (|x| > 16 and z below the row top there) or inside the stage block (|x| < 10, y -24..-16, z < 2.5);
- two BASKETBALL HOOPS at the court ends: backboards at x = +-14.4, y -1, z 9..13 (rim ring at x = +-13.2, z 10),
  on poles at x = +-15.2 with red padding at the foot;
- the SCOREBOARD high on the right wall (x 27.4, y 0, z 12..18, faces -x), glowing digits;
- big hanging CEILING LIGHTS (3 rows x 4: x -14, 0, 14 and y -16, -6, 4, 14, at z 22.6..23.6); high windows
  along both walls at z 14..19; pennants high on both walls; red wall padding, doors in the +y wall, wall clock.
Look keys: "banner" (text, default HERO DAY), "lights" (true by default; false = the ceiling lights are off: the
fixtures go dark and only the high windows light the gym; with the "hall" look's ambient it stays dim but not black).
Dim gym (lights off, light only from the high windows): LOOK='{"base": "hall", "lights": false, "ambient":
{"strength": 0.2, "color": "#8a9cc8"}}' (without the ambient override the hall look's ambient keeps it fairly bright).
The hoops are occluders (hidden when between the camera and the actors); a camera at |x| ~ 28, z ~ 21 (az +-90 high) is fine.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway

X0, X1, Y0, Y1, H = -28.0, 28.0, -26.0, 28.0, 28.0
ROWS = [(16.0 + 2 * r, 18.0 + 2 * r, 1.4 * (r + 1)) for r in range(5)]      # (x near, x far, top z) on the right
BY0, BY1 = -14.0, 14.0                                                         # bleacher y range


def _planks(name, a, b, mortar):
    """Floorboards: 12-stud planks, 2 studs wide, running along x, two wood tones."""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 12.0
    br.inputs["Row Height"].default_value = 2.0
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Mortar Smooth"].default_value = 0.0
    br.offset = 0.4
    for key, c in (("Color1", a), ("Color2", b), ("Mortar", mortar)):
        h = c.lstrip("#")
        br.inputs[key].default_value = tuple((int(h[k:k + 2], 16) / 255) ** 2.2 for k in (0, 2, 4)) + (1,)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.4
    return m


def _line(B, a, b, w, material, z=0.03):
    """A flat painted line from a to b (floor)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    B.box(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), (math.hypot(dx, dy) + w * 0.5, w, 0.04), material,
          yaw=math.degrees(math.atan2(dy, dx)))


def _arc(B, cx, cy, r, a0, a1, w, material, n=14):
    for k in range(n):
        t0 = math.radians(a0 + (a1 - a0) * k / n)
        t1 = math.radians(a0 + (a1 - a0) * (k + 1) / n)
        _line(B, (cx + r * math.cos(t0), cy + r * math.sin(t0)), (cx + r * math.cos(t1), cy + r * math.sin(t1)), w,
              material)


def build(rng, lk):
    L = float(lk.get("lights", 1.0))                  # ceiling lights: True/1.0 on, False/0 off
    on = L > 0.05
    # ---- floor with court lines
    plane("gym_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0,
          _planks("gym_planks", "#d9a560", "#cf9a52", "#9a6c34"))
    line = mat("gym_line", "#fbfaf4", 0.5)
    red = mat("gym_red", "#c8202a", 0.6)
    blue = mat("gym_blue", "#1f56c4", 0.55)
    wood_top = mat("gym_boards", "#e8c07a", 0.6)
    F = Batch("gym_court")
    CY, w = -1.0, 0.22
    for sx in (-1, 1):
        F.box((sx * 8.7, CY, 0.02), (4.8, 6.0, 0.03), red)                                   # painted keys
    _line(F, (-13.5, -10.5), (13.5, -10.5), w, line)
    _line(F, (-13.5, 8.5), (13.5, 8.5), w, line)
    _line(F, (-13.5, -10.5), (-13.5, 8.5), w, line)
    _line(F, (13.5, -10.5), (13.5, 8.5), w, line)
    _line(F, (0, -10.5), (0, 8.5), w, line)
    _arc(F, 0, CY, 3.0, 0, 360, w, line, n=22)
    for sx in (-1, 1):
        _line(F, (sx * 13.5, CY - 3.0), (sx * 6.3, CY - 3.0), w, line)
        _line(F, (sx * 13.5, CY + 3.0), (sx * 6.3, CY + 3.0), w, line)
        _line(F, (sx * 6.3, CY - 3.0), (sx * 6.3, CY + 3.0), w, line)
        _arc(F, sx * 6.3, CY, 3.0, 90 if sx > 0 else -90, 270 if sx > 0 else 90, w, line, n=10)
        _arc(F, sx * 12.5, CY, 9.0, 115 if sx > 0 else -65, 245 if sx > 0 else 65, w, line, n=16)
    F.build(shadows=False)

    # ---- the room: padded lower walls, cream upper walls, cutaways
    wall = mat("gym_wall", "#f4ead2", 0.85)
    pad = mat("gym_pad", "#c8202a", 0.7)
    trim = mat("gym_trim", "#ffffff", 0.5)
    gold = mat("gym_gold", "#f6c623", 0.5)
    glassm = emit_mat("gym_window", "#cfe6ff", 2.2 if True else 1.0)
    frame = mat("gym_wframe", "#dfe3ea", 0.5)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 3.0), (size[0], size[1], 6.0), pad)
        B.box((cx, cy, 6.0 + (H - 6.0) / 2), (size[0], size[1], H - 6.0), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def windows(B, wx, nx, ys):
        for y in ys:
            B.box((wx + nx * 0.3, y, 16.5), (0.2, 6.6, 5.4), frame)
            B.box((wx + nx * 0.42, y, 16.5), (0.1, 6.0, 4.8), glassm)
            B.box((wx + nx * 0.5, y, 16.5), (0.1, 0.25, 4.8), frame)
            B.box((wx + nx * 0.5, y, 16.5), (0.1, 6.0, 0.25), frame)

    def pennants(B, wx, nx, ys):
        cols = ["#ef476f", "#ffd166", "#06d6a0", "#118ab2", "#ff8c42", "#c77dff"]
        B.box((wx + nx * 0.2, (ys[0] + ys[-1]) / 2, 12.6), (0.1, ys[-1] - ys[0] + 2.4, 0.15), mat("gym_cord", "#3a3a3a", 0.6))
        for k, y in enumerate(ys):
            m = mat("gym_pen%d" % (k % 6), cols[k % 6], 0.6)
            xx = wx + nx * 0.28
            B.quad([(xx, y - 0.9, 12.5), (xx, y + 0.9, 12.5), (xx, y, 10.2), (xx, y, 10.2)], m)

    def left(B):
        windows(B, X0, 1, (-18, -8, 2, 12, 22))
        pennants(B, X0, 1, [-22 + 2 * k for k in range(24)])

    def right(B):
        windows(B, X1, -1, (-18, -8, 22))
        pennants(B, X1, -1, [-22 + 2 * k for k in range(24)])

    def back(B):                                     # y -26: behind the stage, stripe of school colours
        B.box((0, Y0 + 0.3, 12.0), (X1 - X0, 0.2, 0.6), gold)
        B.box((0, Y0 + 0.3, 19.0), (X1 - X0, 0.2, 0.6), blue)
        for sx in (-1, 1):
            B.box((sx * 20, Y0 + 0.35, 14.0), (6.0, 0.15, 6.0), frame)
            B.box((sx * 20, Y0 + 0.45, 14.0), (5.4, 0.1, 5.4), glassm)

    def front(B):                                    # y +28 (camera side): double doors, a wall clock, big letters
        for sx in (-1, 1):
            B.box((sx * 6, Y1 - 0.3, 4.0), (5.0, 0.2, 8.0), mat("gym_door", "#8f5a2d", 0.5))
            B.box((sx * 6, Y1 - 0.42, 4.5), (4.2, 0.1, 6.4), mat("gym_door2", "#b27a45", 0.5))
        B.box((0, Y1 - 0.3, 14.0), (3.4, 0.2, 3.4), mat("gym_clock_rim", "#222a38", 0.5))
        B.box((0, Y1 - 0.42, 14.0), (3.0, 0.1, 3.0), mat("gym_clock", "#ffffff", 0.4))
        B.box((0, Y1 - 0.5, 14.5), (0.14, 0.06, 1.2), mat("gym_hand", "#111827", 0.4))
        B.box((0.5, Y1 - 0.5, 14.0), (1.0, 0.06, 0.14), mat("gym_hand", "#111827", 0.4))
        B.box((0, Y1 - 0.3, 19.0), (X1 - X0, 0.2, 0.6), blue)

    wall_group("gym_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("gym_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0), front)
    wall_group("gym_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("gym_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)

    # ---- ceiling, roof trusses, big hanging lights
    C = Batch("gym_ceiling")
    C.box((0, 1, H + 0.3), (X1 - X0 + 60, Y1 - Y0 + 60, 0.6), mat("gym_ceil", "#eef0f4", 0.85))
    truss = mat("gym_truss", "#6b7380", 0.6)
    for y in (-20, -10, 0, 10, 20):
        C.box((0, y, H - 0.5), (X1 - X0, 0.7, 1.0), truss)
    housing = mat("gym_housing", "#3b3f48", 0.5)
    lamp = emit_mat("gym_lamp", "#fff8e6", 4.0 * L) if on else mat("gym_lamp_off", "#7b808a", 0.5)
    for x in (-14, 0, 14):
        for y in (-16, -6, 4, 14):
            for dx in (-1.1, 1.1):
                C.box((x + dx, y, H - 3.4), (0.12, 0.12, 4.2), housing)         # hanging rods
            C.box((x, y, H - 5.9), (5.2, 3.2, 0.9), housing)
            C.box((x, y, H - 6.4), (4.6, 2.6, 0.2), lamp)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))

    # ---- the stage
    B = Batch("gym_stage")
    skirt = mat("gym_skirt", "#1f56c4", 0.6)
    B.box((0, -20, 1.1), (20, 8, 2.2), skirt)
    B.box((0, -20, 2.35), (20.4, 8.4, 0.3), wood_top)                           # top z 2.5
    B.box((0, -16.05, 1.1), (20, 0.1, 0.35), gold)
    B.box((0, -14.8, 0.4), (6.0, 0.8, 0.8), skirt)                              # steps at the front middle
    B.box((0, -14.8, 0.8), (6.0, 0.8, 0.12), wood_top)
    B.box((0, -15.6, 0.8), (6.0, 0.8, 1.6), skirt)
    B.box((0, -15.6, 1.6), (6.0, 0.8, 0.12), wood_top)
    for sx in (-1, 1):
        B.box((sx * 3.3, -15.2, 1.2), (0.3, 1.6, 2.4), gold)                    # stair rails
    # curtain: dark red folds, side legs, valance, banner
    cur_a, cur_b = mat("gym_cur_a", "#7a1020", 0.85), mat("gym_cur_b", "#5e0b18", 0.85)
    for k in range(24):
        x = -11.5 + k * 1.0
        B.box((x, -25.3, 6.2), (1.0, 0.5 + 0.25 * (k % 2), 12.4), cur_a if k % 2 else cur_b)
    for sx in (-1, 1):
        for k in range(3):
            B.box((sx * (12.2 + k * 0.5), -23.5, 7.0), (0.5, 3.0 + 0.4 * k, 14.0 - k * 0.3), cur_a if k % 2 else cur_b)
    B.box((0, -24.9, 12.6), (24.0, 0.7, 1.0), mat("gym_valance", "#9c1628", 0.8))
    B.box((0, -25.5, 16.0), (19.4, 0.4, 5.0), blue)                             # banner
    B.box((0, -25.28, 13.6), (19.6, 0.2, 0.3), gold)
    B.box((0, -25.28, 18.4), (19.6, 0.2, 0.3), gold)
    for sx in (-1, 1):
        B.box((sx * 9.7, -25.28, 16.0), (0.3, 0.2, 5.1), gold)
    B.build()
    banner = str(lk.get("banner", "HERO DAY"))
    longest = max(len(s) for s in banner.split("\n"))
    nl = banner.count("\n") + 1
    size = min(3.0, 17.0 / max(1, longest) / 0.72, 4.2 / nl / 0.9)
    t = K.text(banner, (0, -25.22, 16.0), size, "#ffd23f", extrude=0.1)

    # ---- bleachers on both sides (solid rows: blue risers, wooden tops)
    BL = Batch("gym_bleachers")
    seat = mat("gym_bseat", "#e0b46c", 0.55)
    rise = mat("gym_brise", "#2a5bd7", 0.6)
    rise2 = mat("gym_brise2", "#c8202a", 0.6)
    ln = BY1 - BY0
    for sx in (-1, 1):
        for r, (xa, xb, top) in enumerate(ROWS):
            xc = sx * (xa + xb) / 2
            BL.box((xc, 0.0, (top - 0.25) / 2), (xb - xa, ln, top - 0.25), rise if r % 2 == 0 else rise2)
            BL.box((xc, 0.0, top - 0.125), (xb - xa, ln, 0.25), seat)
            BL.box((sx * (xa + 0.06), 0.0, top - 0.5), (0.12, ln + 0.1, 0.35), gold)      # trim stripe on the row front
        BL.box((sx * 26.0, BY0 - 0.15, 8.0), (4.0, 0.3, 2.0), mat("gym_rail", "#c9ced6", 0.4))   # end panels
        BL.box((sx * 26.0, BY1 + 0.15, 8.0), (4.0, 0.3, 2.0), mat("gym_rail", "#c9ced6", 0.4))
    BL.build()

    # ---- basketball hoops
    steel = mat("gym_steel", "#7b8493", 0.4)
    padm = mat("gym_hpad", "#c8202a", 0.7)
    board = mat("gym_board", "#f7f9fc", 0.35)
    rim = mat("gym_rim", "#ff6a1a", 0.4, emit=0.6)
    net = mat("gym_net", "#ffffff", 0.7)
    for sx in (-1, 1):
        HB = Batch("gym_hoop%d" % sx)
        HB.box((sx * 15.2, -1.0, 2.0), (1.6, 1.6, 4.0), padm)
        HB.box((sx * 15.2, -1.0, 8.0), (0.5, 0.5, 8.0), steel)
        HB.box((sx * 14.7, -1.0, 12.9), (1.2, 0.4, 0.4), steel)                  # arm
        HB.box((sx * 14.7, -1.0, 9.6), (0.4, 0.4, 0.6), steel)
        HB.box((sx * 14.4, -1.0, 11.0), (0.3, 6.0, 4.0), board)
        HB.box((sx * 14.2, -1.0, 10.9), (0.1, 2.2, 1.6), red)                    # target square
        for k in range(8):                                                       # rim ring (octagon)
            a = math.radians(k * 45)
            HB.box((sx * 13.2 + math.cos(a) * 1.0, -1.0 + math.sin(a) * 1.0, 10.0), (0.45, 0.45, 0.2), rim, yaw=math.degrees(a) + 90)
        for k in range(8):                                                       # net strings
            a = math.radians(k * 45 + 22)
            HB.box((sx * 13.2 + math.cos(a) * 0.8, -1.0 + math.sin(a) * 0.8, 9.3), (0.08, 0.08, 1.4), net)
        S.occluder(HB.build())          # hidden when a hoop would stand between the camera and the actors

    # ---- scoreboard on the right wall
    SB = Batch("gym_scoreboard")
    SB.box((27.45, 0.0, 15.0), (0.7, 13.0, 6.4), mat("gym_sb", "#15181f", 0.5))
    SB.box((27.45, 0.0, 18.3), (0.8, 13.4, 0.4), red)
    for sy in (-6.2, 6.2):
        SB.box((27.3, sy, 18.3), (0.5, 0.15, 3.0), steel)
    sb_objs = list(SB.build())
    em = 2.5 * L if on else 0.0
    rt = (math.radians(90), 0, math.radians(270))                                # faces -x
    sb_objs += [K.text("HOME", (26.95, -3.6, 17.0), 1.1, "#ffffff", rot=rt, extrude=0.05),
                K.text("GUEST", (26.95, 3.6, 17.0), 1.1, "#ffffff", rot=rt, extrude=0.05)]
    for sy, n in ((-3.6, "42"), (3.6, "37")):
        sb_objs.append(K.text(n, (26.95, sy, 14.4), 2.6, "#ffd23f" if on else "#4a4a30", rot=rt, extrude=0.08,
                              emit=em if on else 0.0))
    cutaway(sb_objs, (X1, 0, 0), (-1, 0, 0))                                      # hidden with the right wall

    # ---- lights: big soft ceiling panels (on) + cool window light from the high windows (always)
    if on:
        K.area_light((0, 4.0, H - 3.0), (44.0, 40.0), 14000.0 * L, "#fff6ea", shadow=True, square=True)
    for sx in (-1, 1):
        K.area_light((sx * (X1 - 3.0), 0.0, 16.5), (6.0, 36.0), 1800.0, "#dbeafe", shadow=False,
                     rot=(0, math.radians(-90 * sx), 0))
    return t
