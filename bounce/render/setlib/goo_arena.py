"""goo_arena: an outdoor game arena in a forest clearing, with a pool of green goo for whoever gets knocked out
(saved set; metadata in goo_arena.json). Day.

A round fighting ring (centre (0, 0), radius 12) with a painted floor (slate rim, orange band, sand, gold and red
centre) edged by a low white border and ringed by torches. Just
behind it (centre (0, -21), radius 6) a round pool of glowing lime goo inside a chunky grey stone rim (rim top z 1.2,
goo surface z 0.8), with a wooden sign on two posts behind it ("GOO POOL (YOU'RE OUT)"; set option "sign"
changes it, "" = no sign). Goo drips over the rim and a green glow
ring lies round it. A stadium wraps round the back and both sides (bleachers from radius 31, packed with a blocky
crowd, flags, four floodlight towers) with a big screen behind (y -48) showing the set option "title" (default
"THE GAMES", "" = blank). The +y side is open for cameras; pines and hills far behind.
Knock a kid out of the ring into the pool: a launch / tumble from the ring toward (0, -21), landing at z 0.4.
Seen from high above ("wide", "high"), the ring reads as an arena. Any outdoor contest, game show or duel works.
"""
import math
import os

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane

POOL = (0.0, -21.0)
POOL_R = 6.0


def _ring_band(G, r0, r1, z, m, sides=64):
    """A flat coloured band between radius r0 and r1 (painted ring floor)."""
    for k in range(sides):
        a = 2 * math.pi * (k + 0.5) / sides
        r = (r0 + r1) / 2
        G.box((r * math.cos(a), r * math.sin(a), z), (r1 - r0, 2 * math.pi * r / sides + 0.08, 0.04), m,
              math.degrees(a))


