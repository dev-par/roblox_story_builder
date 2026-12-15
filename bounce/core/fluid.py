"""FLUID MOTION: the standard movement of every new video (its story.py sets plan_story.MOTION = "fluid"; a plan can
also say "motion": "fluid" or "classic").

What it changes (videos without the key are untouched):
- softer springs and longer travel: a pose arrives in ~6-8 thirtieths of a second with one soft overshoot, not 2 + a rattle
- overlap: torso first, then arms, then head
- anticipation: a big arm / torso move first dips a little the other way
- living holds: breathing, weight shift, small head drift; heads and shoulders pulse gently on the spoken words
- elbows and knees ("larm.bend" etc., degrees; the renderer bends the limb: blender/fluid_limbs.py). Arms bend by
  themselves with the pose (a pose can ask: "arms.bend": 70); an arm that HOLDS a prop stays straight, so framed
  props do not move. Knees bend in the swing of a step and take up every crouch and landing.
- moving mouths: "talk" opens and closes while the narrator speaks, "joy" laughs, "scream" / "terror" pulse and tremble
- camera shakes ring and fade instead of jumping
- blinks, also on most expression changes (needs faces/<name>~half.png and ~shut.png: tools/draw_face.py --blinks)
Standard at 30 fps; 60 (plan_story.FPS = 60 in the clip's story.py) is silkier in fast moves and takes twice as long.
"""
import math
import os
import random

import anim

VERSION = 3             # raise only when blender/fluid_limbs.py draws differently (every fluid beat then redraws)
F = 1 / 30.0
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARMS, LEGS = ("larm", "rarm"), ("lleg", "rleg")
PART = {"larm": "Left Arm", "rarm": "Right Arm", "lleg": "Left Leg", "rleg": "Right Leg"}
MAX_BEND = 100.0


def install(A, W, C=None):
    """Soften the shared timing tables (this process only builds this one clip)."""
    anim.SPRING_DEFAULT.update({"root.z": (0.20, 0.62), "root.yaw": (0.30, 0.75), "torso": (0.34, 0.72),
                                "head": (0.40, 0.64), "larm": (0.37, 0.64), "rarm": (0.37, 0.64),
                                "lleg": (0.26, 0.75), "rleg": (0.26, 0.75)})
    anim.SPRING_CLASS["std"] = (0.37, 0.64, 0.0)
    A.P.update(travel_fr=5.0, gravity_tail_fr=6.0, face_lead_fr=0.5, arm2_lag_fr=1.5, switch_dip=0.06,
               dip_down_fr=3.0, dip_up_fr=5.0, point_fr=4.0, point_over=0.05, point_head_lag_fr=-1.0,
               wave_period_fr=13.0, wave_amp=20.0, nod_down_fr=4.0, nod_up_fr=6.0,
               scrub_period_fr=12.0, swat_period_fr=9.0, shock_antic_fr=3.0, shock_up_fr=4.0)
    if C is not None:
        C.P["shake_smooth"] = True
    full = A._full

    def whole_arms(p):                                  # a pose that moves an arm says where ALL of that arm goes
        out = full(p)                                   # (else the last pose's bent elbow or twist stays on)
        for g in ARMS:
            if any(c.startswith(g) for c in out):
                for c in ("swing", "raise", "twist", "bend"):
                    out.setdefault("%s.%s" % (g, c), 0.0)
        return out
    A._full = whole_arms

    def settled(fn):                                    # a reaction that starts while the body is still rising or sinking
        def run(a, t, *k, **kw):                        # (sitting up in bed, landing) takes its height from where that
            z = a.ch["root.z"]                          # move ENDS, not from halfway
            late = [q for q in z.keys if t < q[0] < t + 0.8]
            if not late or abs(late[-1][1] - z.sample(t)) < 0.05:
                return fn(a, t, *k, **kw)
            end, was = late[-1][1], z.sample
            z.sample = lambda u: end if abs(u - t) < 1e-6 else was(u)
            try:
                return fn(a, t, *k, **kw)
            finally:
                del z.sample
        return run
    A.shock = settled(A.shock)
    for c in ("larm.bend", "rarm.bend"):
        if c not in A.UPPER:
            A.UPPER.append(c)
    A.POSES.update({                                    # the poses that only make sense with an elbow
        "hands_on_face": {"arms.swing": (88, 88), "arms.twist": (34, 34), "arms.bend": 78, "head.nod": 12, "torso.pitch": 7},
        "hands_on_head": {"arms.swing": (130, 130), "arms.raise": (-15, -15), "arms.twist": (44, 44), "arms.bend": 84,
                          "head.nod": -4},
        "arms_crossed": {"arms.swing": (44, 50), "arms.twist": (46, 42), "arms.bend": 66, "head.tilt": -6,
                         "head.nod": -4, "torso.roll": -3},
        "hips": {"arms.raise": (40, 40), "arms.swing": (-30, -30), "arms.twist": (50, 50), "arms.bend": 80,
                 "torso.roll": 4, "head.tilt": 6},
        "shrug": {"arms.raise": (24, 24), "arms.swing": (24, 24), "arms.twist": (-38, -38), "arms.bend": 62,
                  "head.tilt": 13, "head.nod": -4},
        "facepalm": {"rarm.swing": 98, "rarm.twist": 58, "rarm.bend": 82, "head.nod": 16, "torso.pitch": 6},
        "think": {"rarm.swing": 52, "rarm.twist": 34, "rarm.bend": 92, "larm.swing": 30, "larm.twist": 48,
                  "larm.bend": 60, "head.tilt": 10, "head.turn": 6},
        "shush": {"rarm.swing": 78, "rarm.twist": 26, "rarm.bend": 84, "head.nod": 7, "torso.pitch": 7},
        "hug_self": {"arms.swing": (40, 40), "arms.twist": (54, 54), "arms.bend": 74, "head.nod": 10, "torso.pitch": 6},
    })
    W.P.update(grid_fps=0, turn_time_180=8 * F, whip_time=4 * F, turn_spring=(0.30, 0.75), turn_body_lag=1.2 * F,
               turn_dip_time=3 * F, stop_in=4 * F, stop_lead=4 * F, stop_out=7 * F, stop_extra=5.0, stop_arms=14.0,
               stop_head=7.0, plant_fade=5 * F)
    W.P["gaits"]["walk"].update(step=7 * F, arm=26.0, arm_lag=-1.5 * F, bob=0.07, stop_extra=5.0, accel=6 * F, decel=8 * F)
    W.P["gaits"]["carry"].update(step=7 * F, bob=0.06, stop_extra=4.0, accel=6 * F, decel=8 * F)
    W.P["gaits"]["run"].update(step=4.5 * F, arm=58.0, arm_lag=-3.0 * F, stop_extra=8.0, accel=6 * F, decel=8 * F)


