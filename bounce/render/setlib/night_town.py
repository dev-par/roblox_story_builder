"""night_town: a small town at night, kid-sized (saved set; metadata in night_town.json). Also works by day.

A long red-brick promenade runs along y (x -8..8, from y 60 behind the camera to a stone church tower at y -100),
lit by lampposts every 20 studs (x +-9). Neat 2-storey houses with lit windows and porches face it on both sides
(fronts at x -22 and x +22), bare trees on the lawns between, a diner on the right at y -42 (a brick shop with a lit
window band and a sign: look key "diner", default "OPEN ALL NIGHT"; "" = no diner sign), and the tower (clock
face at z 21; look key "clock", default "12:00"; a bell glows in the belfry). Houses also close the view behind the
camera (y 52). Actors stand on the walk around the origin; the camera comes from +y.
Looks: "city_night" (default; windows and lamps lit), "twilight", "night", or "day" (lights off, a plain street).
"""
import math

import sets as S
import sets_school
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    lit = S.lit_look(lk)
    L = lk.get("lights", 1.0)
    plane("nt_road", -400, -400, 400, 400, 0.0, S.asphalt_mat("nt_asphalt"))
    plane("nt_walk", -8.0, -150, 8.0, 80, 0.04,
          S.plank_mat("nt_brick", "#a54a36", "#8d3d2d", width=0.7, length=1.6, gap="#3a221c", rough=0.8, grain=0.2))
    for sx in (-1, 1):
        plane("nt_lawn%d" % sx, sx * 8.6 if sx > 0 else -40.0, -150, 40.0 if sx > 0 else -8.6, 80, 0.03,
              S.grass_mat("nt_grass%d" % sx) if not lit else mat("nt_lawn_dark%d" % sx, "#27402c", 0.95))
    B = Batch("nt_town")
    curb = mat("nt_curb", "#b9b6b0", 0.8)
    for sx in (-1, 1):
        B.box((sx * 8.3, -35.0, 0.25), (0.6, 230.0, 0.5), curb)
    walls = [mat("nt_wall%d" % i, c, 0.85) for i, c in enumerate(
        ("#8f3b2e", "#3b4f86", "#7d9a7a", "#d9b24c", "#6b4a7a", "#c98f72", "#47658a"))]
    roofs = [mat("nt_roof%d" % i, c, 0.8) for i, c in enumerate(("#3d2f33", "#4a3a3a", "#2e3a44", "#55403a"))]
    trim = mat("nt_trim", "#f1ece2", 0.7)
    doors = [mat("nt_door%d" % i, c, 0.6) for i, c in enumerate(("#a02f2f", "#2f5a8a", "#2f6a4a", "#d9a02f"))]
    shut = [mat("nt_shut%d" % i, c, 0.6) for i, c in enumerate(("#2f3f6a", "#4a2f3a", "#2f5a4a"))]
    glass = emit_mat("nt_glass", "#ffcf7a", 2.4) if lit else mat("nt_glass_day", "#7fa8c8", 0.15)
    bark = mat("nt_bark", "#2a2228", 0.9)
    # houses facing the walk
    def row(x, yaw, ys):
        for y in ys:
            w = rng.choice((12.0, 14.0, 16.0))
            S.townhouse(B, x + (rng.uniform(-1, 1)), y, yaw, w, 12.0, 14.0, rng, rng.choice(walls), rng.choice(roofs),
                        trim, glass, rng.choice(doors), floors=2, porch=3.5 if rng.random() < 0.6 else 0.0,
                        chimney=rng.random() < 0.5, shutters=shut, door_at=rng.uniform(-0.3, 0.3))
    row(-23.0, -90.0, (50.0, 34.0, 18.0, 2.0, -14.0, -30.0, -46.0, -62.0, -78.0))
    row(23.0, 90.0, (50.0, 34.0, 18.0, 2.0, -14.0, -62.0, -78.0))
    row(0.0, 180.0, ())
    # the diner (right, y -42): brick shop, lit window band, awning, sign
    dy, dxf = -42.0, 22.0
    brick = S._brick_mat("nt_dbrick", "#9c3a2c", "#8a3226", "#cfc2b8", scale=1.4)
    B.box((dxf + 6.0, dy, 6.0), (12.0, 22.0, 12.0), brick)
    B.box((dxf - 0.2, dy, 0.5), (0.8, 22.4, 1.0), trim)
    B.box((dxf - 0.2, dy, 12.2), (1.0, 22.6, 0.6), trim)
    win = emit_mat("nt_diner_glass", "#ffd9a0", 2.6) if lit else mat("nt_dglass_day", "#9ec4dc", 0.1)
    for k in range(3):
        B.box((dxf - 0.1, dy - 6.5 + k * 6.5, 4.6), (0.3, 5.0, 4.4), win)
        B.box((dxf - 0.3, dy - 6.5 + k * 6.5, 6.9), (0.3, 5.4, 0.4), trim)
        B.box((dxf - 0.3, dy - 6.5 + k * 6.5, 2.3), (0.3, 5.4, 0.4), trim)
    B.box((dxf - 0.1, dy + 8.6, 4.4), (0.3, 3.0, 8.2), mat("nt_ddoor", "#3a3030", 0.6))
    for k in range(8):                                                       # striped awning
        yy = dy - 9.0 + k * 2.6
        B.quad([(dxf - 0.4, yy, 8.6), (dxf - 0.4, yy + 1.3, 8.6), (dxf - 2.6, yy + 1.3, 7.6), (dxf - 2.6, yy, 7.6)],
               mat("nt_awn%d" % (k % 2), "#f3ece0" if k % 2 else "#b3342c", 0.8), thick=0.12)
    B.build()
    sign = lk.get("diner", "OPEN ALL NIGHT")
    if sign:
        sb = Batch("nt_sign")
        sb.box((dxf - 0.9, dy, 10.4), (0.5, 12.5, 2.4), mat("nt_signbd", "#1b1f2a", 0.5))
        sb.build()
        t = sets_school.text(sign, (dxf - 1.2, dy, 10.4), 1.15, "#fff4d8", rot=(math.radians(90), 0, math.radians(90)),
                             extrude=0.1, emit=3.0 if lit else 0.0)
    # lampposts
    T = Batch("nt_lamps")
    iron = mat("nt_iron", "#1c1c22", 0.5)
    lamp_m = emit_mat("nt_lamp", "#ffd9a0", 9.0) if lit else mat("nt_lamp_off", "#e9e2d0", 0.4)
    for y in range(52, -140, -20):
        for sx in (-1, 1):
            x = sx * 9.2
            T.cone((x, y, 0.0), 0.5, 0.35, 0.9, iron, sides=8)
            T.cone((x, y, 0.9), 0.22, 0.16, 9.6, iron, sides=8)
            T.box((x, y, 10.6), (0.9, 0.9, 0.35), iron)
            T.box((x, y, 11.5), (0.7, 0.7, 1.3), lamp_m)
            T.cone((x, y, 12.1), 0.8, 0.0, 0.9, iron, sides=4, rot=math.pi / 4)
    T.build(shadows=False)
    # bare trees on the lawns
    TB = Batch("nt_trees")
    for y in range(44, -130, -17):
        for sx in (-1, 1):
            S.bare_tree(TB, sx * rng.uniform(12.5, 15.0), y + rng.uniform(-3, 3), rng.uniform(1.0, 1.35), rng, bark)
    TB.build()
    # the church tower closing the far end, with a low nave behind it
    C = Batch("nt_church")
    stone = S._noise_mat("nt_stone", "#8d93a3", "#767c8c", scale=16.0, rough=0.9, speck="#5e6474", bump=0.25)
    ty = -100.0
    C.box((0.0, ty, 13.0), (10.0, 10.0, 26.0), stone)
    C.box((0.0, ty, 26.4), (11.0, 11.0, 1.0), trim)
    for (px, py) in ((-4.4, -4.4), (4.4, -4.4), (-4.4, 4.4), (4.4, 4.4)):
        C.box((px, ty + py, 31.0), (1.2, 1.2, 8.0), stone)
    dark = mat("nt_belfry_dark", "#0d0d12", 0.9)
    C.box((0.0, ty, 31.0), (8.0, 8.0, 7.0), dark)
    for (dx_, dy_, yw) in ((0, 4.1, 0), (0, -4.1, 0)):
        C.box((dx_, ty + dy_, 31.0), (4.4, 0.4, 6.0), emit_mat("nt_belfry_glow", "#ffb455", 2.2) if lit else dark)
    C.box((0.0, ty, 35.3), (11.0, 11.0, 0.8), trim)
    C.cone((0.0, ty, 35.7), 6.8, 0.0, 15.0, mat("nt_spire", "#2a3140", 0.7), sides=4, rot=math.pi / 4)
    C.cone((0.0, ty + 0.0, 26.6), 1.6, 1.0, 2.2, mat("nt_bell", "#c9a24a", 0.35), sides=10)
    C.box((0.0, ty - 15.0, 8.0), (18.0, 20.0, 16.0), stone)
    for side in (-1, 1):
        C.quad([(side * 9.6, ty - 4.0, 16.0), (side * 9.6, ty - 26.0, 16.0), (0.0, ty - 26.0, 23.0),
                (0.0, ty - 4.0, 23.0)][::side], mat("nt_nave_roof", "#3a3036", 0.8), thick=0.5)
    C.box((0.0, ty + 5.1, 3.6), (4.2, 0.4, 7.2), mat("nt_churchdoor", "#4a2f24", 0.7))
    for sx in (-1, 1):
        C.box((sx * 6.5, ty + 5.1, 8.0), (2.2, 0.4, 4.4), emit_mat("nt_churchglass", "#7aa0ff", 1.4) if lit else
              mat("nt_cg_day", "#7a9ac8", 0.2))
    C.build()
    S.clock_face((0.0, ty + 5.15, 21.0), 3.3, lk.get("clock", "12:00"), yaw=0.0, name="nt_clock", lit=lit)
    if lit:                                                              # pools of lamp light and house glow
        for y in (30.0, 8.0, -12.0):
            for sx in (-1, 1):
                S.point((sx * 8.0, y, 9.5), "#ffcf8a", 420.0 * L, 1.5)
        S.point((0.0, 4.0, 14.0), "#bcd0ff", 260.0 * L, 3.0)
        S.point((0.0, ty + 8.0, 30.0), "#ffb455", 500.0 * L, 2.0)
