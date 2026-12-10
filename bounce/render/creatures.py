"""Bug creatures for the cooties story (2026-11-19): chunky Roblox-style bugs built from bevelled parts.

Styles (all face +y at yaw 0, base at z = 0, kid-sized so `scale` sets the size the same way turkeys do):
  beetle      a kid turned into a beetle: green shell, big cartoon eyes      ("beetle:#ef4444" adds a cap in that colour)
  ladybug     red shell with black dots                                       ("ladybug:sash" adds the mayor's sash)
  firefly     dark body, glowing yellow tail, flapping wings (fly it with "z")
  cootie      the small cootie bug that spreads it (green, big eyes); scale 0.3-0.5 for swarms
  queen       the Cootie Queen: crowned, angry face, purple-spotted, big wings; use scale 3.5-4.5
  dog         a friendly brown dog with floppy ears and a red collar (scale 0.8)
  gatekeeper  the maze's stone giant ("gatekeeper[:reach|:wide][:red]"); use scale 3.5-4.5

Wing pivots are empties named "bugwing_L/R"; sets.prop() keyframes their flap along the prop's path.
Used through the turkey/creature system: plan beat "turkeys": [{"id": "q", "style": "queen", "scale": 4, ...}].
"""
import math
import re

import proplib

STYLES = ("beetle", "ladybug", "firefly", "cootie", "queen", "dog", "gatekeeper", "cat", "kitty")