# ------------------------------------------------------------------ one actor

def _unbend(a):
    """An action that moves an arm without a word about its elbow (give, point, reach...) lets go of the last pose's bend."""
    for g in ARMS:
        bend, sw = a.ch[g + ".bend"], a.ch[g + ".swing"]
        for (t0, v0, _), (t1, v1, _) in zip(sw.keys, sw.keys[1:]):
            if abs(v1 - v0) > 15 and bend.sample(t0) > 1 and not any(t0 - 0.12 < k[0] < t1 + 0.12 for k in bend.keys):
                nxt = min([k[0] for k in bend.keys if k[0] > t1] or [1e9])
                after = bend.sample(nxt) if nxt < 1e9 else 0.0
                bend.key(t0, bend.sample(t0), "smooth")
                bend.key(t1, 0.0, "smooth")
                if nxt < 1e9 and after > 0 and nxt - 0.2 > t1:      # the next pose brings its own bend again
                    bend.key(nxt - 0.2, 0.0, "smooth")


def _anticipate(a, dur):
    for c in ("larm.swing", "rarm.swing", "larm.raise", "rarm.raise", "torso.pitch", "torso.twist", "head.nod"):
        ks = a.ch[c].keys
        add = []
        for i in range(1, len(ks)):
            t0, v0, _ = ks[i - 1]
            t1, v1, _ = ks[i]
            dv, gap = v1 - v0, t0 - (ks[i - 2][0] if i > 1 else 0.0)
            if abs(dv) > (34 if "arm" in c else 12) and t1 - t0 < 0.32 and t0 > 0.22 and gap > 0.22:
                add.append((t0 - 0.12, v0, t0, v0 - 0.11 * dv))
        for ta, va, tb, vb in add:
            a.ch[c].key(ta, va, "smooth")
            a.ch[c].key(tb, vb, "smooth")


