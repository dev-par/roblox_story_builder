"""game_square: a town square on game day (saved set; metadata in game_square.json). Day look.

A big plaza of light grey and white tiles. The actors' stage area is the open plaza near the origin; the camera
side is +y. Pieces to stage with:
- the STAGE at the back: x -15..15, y -27..-15, top z 1.5 (red skirt, tan boards), under a blue banner on two
  poles (banner text = look key "banner", default "THE ANNUAL GAME", centre (0, -25.5, 14)). Coloured bunting
  runs from the banner poles out to lamp posts on both sides;
- the GAME TABLE on the stage at (0, -19): a red table, top z 4.3, piled with three stacks of board games
  (look key "table": false leaves it out, e.g. for a spelling bee or the final stare-down);
- THE RULES stone on the left front at (-16, 2), facing +y: a grey slab with the rules carved in dark letters
  (look key "rules" replaces the text), and right behind it the TALLY WALL (-16, -1.5): a dark slab up to z 15
  with 100 tally marks (20 groups of five) for the hundred games;
- glass office blocks and white buildings all round (the blue and white town of the reference), a few trees.
Look keys: "banner" (text), "table" (true), "rules" (text), "tally" (true).
"""
import math

import sets as S
import sets_school
from sets import Batch, mat, emit_mat, _noise_mat, plane

RULES = "THE RULES\n1. THE KID PICKS THE GAME\n2. IT ALWAYS PLAYS FAIR\n3. IF IT LOSES, IT LEAVES\nTHIS TOWN FOREVER"


def _tiles(name, a, b):
    """A big two-tone tile floor (4-stud tiles)."""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 1.0
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / 8.0, 1 / 8.0, 1 / 8.0)
    for i, c in enumerate((a, b)):
        h = c.lstrip("#")
        ck.inputs["Color%d" % (i + 1)].default_value = tuple(int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)) + (1,)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.55
    return m


