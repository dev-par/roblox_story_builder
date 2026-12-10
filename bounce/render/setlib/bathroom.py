"""bathroom: a small bathroom with a bathtub to hide in (saved set; metadata in bathroom.json).

Pink-tiled lower walls with white above, a grey marble floor, a window over the tub (night; or "look": "day"), a sink
on the left and a shower curtain rail. The tub is hollow, along the back wall: outside 7.4 wide x 3.6 deep x 2.8 high
(front wall pink, white rim), centre (0, -6.4), inside floor z 0.7. A person hiding stands/crouches at (0, -6.4)
with `{"do": "fly", "h": 0.7}` and shows from the chest up over the front rim (rim top z 2.8). A door in the right wall
at y 6. Room: x -9..9, y -9..40, 12 high, no ceiling, the room is long toward +y so cameras stay inside.
Look keys: "tile" (the pink), "wall" (the white). Looks: "room_night" (default) or "room" (daylight).
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, plane

X0, X1, Y0, Y1, H = -9.0, 9.0, -9.0, 40.0, 12.0


def build(rng, lk):
    L = lk.get("lights", 1.0)
    lit = bool(lk.get("night")) or lk.get("name") in ("room_night", "dark_home", "twilight", "night")
    tile = mat("bt_tile", lk.get("tile", "#e8a9bd"), 0.4)
    wall = mat("bt_wall", lk.get("wall", "#f3f1f6"), 0.8)
    white = mat("bt_white", "#fbfbfd", 0.35)
    plane("bt_floor", X0 - 1, Y0 - 1, X1 + 1, Y1 + 1, 0.0,
          S.tex_mat("bt_marble", "concrete", tile=8.0, tint="#aab4c4", tint_mix=0.55, bright=1.05, rough=0.35, normal=0.2))
    B = Batch("bt_room")
    TH = 5.0                                                                            # tile height
    wx, wz, ww, wh = 0.0, 7.4, 4.6, 3.6                                                 # window over the tub
    B.box((X0 - 0.5, (Y0 + Y1) / 2, H / 2), (1.0, Y1 - Y0 + 2, H), wall)
    B.box((X0 + 0.05, (Y0 + Y1) / 2, TH / 2), (0.15, Y1 - Y0, TH), tile)
    dy, dw, dh = 6.0, 4.0, 7.4                                                          # right wall with a door gap
    for (y0_, y1_) in ((Y0 - 1, dy - dw / 2), (dy + dw / 2, Y1 + 1)):
        B.box((X1 + 0.5, (y0_ + y1_) / 2, H / 2), (1.0, y1_ - y0_, H), wall)
        B.box((X1 - 0.05, (y0_ + y1_) / 2, TH / 2), (0.15, y1_ - y0_, TH), tile)
    B.box((X1 + 0.5, dy, (dh + H) / 2), (1.0, dw, H - dh), wall)
    for (cx, cz, sx, sz) in ((( X0 + wx - ww / 2) / 2, H / 2, (wx - ww / 2) - X0, H), ((wx + ww / 2 + X1) / 2, H / 2, X1 - (wx + ww / 2), H),
                             (wx, (wz - wh / 2) / 2, ww, wz - wh / 2), (wx, (wz + wh / 2 + H) / 2, ww, H - (wz + wh / 2))):
        B.box((cx, Y0 - 0.5, cz), (sx, 1.0, sz), wall)
    for (cx, cz, sx, sz) in ((( X0 + wx - ww / 2) / 2, TH / 2, (wx - ww / 2) - X0, TH), ((wx + ww / 2 + X1) / 2, TH / 2, X1 - (wx + ww / 2), TH)):
        B.box((cx, Y0 + 0.05, cz), (sx, 0.15, sz), tile)
    B.box((wx, Y0 + 0.05, TH / 2), (ww, 0.15, TH), tile)
    for (cx, cz, sx, sz) in ((wx, wz - wh / 2, ww + 0.6, 0.35), (wx, wz + wh / 2, ww + 0.6, 0.35),
                             (wx - ww / 2, wz, 0.35, wh), (wx + ww / 2, wz, 0.35, wh), (wx, wz, 0.2, wh)):
        B.box((cx, Y0 + 0.05, cz), (sx, 0.5, sz), white)
    # the tub: a hollow shell (pink front, white rim and inside)
    ty = -6.4
    B.box((0.0, ty + 1.7, 1.4), (7.4, 0.3, 2.8), tile)                                  # front (toward +y)
    B.box((0.0, ty - 1.7, 1.4), (7.4, 0.3, 2.8), white)                                 # back
    for sx in (-1, 1):
        B.box((sx * 3.55, ty, 1.4), (0.3, 3.6, 2.8), tile)
    B.box((0.0, ty, 0.35), (7.0, 3.4, 0.7), white)                                      # tub bottom (inside z 0.7)
    B.box((0.0, ty + 1.7, 2.85), (7.6, 0.55, 0.15), white)                              # rim
    B.box((0.0, ty - 1.7, 2.85), (7.6, 0.55, 0.15), white)
    for sx in (-1, 1):
        B.box((sx * 3.7, ty, 2.85), (0.55, 3.8, 0.15), white)
    B.box((0.0, ty - 1.2, 3.4), (0.4, 0.4, 1.2), mat("bt_chrome", "#c8ced8", 0.2))      # tap
    B.box((0.0, ty - 1.0, 3.9), (0.4, 1.0, 0.3), mat("bt_chrome", "#c8ced8", 0.2))
    # sink and mirror
    B.box((-8.2, 4.0, 2.7), (1.6, 3.4, 0.5), white)
    B.box((-8.5, 4.0, 1.3), (0.8, 0.8, 2.6), white)
    B.box((-8.8, 4.0, 6.8), (0.2, 3.4, 4.0), mat("bt_mirror", "#cfe0ee", 0.05))
    B.build()
    sky = Batch("bt_sky")
    if lit:
        sky.box((wx, Y0 - 40.0, wz), (90.0, 1.0, 60.0), emit_mat("bt_night", "#18307a", 1.4))
        sky.box((wx + 3.0, Y0 - 38.0, wz + 2.0), (2.2, 0.4, 2.2), emit_mat("bt_moon", "#fffbe8", 7.0))
    else:
        sky.box((wx, Y0 - 40.0, wz), (90.0, 1.0, 60.0), emit_mat("bt_day", "#b9defc", 3.0))
    sky.box((X1 + 12.0, dy, 6.0), (1.0, 12.0, 14.0), emit_mat("bt_hall", "#2a2a40", 0.4))   # dark hall beyond the door
    sky.build(shadows=False)
    if lit:
        S.point((0.0, 6.0, 11.0), "#cfd8ff", 380.0 * L, 3.0)
        S.point((wx, Y0 + 3.0, wz), "#8fa8ff", 300.0 * L, 2.0)
        S.point((-6.0, 4.0, 7.0), "#ffe6c8", 160.0 * L, 1.5)
    else:
        S.point((wx, Y0 + 3.0, wz), "#fff1d6", 420.0 * L, 2.5)
        S.point((0.0, 6.0, 11.0), "#ffffff", 300.0 * L, 3.0)
