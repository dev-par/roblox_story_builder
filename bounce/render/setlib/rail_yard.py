"""rail_yard: a freight rail yard on the edge of the city (saved set; metadata in rail_yard.json). Night by default;
a beat's "look": "day" or "dusk" works too.

Gravel everywhere. The main track runs left-right through the origin (rails at y -2 and +2, top at z 0.55), so a
person can stand beside it or lie across it (lying on the track: z 0.6). Behind it a second, empty track
(y -11) and a third (y -21) with two parked freight cars (x -40..-10 and 8..38). A concrete wall (y -31, 9 high)
closes the yard, with a billboard on posts above it (x 16) and a lit city skyline beyond. Two floodlight towers
(x -20 and 24, y -6.5) throw orange pools of light; a signal post (x -13, y 4) shows a red lamp. Barrels and
concrete blocks sit at the sides. Toward the camera (+y) it is open gravel with a few weeds.
"""
import math

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane

RAIL_Z = 0.55          # top of the rails (stand beside, or lie across at z 0.6)
TRACKS = (0.0, -11.0, -21.0)


def _track(B, y, x0, x1, rail, tie, bed):
    B.box(((x0 + x1) / 2, y, 0.12), (x1 - x0, 7.0, 0.24), bed)                       # ballast bed
    x = x0 + 0.6
    while x < x1:
        B.box((x, y, 0.3), (0.9, 6.4, 0.16), tie)                                   # sleepers
        x += 2.0
    for dy in (-2.0, 2.0):
        B.box(((x0 + x1) / 2, y + dy, 0.47), (x1 - x0, 0.34, 0.18), rail)          # rail head
        B.box(((x0 + x1) / 2, y + dy, 0.4), (x1 - x0, 0.14, 0.12), rail)           # web


def _freight_car(B, x0, x1, y, body, rib, dark, rng):
    L, W, H, z0 = x1 - x0, 6.0, 7.5, 1.9
    xc = (x0 + x1) / 2
    B.box((xc, y, z0 + H / 2), (L, W, H), body)
    B.box((xc, y, z0 + H + 0.2), (L + 0.2, W + 0.3, 0.4), dark)                     # roof
    x = x0 + 1.2
    while x < x1 - 0.5:
        B.box((x, y + W / 2 + 0.06, z0 + H / 2), (0.25, 0.14, H - 0.4), rib)        # side ribs (camera side)
        x += 2.4
    B.box((xc, y + W / 2 + 0.1, z0 + H * 0.45), (5.0, 0.12, H * 0.75), rib)         # sliding door
    B.box((xc, y, z0 - 0.35), (L - 1.0, W - 1.0, 0.7), dark)                        # underframe
    for wx in (x0 + 2.5, x0 + 5.0, x1 - 5.0, x1 - 2.5):
        for dy in (-2.0, 2.0):
            B.box((wx, y + dy, 1.0), (1.7, 0.35, 1.7), dark)                        # wheels