def build(rng, lk):
    plane("ga_lawn", -500, -500, 500, 500, 0.0, S.grass_mat("ga_lawn"))
    G = Batch("ga_ring")
    G.cone((0, 0, -0.02), 29.5, 29.5, 0.04, S._noise_mat("ga_apron", "#3b4a6b", "#34425f", scale=10.0, rough=0.8,
                                                         speck="#2c3852", bump=0.05), sides=72)
    # painted ring floor: dark rim, bright orange band, sand, a gold centre emblem
    G.cone((0, 0, 0.0), 12.0, 12.0, 0.08, mat("ga_slate", "#2f3542", 0.7), sides=64)
    _ring_band(G, 10.6, 11.6, 0.1, mat("ga_orange", "#ff7a1a", 0.5))
    G.cone((0, 0, 0.0), 10.4, 10.4, 0.1, S._noise_mat("ga_sand", "#e2c38c", "#d6b47a", scale=16.0, rough=0.9,
                                                      speck="#b8955e", bump=0.1), sides=64)
    _ring_band(G, 5.6, 6.0, 0.12, mat("ga_white", "#f2f2ee", 0.6))
    G.cone((0, 0, 0.0), 2.6, 2.6, 0.13, mat("ga_gold", "#f4c430", 0.35), sides=40)
    G.cone((0, 0, 0.0), 1.6, 1.6, 0.14, mat("ga_red", "#d62839", 0.5), sides=40)
    white = mat("ga_white", "#f2f2ee", 0.6)
    for k in range(48):                                                   # low white border
        a = 2 * math.pi * (k + 0.5) / 48
        G.box((12.3 * math.cos(a), 12.3 * math.sin(a), 0.2), (1.7, 0.5, 0.4), white, math.degrees(a) + 90)
    # torches around the ring (glowing flames on dark posts)
    post = mat("ga_post", "#2b2b30", 0.6)
    flame = emit_mat("ga_flame", "#ffb030", 6.0)
    core = emit_mat("ga_core", "#fff1a8", 8.0)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        if abs(math.degrees(a) - 270) < 30:                               # leave the way to the pool open
            continue
        x, y = 13.6 * math.cos(a), 13.6 * math.sin(a)
        G.box((x, y, 1.0), (0.4, 0.4, 2.0), post)
        G.cone((x, y, 2.0), 0.6, 0.8, 0.3, post, sides=8)
        G.cone((x, y, 2.3), 0.5, 0.0, 1.1, flame, sides=7)
        G.cone((x, y, 2.3), 0.28, 0.0, 0.65, core, sides=6)
    G.build()
    # the goo pool: stone rim with goo dripping over it, glowing goo, a glow ring on the ground
    P = Batch("ga_pool")
    stone = mat("ga_stone", "#6f7480", 0.85)
    px, py = POOL
    goo = emit_mat("ga_goo", "#4fcf1f", 0.9)
    n = 30
    for k in range(n):
        a = 2 * math.pi * k / n
        P.box((px + (POOL_R + 0.6) * math.cos(a), py + (POOL_R + 0.6) * math.sin(a), 0.6),
              (1.6, 2 * math.pi * (POOL_R + 0.6) / n + 0.25, 1.2), stone, math.degrees(a))
        if k % 3 == 0:                                                    # goo drips over the rim
            r = POOL_R + rng.uniform(0.4, 1.2)
            P.blob((px + r * math.cos(a), py + r * math.sin(a), 1.2), rng.uniform(0.35, 0.6), goo, rng, squash=0.5)
            P.box((px + (POOL_R + 1.42) * math.cos(a), py + (POOL_R + 1.42) * math.sin(a), 0.75),
                  (0.12, 0.45, rng.uniform(0.6, 1.0)), goo, math.degrees(a))
    P.cone((px, py, 0.0), POOL_R + 0.2, POOL_R + 0.2, 0.9, goo, sides=40)
    _ring_band(P, POOL_R + 1.4, POOL_R + 2.6, 0.03, emit_mat("ga_glow", "#9dff5a", 0.8, alpha=0.55), sides=40)
    for k in range(12):                                                   # bubbles on the surface
        a, r = rng.uniform(0, 6.28), rng.uniform(0.5, POOL_R - 1.0)
        P.blob((px + math.cos(a) * r, py + math.sin(a) * r, 0.95), rng.uniform(0.25, 0.6),
               emit_mat("ga_bubble", "#c8ff8a", 2.0), rng, squash=0.6)
    sign = lk.get("sign", os.environ.get("GOO_SIGN", "GOO POOL\n(YOU'RE OUT)"))
    wood = mat("ga_wood", "#8a5a32", 0.8)
    if sign:
        for sx in (-1, 1):
            P.box((px + sx * 3.0, py - POOL_R - 2.2, 2.6), (0.5, 0.5, 5.2), wood)
        P.box((px, py - POOL_R - 2.2, 5.2), (7.4, 0.4, 3.2), mat("ga_board", "#f3e9c6", 0.7))
        P.box((px, py - POOL_R - 2.3, 5.2), (7.8, 0.3, 3.6), wood)
    P.build()
    if sign:
        K.text(str(sign), (px, py - POOL_R - 1.95, 5.2), 0.8, "#2b2b2b", extrude=0.03)
    _stadium(rng, lk)
    # far trees and hills behind the stadium
    T = Batch("ga_trees")
    leaf = [mat("ga_leaf%d" % i, c, 0.85) for i, c in enumerate(("#2f7a3a", "#3a8f45", "#276b33"))]
    trunk = mat("ga_trunk", "#6b4a30", 0.85)
    for i in range(60):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(78, 100)
        S.lowpoly_pine(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.2, 3.2), rng.choice(leaf), trunk,
                       rot=rng.uniform(0, 1))
    for i in range(10):
        a = math.pi * (1.05 + 0.9 * i / 9)
        T.blob((math.cos(a) * 150, math.sin(a) * 150, -8), rng.uniform(30, 45), mat("ga_hill", "#5d9a4e", 0.9),
               rng, squash=0.5)
    T.build()


TEAM = ("#e63946", "#f4a261", "#2a9d8f", "#457b9d", "#9b5de5", "#f15bb5", "#fee440", "#00bbf9", "#ffffff",
        "#06d6a0", "#ef476f", "#ffd166")
SKIN = ("#f2c9a0", "#e0ac86", "#c68642", "#8d5524", "#f5d0b0", "#f8e16c")