def _eyes(k, x0, y, z, r=0.32, angry=False):
    for sx in (-1, 1):
        k.sphere(r, (sx * x0, y, z), "#ffffff", scale=(1, 0.55, 1.15), rough=0.3)
        k.sphere(r * 0.48, (sx * x0 * 0.92, y + r * 0.42, z - r * 0.15), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.sphere(r * 0.14, (sx * x0 * 0.86, y + r * 0.62, z), "#ffffff", rough=0.2)           # catch-light
        if angry:
            k.box((r * 2.2, 0.18, 0.2), (sx * x0, y + 0.05, z + r * 1.25), "#111111", rot=(0, sx * 22, 0), bevel=0.05)


def _legs(k, color, n=3, half_w=1.1, ys=(0.9, 0.0, -0.9), z=0.75, thick=0.22, reach=0.9):
    for sx in (-1, 1):
        for y in ys[:n]:
            k.box((reach, thick, thick), (sx * (half_w + reach / 2 - 0.1), y, z), color, rot=(0, sx * -20, 0), bevel=0.06)
            k.box((thick, thick, z + 0.1), (sx * (half_w + reach - 0.15), y, (z + 0.1) / 2), color, bevel=0.06)


def _antennae(k, x0, y, z, color, tip, length=1.1):
    for sx in (-1, 1):
        k.box((0.1, 0.1, length), (sx * x0, y + 0.25, z + length / 2), color, rot=(-25, sx * 20, 0), bevel=0.03)
        k.sphere(0.16, (sx * (x0 + 0.2), y + 0.55, z + length * 0.95), tip)


def _wings(k, x0, y, z, L, W, color="#dff6ff", emit=0.35, tilt=20):
    """Two wing pivots (bugwing_L / bugwing_R) at the back; each holds a translucent-looking pane + a vein."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        w = k.sphere(1.0, (0, 0, 0), color, scale=(L / 2, W / 2, 0.05), emit=emit, rough=0.2)   # oval wing
        v = k.box((L * 0.85, 0.08, 0.07), (0, 0, 0), "#7dd3fc", bevel=0.02)                     # vein
        for o in (w, v):
            o.parent = piv
            o.location = (sx * L / 2, -W * 0.3, 0.0 if o is w else 0.05)
            o.rotation_euler = (0, 0, math.radians(sx * -tilt))


def beetle(k, cap=None, shell="#2fa84f", dots=None):
    dark = "#14532d" if not dots else "#111111"
    k.box((2.3, 3.0, 0.6), (0, -0.1, 0.75), "#1f2937", bevel=0.2)                          # belly
    k.sphere(1.45, (0, -0.25, 1.35), shell, scale=(0.95, 1.2, 0.62), rough=0.25)           # shell
    k.box((0.09, 3.2, 0.12), (0, -0.25, 2.25), dark, rot=(0, 0, 0), bevel=0.02)             # wing-case split
    if dots:
        for (x, y) in ((-0.7, 0.4), (0.7, 0.4), (-0.85, -0.7), (0.85, -0.7), (-0.4, -1.5), (0.4, -1.5), (0, 0.9)):
            k.sphere(0.28, (x, y - 0.25, 2.0 - 0.15 * abs(x)), "#111111", scale=(1, 1, 0.45), rough=0.3)
    k.box((1.5, 1.2, 1.15), (0, 1.7, 1.3), "#1f2937", bevel=0.3)                            # head
    _eyes(k, 0.42, 2.25, 1.55, r=0.3)
    k.box((0.5, 0.1, 0.12), (0, 2.32, 0.95), "#111111", bevel=0.03)                         # mouth
    _antennae(k, 0.35, 1.9, 1.85, "#111111", "#111111")
    _legs(k, "#111111", half_w=1.0, ys=(0.8, -0.1, -1.0), z=0.7)
    if cap:                                                                                 # the kid's cap
        k.box((1.3, 1.2, 0.45), (0, 1.65, 2.05), cap, bevel=0.15)
        k.box((1.2, 0.8, 0.12), (0, 2.4, 1.86), cap, bevel=0.04)


def ladybug(k, sash=False):
    beetle(k, shell="#e11d2e", dots=True)
    if sash:
        k.box((0.35, 0.12, 2.6), (0, 0.5, 1.75), "#facc15", rot=(55, 0, 90), bevel=0.04)


def firefly(k):
    k.box((1.3, 1.4, 1.1), (0, 0.4, 1.5), "#3f2a1d", bevel=0.3)                             # thorax
    k.box((1.15, 1.8, 1.0), (0, -1.1, 1.35), "#fde047", emit=3.0, bevel=0.35)               # glowing tail
    k.box((1.1, 1.0, 1.0), (0, 1.5, 1.6), "#1f2937", bevel=0.3)                             # head
    k.box((1.25, 0.5, 0.25), (0, 1.3, 2.15), "#ef4444", bevel=0.08)                         # red head shield
    _eyes(k, 0.32, 2.0, 1.65, r=0.26)
    _antennae(k, 0.25, 1.6, 2.0, "#111111", "#111111", length=1.0)
    _legs(k, "#111111", half_w=0.6, ys=(0.7, 0.2, -0.3), z=0.85, thick=0.16, reach=0.6)
    _wings(k, 0.35, 0.2, 2.1, 2.3, 1.3)


def cootie(k):
    k.sphere(1.0, (0, -0.1, 1.15), "#5fd13f", scale=(1.0, 1.2, 0.85), rough=0.4)            # round body
    for (x, y, z) in ((-0.55, -0.6, 1.7), (0.6, -0.2, 1.8), (0.0, -1.1, 1.3), (0.7, -0.9, 1.1)):
        k.sphere(0.22, (x, y, z), "#3c9a2a", scale=(1, 1, 0.5), rough=0.4)
    k.sphere(0.75, (0, 1.05, 1.4), "#7ee05a", rough=0.4)                                     # head
    _eyes(k, 0.3, 1.62, 1.55, r=0.3)
    k.box((0.45, 0.1, 0.1), (0, 1.78, 1.05), "#14532d", bevel=0.03)
    _antennae(k, 0.3, 1.05, 2.0, "#14532d", "#a3e635", length=0.9)
    _legs(k, "#14532d", half_w=0.85, ys=(0.6, -0.1, -0.8), z=0.6, thick=0.17, reach=0.7)


def queen(k):
    body, spot, dark = "#4fbf35", "#7c3aed", "#14532d"
    k.sphere(1.3, (0, -1.4, 1.5), body, scale=(1.0, 1.35, 0.8), rough=0.35)                 # abdomen
    k.box((2.1, 1.6, 1.6), (0, 0.4, 1.7), body, bevel=0.4)                                   # thorax
    for (x, y, z) in ((-0.7, -1.2, 2.3), (0.75, -1.8, 2.1), (0.1, -2.5, 1.8), (-0.9, -2.2, 1.3), (0.9, -0.7, 2.2)):
        k.sphere(0.3, (x, y, z), spot, scale=(1, 1, 0.5), rough=0.3)
    k.box((2.0, 1.7, 1.7), (0, 1.75, 2.35), "#5fd13f", bevel=0.45)                           # big head
    _eyes(k, 0.48, 2.6, 2.55, r=0.38, angry=True)
    k.box((1.0, 0.12, 0.2), (0, 2.66, 1.85), "#111111", bevel=0.04)                          # frown
    for sx in (-1, 1):                                                                       # mandibles
        k.box((0.25, 0.8, 0.25), (sx * 0.45, 2.75, 1.55), dark, rot=(0, 0, sx * 25), bevel=0.08)
    gold = "#facc15"
    k.box((1.5, 1.2, 0.3), (0, 1.75, 3.35), gold, bevel=0.08)                                # crown band
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        k.cyl(0.22, 0.6, (x, 1.75 + (0.35 if i == 1 else 0.0), 3.75), gold, r2=0.02, sides=4, bevel=0.0)
        k.sphere(0.1, (x, 2.3, 3.4), ("#ef4444", "#3b82f6", "#ef4444")[i])
    _antennae(k, 0.55, 1.75, 3.3, dark, "#a3e635", length=1.3)
    _legs(k, dark, half_w=1.0, ys=(0.9, 0.0, -0.9), z=1.0, thick=0.3, reach=1.2)
    _wings(k, 0.6, -0.2, 2.6, 3.2, 1.8, color="#e9d5ff", emit=0.4, tilt=25)


def dog(k, coat="#c58a50"):
    k.box((1.3, 2.6, 1.2), (0, 0, 1.55), coat, bevel=0.3)                                  # body
    k.box((1.15, 1.1, 1.05), (0, 1.55, 2.35), coat, bevel=0.3)                             # head
    k.box((0.7, 0.7, 0.5), (0, 2.25, 2.15), "#e8c79c", bevel=0.18)                         # snout
    k.sphere(0.16, (0, 2.62, 2.3), "#111111", rough=0.3)                                   # nose
    k.box((0.4, 0.04, 0.12), (0, 2.6, 1.98), "#7f1d1d", bevel=0.03)                        # mouth
    k.box((0.3, 0.15, 0.32), (0, 2.5, 1.8), "#f472b6", bevel=0.08)                         # tongue
    for sx in (-1, 1):
        k.sphere(0.13, (sx * 0.3, 2.1, 2.6), "#111111", rough=0.2)                         # eyes
        k.sphere(0.04, (sx * 0.27, 2.21, 2.65), "#ffffff", rough=0.2)
        k.box((0.3, 0.45, 0.7), (sx * 0.62, 1.4, 2.5), "#7c4a24", rot=(0, sx * -15, 0), bevel=0.1)   # floppy ears
        for y in (0.9, -0.9):
            k.box((0.38, 0.38, 1.0), (sx * 0.4, y, 0.5), coat, bevel=0.1)                  # legs
            k.box((0.42, 0.5, 0.18), (sx * 0.4, y + 0.08, 0.09), "#e8c79c", bevel=0.06)    # paws
    k.box((0.22, 0.9, 0.22), (0, -1.6, 2.2), coat, rot=(-40, 0, 0), bevel=0.08)            # tail
    k.box((1.2, 0.2, 0.25), (0, 1.0, 2.0), "#ef4444", bevel=0.06)                          # collar


def cat(k, sit=False, fur="#f0a24a"):
    """Biscuit: a smug orange cat (half-lidded eyes, little smirk). ~2.7 studs tall running, ~3.2 sitting.
    Styles: "cat" (on all fours, for running/walking), "cat:sit" (upright, tail curled round the paws)."""
    dark, cream, pink = "#c9741f", "#fff1d6", "#f7a8b8"
    if not sit:
        k.box((1.1, 2.1, 1.0), (0, 0, 1.45), fur, bevel=0.28)                              # body
        for i, y in enumerate((-0.6, 0.0, 0.6)):
            k.box((1.12, 0.22, 0.08), (0, y, 1.97), dark, bevel=0.03)                      # stripes
        hy, hz = 1.45, 2.05
        for sx in (-1, 1):
            for y in (0.7, -0.7):
                k.box((0.32, 0.32, 1.0), (sx * 0.38, y, 0.55), fur, bevel=0.09)            # legs
                k.box((0.36, 0.5, 0.16), (sx * 0.38, y + 0.08, 0.09), cream, bevel=0.06)   # paws
        k.box((0.24, 0.24, 1.0), (0, -1.2, 2.0), fur, rot=(-22, 0, 0), bevel=0.08)         # tail up
        k.box((0.24, 0.24, 0.55), (0, -1.45, 2.65), dark, rot=(-50, 0, 0), bevel=0.08)     # tail tip
    else:
        k.box((1.15, 1.35, 1.1), (0, -0.35, 0.62), fur, bevel=0.3)                         # haunches
        k.box((0.95, 0.9, 1.5), (0, 0.2, 1.45), fur, bevel=0.25)                           # chest
        k.box((0.6, 0.12, 1.1), (0, 0.66, 1.2), cream, bevel=0.05)                         # white bib
        for sx in (-1, 1):
            k.box((0.3, 0.3, 1.05), (sx * 0.28, 0.62, 0.55), fur, bevel=0.08)              # front legs
            k.box((0.34, 0.5, 0.16), (sx * 0.28, 0.7, 0.09), cream, bevel=0.06)            # paws
        k.box((0.22, 1.5, 0.22), (0.75, 0.15, 0.15), fur, rot=(0, 0, 22), bevel=0.08)      # tail curled round
        k.box((0.22, 0.5, 0.22), (0.55, 0.95, 0.15), dark, rot=(0, 0, 55), bevel=0.08)
        hy, hz = 0.62, 2.65
    k.box((1.2, 1.0, 1.0), (0, hy, hz), fur, bevel=0.3)                                    # head
    k.box((0.55, 0.32, 0.34), (0, hy + 0.55, hz - 0.18), cream, bevel=0.12)                # muzzle
    k.box((0.2, 0.1, 0.14), (0, hy + 0.72, hz - 0.02), pink, bevel=0.04)                   # nose
    k.box((0.34, 0.04, 0.07), (-0.11, hy + 0.7, hz - 0.28), "#7f1d1d", rot=(0, 0, 12), bevel=0.01)   # smirk
    k.box((0.34, 0.04, 0.07), (0.11, hy + 0.7, hz - 0.28), "#7f1d1d", rot=(0, 0, -12), bevel=0.01)
    for sx in (-1, 1):
        k.box((0.36, 0.28, 0.5), (sx * 0.42, hy - 0.05, hz + 0.62), fur, rot=(0, sx * -14, 0), bevel=0.08)   # ears
        k.box((0.2, 0.06, 0.32), (sx * 0.42, hy + 0.1, hz + 0.58), pink, rot=(0, sx * -14, 0), bevel=0.02)
        k.sphere(0.2, (sx * 0.3, hy + 0.5, hz + 0.1), "#ffffff", scale=(1, 0.5, 1.0), rough=0.3)             # eyes
        k.sphere(0.1, (sx * 0.3, hy + 0.6, hz + 0.06), "#111111", scale=(1, 0.5, 1.2), rough=0.2)
        k.box((0.46, 0.14, 0.2), (sx * 0.3, hy + 0.58, hz + 0.2), fur, bevel=0.04)                          # lazy lid
        for j in (-1, 0, 1):
            k.box((0.8, 0.025, 0.025), (sx * 0.78, hy + 0.55, hz - 0.2 + j * 0.1), "#ffffff",
                  rot=(0, 0, sx * (-8 + j * 10)), bevel=0.0)                                                # whiskers


def gatekeeper(k, pose="down", red=False):
    """The maze's Gatekeeper (2026-11-20): a hunched stone giant, mossy, heavy brow, glowing eyes (cyan, or red when
    it hunts), a big nose (it sniffs) and arms so long the fists hang by its ankles. Kid-sized like the other
    creatures: about 7.3 tall at scale 1, so scale 3.5-4.5 makes it 26-33 studs (the maze walls are 36).
    pose: "down" (arms hanging), "reach" (both arms straight forward, hands open), "wide" (arms out to the sides,
    wall to wall). Build variants and swap them with show/hide to change pose or eye colour."""
    import bpy
    st, st2, moss = "#a2a6aa", "#b3b6b8", "#4f9a3f"
    eye = "#ff2a2a" if red else "#5ef2ff"
    dark = eye                                                         # cracks glow with the eyes (reads at night)
    for sx in (-1, 1):                                                                    # legs + feet
        k.box((1.2, 1.3, 2.4), (sx * 0.8, -0.1, 1.3), st, rough=0.9, bevel=0.12)
        k.box((1.5, 1.9, 0.6), (sx * 0.8, 0.15, 0.3), st2, rough=0.9, bevel=0.12)
        k.box((0.7, 0.12, 0.07), (sx * 0.8, 0.56, 1.6), dark, emit=2.5, rough=0.9, bevel=0.0)       # knee crack
    k.box((2.9, 1.5, 0.9), (0, -0.1, 2.9), st2, rough=0.9, bevel=0.15)                   # hips
    k.box((3.8, 2.1, 2.9), (0, 0.1, 4.7), st, rot=(10, 0, 0), rough=0.9, bevel=0.2)       # hunched torso
    k.box((1.6, 0.12, 0.08), (0.6, 1.2, 4.2), dark, rot=(10, 0, 20), emit=2.5, rough=0.9, bevel=0.0)    # cracks
    k.box((0.08, 0.12, 1.0), (-0.9, 1.2, 5.2), dark, rot=(10, 12, 0), emit=2.5, rough=0.9, bevel=0.0)
    for sx in (-1, 1):                                                                    # mossy shoulders
        k.box((1.5, 1.9, 0.5), (sx * 1.6, 0.0, 6.25), moss, rough=0.95, bevel=0.15)
    k.box((2.2, 2.0, 1.8), (0, 0.75, 6.8), st2, rough=0.9, bevel=0.2)                     # head
    k.box((2.4, 0.7, 0.55), (0, 1.75, 7.35), st, rough=0.9, bevel=0.12)                   # heavy brow
    for sx in (-1, 1):
        k.box((0.6, 0.12, 0.3), (sx * 0.5, 1.78, 6.95), eye, emit=9.0, rough=0.4, bevel=0.03)   # glowing eyes
    k.box((0.55, 0.7, 0.75), (0, 1.95, 6.55), st, rough=0.9, bevel=0.12)                  # big nose
    k.box((1.3, 0.12, 0.14), (0, 1.77, 6.0), "#2b2f36", rough=0.9, bevel=0.0)                  # stone mouth slit
    k.box((1.2, 1.4, 0.4), (0.2, 0.6, 7.85), moss, rough=0.95, bevel=0.12)                # moss on its head
    for sx, nm in ((-1, "L"), (1, "R")):                                                  # long arms on pivots
        piv = bpy.data.objects.new("gk_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 2.35, 0.2, 6.0)
        parts = [k.box((1.1, 1.1, 2.8), (0, 0, -1.4), st, rough=0.9, bevel=0.12),        # upper arm
                 k.box((1.2, 1.2, 2.6), (0, 0.05, -4.0), st2, rough=0.9, bevel=0.12),     # forearm
                 k.box((1.6, 1.4, 1.3), (0, 0.1, -5.9), st, rough=0.9, bevel=0.15),       # big hand
                 k.box((0.35, 0.4, 0.8), (-0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),  # fingers
                 k.box((0.35, 0.4, 0.8), (0.0, 0.6, -6.75), st2, rough=0.9, bevel=0.06),
                 k.box((0.35, 0.4, 0.8), (0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),
                 k.box((0.6, 0.12, 0.07), (0.1, 0.6, -2.6), dark, emit=2.5, rough=0.9, bevel=0.0)]    # elbow crack
        for o in parts:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        if pose == "reach":
            piv.rotation_euler = (math.radians(95), 0, math.radians(sx * 6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 95), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 6), 0)


# ------------------------------------------------------------------ kitty: an acting cat (2026-12, Meow rebuild)
KITTY_FACES = ("neutral", "happy", "meow", "sad", "smug", "shock", "closed")


def _pivot(k, name, loc, parent=None):
    import bpy
    p = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(p)
    p.parent = parent or k.root
    p.location = loc
    return p


class _Group:
    """Parts made inside `with _Group(k, pivot):` are re-parented to the pivot, keeping where they are."""
    def __init__(self, k, pivot):
        self.k, self.pivot = k, pivot

    def __enter__(self):
        self.before = set(self.k.root.children)
        return self

    def __exit__(self, *a):
        off, p = [0.0, 0.0, 0.0], self.pivot
        while p is not None and p is not self.k.root:                 # the pivot's place in the creature's space
            for i in range(3):
                off[i] += p.location[i]
            p = p.parent
        for o in set(self.k.root.children) - self.before:
            if o is self.pivot:
                continue
            o.parent = self.pivot
            o.location = tuple(o.location[i] - off[i] for i in range(3))
        return False


def _kitty_eye(k, x, y, z, iris, look="open"):
    """A big glossy cartoon eye centred at (x, y, z), facing +y."""
    if look == "closed":                                                    # a curved shut line
        k.box((0.42, 0.06, 0.07), (x, y + 0.2, z - 0.02), "#1f1720", bevel=0.02)
        return
    k.sphere(0.3, (x, y, z), "#141018", scale=(1.0, 0.55, 1.12), rough=0.15)               # dark eye
    k.sphere(0.22, (x, y + 0.05, z - 0.03), iris, scale=(1.0, 0.55, 1.1), rough=0.15)       # iris
    k.sphere(0.13, (x, y + 0.11, z - 0.03), "#050407", scale=(1.0, 0.5, 1.15), rough=0.1)   # pupil
    k.sphere(0.085, (x + 0.09, y + 0.17, z + 0.11), "#ffffff", emit=0.6, rough=0.1)         # big shine
    k.sphere(0.04, (x - 0.08, y + 0.17, z - 0.11), "#ffffff", emit=0.6, rough=0.1)          # small shine


def _kitty_face(k, name, hy, hz, fur, iris):
    """One expression: eyes, lids/brows and mouth. hy/hz = head centre (front face at hy + 0.55)."""
    fy = hy + 0.5
    ex, ez = 0.31, hz + 0.08
    shut = name == "closed"
    for sx in (-1, 1):
        _kitty_eye(k, sx * ex, fy, ez, iris, "closed" if shut else "open")
        if name == "smug":                                                  # flat half lids
            k.box((0.66, 0.2, 0.3), (sx * ex, fy + 0.12, ez + 0.2), fur, bevel=0.05)
        elif name == "sad":                                                 # lids slanting down to the outside
            k.box((0.66, 0.2, 0.22), (sx * ex, fy + 0.13, ez + 0.26), fur, rot=(0, sx * 18, 0), bevel=0.05)
        elif name == "shock":                                               # raised brows
            k.box((0.32, 0.06, 0.07), (sx * ex, fy + 0.08, ez + 0.5), "#3a2a2a", rot=(0, sx * -12, 0), bevel=0.02)
    my, mz = fy + 0.17, hz - 0.33
    if name in ("meow", "shock"):                                           # open mouth (+ tongue for a meow)
        big = 1.0 if name == "meow" else 0.6
        k.sphere(0.17 * big + 0.03, (0, my, mz - 0.06), "#5b1a24", scale=(1.0, 0.4, 1.15), rough=0.4)
        if name == "meow":
            k.sphere(0.1, (0, my + 0.04, mz - 0.14), "#f472a0", scale=(1.0, 0.45, 0.6), rough=0.4)
    elif name in ("happy", "smug"):                                         # a wide "w" smile
        for sx in (-1, 1):
            k.box((0.2, 0.05, 0.06), (sx * 0.09, my, mz), "#3a1a1a", rot=(0, sx * -28, 0), bevel=0.015)
    elif name == "sad":                                                     # a little frown
        for sx in (-1, 1):
            k.box((0.16, 0.05, 0.06), (sx * 0.07, my, mz - 0.02), "#3a1a1a", rot=(0, sx * 25, 0), bevel=0.015)
    else:                                                                   # neutral / closed: small "w"
        for sx in (-1, 1):
            k.box((0.14, 0.05, 0.06), (sx * 0.06, my, mz), "#3a1a1a", rot=(0, sx * -20, 0), bevel=0.015)


def _kitty_opts(arg):
    o = dict(pose="sit", fur="#f0902a", dark="#c4631a", belly="#fff4e3", eye="#58c46a", collar=None, bell=False,
             ear="#f7a8b8", stripes=True)
    for tok in [t for t in re.split(r"[;:]", arg or "") if t]:
        if "=" in tok:
            key, val = tok.split("=", 1)
            o[key] = val
        elif tok in ("sit", "stand"):
            o["pose"] = tok
        elif tok == "bell":
            o["bell"] = True
        elif tok == "plain":
            o["stripes"] = False
    return o


def kitty(k, arg=""):
    """An acting cat, Roblox-chunky with big glossy cartoon eyes (~3.3 studs tall sitting, ~2.9 standing).
    Spec "kitty[:sit|:stand][;fur=#hex][;dark=#hex][;belly=#hex][;eye=#hex][;collar=#hex][;bell][;plain]".
    Rig (animated per frame by sets.update_rigs): kitty_head pivot (turn / nod), kitty_leg_* (walk), kitty_tail
    (sway), one group per expression in KITTY_FACES (kitty_face_<name>), and three meow dots above the head
    (kitty_dot<i>_on: glowing ball, kitty_dot<i>_off: empty ring)."""
    o = _kitty_opts(arg)
    fur, dark, belly, eye = o["fur"], o["dark"], o["belly"], o["eye"]
    sit = o["pose"] == "sit"
    if sit:
        k.box((1.3, 1.45, 1.1), (0, -0.3, 0.58), fur, bevel=0.32)                         # haunches
        k.box((1.05, 1.0, 1.55), (0, 0.15, 1.42), fur, bevel=0.3)                         # chest
        k.box((0.66, 0.1, 1.15), (0, 0.66, 1.25), belly, bevel=0.05)                      # bib
        for sx in (-1, 1):
            k.box((0.32, 0.32, 1.1), (sx * 0.3, 0.55, 0.55), fur, bevel=0.09)             # front legs
            k.box((0.38, 0.5, 0.18), (sx * 0.3, 0.66, 0.1), belly, bevel=0.07)            # paws
            k.box((0.5, 0.9, 0.36), (sx * 0.62, -0.1, 0.2), fur, bevel=0.12)              # back feet
        neck, head_off, tail_at = (0, 0.2, 2.15), (0, 0.15, 0.6), (0, -0.95, 0.35)
        top = 3.45
    else:
        k.box((1.15, 2.1, 1.05), (0, -0.1, 1.45), fur, bevel=0.3)                         # body
        k.box((0.7, 1.4, 0.1), (0, 0.0, 0.92), belly, bevel=0.04)                         # tummy
        neck, head_off, tail_at = (0, 0.85, 1.75), (0, 0.4, 0.45), (0, -1.15, 1.7)
        top = 3.05
        for i, (sx, y) in enumerate(((-1, 0.65), (1, 0.65), (-1, -0.8), (1, -0.8))):
            leg = _pivot(k, "kitty_leg_%d" % i, (sx * 0.36, y, 1.15))
            leg["phase"] = 0 if (i in (0, 3)) else 1
            with _Group(k, leg):
                k.box((0.33, 0.33, 1.05), (sx * 0.36, y, 0.6), fur, bevel=0.09)
                k.box((0.38, 0.5, 0.17), (sx * 0.36, y + 0.08, 0.09), belly, bevel=0.06)
    if o["stripes"]:
        for i, y in enumerate((-0.55, -0.05, 0.4) if not sit else (-0.75, -0.3)):
            k.box((1.18 if not sit else 1.33, 0.2, 0.08), (0, y, 1.99 if not sit else 1.13), dark, bevel=0.03)
    if o["collar"]:
        k.cyl(0.55, 0.18, (neck[0], neck[1] + 0.05, neck[2] - 0.1), o["collar"], rot=(10, 0, 0))
        if o["bell"]:
            k.sphere(0.17, (neck[0], neck[1] + 0.58, neck[2] - 0.28), "#f2c230", rough=0.25)
    tail = _pivot(k, "kitty_tail", tail_at)
    with _Group(k, tail):
        tx, ty, tz = tail_at
        k.box((0.24, 0.24, 1.2), (tx, ty - 0.15, tz + 0.55), fur, rot=(-18, 0, 0), bevel=0.08)
        k.box((0.24, 0.24, 0.6), (tx, ty - 0.45, tz + 1.3), dark, rot=(-40, 0, 0), bevel=0.08)
    head = _pivot(k, "kitty_head", neck)
    hy, hz = neck[1] + head_off[1], neck[2] + head_off[2]
    with _Group(k, head):
        k.box((1.4, 1.1, 1.08), (0, hy, hz), fur, bevel=0.34)                             # head
        k.box((0.62, 0.34, 0.36), (0, hy + 0.5, hz - 0.28), belly, bevel=0.14)            # muzzle
        k.box((0.2, 0.1, 0.13), (0, hy + 0.68, hz - 0.12), "#f59ab0", bevel=0.04)         # nose
        if o["stripes"]:
            for j in (-1, 0, 1):
                k.box((0.12, 0.6, 0.06), (j * 0.24, hy - 0.05, hz + 0.53), dark, rot=(0, j * 8, 0), bevel=0.02)
        for sx in (-1, 1):
            k.box((0.42, 0.3, 0.55), (sx * 0.45, hy - 0.05, hz + 0.68), fur, rot=(0, sx * -16, 0), bevel=0.08)
            k.box((0.24, 0.06, 0.34), (sx * 0.45, hy + 0.11, hz + 0.63), o["ear"], rot=(0, sx * -16, 0), bevel=0.02)
            for j in (-1, 0, 1):
                k.box((0.85, 0.025, 0.025), (sx * 0.8, hy + 0.5, hz - 0.22 + j * 0.1), "#ffffff",
                      rot=(0, 0, sx * (-8 + j * 10)), bevel=0.0)                          # whiskers
    for name in KITTY_FACES:
        g = _pivot(k, "kitty_face_" + name, (0, 0, 0), parent=head)
        with _Group(k, g):
            _kitty_face(k, name, hy, hz, fur, eye)
    for i in range(3):                                                                  # meow dots
        x = (i - 1) * 0.6
        on = k.sphere(0.17, (x, hy, top + 0.55), "#ffd34d", emit=4.0, rough=0.2)
        on.name = "kitty_dot%d_on" % i
        off = k.torus(0.16, 0.035, (x, hy, top + 0.55), "#f8f4e8", rot=(90, 0, 0), emit=0.8)
        off.name = "kitty_dot%d_off" % i


def build(style_spec, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    style, _, arg = str(style_spec).partition(":")
    k = proplib.Kit("bug_" + style)
    if style == "beetle":
        beetle(k, cap=arg or None)
    elif style == "ladybug":
        ladybug(k, sash=(arg == "sash"))
    elif style == "firefly":
        firefly(k)
    elif style == "cootie":
        cootie(k)
    elif style == "queen":
        queen(k)
    elif style == "dog":
        dog(k)
    elif style == "cat":                             # "cat" (all fours) or "cat:sit"
        cat(k, sit=(arg == "sit"))
    elif style == "kitty":                           # an acting cat (see kitty)
        kitty(k, arg)
    elif style == "gatekeeper":                     # "gatekeeper", "gatekeeper:reach", "gatekeeper:wide:red"
        opts = arg.split(":") if arg else []
        gatekeeper(k, pose=next((o for o in opts if o in ("down", "reach", "wide")), "down"), red="red" in opts)
    else:
        raise ValueError("unknown creature style %r" % style_spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    return k.root


def is_bug(style_spec):
    return str(style_spec).partition(":")[0] in STYLES