def _office(B, x, y, w, d, h, glass, white, frame):
    """A glass office block: white floor slabs between blue glass bands."""
    B.box((x, y, h / 2), (w, d, h), glass)
    fl = 4.0
    z = fl
    while z < h - 0.5:
        B.box((x, y, z), (w + 0.25, d + 0.25, 0.7), white)
        z += fl
    B.box((x, y, h + 0.3), (w + 0.6, d + 0.6, 0.6), frame)
    for k in range(int(w // 6) + 1):                                      # vertical mullions on the front
        B.box((x - w / 2 + k * w / max(1, int(w // 6)), y + d / 2 + 0.1, h / 2), (0.35, 0.3, h), white)


def _plain_block(B, x, y, w, d, h, wall, win):
    B.box((x, y, h / 2), (w, d, h), wall)
    for zf in range(1, int(h // 5)):
        for k in range(int(w // 4)):
            B.box((x - w / 2 + 2 + k * 4, y + d / 2 + 0.05, zf * 5), (1.8, 0.2, 2.2), win)


def build(rng, lk):
    plane("gs_floor", -300, -300, 300, 300, 0.0, _tiles("gs_tiles", "#e9ebee", "#c9ccd2"))
    B = Batch("gs_square")
    red, tan = mat("gs_red", "#c8202a", 0.6), mat("gs_boards", "#e2c08a", 0.75)
    dark = mat("gs_dark", "#2a2a30", 0.8)
    pole = mat("gs_pole", "#e6e6ea", 0.4)
    blue = mat("gs_banner", "#1d4fbf", 0.55)
    stone = _noise_mat("gs_stone", "#aaa8a3", "#94928c", scale=70.0, rough=0.9, speck="#7b7973", bump=0.35)
    # the stage
    B.box((0, -21, 0.65), (30, 12, 1.3), red)
    B.box((0, -21, 1.4), (30.4, 12.4, 0.2), tan)
    for sx in (-1, 1):                                                      # steps up at the front corners
        B.box((sx * 11, -14.2, 0.35), (4, 1.6, 0.7), tan)
    # banner on two poles
    for sx in (-1, 1):
        B.box((sx * 14, -26, 8.5), (0.6, 0.6, 17), pole)
    B.box((0, -26, 14.0), (27.4, 0.5, 4.0), blue)
    B.box((0, -25.7, 12.1), (27.4, 0.3, 0.3), mat("gs_yel", "#f6c623", 0.5))
    B.box((0, -25.7, 15.9), (27.4, 0.3, 0.3), mat("gs_yel2", "#f6c623", 0.5))
    t = sets_school.text(lk.get("banner", "THE ANNUAL GAME"), (0, -25.68, 13.4), 2.3, "#f6c623", extrude=0.08)
    # bunting from the poles out to lamp posts, and across the front of the stage
    flags = [mat("gs_f%d" % i, c, 0.6) for i, c in enumerate(("#ef476f", "#ffd166", "#06d6a0", "#118ab2",
                                                                   "#c77dff", "#ff8c42"))]
    cord = mat("gs_cord", "#3a3a3a", 0.6)
    off = mat("gs_bulb", "#f4f1e8", 0.4)
    for sx in (-1, 1):
        B.box((sx * 34, -10, 7), (0.5, 0.5, 14), pole)
        S.string_lights(B, (sx * 14, -26, 16.5), (sx * 34, -10, 13.5), rng, off, cord, flags=flags, sag=1.8, n=10)
        S.string_lights(B, (sx * 34, -10, 13.5), (sx * 30, 30, 13.0), rng, off, cord, flags=flags, sag=2.4, n=14)
    S.string_lights(B, (-14, -26, 10.5), (14, -26, 10.5), rng, off, cord, flags=flags, sag=1.2, n=14)
    # the game table with stacks of board games
    if lk.get("table", True):
        B.box((0, -19, 3.4), (9, 3.4, 0.5), red)
        for sx in (-1, 1):
            B.box((sx * 4.1, -19, 2.4), (0.5, 3.0, 1.9), red)
        cols = ["#2563eb", "#16a34a", "#facc15", "#dc2626", "#7c3aed", "#f97316", "#0ea5e9"]
        for sx in (-3.0, 0.0, 3.0):
            z = 3.65
            for j in range(rng.randint(3, 5)):
                c = mat("gs_game%d" % rng.randint(0, 9999), rng.choice(cols), 0.5)
                B.box((sx + rng.uniform(-0.2, 0.2), -19 + rng.uniform(-0.2, 0.2), z + 0.18), (2.2, 1.8, 0.36), c,
                      yaw=rng.uniform(-8, 8))
                z += 0.38
    # THE RULES stone and the tally wall
    B.box((-16, 2.0, 0.4), (11, 2.6, 0.8), stone)
    B.box((-16, 2.0, 4.0), (10, 1.6, 6.6), stone)
    sets_school.text(lk.get("rules", RULES), (-16, 2.82, 4.1), 0.62, "#3b3a3f", extrude=0.04)
    if lk.get("tally", True):
        wall = _noise_mat("gs_tallywall", "#4a4a52", "#3f3f47", scale=50.0, rough=0.9)
        mark = mat("gs_mark", "#121214", 0.8)
        B.box((-16, -1.5, 7.5), (11, 1.2, 15), wall)
        for g in range(20):
            gx, gz = -16 - 4.2 + (g % 5) * 2.1, 14.0 - (g // 5) * 1.9
            for m in range(4):
                B.box((gx - 0.6 + m * 0.3, -0.85, gz), (0.13, 0.1, 1.3), mark)
            B.box((gx - 0.15, -0.83, gz), (1.6, 0.1, 0.13), mark, yaw=0)
    # the town round the square
    glass = mat("gs_glass", "#2f86d9", 0.15)
    white = mat("gs_white", "#eef1f4", 0.6)
    frame = mat("gs_frame", "#c9d1da", 0.6)
    wallw = _noise_mat("gs_wallw", "#e6e2dc", "#d8d3cb", scale=60.0, rough=0.9)
    win = mat("gs_win", "#7aa7d6", 0.2)
    for (x, y, w, d, h) in ((-40, -70, 30, 18, 36), (0, -78, 34, 18, 44), (42, -70, 30, 18, 32),
                            (-78, -30, 18, 30, 40), (78, -30, 18, 30, 38), (-78, 22, 18, 30, 30),
                            (78, 22, 18, 30, 34), (-40, 80, 30, 18, 34), (40, 80, 30, 18, 38)):
        _office(B, x, y, w, d, h, glass, white, frame)
    for (x, y, w, d, h) in ((-62, -60, 16, 16, 26), (62, -58, 16, 16, 24), (0, 90, 26, 16, 26)):
        _plain_block(B, x, y, w, d, h, wallw, win)
    leaf = mat("gs_leaf", "#4f9a3a", 0.8)
    trunk = mat("gs_trunk", "#6b4a2b", 0.8)
    for (x, y) in ((-30, -40), (30, -40), (-48, 6), (48, 6), (-30, 40), (30, 40)):
        B.box((x, y, 2.5), (1.2, 1.2, 5), trunk)
        B.box((x, y, 7.0), (6, 6, 5), leaf)
        B.box((x, y, 9.8), (4, 4, 2), leaf)
    B.build()
    return t