def _stadium(rng, lk):
    """Bleachers in a horseshoe behind the pool and down both sides, packed with a blocky crowd; flags,
    floodlight towers and a big screen. The +y side (where cameras usually stand) stays open."""
    B = Batch("ga_stands")
    step = mat("ga_step", "#c9ccd3", 0.7)
    rail = mat("ga_rail", "#1f2a44", 0.5)
    shirts = [mat("ga_sh%d" % i, c, 0.7) for i, c in enumerate(TEAM)]
    skins = [mat("ga_sk%d" % i, c, 0.7) for i, c in enumerate(SKIN)]
    for (R0, rows, a0, a1) in ((31.0, 6, math.radians(150), math.radians(390)),   # the main horseshoe
                               (46.0, 5, math.radians(30), math.radians(150))):   # far stand behind the cameras
        _stand(B, rng, step, rail, shirts, skins, R0, rows, a0, a1)
    _rest(B, rng, lk, rail, shirts)


def _stand(B, rng, step, rail, shirts, skins, R0, rows, a0, a1):
    depth, rise = 2.2, 1.3
    for row in range(rows):
        r = R0 + row * depth
        z = 1.2 + row * rise
        n = int((a1 - a0) * r / 2.0)
        for k in range(n):
            a = a0 + (a1 - a0) * (k + 0.5) / n
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(a) + 90
            B.box((x, y, z / 2), (2.2, 2 * math.pi * r / (n * 2 * math.pi / (a1 - a0)) + 0.1, z), step,
                  math.degrees(a))
            if rng.random() < 0.88:                                       # a fan: body + head, facing the ring
                cx, cy = (r - 0.2) * math.cos(a), (r - 0.2) * math.sin(a)
                B.box((cx, cy, z + 0.75), (0.75, 1.0, 1.5), rng.choice(shirts), math.degrees(a))
                B.box((cx, cy, z + 1.85), (0.7, 0.7, 0.7), rng.choice(skins), math.degrees(a))
                if rng.random() < 0.3:                                    # arms up, cheering
                    B.box((cx, cy, z + 2.1), (0.25, 1.4, 0.9), rng.choice(skins), math.degrees(a))
        if row == 0:                                                      # front wall with a coloured band
            m = int((a1 - a0) * (R0 - 1.2) / 2.0)
            for k in range(m):
                a = a0 + (a1 - a0) * (k + 0.5) / m
                rr = R0 - 1.3
                B.box((rr * math.cos(a), rr * math.sin(a), 0.9), (0.4, 2 * math.pi * rr / (m * 2 * math.pi / (a1 - a0)) + 0.1, 1.8),
                      shirts[(k // 3) % 4 + 2] if k % 6 < 3 else rail, math.degrees(a))


def _rest(B, rng, lk, rail, shirts):
    # flags on tall poles along the front wall
    pole = mat("ga_pole", "#d9d9de", 0.3)
    for i, deg in enumerate(range(160, 385, 25)):
        a = math.radians(deg)
        x, y = 28.5 * math.cos(a), 28.5 * math.sin(a)
        B.box((x, y, 5.5), (0.25, 0.25, 11.0), pole)
        col = shirts[i % len(shirts)]
        t = (-math.sin(a), math.cos(a))
        B.quad([(x, y, 10.8), (x + t[0] * 3.2, y + t[1] * 3.2, 10.4), (x + t[0] * 3.2, y + t[1] * 3.2, 8.4),
                (x, y, 8.6)], col, thick=0.06)
    # floodlight towers
    lamp = emit_mat("ga_lamp", "#fffbe0", 10.0)
    for (x, y) in ((-34, -30), (34, -30), (-40, 6), (40, 6)):
        B.box((x, y, 11), (0.9, 0.9, 22), rail)
        B.box((x, y, 22.5), (4.6, 1.0, 2.6), rail)
        for j in range(3):
            for i2 in range(2):
                B.box((x - 1.5 + j * 1.5, y + 0.55, 22.0 + i2 * 1.1), (1.1, 0.2, 0.8), lamp)
    # big screen behind the back stands
    title = lk.get("title", "THE GAMES")
    sy = -48.0
    B.box((-9, sy, 9), (1.2, 1.2, 18), rail)
    B.box((9, sy, 9), (1.2, 1.2, 18), rail)
    B.box((0, sy, 18.5), (22, 1.2, 8.5), rail)
    B.box((0, sy + 0.65, 18.5), (20.6, 0.1, 7.2), emit_mat("ga_screen", "#16213e", 1.0))
    B.build()
    if title:
        K.text(str(title), (0, sy + 0.75, 18.5), 2.6, "#ffd60a", extrude=0.05, emit=4.0)
