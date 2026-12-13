"""Zoo animals for the video engine: chunky, bevelled, toy-bright Roblox pets with big glossy cartoon eyes.

All face +y at yaw 0, feet at z 0.  Heights at scale 1 (studs):
  frog        ~3     "frog" | "frog:cool" (sunglasses + gold crown)
  gorilla     ~7
  fox         ~3.6
  lion        ~5
  penguin     ~3     light (< 25 objects) for crowds
  polar_bear  ~5     "polar_bear" | "polar_bear:sleep" (curled up, eyes shut, ~1.8 tall; fits a bathtub)
  trex        ~10
  dragon      ~10    gold; "dragon" | "dragon:bow" (head down) | "dragon:fly" (legs tucked, wings wide)
  shadow_beast ~20   head and shoulders only, glowing eyes + purple cracks, no feet (sits at z 0 .. 20)
Dragon wings are pivots named bugwing_L/R (the renderer flaps them when the creature moves).
Use through creatures.build("frog:cool"): zoo.build(style, k, arg) is called with a proplib.Kit.
"""
import math

STYLES = ("frog", "gorilla", "fox", "lion", "penguin", "polar_bear", "trex", "dragon", "shadow_beast")


# ------------------------------------------------------------------ helpers

def _eye(k, x, y, z, r=0.3, iris="#2b1b10", look="open", pupil_k=0.5):
    """Big glossy cartoon eye centred at (x, y, z) facing +y: white, iris, pupil, two shine dots."""
    if look == "closed":
        k.box((r * 1.5, 0.07, 0.08), (x, y + r * 0.5, z - 0.02), "#1f1720", bevel=0.02)
        k.box((r * 0.5, 0.07, 0.08), (x - r * 0.6, y + r * 0.5, z + 0.05), "#1f1720", rot=(0, -35, 0), bevel=0.02)
        k.box((r * 0.5, 0.07, 0.08), (x + r * 0.6, y + r * 0.5, z + 0.05), "#1f1720", rot=(0, 35, 0), bevel=0.02)
        return
    k.sphere(r, (x, y, z), "#ffffff", scale=(1.0, 0.55, 1.12), rough=0.15)
    k.sphere(r * 0.72, (x, y + r * 0.22, z - r * 0.05), iris, scale=(1.0, 0.55, 1.1), rough=0.15)
    k.sphere(r * pupil_k, (x, y + r * 0.42, z - r * 0.05), "#050407", scale=(1.0, 0.5, 1.15), rough=0.1)
    k.sphere(r * 0.28, (x + r * 0.28, y + r * 0.6, z + r * 0.33), "#ffffff", emit=0.7, rough=0.1)
    k.sphere(r * 0.13, (x - r * 0.26, y + r * 0.6, z - r * 0.33), "#ffffff", emit=0.7, rough=0.1)


def _blush(k, x, y, z, r=0.2, color="#ff8fb1"):
    k.sphere(r, (x, y, z), color, scale=(1.3, 0.35, 0.8), rough=0.6)


def _limb(k, p0, p1, w, color, d=None, bevel=0.15, rough=0.5, emit=0.0):
    """A box from p0 to p1 (width w in x, depth d in z): any direction."""
    dx, dy, dz = (p1[i] - p0[i] for i in range(3))
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    yaw = math.degrees(math.atan2(-dx, dy))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    mid = tuple((p0[i] + p1[i]) / 2 for i in range(3))
    return k.box((w, L, d or w), mid, color, rot=(pitch, 0, yaw), bevel=bevel, rough=rough, emit=emit)