def _floodlight(B, x, y, pole, lamp_mat, lights):
    B.box((x, y, 9.0), (0.6, 0.6, 18.0), pole)
    B.box((x, y, 18.2), (4.2, 0.8, 0.5), pole)
    for dx in (-1.4, 0.0, 1.4):
        B.box((x + dx, y + 0.45, 17.8), (1.0, 0.3, 0.8), lamp_mat)
    L = bpy.data.lights.new("ry_flood", "SPOT")
    L.energy = 60000.0 * lights
    L.color = (1.0, 0.72, 0.42)
    L.spot_size = math.radians(110)
    L.spot_blend = 0.6
    L.shadow_soft_size = 1.2
    ob = bpy.data.objects.new("ry_flood", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (x, y + 1.0, 17.5)
    ob.rotation_euler = (math.radians(25 if y < 0 else -25), 0, 0)     # tilt toward the tracks


def build(rng, lk):
    night = bool(lk.get("night")) or lk.get("name") == "night"
    lights = lk.get("lights", 1.0) if night else 0.0
    gravel = _noise_mat("ry_gravel", "#47433f", "#6f6961", scale=260.0, rough=0.95, speck="#26231f", bump=0.6, detail=6.0)
    plane("ry_ground", -900, -900, 900, 900, 0.0, gravel)
    rail = mat("ry_rail", "#9aa0a8", 0.3, spec=0.6)
    tie = mat("ry_tie", "#4a3a2e", 0.9)
    bed = _noise_mat("ry_bed", "#5a554f", "#7e776e", scale=300.0, rough=0.95, bump=0.6, detail=6.0)
    T = Batch("ry_tracks")
    for y in TRACKS:
        _track(T, y, -260, 260, rail, tie, bed)
    T.build()
    # freight cars on the back track
    F = Batch("ry_cars")
    dark = mat("ry_dark", "#24252a", 0.7)
    rust, rust2 = mat("ry_rust", "#8a3b2a", 0.75), mat("ry_rust_rib", "#6e2e21", 0.75)
    blue, blue2 = mat("ry_blue", "#3e5f7a", 0.7), mat("ry_blue_rib", "#2f4a61", 0.7)
    _freight_car(F, -40.0, -10.0, TRACKS[2], rust, rust2, dark, rng)
    _freight_car(F, 8.0, 38.0, TRACKS[2], blue, blue2, dark, rng)
    _freight_car(F, -76.0, -46.0, TRACKS[2], mat("ry_green", "#4d6b45", 0.75), mat("ry_green_rib", "#3c5536", 0.75), dark, rng)
    F.build()
    # the wall, billboard and skyline
    W = Batch("ry_wall")
    conc = S.concrete_mat("ry_wall", "#9b978f")
    W.box((0, -31.0, 4.5), (520, 1.2, 9.0), conc)
    for x in range(-250, 251, 10):
        W.box((x, -30.3, 4.5), (0.8, 0.4, 9.0), mat("ry_wall_post", "#87837b", 0.9))
    stains = [mat("ry_tag%d" % i, c, 0.8) for i, c in enumerate(("#c2410c", "#7c3aed", "#0e7490", "#be185d"))]
    for k in range(9):                                       # painted blocks of colour along the wall (no words)
        x = rng.uniform(-70, 70)
        W.box((x, -30.35, rng.uniform(1.6, 3.4)), (rng.uniform(3, 7), 0.12, rng.uniform(1.2, 2.6)), rng.choice(stains))
    pole = mat("ry_pole", "#3b3d42", 0.6)
    W.box((12.0, -33.0, 13.0), (0.6, 0.6, 26.0), pole)
    W.box((20.0, -33.0, 13.0), (0.6, 0.6, 26.0), pole)
    W.box((16.0, -32.6, 21.5), (16.0, 0.5, 7.0), mat("ry_board_frame", "#1f2937", 0.6))
    board = emit_mat("ry_board", "#7dd3fc", 0.7 if night else 0.5)
    W.box((16.0, -32.3, 21.5), (15.0, 0.2, 6.2), board)
    lamp = emit_mat("ry_lamp", "#ffd9a0", 6.0 if night else 0.8)
    _floodlight(W, -20.0, -6.5, pole, lamp, lights)
    _floodlight(W, 24.0, -6.5, pole, lamp, lights)
    # signal post with a red lamp, a switch box
    W.box((-13.0, 4.0, 3.0), (0.35, 0.35, 6.0), pole)
    W.box((-13.0, 4.0, 6.4), (1.0, 0.7, 1.8), dark)
    W.box((-13.0, 4.38, 6.8), (0.5, 0.1, 0.5), emit_mat("ry_red", "#ff2a2a", 5.0))
    W.box((-13.0, 4.38, 6.1), (0.5, 0.1, 0.5), mat("ry_off", "#1a3d22", 0.4))
    W.box((-16.0, 4.6, 0.9), (1.6, 1.0, 1.8), mat("ry_box", "#6b7280", 0.6))
    # side clutter: barrels and concrete blocks (kept out of the camera lane in front of the origin)
    barrel = mat("ry_barrel", "#1e40af", 0.6)
    for (x, y) in ((22.0, 5.5), (23.6, 6.4), (22.6, 7.4), (-26.0, -6.0), (-24.6, -5.4)):
        W.cone((x, y, 0.0), 0.75, 0.75, 2.2, barrel, 12)
    for (x, y, yaw) in ((27.0, 4.0, 10), (-28.0, 6.0, -8), (-34.0, -15.0, 0), (36.0, -14.5, 0)):
        W.box((x, y, 1.0), (4.0, 2.0, 2.0), conc, yaw=yaw)
    weeds = mat("ry_weed", "#556b2f", 0.9)
    for k in range(70):
        x, y = rng.uniform(-80, 80), rng.uniform(5, 60)
        if abs(x) < 10 and y < 30:
            continue
        W.cone((x, y, 0.0), rng.uniform(0.3, 0.6), 0.0, rng.uniform(0.6, 1.4), weeds, 5)
    K.text("CITY NIGHTS", (16.0, -32.15, 21.5), 2.2, "#0b1220")
    # low warehouses and a fence toward +y, so reverse angles see a lit yard edge, not a void
    shed = mat("ry_shed", "#4b4f57", 0.8)
    shed_lit = emit_mat("ry_shed_win", "#ffcf8a", 2.0 if night else 0.0)
    for (x, y, w, h) in ((-55, 85, 40, 12), (-10, 95, 30, 9), (35, 88, 44, 14), (80, 80, 30, 10)):
        W.box((x, y, h / 2), (w, 16, h), shed)
        for k in range(int(w / 6)):
            if rng.random() < 0.6:
                W.box((x - w / 2 + 3 + k * 6, y - 8.1, h * 0.6), (2.4, 0.2, 1.6), shed_lit)
    fence = mat("ry_fence", "#5b6068", 0.5)
    for x in range(-150, 151, 6):
        W.box((x, 66.0, 2.5), (0.25, 0.25, 5.0), fence)
    W.box((0, 66.0, 4.8), (300, 0.15, 0.15), fence)
    W.box((0, 66.0, 2.5), (300, 0.12, 0.12), fence)
    W.build()
    S.city_skyline(rng, night, tall_side=-1)