def _walk_w(a, t):
    for s0, s1, _fn in (getattr(a, "_wk", None) or {}).get("segs", []):
        if s0 <= t <= s1:
            return min(1.0, (t - s0) / 0.15, (s1 - t) / 0.15)
    return 0.0


def _life(a, words, amount, rng, leg_comp):
    ph = [rng.uniform(0, 6.283) for _ in range(9)]
    k = [rng.uniform(0.88, 1.14) for _ in range(9)]
    hits = [(t, rng.uniform(0.6, 1.0) * (1.0 if n > 3 else 0.45), rng.choice((-1, 1))) for t, n in words]

    def s(i, period, t):
        return math.sin(2 * math.pi * t / (period * k[i]) + ph[i])

    def fn(actor, t):
        w = amount * (1.0 - 0.75 * _walk_w(actor, t))
        acc = side = 0.0
        for th, st, sd in hits:
            u = (t - th + 0.06) / 0.42
            if 0 < u < 1:
                p = st * math.sin(math.pi * (1 - (1 - u) ** 1.5)) ** 2
                acc, side = acc + p, side + p * sd
        br = s(0, 2.7, t)
        pitch = w * (1.1 * br + 1.5 * acc)
        roll = w * (1.5 * s(1, 3.6, t) + 0.8 * side)
        sw, rc = leg_comp(pitch, roll)
        return {"torso.pitch": pitch, "torso.roll": roll, "torso.twist": w * (1.8 * s(2, 4.4, t) + 1.2 * side),
                "head.nod": w * (1.5 * s(3, 2.9, t) + 4.0 * acc), "head.turn": w * (3.0 * s(4, 3.9, t) + 1.5 * side),
                "head.tilt": w * (2.0 * s(5, 4.7, t) + 1.8 * side),
                "larm.swing": w * (2.4 * s(6, 3.1, t) + 3.0 * acc), "rarm.swing": w * (2.4 * s(7, 3.4, t) + 3.0 * acc),
                "arms.raise": w * (1.8 + 1.6 * br),
                "legs.swing": sw, "lleg.raise": -rc, "rleg.raise": rc}
    fn.idle = True
    a.layer(fn)


def _joints(a, holds):
    """Elbows and knees, worked out from the finished pose."""
    H = 1 / 60.0

    def post(actor, t, out, prev):
        for g in ARMS:
            sw = out[g + ".swing"]
            vel = (sw - prev(t - H)[g + ".swing"]) / H if t > H else 0.0
            nat = 9.0 + 34.0 * max(0.0, math.sin(math.radians(max(0.0, min(180.0, sw)))))
            nat += 0.35 * 45.0 * _walk_w(actor, t)
            b = max(nat, out[g + ".bend"]) - max(-24.0, min(16.0, 0.05 * vel))
            for t0, t1 in holds.get(g, ()):
                if t0 - 0.2 < t < t1 + 0.2:
                    b *= 1.0 - min(1.0, (t - t0 + 0.2) / 0.2, (t1 + 0.2 - t) / 0.2)
            out[g + ".bend"] = max(0.0, min(MAX_BEND, b))
        ww = _walk_w(actor, t)
        near = [prev(max(0.0, t + k * 0.02)) for k in range(-3, 4)] if ww > 0 else None     # +-0.06 s
        for g in LEGS:
            b = out[g + ".bend"]
            if near:                                       # no pop when a foot leaves the floor: blend over 0.1 s
                sw = [q[g + ".swing"] for q in near]
                soft = (sw[0] + 2 * sw[1] + 3 * sw[2] + 4 * sw[3] + 3 * sw[4] + 2 * sw[5] + sw[6]) / 16.0
                out[g + ".swing"] += ww * (soft - out[g + ".swing"])
                v = [(sw[k + 1] - sw[k]) / 0.02 for k in range(6)]
                v = (v[0] + 2 * v[1] + 3 * v[2] + 3 * v[3] + 2 * v[4] + v[5]) / 12.0
                kn = ww * 66.0 * math.tanh(max(0.0, 0.0034 * v))
                b += kn
                out[g + ".swing"] += 0.42 * kn
            out[g + ".bend"] = b
        d = -actor._raw("root.z", t)                       # a crouch / landing: the knees take it, feet stay down
        if d > 0.01 and abs(out["lleg.swing"]) < 60 and abs(out["torso.pitch"]) < 50 and not ww:
            d = min(d, 0.9)
            th = math.degrees(math.acos(1 - d / 2))
            for g in LEGS:
                out[g + ".swing"] += th
                out[g + ".bend"] += 2 * th
            out["root.z"] += d
        return out
    a.post = post


