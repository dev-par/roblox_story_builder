"""cobble_lane: a cosy storybook village street of rounded cobblestones, seen at a cat's eye level (saved set;
metadata in cobble_lane.json). Dusk by default (windows and lanterns glowing, string lights on); a beat's "look"
can be "day", "twilight" or "night".

The street runs along y (from y 70 behind the camera to the clock tower at y -104) and is 20 studs wide
(x -10..10). Tall stone and plaster cottages line both sides, their fronts at x -10 (left) and x 10 (right), with
arched doors (10 high, so cats look small), shuttered windows and flower boxes. String lights with bunting cross
the street every 20 studs at z ~19. Pieces to stage with:
- a low stone garden wall on the left, x -8.8, y -2..12, top (a ledge to sit on) at z 3.0;
- a shop on the right with a big display window: glass at x 10.2, y -26..-14, an empty lit display bay behind it
  (x 10.6..14, floor z 0.6) for a reflection or a shop cat;
- the stone clock tower at the far end (0, -104), its clock face at z 46 facing the street. The hands show
  look key "clock" (default "10:10"): a beat's "look": {"base": "day", "clock": "7:01"};
- the tallest house (the "highest roof in town") on the left at y -60: its ridge runs along x -18 at z 43.1
  (a cat stands on it at (-18, -60), "z": 43.1), with a chimney. At night/twilight a full moon hangs behind it
  (look key "moon": true adds it to any look; "moon_at": [x, y, z] moves it).
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    lit = S.lit_look(lk)
    L = lk.get("lights", 1.0)
    plane("cl_street", -400, -400, 400, 400, 0.0, S.cobble_mat("cl_cobbles"))
    B = Batch("cl_houses")
    walls = [_noise_mat("cl_wall%d" % i, a, b, scale=60.0, rough=0.9, bump=0.15) for i, (a, b) in enumerate((
        ("#e8dcc4", "#d9caae"), ("#f0d2b4", "#e3c09e"), ("#cfd8c4", "#bfcab3"), ("#d4dbe2", "#c2cbd4"),
        ("#e9c9a8", "#dcb48e"), ("#c9b8a3", "#b8a690")))]
    walls.append(S._brick_mat("cl_brick", "#a8735e", "#96644f", "#d8ccc0", scale=1.2))
    stone = _noise_mat("cl_stone", "#b8b2a6", "#a29b8e", scale=90.0, rough=0.9, speck="#8a8478", bump=0.3)
    roofs = [mat("cl_roof%d" % i, c, 0.75) for i, c in enumerate(("#8c3f2e", "#6b4a3c", "#a2553a", "#5c4b52"))]
    trim = mat("cl_trim", "#efe8da", 0.7)
    door_m = [mat("cl_door%d" % i, c, 0.6) for i, c in enumerate(("#7a4a2a", "#3f6f5a", "#8e3b34", "#3d5a80"))]
    shut = [mat("cl_shut%d" % i, c, 0.6) for i, c in enumerate(("#3f7a5a", "#5b7fa6", "#9b4a3a", "#7a8c3f"))]
    flow = [mat("cl_fl%d" % i, c, 0.7) for i, c in enumerate(("#ff6b8b", "#ffd166", "#c77dff", "#ffffff", "#ef476f"))]
    leaf = mat("cl_leaf", "#4f8f3a", 0.8)
    flow.append(leaf)
    flow.append(leaf)
    glass = emit_mat("cl_glass_lit", "#ffc46b", 2.2) if lit else mat("cl_glass", "#2f4258", 0.12)
    lant = emit_mat("cl_lantern", "#ffd27a", 5.0) if lit else mat("cl_lantern_off", "#f3e2b0", 0.3)
    lanterns = []

    def house(xf, yaw, cy, w, h, chimney=None):
        S.cottage(B, xf, cy, yaw, w - 0.8, 16.0, h, rng, rng.choice(walls), rng.choice(roofs), stone, glass,
                  rng.choice(door_m), shutters=shut, flowers=flow, floors=2 if h < 30 else 3,
                  chimney=rng.random() < 0.4 if chimney is None else chimney, lantern=lant,
                  door_at=rng.uniform(-0.4, 0.4))
        lanterns.append((xf + (1.2 if xf < 0 else -1.2), cy, 9.0))

    def row(xf, yaw, y0, y1):
        y = y0
        while y - 15.0 > y1 - 4.0:
            w = min(rng.uniform(15.0, 20.0), max(15.0, y - y1))
            house(xf, yaw, y - w / 2, w, rng.choice((22.0, 24.0, 26.0, 28.0)))
            y -= w
    # left fronts face +x (yaw -90), right fronts face -x (yaw 90)
    row(-10.0, -90.0, 72.0, -51.0)
    house(-10.0, -90.0, -60.0, 18.0, 36.0, chimney=True)                   # the tall house: the highest roof
    row(-10.0, -90.0, -69.0, -96.0)
    row(10.0, 90.0, 72.0, -14.0)
    row(10.0, 90.0, -34.0, -96.0)
    # the shop (right, y -34..-14): set back 4, a lit display bay in front with a big window
    S.cottage(B, 14.0, -24.0, 90.0, 19.0, 14.0, 24.0, rng, walls[3], roofs[0], stone, glass, door_m[3],
              shutters=shut, flowers=flow, door_at=0.45)
    bay = mat("cl_bay", "#efe3cf", 0.8)
    B.box((12.3, -24.0, 0.3), (3.6, 13.0, 0.6), stone)                       # display floor
    B.box((12.3, -24.0, 11.0), (3.8, 13.6, 0.6), stone)                      # bay roof
    for yy in (-30.6, -17.4):
        B.box((12.3, yy, 5.7), (3.6, 0.8, 11.4), stone)                      # side piers
    B.box((13.9, -24.0, 5.5), (0.2, 12.4, 10.0), bay)                         # back wall of the display
    awn = [mat("cl_awn0", "#d94f4f", 0.8), mat("cl_awn1", "#f6efe6", 0.8)]
    for k in range(14):                                                       # striped awning
        yy = -30.5 + k * (13.0 / 13)
        B.quad([(10.2, yy - 0.47, 12.6), (10.2, yy + 0.47, 12.6), (7.6, yy + 0.47, 10.6), (7.6, yy - 0.47, 10.6)],
               awn[k % 2], thick=0.15)
    gm = mat("cl_shopglass", "#cfe6ff", 0.04)
    gm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.16
    try:
        gm.surface_render_method = "BLENDED"
    except Exception:
        gm.blend_method = "BLEND"
    G = Batch("cl_shopwindow")
    G.box((10.2, -24.0, 5.8), (0.12, 12.4, 9.6), gm)
    G.build(shadows=False)
    S.point((12.5, -24.0, 9.5), "#ffe2b0", 260.0 * L, 1.5)
    # garden wall with a ledge on the left (cats sit on top: z 3.0)
    for k in range(12):
        B.box((-8.8, -1.5 + k * 1.2, 1.4), (1.8, 1.25, 2.8), stone)
    B.box((-8.8, 5.0, 2.85), (2.3, 14.6, 0.35), stone)
    for k in range(6):                                                        # a hedge and flowers behind it
        B.blob((-9.6, -1.0 + k * 2.6, 3.8), 1.4, leaf, rng, squash=0.8)
    # far end: clock tower, with a row of houses behind it closing the view
    B.box((0.0, -104.0, 26.0), (12.0, 12.0, 52.0), stone)
    for z in (14.0, 30.0, 52.5):
        B.box((0.0, -104.0, z), (13.0, 13.0, 1.0), trim)
    B.cone((0.0, -104.0, 53.0), 9.0, 0.3, 14.0, roofs[3], sides=4, rot=math.radians(45))
    B.box((0.0, -97.6, 5.5), (5.0, 0.6, 11.0), door_m[0])
    for x in (-32.0, -14.0, 14.0, 32.0):
        S.cottage(B, x, -110.0, 0.0, 17.0, 14.0, rng.choice((24.0, 28.0)), rng, rng.choice(walls),
                  rng.choice(roofs), stone, glass, rng.choice(door_m), shutters=shut, flowers=flow)
    S.clock_face((0.0, -97.6, 46.0), 4.2, lk.get("clock", "10:10"), yaw=0.0, name="cl_clock", lit=lit)
    # behind the camera: a house across the street closes the reverse view
    S.cottage(B, 0.0, 74.0, 180.0, 22.0, 14.0, 26.0, rng, walls[0], roofs[1], stone, glass, door_m[1],
              shutters=shut, flowers=flow, chimney=True)
    # potted shrubs and barrels along the walls
    pot = mat("cl_pot", "#b5653e", 0.8)
    for (x, y) in ((-8.6, 22.0), (8.6, 14.0), (-8.6, -12.0), (8.6, -40.0), (-8.6, -34.0), (8.6, 30.0), (-8.6, 40.0)):
        B.cone((x, y, 0.0), 1.1, 1.4, 1.8, pot, sides=12)
        B.blob((x, y, 3.0), 1.6, leaf, rng, squash=0.9)
    B.build()
    # string lights + bunting across the street
    SL = Batch("cl_strings")
    bulb = emit_mat("cl_bulb", "#ffd98a", 6.0 if lit else 1.2)
    cord = mat("cl_cord", "#2a2622", 0.6)
    flags = [mat("cl_flag%d" % i, c, 0.8) for i, c in enumerate(("#e85d5d", "#f2c14e", "#5fa8d3", "#7cc47a", "#f4f1e8"))]
    for y in (36.0, 18.0, 0.0, -18.0, -36.0, -54.0, -72.0, -88.0):
        dy = rng.uniform(-3, 3)
        S.string_lights(SL, (-10.2, y + dy, 19.5), (10.2, y - dy, 19.5), rng, bulb, cord, flags, sag=3.0, n=12)
    SL.build(shadows=False)
    if lk.get("name") in ("night", "twilight", "city_night") or lk.get("moon"):
        mx, my, mz = lk.get("moon_at", (-200.0, -60.0, 300.0))  # above the tall house, seen from the street below
        S.moon((mx, my, mz), 40.0)
    if lit:                                                    # warm pools under some lanterns
        for (x, y, z) in lanterns[::2][:8]:
            if -60 < y < 40:
                S.point((x * 0.9, y, z), "#ffbe6b", 900.0 * L, 1.0)
        for y in (18.0, 0.0, -18.0):
            S.point((0.0, y, 16.0), "#ffd28a", 700.0 * L, 2.0)