def _pivot_wings(k, x0, y, z, L, W, color, bone, emit=0.2, tilt=15, rough=0.2):
    """bugwing_L / bugwing_R pivots (flapped by the renderer) holding a golden membrane and bone struts."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        parts = [k.sphere(1.0, (0, 0, 0), color, scale=(L / 2, W / 2, 0.06), emit=emit, rough=rough)]
        offs = [(sx * L / 2, -W * 0.25, 0.0)]
        rots = [(0, 0, math.radians(sx * -tilt))]
        parts.append(k.box((L * 0.95, 0.22, 0.2), (0, 0, 0), bone, bevel=0.06, emit=emit, rough=rough))      # arm bone
        offs.append((sx * L / 2, W * 0.12, 0.08))
        rots.append((0, 0, math.radians(sx * -tilt * 0.4)))
        for f, (fx, fy) in enumerate(((0.8, -0.9), (0.55, -1.3), (0.28, -1.5))):                            # finger bones
            parts.append(k.box((L * 0.55, 0.13, 0.13), (0, 0, 0), bone, bevel=0.04, emit=emit, rough=rough))
            offs.append((sx * L * (0.12 + 0.3 * f / 2 + 0.25), -W * 0.2 + fy * 0.5, 0.08))
            rots.append((0, 0, math.radians(sx * (-tilt + 50 + 28 * f))))
        for o, off, rot in zip(parts, offs, rots):
            o.parent = piv
            o.location = off
            o.rotation_euler = rot


# ------------------------------------------------------------------ frog

def frog(k, arg=""):
    g, g2, belly = "#5bd14a", "#4cbd3c", "#f4f1c8"
    k.sphere(1.0, (0, 0, 0.95), g, scale=(1.3, 1.2, 0.95), rough=0.4)                      # body
    k.sphere(1.0, (0, 0.55, 0.85), belly, scale=(0.95, 0.65, 0.78), rough=0.5)             # belly
    k.sphere(1.0, (0, 0.55, 1.75), g, scale=(1.4, 1.05, 0.72), rough=0.4)                  # wide head
    for sx in (-1, 1):
        k.sphere(0.62, (sx * 1.05, -0.2, 0.62), g2, scale=(0.75, 1.1, 0.95), rough=0.4)     # back thighs
        k.box((0.75, 1.0, 0.24), (sx * 1.0, 0.85, 0.12), g2, bevel=0.1)                    # big flat feet
        for t in (-0.25, 0.0, 0.25):
            k.sphere(0.12, (sx * 1.0 + t, 1.4, 0.16), g2, scale=(1, 1, 0.8))                # toes
        k.box((0.34, 0.34, 0.8), (sx * 0.62, 1.0, 0.48), g2, bevel=0.1)                    # front arms
        k.box((0.5, 0.42, 0.2), (sx * 0.62, 1.2, 0.1), g2, bevel=0.08)                     # hands
        k.sphere(0.5, (sx * 0.72, 0.62, 2.3), g, scale=(1, 1, 1), rough=0.4)               # eye bumps
        _eye(k, sx * 0.72, 0.9, 2.38, r=0.48, iris="#f59e0b", pupil_k=0.42)
        _blush(k, sx * 1.15, 1.18, 1.62, 0.26)
    # wide smile: a curved line made of three boxes, with up-turned ends
    k.box((1.2, 0.08, 0.09), (0, 1.5, 1.42), "#2c4a1f", bevel=0.02)
    for sx in (-1, 1):
        k.box((0.34, 0.08, 0.09), (sx * 0.72, 1.44, 1.5), "#2c4a1f", rot=(0, sx * -35, 0), bevel=0.02)
    for sx in (-1, 1):
        k.sphere(0.06, (sx * 0.14, 1.52, 1.78), "#2c4a1f")                                  # nostrils
    if arg == "cool":
        for sx in (-1, 1):
            k.box((0.85, 0.2, 0.6), (sx * 0.72, 1.28, 2.38), "#0b0b0f", bevel=0.14, rough=0.1)    # lens
            k.box((0.3, 0.05, 0.14), (sx * 0.9, 1.4, 2.55), "#ffffff", rot=(0, 25, 0), emit=0.5, bevel=0.01)   # glint
            k.box((0.1, 0.5, 0.12), (sx * 1.2, 0.95, 2.4), "#0b0b0f", bevel=0.03)           # arm
        k.box((0.5, 0.18, 0.14), (0, 1.28, 2.45), "#0b0b0f", bevel=0.04)                    # bridge
        # small gold crown sitting between the eyes
        k.cyl(0.38, 0.28, (0, 0.45, 2.55), "#f5c518", sides=16, rough=0.2, emit=0.15)
        for a in range(5):
            ang = a * 2 * math.pi / 5
            k.cyl(0.1, 0.3, (0.3 * math.sin(ang), 0.45 + 0.3 * math.cos(ang), 2.85), "#f5c518",
                  r2=0.01, sides=4, rough=0.2, emit=0.15, bevel=0.0)
        k.sphere(0.08, (0, 0.78, 2.6), "#ef4444", emit=0.4)


# ------------------------------------------------------------------ gorilla

def gorilla(k, arg=""):
    d, face, ch = "#3a3a40", "#8a8a92", "#55555d"
    for sx in (-1, 1):
        k.box((1.3, 1.5, 2.0), (sx * 0.85, 0.0, 1.0), d, bevel=0.3)                         # stubby legs
        k.box((1.4, 1.9, 0.6), (sx * 0.85, 0.35, 0.3), d, bevel=0.2)                        # feet
        k.box((1.2, 1.2, 4.0), (sx * 2.35, 0.55, 3.0), d, rot=(-8, 0, sx * -6), bevel=0.35)   # long arms
        k.box((1.35, 1.5, 0.95), (sx * 2.5, 0.85, 0.5), d, bevel=0.28)                       # fists on the ground
        for f in (-0.4, 0, 0.4):
            k.box((0.28, 0.2, 0.24), (sx * 2.5 + f, 1.62, 0.42), ch, bevel=0.06)             # knuckles
        k.sphere(1.05, (sx * 1.7, 0.0, 5.0), d, scale=(1, 1, 0.85))                         # shoulder bulge
    k.box((3.1, 2.1, 3.0), (0, 0, 3.7), d, bevel=0.5)                                       # torso
    k.box((2.2, 0.25, 1.9), (0, 1.05, 4.0), ch, bevel=0.2)                                  # grey chest plate
    k.box((0.12, 0.28, 1.5), (0, 1.12, 4.0), d, bevel=0.03)                                 # centre line
    k.box((1.9, 1.7, 1.5), (0, 0.5, 5.9), d, bevel=0.4)                                     # head
    k.box((1.9, 0.5, 0.45), (0, 1.15, 6.35), d, bevel=0.14)                                 # heavy brow
    k.box((1.35, 0.3, 0.95), (0, 1.3, 5.7), face, bevel=0.2)                                # face plate
    k.box((0.7, 0.25, 0.4), (0, 1.38, 5.4), "#6f6f78", bevel=0.12)                          # muzzle
    for sx in (-1, 1):
        _eye(k, sx * 0.42, 1.42, 5.92, r=0.24, iris="#4a2c12", pupil_k=0.55)
        k.sphere(0.07, (sx * 0.12, 1.62, 5.44), "#16161a")                                  # nostrils
        k.sphere(0.35, (sx * 1.05, 0.4, 5.9), face, scale=(0.5, 1, 1))                      # ears
    k.box((0.7, 0.1, 0.1), (0, 1.52, 5.2), "#16161a", bevel=0.03)                           # mouth
    k.box((1.1, 1.6, 0.9), (0, -1.0, 3.3), d, bevel=0.3)                                    # rump
    k.box((2.0, 1.8, 2.4), (0, -0.4, 5.1), d, bevel=0.4)                                    # hump


# ------------------------------------------------------------------ fox

def fox(k, arg=""):
    o, w, bk = "#f26b1d", "#ffffff", "#17120f"
    k.box((1.2, 2.1, 1.2), (0, -0.1, 1.6), o, bevel=0.35)                                   # body
    k.box((0.95, 0.5, 0.95), (0, 0.9, 1.65), w, bevel=0.25)                                 # white chest
    for sx in (-1, 1):
        for y in (0.7, -0.8):
            k.box((0.34, 0.36, 0.95), (sx * 0.38, y, 0.65), o, bevel=0.1)                    # legs
            k.box((0.4, 0.5, 0.26), (sx * 0.38, y + 0.08, 0.13), bk, bevel=0.08)            # black paws
    k.box((1.6, 1.25, 1.2), (0, 1.15, 2.55), o, bevel=0.4)                                  # head
    k.box((0.7, 0.65, 0.5), (0, 1.8, 2.35), w, bevel=0.2)                                   # muzzle
    k.sphere(0.13, (0, 2.15, 2.5), bk, rough=0.2)                                           # nose
    for sx in (-1, 1):
        k.box((0.5, 0.4, 0.5), (sx * 0.72, 1.55, 2.28), w, bevel=0.16)                       # cheek fluff
        k.cyl(0.38, 0.9, (sx * 0.55, 1.05, 3.45), o, r2=0.02, sides=4, rot=(0, sx * 12, 0), bevel=0.0)   # ears
        k.cyl(0.22, 0.6, (sx * 0.55, 1.12, 3.4), "#3b1a10", r2=0.01, sides=4, rot=(0, sx * 12, 0), bevel=0.0)
        _eye(k, sx * 0.45, 1.78, 2.72, r=0.3, iris="#3a2418")
        _blush(k, sx * 0.78, 1.78, 2.38, 0.2)
    k.box((0.3, 0.06, 0.07), (0, 2.18, 2.2), "#3a1d10", bevel=0.01)                         # mouth
    for i, (y, z, s) in enumerate(((-1.25, 1.75, 0.5), (-1.7, 2.25, 0.58), (-1.9, 2.85, 0.5))):
        k.sphere(s, (0, y, z), o, scale=(0.9, 1.0, 1.0))                                    # fluffy tail
    k.sphere(0.5, (0, -1.95, 3.25), w, scale=(0.9, 1.0, 1.0))                               # white tip


# ------------------------------------------------------------------ lion

def lion(k, arg=""):
    t, m, md = "#e0a23c", "#8a4b1c", "#6e3a14"
    k.box((1.8, 3.0, 1.6), (0, -0.2, 2.35), t, bevel=0.4)                                   # body
    for sx in (-1, 1):
        for y in (1.0, -1.3):
            k.box((0.55, 0.6, 1.6), (sx * 0.6, y, 0.8), t, bevel=0.15)                       # legs
            k.box((0.62, 0.8, 0.28), (sx * 0.6, y + 0.1, 0.14), "#f2c777", bevel=0.1)        # paws
    for i in range(3):
        k.sphere(0.2 + 0.03 * i, (0.1 * (i - 1), -1.95 - 0.05 * i, 2.5 - 0.35 * i), t)       # tail
    k.sphere(0.36, (0, -2.2, 1.55), m, scale=(0.9, 1.1, 1.0))                                # tail tuft
    hy, hz = 2.05, 3.35
    k.sphere(1.3, (0, hy - 0.5, hz), md, scale=(1.0, 0.55, 1.0))                            # dark mane base
    k.sphere(1.0, (0, 1.4, 2.3), m, scale=(1.0, 0.8, 0.9))                                  # mane drapes on chest
    for ring, (R, L, r, dy, n, off) in enumerate(((1.0, 1.0, 0.34, -0.3, 14, 0.0), (0.8, 0.8, 0.3, 0.0, 12, 0.5))):
        for i in range(n):
            a = 2 * math.pi * (i + off) / n
            dx, dz = math.sin(a), math.cos(a)
            base = (dx * R, hy + dy, hz + dz * R)
            k.cyl(r, L, (dx * (R + L / 2 - 0.1), hy + dy, hz + dz * (R + L / 2 - 0.1)), m if ring == 0 else "#a45f27",
                  r2=0.01, sides=4, rot=(0, math.degrees(a), 0), bevel=0.0)
    k.box((1.5, 1.2, 1.4), (0, hy + 0.35, hz), t, bevel=0.45)                               # face
    k.box((0.8, 0.6, 0.55), (0, hy + 0.95, hz - 0.3), "#f2c777", bevel=0.2)                 # muzzle
    k.box((0.34, 0.2, 0.2), (0, hy + 1.25, hz - 0.05), "#4a2a14", bevel=0.07)               # nose
    k.box((0.3, 0.06, 0.07), (0, hy + 1.27, hz - 0.45), "#4a2a14", bevel=0.01)
    for sx in (-1, 1):
        k.sphere(0.28, (sx * 0.75, hy + 0.15, hz + 0.78), t, scale=(1, 0.6, 1))             # round ears
        k.sphere(0.15, (sx * 0.75, hy + 0.25, hz + 0.78), "#c07a54", scale=(1, 0.5, 1))
        _eye(k, sx * 0.42, hy + 0.9, hz + 0.18, r=0.28, iris="#6b3a12")
        _blush(k, sx * 0.72, hy + 0.9, hz - 0.2, 0.17)


# ------------------------------------------------------------------ penguin (light)

def penguin(k, arg=""):
    bk, w = "#1d1d24", "#fafafa"
    k.sphere(1.0, (0, 0, 1.3), bk, scale=(1.0, 0.9, 1.25), rough=0.4)                       # body
    k.sphere(1.0, (0, 0.2, 1.25), w, scale=(0.8, 0.78, 1.05), rough=0.5)                    # white belly
    k.sphere(0.72, (0, 0.05, 2.45), bk, rough=0.4)                                           # head
    k.sphere(0.55, (0, 0.38, 2.4), w, scale=(1.1, 0.5, 0.9))                                 # white face patch
    k.box((0.34, 0.3, 0.16), (0, 0.92, 2.28), "#ff8a1f", bevel=0.05)                        # beak
    for sx in (-1, 1):
        _eye(k, sx * 0.3, 0.65, 2.55, r=0.2, iris="#2b1b10", pupil_k=0.55)
        _blush(k, sx * 0.52, 0.72, 2.25, 0.13)
        k.box((0.22, 0.7, 1.35), (sx * 1.05, 0.0, 1.5), bk, rot=(0, sx * -18, 0), bevel=0.08)   # flippers
        k.box((0.6, 0.9, 0.2), (sx * 0.4, 0.45, 0.1), "#ff8a1f", bevel=0.07)                 # feet


# ------------------------------------------------------------------ polar bear

def polar_bear(k, arg=""):
    w, sh, nose = "#f3f4f6", "#dfe3ea", "#16161a"
    if arg == "sleep":
        k.sphere(1.0, (0, -0.3, 1.0), w, scale=(1.45, 1.7, 1.0), rough=0.5)                 # curled round body
        k.sphere(0.6, (0, -2.0, 0.7), w, scale=(0.9, 0.9, 0.8))                              # tail / rump
        for sx in (-1, 1):
            k.sphere(0.5, (sx * 0.95, 1.2, 0.5), sh, scale=(0.8, 1.2, 0.7))                  # front paws tucked
            k.sphere(0.2, (sx * 0.95, 1.95, 0.4), "#ffffff", scale=(1, 0.6, 0.8))
        k.sphere(1.0, (0, 1.9, 1.15), w, scale=(1.15, 0.95, 0.9), rough=0.5)                # head resting on the paws
        k.sphere(0.5, (0, 2.65, 0.95), sh, scale=(0.95, 0.9, 0.7))                           # muzzle
        k.sphere(0.17, (0, 3.05, 1.05), nose, scale=(1.3, 0.7, 0.9), rough=0.2)             # nose
        for sx in (-1, 1):
            k.sphere(0.34, (sx * 0.8, 1.55, 1.95), w, scale=(1, 0.7, 1))                     # ears
            k.sphere(0.18, (sx * 0.8, 1.65, 1.95), "#f4c2c2", scale=(1, 0.6, 1))
            _eye(k, sx * 0.48, 2.5, 1.38, r=0.26, look="closed")
            _blush(k, sx * 0.85, 2.55, 1.0, 0.18)
        return
    k.box((2.3, 3.3, 2.2), (0, -0.2, 2.75), w, bevel=0.65)                                  # body
    k.box((1.7, 1.2, 1.8), (0, 1.0, 3.1), w, bevel=0.55)                                    # shoulder hump
    for sx in (-1, 1):
        for y in (1.2, -1.5):
            k.box((0.8, 0.9, 1.9), (sx * 0.75, y, 0.95), w, bevel=0.25)                      # legs
            k.box((0.9, 1.15, 0.38), (sx * 0.75, y + 0.15, 0.19), sh, bevel=0.15)            # paws
            for c in (-0.25, 0.0, 0.25):
                k.sphere(0.07, (sx * 0.75 + c, y + 0.72, 0.15), nose)                         # claws
    k.box((1.8, 1.55, 1.6), (0, 2.25, 4.0), w, bevel=0.6)                                   # head
    k.box((0.95, 0.8, 0.7), (0, 3.1, 3.7), sh, bevel=0.28)                                  # muzzle
    k.sphere(0.2, (0, 3.5, 3.88), nose, scale=(1.3, 0.9, 1.0), rough=0.2)                   # nose
    k.box((0.34, 0.06, 0.07), (0, 3.5, 3.45), nose, bevel=0.01)                             # mouth
    for sx in (-1, 1):
        k.sphere(0.4, (sx * 0.85, 2.0, 4.85), w, scale=(1, 0.7, 1))                          # round ears
        k.sphere(0.22, (sx * 0.85, 2.1, 4.85), "#f4c2c2", scale=(1, 0.6, 1))
        _eye(k, sx * 0.5, 3.0, 4.2, r=0.28, iris="#2b1b10")
        _blush(k, sx * 0.88, 3.0, 3.75, 0.2)
    k.box((0.5, 0.6, 0.5), (0, -2.1, 3.0), w, bevel=0.2)                                    # tail


# ------------------------------------------------------------------ t-rex

def trex(k, arg=""):
    g, gd, bl = "#3fa34d", "#2f8a3d", "#bfe7a4"
    for sx in (-1, 1):
        k.box((1.5, 2.2, 3.8), (sx * 1.5, 0.0, 3.0), g, bevel=0.5)                           # thighs
        k.box((1.1, 1.3, 2.2), (sx * 1.5, 0.5, 1.2), gd, bevel=0.35)                         # shins
        k.box((1.5, 2.4, 0.6), (sx * 1.5, 1.2, 0.3), gd, bevel=0.22)                         # feet
        for c in (-0.45, 0, 0.45):
            k.box((0.3, 0.4, 0.3), (sx * 1.5 + c, 2.5, 0.28), "#f5f1d6", bevel=0.08)         # claws
        k.box((0.45, 0.9, 0.45), (sx * 1.35, 2.5, 4.3), g, rot=(-35, 0, 0), bevel=0.15)      # tiny arms
        k.box((0.3, 0.3, 0.3), (sx * 1.35, 2.85, 3.85), "#f5f1d6", bevel=0.08)
    k.box((3.4, 4.4, 4.0), (0, -0.4, 5.9), g, rot=(12, 0, 0), bevel=0.8)                    # torso
    k.box((2.4, 0.5, 3.0), (0, 1.55, 5.5), bl, rot=(12, 0, 0), bevel=0.2)                    # pale belly
    # thick tail tapering backward, drooping slightly
    for i, (y, z, s) in enumerate(((-2.6, 5.3, 2.6), (-4.2, 4.9, 2.1), (-5.6, 4.5, 1.6), (-6.8, 4.1, 1.2), (-7.8, 3.8, 0.8))):
        k.box((s, 1.7, s), (0, y, z), g if i % 2 == 0 else gd, bevel=min(0.4, s * 0.25))
    for i, (y, z) in enumerate(((-1.7, 7.6), (-3.1, 6.9), (-4.5, 6.2), (-5.6, 5.5))):
        k.cyl(0.2, 0.5, (0, y, z), "#256f31", r2=0.01, sides=4, rot=(-30, 0, 0), bevel=0.0)  # back ridge
    _limb(k, (0, 1.2, 7.4), (0, 2.1, 8.3), 2.2, g, d=2.2, bevel=0.6)                        # neck
    hy, hz = 3.2, 8.7
    k.box((2.6, 3.0, 2.0), (0, hy, hz + 0.1), g, bevel=0.6)                                 # big head (upper jaw)
    k.box((2.0, 1.2, 1.1), (0, hy + 1.9, hz - 0.1), g, bevel=0.4)                           # snout
    k.box((2.2, 3.0, 0.6), (0, hy + 0.1, hz - 1.2), gd, bevel=0.2)                           # lower jaw
    k.box((1.7, 1.2, 0.2), (0, hy + 1.1, hz - 0.75), "#5a1220", bevel=0.05)                  # mouth inside
    for sx in (-1, 1):
        for j in range(4):
            k.cyl(0.14, 0.4, (sx * 0.8, hy + 0.5 + 0.55 * j, hz - 0.75), "#ffffff", r2=0.02, sides=4,
                  rot=(180, 0, 0), bevel=0.0)                                               # top teeth
        for j in range(3):
            k.cyl(0.12, 0.3, (sx * 0.65, hy + 0.9 + 0.6 * j, hz - 0.85), "#ffffff", r2=0.02, sides=4, bevel=0.0)
        k.sphere(0.12, (sx * 0.5, hy + 2.55, hz + 0.25), "#14301a", scale=(1, 0.5, 1))       # nostrils
        k.box((0.9, 0.7, 0.4), (sx * 0.95, hy + 0.2, hz + 0.95), gd, bevel=0.15)             # brow ridge
        _eye(k, sx * 1.28, hy + 0.35, hz + 0.45, r=0.42, iris="#f59e0b", pupil_k=0.5)
    for sx in (-1, 1):
        k.cyl(0.18, 0.5, (sx * 0.8, hy - 0.6, hz + 1.2), gd, r2=0.01, sides=4, bevel=0.0)    # little head bumps


# ------------------------------------------------------------------ dragon (gold)

def dragon(k, arg=""):
    gold, dk = "#eaa10a", "#b8780a"
    kw = dict(rough=0.18, emit=0.12)
    bow, fly = arg == "bow", arg == "fly"
    k.box((2.7, 4.4, 2.4), (0, 0, 3.7 if not fly else 4.3), gold, bevel=0.7, **kw)           # body
    bz = 3.7 if not fly else 4.3
    k.box((1.9, 3.6, 0.5), (0, 0.4, bz - 1.05), "#ffe27a", bevel=0.2, **kw)                  # pale belly strip
    for sx in (-1, 1):
        for y in (1.5, -1.5):
            if fly:
                k.box((0.9, 1.0, 1.0), (sx * 1.35, y + 0.2, 3.5), gold, rot=(-40, 0, 0), bevel=0.3, **kw)   # tucked legs
                k.box((0.9, 1.1, 0.5), (sx * 1.35, y + 0.55, 3.0), dk, bevel=0.2, **kw)
            else:
                k.box((1.0, 1.1, 2.6), (sx * 1.4, y, 1.5), gold, bevel=0.35, **kw)           # legs
                k.box((1.15, 1.7, 0.5), (sx * 1.4, y + 0.3, 0.25), dk, bevel=0.2, **kw)      # feet
                for c in (-0.3, 0.0, 0.3):
                    k.cyl(0.1, 0.35, (sx * 1.4 + c, y + 1.2, 0.2), "#fff3c4", r2=0.01, sides=4,
                          rot=(-90, 0, 0), bevel=0.0)                                       # claws
    # tail: long, tapering, curling up at the tip
    pts = [(0, -2.2, bz), (0, -4.2, bz - 0.3), (0, -6.2, bz - 0.9), (0, -8.0, bz - 0.7), (0, -9.3, bz + 0.2)]
    for i in range(len(pts) - 1):
        _limb(k, pts[i], pts[i + 1], 1.7 - 0.3 * i, gold if i % 2 == 0 else dk, d=1.5 - 0.28 * i, bevel=0.3, **kw)
    k.cyl(0.6, 1.0, (0, -9.7, bz + 0.6), gold, r2=0.01, sides=4, rot=(-60, 0, 0), bevel=0.0, **kw)   # tail spade
    # neck: chain of limbs from the shoulders to the head
    if bow:
        neck = [(0, 2.0, bz + 0.4), (0, 3.6, bz + 0.9), (0, 5.2, bz - 0.2), (0, 6.2, bz - 1.6)]
        head_c, head_pitch = (0, 7.0, 2.4), -60
    elif fly:
        neck = [(0, 2.0, bz + 0.5), (0, 3.0, bz + 2.0), (0, 3.6, bz + 3.6), (0, 4.4, bz + 4.8)]
        head_c, head_pitch = (0, 5.4, bz + 5.2), 8
    else:
        neck = [(0, 2.0, bz + 0.5), (0, 2.9, bz + 1.8), (0, 3.5, bz + 3.3), (0, 4.2, bz + 4.6)]
        head_c, head_pitch = (0, 5.2, bz + 5.0), 8
    for i in range(len(neck) - 1):
        _limb(k, neck[i], neck[i + 1], 1.5 - 0.1 * i, gold if i % 2 == 0 else "#ffd84a", d=1.5 - 0.1 * i, bevel=0.4, **kw)
    # head: built in local space around head_c, pitched about x
    import bpy
    from creatures import _pivot, _Group
    hp = _pivot(k, "dragon_head", head_c)
    hp.rotation_euler = (math.radians(-head_pitch if bow else -head_pitch), 0, 0)
    with _Group(k, hp):
        hx, hy, hz = head_c
        k.box((1.9, 2.0, 1.6), (hx, hy, hz), gold, bevel=0.5, **kw)                          # skull
        k.box((1.3, 1.3, 0.9), (hx, hy + 1.2, hz - 0.25), "#ffd84a", bevel=0.3, **kw)        # snout
        k.box((1.3, 1.1, 0.35), (hx, hy + 1.0, hz - 0.85), dk, bevel=0.12, **kw)             # jaw
        for sx in (-1, 1):
            k.sphere(0.1, (hx + sx * 0.3, hy + 1.88, hz - 0.1), "#7a4a00", scale=(1, 0.6, 1))      # nostrils
            _eye(k, hx + sx * 0.6, hy + 0.85, hz + 0.25, r=0.36, iris="#ef4444", pupil_k=0.45)
            k.box((0.75, 0.25, 0.22), (hx + sx * 0.62, hy + 0.9, hz + 0.72), dk, rot=(0, sx * -18, 0), bevel=0.06, **kw)  # brow
            k.cyl(0.26, 1.7, (hx + sx * 0.7, hy - 0.6, hz + 1.2), "#fff3c4", r2=0.01, sides=4,
                  rot=(-50, sx * 12, 0), bevel=0.0, rough=0.3)                               # horns back
            k.box((0.18, 0.22, 0.3), (hx + sx * 0.4, hy + 1.82, hz - 0.78), "#ffffff", bevel=0.03)   # fangs
        k.box((0.4, 0.5, 0.45), (hx, hy + 0.1, hz + 0.95), dk, rot=(-25, 0, 0), bevel=0.1, **kw)    # crest
    # spine spikes
    for y in (1.4, 0.2, -1.0, -2.0):
        k.cyl(0.25, 0.7, (0, y, bz + 1.4), dk, r2=0.01, sides=4, bevel=0.0, **kw)
    # wings: pivots flapped by the renderer
    L, W = (9.0, 5.5) if fly else (7.5, 4.6)
    _pivot_wings(k, 1.2, -0.6, bz + 1.0, L, W, "#ffd84a", dk, emit=0.18, tilt=(10 if fly else 22))


# ------------------------------------------------------------------ shadow beast

def shadow_beast(k, arg=""):
    d, d2, cr, ce = "#0e0a18", "#1a1228", "#c026d3", "#ffffff"
    k.box((22.0, 8.0, 9.0), (0, 0, 4.0), d, bevel=1.6, rough=0.8)                            # broad shoulders
    for sx in (-1, 1):
        k.box((7.0, 7.0, 6.0), (sx * 10.0, 0.0, 8.5), d2, rot=(0, sx * 15, 0), bevel=1.4, rough=0.8)   # shoulder pads
        for j in range(3):
            k.cyl(0.9 - 0.15 * j, 4.5, (sx * (7.5 + 3.4 * j), 0.5, 13.0 + 0.5 * j - 0.7 * j), d,
                  r2=0.01, sides=4, rot=(0, sx * (-10 + 22 * j), 0), bevel=0.0, rough=0.6)   # shoulder spikes
    k.box((7.5, 5.5, 4.0), (0, 0, 10.4), d, bevel=1.0, rough=0.8)                            # neck
    hx, hy, hz = 0, 0.3, 14.0
    k.box((9.0, 6.5, 7.5), (hx, hy, hz), d, bevel=1.6, rough=0.7)                            # head
    k.box((9.6, 3.0, 2.0), (0, hy + 2.9, hz + 1.7), d2, bevel=0.5, rough=0.6)                # heavy brow
    for sx in (-1, 1):
        # long jagged horns: segmented, curving up and out
        _limb(k, (sx * 3.4, 0.0, hz + 3.2), (sx * 5.6, -0.6, hz + 6.2), 1.8, d2, d=1.8, bevel=0.5, rough=0.6)
        _limb(k, (sx * 5.6, -0.6, hz + 6.2), (sx * 6.8, -1.0, hz + 9.6), 1.2, d2, d=1.2, bevel=0.3, rough=0.6)
        k.cyl(0.65, 3.2, (sx * 7.3, -1.2, hz + 11.8), d2, r2=0.01, sides=4, rot=(0, sx * 10, 0), bevel=0.0, rough=0.6)
        k.cyl(0.45, 2.2, (sx * 4.6, 1.2, hz + 4.0), d, r2=0.01, sides=4, rot=(-20, sx * 40, 0), bevel=0.0)   # small side horn
        # slanted glowing white eyes
        k.box((2.6, 0.5, 0.95), (sx * 2.3, hy + 3.4, hz + 0.6), ce, rot=(0, sx * -24, 0), emit=6.0, bevel=0.2, rough=0.3)
        k.box((1.2, 0.3, 0.45), (sx * 2.3, hy + 3.7, hz + 0.6), "#e9d5ff", rot=(0, sx * -24, 0), emit=3.0, bevel=0.1)
    k.box((4.6, 0.5, 0.5), (0, hy + 3.3, hz - 1.9), cr, emit=4.0, bevel=0.1)                 # glowing jagged mouth
    for i in range(-2, 3):
        k.cyl(0.4, 1.0, (i * 0.9, hy + 3.4, hz - 1.5 if i % 2 == 0 else hz - 2.3), ce, r2=0.01, sides=4,
              rot=(0, 0, 0) if i % 2 == 0 else (180, 0, 0), emit=2.5, bevel=0.0)
    # purple cracks / veins running over face, neck, chest and shoulders
    cracks = [((-4.0, hz + 2.8), (-2.4, hz + 0.6)), ((4.0, hz + 2.4), (2.6, hz - 0.4)),
              ((0.0, hz + 3.7), (0.6, hz + 1.8)), ((-3.6, hz - 1.4), (-4.2, hz - 3.2)),
              ((3.4, hz - 1.0), (4.1, hz - 3.0))]
    for (a, b) in cracks:
        _limb(k, (a[0], hy + 3.35, a[1]), (b[0], hy + 3.35, b[1]), 0.26, cr, d=0.22, bevel=0.04, emit=4.0)
    chest = [((0, 8.4), (-1.5, 6.4)), ((-1.5, 6.4), (-3.5, 5.2)), ((-1.5, 6.4), (-0.8, 3.2)), ((-0.8, 3.2), (-3.0, 1.4)),
             ((5.0, 7.5), (7.0, 5.0)), ((7.0, 5.0), (6.2, 2.4)), ((-6.0, 7.0), (-8.5, 5.4)), ((-8.5, 5.4), (-8.0, 2.0)),
             ((2.5, 6.5), (4.5, 4.4)), ((3.0, 2.8), (5.0, 1.2))]
    for (a, b) in chest:
        _limb(k, (a[0], 4.05, a[1]), (b[0], 4.05, b[1]), 0.34, cr, d=0.25, bevel=0.05, emit=4.0)
    for sx in (-1, 1):
        _limb(k, (sx * 10.5, 3.0, 11.5), (sx * 11.8, 3.0, 8.0), 0.34, cr, d=0.25, bevel=0.05, emit=4.0)


# ------------------------------------------------------------------ dispatch

_BUILDERS = {"frog": frog, "gorilla": gorilla, "fox": fox, "lion": lion, "penguin": penguin,
             "polar_bear": polar_bear, "trex": trex, "dragon": dragon, "shadow_beast": shadow_beast}


def build(style, k, arg=""):
    if style not in _BUILDERS:
        raise ValueError("unknown zoo style %r" % style)
    _BUILDERS[style](k, arg or "")