def _blinks(a, dur, rng):
    fd = os.path.join(ROOT, "assets", "avatars_classic", a.avatar, "faces")
    has = {f[:-4] for f in os.listdir(fd)} if os.path.isdir(fd) else set()
    ks = sorted(a.face_keys)
    changes = [t for i, (t, n) in enumerate(ks) if i and n != ks[i - 1][1] and t > 0.2]
    at = [t for t in changes if rng.random() < 0.65]           # a blink hides the change of expression
    t = rng.uniform(0.5, 1.6)
    while t < dur - 0.2:
        if all(abs(t - c) > 0.4 for c in changes + at):
            at.append(t)
        t += rng.uniform(1.3, 2.8)
    new, drop = [], set()
    for tb in sorted(at):
        for off, kind in ((-0.07, "half"), (-0.035, "shut"), (0.035, "half")):
            n = a.face_at(tb + off) or "neutral"
            if "%s~%s" % (n, kind) in has and n not in ("scream", "shock", "terror"):     # wide eyes stay wide
                new.append((tb + off, "%s~%s" % (n, kind)))
                drop.add(tb)
        if tb in drop:
            new.append((tb + 0.07, a.face_at(tb + 0.07) or "neutral"))
    # only where a blink was really added: a face with no blink pictures keeps its own change
    a.face_keys = sorted([k for k in a.face_keys if not any(-0.071 < k[0] - tb < 0.071 for tb in drop)] + new,
                         key=lambda k: k[0])


MOUTHS = {"talk": 0.085, "joy": 0.13, "scream": 0.07, "terror": 0.09}       # seconds per open / half-open mouth


def _mouths(a, dur, rng):
    """After the blinks: wherever one of these faces shows, flip between it and its half-open twin."""
    fd = os.path.join(ROOT, "assets", "avatars_classic", a.avatar, "faces")
    ks, out, shaky = sorted(a.face_keys), [], []
    for i, (t, n) in enumerate(ks):
        out.append((t, n))
        end = ks[i + 1][0] if i + 1 < len(ks) else dur
        if n in MOUTHS and os.path.exists(os.path.join(fd, n + "~small.png")):
            if n in ("scream", "terror"):
                shaky.append((t, end))
            u, small = t + MOUTHS[n] * 1.6, True
            while u < end - 0.05:
                out.append((u, n + "~small" if small else n))
                u += MOUTHS[n] * rng.uniform(0.75, 1.5)
                small = not small
    a.face_keys = out
    if shaky:
        def fn(actor, t):
            for t0, t1 in shaky:
                if t0 <= t <= t1:
                    w = min(1.0, (t - t0) / 0.1, (t1 - t) / 0.1) * (0.45 + 0.55 * math.exp(-(t - t0) / 0.6))
                    return {"head.turn": w * 2.0 * math.sin(t * 61), "torso.roll": w * 0.7 * math.sin(t * 53 + 1),
                            "arms.swing": w * 2.4 * math.sin(t * 57 + 2)}
            return {}
        fn.idle = True
        a.layer(fn)


def finish(plan, S, b, actors, at, T0, W):
    """Call once per beat after every action is keyed and before the cameras are set."""
    words = [(t - T0, len(w)) for t, w in zip(b["_wt"], b["text"].split())]
    lead = plan.p.get("narrator")
    for name, a in sorted(actors.items()):
        rng = random.Random("%s|%s" % (S.name, name))
        a.lag.update(torso=0.0, head=2.0 * F, larm=1.0 * F, rarm=1.5 * F)
        _unbend(a)
        _anticipate(a, S.duration)
        _life(a, words, 1.15 if name == lead else 0.9, rng, W._leg_comp)
        holds = {}
        for d in b.get("do", []):
            if d.get("who") == name and d["do"] in ("hold", "give", "eat", "scoop", "draw", "photo", "selfie", "throw"):
                g = "larm" if d.get("hand") == "left" else "rarm"
                holds.setdefault(g, []).append((at(d.get("at", 0.0)), at(d["until"]) if "until" in d else S.duration))
        _joints(a, holds)
        _blinks(a, S.duration, rng)
        _mouths(a, S.duration, rng)
    S.fluid = VERSION
