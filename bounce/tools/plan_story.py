"""Automatic staging: plan.json (beats: line, place, marks, actions, optional shots) -> animated segments.

A clip folder with plan.json gets this story.py (make_video.py writes it):

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
    import plan_story
    FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))

plan.json
{
  "cast": {"leo": "red", "mia": "mia"},                 role -> avatar (assets/avatars_classic/<avatar> preferred)
  "beats": [
    {"text": "In this world, when you fall for someone, you literally fall.",   exact script words, in order
     "set": "school_front",                                                     render/sets.py, sets_school, setlib
     "place": {"leo": [-7, 0.5, -90], "mia": [9, -1.5, 90]},                    x, y, yaw (yaw 0 faces the camera +y)
     "do": [{"who": "leo", "do": "run", "to": [-0.5, 0.5], "at": "w0"},
            {"who": "leo", "do": "face", "face": "love", "at": "w5"},
            {"who": "leo", "do": "fall", "at": "w9"}],                          fall: the IMPACT lands at that word
     "shots": [{"at": "w0", "on": "leo", "size": "medium", "height": "chest", "az": 45, "follow": true}],  optional
     "life": [4, 2],            extras: walkers, idle groups (default from the set; [0, 0] = nobody)
     "bus": "w2",               a school bus passes behind (school_front)
     "sfx": [["sparkle", "w5", 0.5], ["hum", 0, 0.4, 6.0]],   (optional 4th value = play only that many seconds)
     "look": "hall_night"}      optional look override
  ]
}

"at": "wN" = start of the beat's N-th word (0-based), "wN+0.3" / "wN-0.2" offsets, or seconds from the beat start.
Verbs: walk run scurry carry (to [x,y], "stop": false keeps walking), fall (face, direction), fall_back,
drop (height: falls out of the sky, impact at "at"), sink (to/by, slam), pop (out of the floor), slide (dist, after a fall), backwards (dist, dur), get_up,
help_up (target), jump (dx, dy, height), hop, pose (pose, face), look (turn, nod), nod, shock, wave (side),
point (xy), face (face), turn (yaw), alive (until), hide, show, sfx (name, gain), hold (item), loop (kind: scrub/headscrub/swat/draw/tantrum/clap/flip, until), sit (on: a set seat or a chair prop's name; "seated": true = already sitting; "sway": 0..1 = idle rocking, default 1), stand,
lie, sleep (on: bed), eat (item, until), ride (to, until), give (to, item), fly (h, dur, "ease": "in" = gravity fall,
"spin": tumble deg/s), drift (to, dur: glide, no steps), launch (to, h, dur, spins, splash: "goo"/"water"/"dust":
blasted away on a smooth fast arc, flipping, landing at `to`), slump (goes limp: head drops, eyes shut, no more idle motion:
dying, fainting), still (stops breathing/swaying from then on),
shrink (to, dur; >1 grows),
glow (to 0..1, dur; ghosts only), throw (item, to, h, dur, scale, trail: wind up and throw food on an arc; see
throw_item). See STORY_PIPELINE "Using the set".
Top-level "ghosts": {"<actor>": "#colour"} renders that actor see-through and glowing (STORY_PIPELINE "Quality kit").
Faces: "face": "<expression>" uses the character's own faces/<expression>.png if they have one (CHARACTERS.md).
Actors with no actions in a beat stay alive (breathing). Shots: omitted -> automatic coverage (a cut every
<= 2.2 s, size/angle variety, follow on walkers, a low kick shot on every fall, a punch on reactions).
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import walk as W  # noqa: E402
import jump as J  # noqa: E402
import fall as FL  # noqa: E402
import sit as SI  # noqa: E402
import act as A  # noqa: E402
import shots as C  # noqa: E402
import crowd  # noqa: E402
import setinfo  # noqa: E402
import propinfo  # noqa: E402
import use as U  # noqa: E402

F = anim.F30
FPS = 24
MOTION = None       # default for a plan without "motion". New clips' story.py (make_video.py STUB) sets FPS 30 and "fluid"
AUTO = [("medium", "chest", 20), ("wide", "chest", -35), ("close", "chest", 10), ("medium", "high", 55),
        ("medium", "ground", -50), ("wide", "high", 120), ("close", "chest", -25)]


def _words(text):
    return [w for w in text.split() if w.strip()]


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


class Plan:
    def __init__(self, clip):
        self.clip = clip
        self.p = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
        tp = os.path.join(clip, "timings.json")
        self.tm = json.load(open(tp)) if os.path.exists(tp) else None
        self._time_beats()

    def _time_beats(self):
        beats = self.p["beats"]
        if self.tm:
            words, times = self.tm["words"], self.tm["times"]
            dur = self.tm["duration"]
        else:                                    # no voice yet: 2.6 words per second placeholder timing
            words = [w for b in beats for w in _words(b["text"])]
            times = [[i / 2.6, (i + 1) / 2.6] for i in range(len(words))]
            dur = len(words) / 2.6 + 0.5
        k = 0
        for b in beats:
            bw = _words(b["text"])
            b["_wt"] = []
            for w in bw:
                # tolerate small mismatches: search forward a few words for the same word
                j = k
                while j < min(len(words), k + 4) and _norm(words[j]) != _norm(w):
                    j += 1
                if j >= len(words) or _norm(words[j]) != _norm(w):
                    j = min(k, len(words) - 1)
                b["_wt"].append(times[j][0])
                k = j + 1
        for i, b in enumerate(beats):
            t0 = 0.0 if i == 0 else b["_wt"][0]
            t1 = beats[i + 1]["_wt"][0] if i + 1 < len(beats) else dur
            b["_t0"], b["_t1"] = t0, t1
        self.duration = dur

    def segments(self):
        return [("b%02d" % i, b["_t0"], b["_t1"], b.get("set", "baseplate"), None) for i, b in enumerate(self.p["beats"])]


def frames_of(t0, t1):
    return int(round(t0 * FPS)), int(round(t1 * FPS))


def _at(b, v, T0):
    """'wN[+-x]' or seconds-from-beat-start -> segment-local seconds."""
    if isinstance(v, (int, float)):
        return max(0.0, b["_t0"] - T0 + v)
    m = re.match(r"w(\d+)\s*([+-]\s*[\d.]+)?$", str(v).strip())
    if not m:
        return max(0.0, b["_t0"] - T0)
    i = min(int(m.group(1)), len(b["_wt"]) - 1)
    off = float(m.group(2).replace(" ", "")) if m.group(2) else 0.0
    return max(0.0, b["_wt"][i] - T0 + off)


# ------------------------------------------------------------------ story helpers (segment-local times)

def fall_now(S, a, t, face="love", direction=1):
    t0 = t - 5 * F
    if face:
        a.face(t0 - F, face)
    W.release(a, t0 - F)
    FL.trip_fall(a, t0, direction=direction, scene=S)


def drop_from(a, s, e, h):
    @a.layer
    def fn(actor, t):
        if t <= s:
            return {"root.z": h}
        if t >= e:
            return {}
        u = (t - s) / (e - s)
        return {"root.z": h * (1 - u * u)}


def slide(a, s, dist, dur=0.45):
    @a.layer
    def fn(actor, t):
        if t <= s:
            return {}
        u = min(1.0, (t - s) / dur)
        d = dist * (1 - (1 - u) ** 3)
        yaw = math.radians(actor.value("root.yaw", t))
        return {"root.x": -math.sin(yaw) * d, "root.y": math.cos(yaw) * d}


def backwards(a, s, e, dist):
    yaw = math.radians(a.value("root.yaw", s))
    x0, y0 = a.value("root.x", s), a.value("root.y", s)
    a.hold(s, ["root.x", "root.y"])
    a.ch["root.x"].key(e, x0 + math.sin(yaw) * dist, "linear")
    a.ch["root.y"].key(e, y0 - math.cos(yaw) * dist, "linear")

    @a.layer
    def fn(actor, t):
        if t < s or t > e:
            return {}
        k = math.sin(2 * math.pi * (t - s) / (10 * F))
        return {"lleg.swing": 26 * k, "rleg.swing": -26 * k, "larm.swing": -22 * k, "rarm.swing": 22 * k,
                "root.z": 0.05 * abs(k), "torso.pitch": -6}


def reach_down(a, t):
    W.release(a, t - F)
    A.pose(a, t, {"torso.pitch": 42, "head.nod": 18, "rarm.swing": 75, "larm.swing": 20, "rarm.raise": 6}, dur=2 * F)


def straighten(a, t, face=None):
    A.pose(a, t, {"torso.pitch": 0, "head.nod": 0, "rarm.swing": 0, "larm.swing": 0, "rarm.raise": 0}, dur=2 * F,
           face=face)


def bus_pass(S, t_mid, y=-9.5, speed=42.0, direction=1):
    span = 140.0
    ta, tb = t_mid - span / 2 / speed, t_mid + span / 2 / speed
    yaw = 0.0 if direction > 0 else 180.0
    S.props.append(dict(kind="bus", pos=(-direction * span / 2, y, 0.06), yaw=yaw,
                        path=[(ta, -direction * span / 2, y, yaw), (tb, direction * span / 2, y, yaw)]))
    S.effect(t_mid - 3.0, "sfx", name="bus_pass", gain=0.45)


# ------------------------------------------------------------------ creature props (turkey)

def _turkey_keys(start, legs, pecks, dur, speed=5.5, z0=0.0):
    """Waddle keys: start (t, x, y, yaw); legs [(t, x, y)] walk to each point from t; pecks [t]. Body bobs and
    rocks while walking, a peck pitches the whole bird forward. Keys every 1/12 s."""
    t0, x, y, yaw = start
    plan = []                         # (t_start, t_end, x0, y0, x1, y1)
    cx, cy, ct = x, y, t0
    for (t, x1, y1) in legs:
        ts = max(t, ct)
        d = math.hypot(x1 - cx, y1 - cy)
        plan.append((ts, ts + d / speed, cx, cy, x1, y1))
        cx, cy, ct = x1, y1, ts + d / speed
    keys = []
    n = int(dur * 12) + 1
    yw = yaw
    for i in range(n):
        t = i / 12.0
        px, py, z, rock, moving = x, y, 0.0, 0.0, False
        for (a, b_, x0, y0, x1, y1) in plan:
            if t >= b_:
                px, py = x1, y1
            elif t >= a:
                u = (t - a) / max(1e-6, b_ - a)
                px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
                yw = math.degrees(math.atan2(-(x1 - x0), (y1 - y0)))
                z = 0.18 * abs(math.sin((t - a) * 14))
                rock = 8 * math.sin((t - a) * 14)
                moving = True
                break
        pitch = 0.0
        for pk in pecks:
            if 0 <= t - pk < 0.35:
                pitch = -28 * math.sin(math.pi * (t - pk) / 0.35)
        if not moving and pitch == 0.0:
            z = 0.03 * math.sin(t * 5)
        keys.append((t, px, py, yw + rock, z + z0, pitch))
        x, y = px, py
    return keys


def _kitty_rig(S, tk, at):
    """Acting-cat keys from a turkeys entry with "style": "kitty...":
    "face": [["w2", "sad"], ...]   expressions: neutral happy meow sad smug shock closed (neutral blinks by itself)
    "head": [[0, turn, nod], ["w4", 30, 25]]   degrees; turn + = to the cat's left, nod + = looking up; eased
    "dots": [[0, 3], ["w6", 0]]   meow dots shown above the head (n glowing of 3; leave out = no dots)
    "meows": ["w5", ...]   a meow: mouth open 0.55 s, one dot goes out, a meow sound
    "loud_meows": ["w8"]   a VERY loud meow: mouth open 0.9 s, a dot goes out, an echoing "meowbig" sound (falls
                           back to "meow"), sound rings burst from the head and a soft white flash ("meow_ring" colour)
    "silent_meows": ["w9"]  the mouth opens but nothing comes out (no sound, no dot change)"""
    face = [[at(k[0]), k[1]] for k in tk.get("face", [])]
    head = [[at(k[0]), k[1], k[2] if len(k) > 2 else 0.0] for k in tk.get("head", [])]
    dots = [[at(k[0]), k[1]] for k in tk.get("dots", [])]

    def face_at(t):
        v = "neutral"
        for k in sorted(face):
            if k[0] <= t:
                v = k[1]
        return v

    def dots_at(t):
        v = None
        for k in sorted(dots):
            if k[0] <= t:
                v = k[1]
        return v
    adds = []
    for w in tk.get("meows", []):
        t = at(w)
        back = face_at(t + 0.56)
        adds += [[t, "meow"], [t + 0.55, back if back != "meow" else "neutral"]]
        n = dots_at(t)
        if n:
            dots.append([t + 0.15, n - 1])
        S.effect(t, "sfx", name="meow", gain=tk.get("meow_gain", 0.8))
    x_, y_ = (tk.get("at") or [0, 0, 0])[:2] if not isinstance(tk.get("at"), str) else (0.0, 0.0)
    for w in tk.get("loud_meows", []):
        t = at(w)
        back = face_at(t + 0.91)
        adds += [[t, "meow"], [t + 0.9, back if back != "meow" else "happy"]]
        n = dots_at(t)
        if n:
            dots.append([t + 0.2, n - 1])
        S.effect(t, "sfx", name="meowbig", gain=tk.get("meow_gain", 1.3))
        S.effect(t + 0.05, "soundwave", pos=(x_, y_, tk.get("z", 0.0) + 3.4), color=tk.get("meow_ring", "#fff4d6"),
                 radius=tk.get("ring_radius", 4.5), n=5, gap=0.1, dur=0.85)
        S.effect(t + 0.05, "flash", color="#ffffff", half=2, peak=0.22, frames=5)
    for w in tk.get("silent_meows", []):
        t = at(w)
        back = face_at(t + 0.9)
        adds += [[t, "meow"], [t + 0.9, back if back != "meow" else "sad"]]
    return dict(face=sorted(face + adds, key=lambda k: k[0]), head=sorted(head), dots=sorted(dots))


def _grinner_rig(S, tk, at):
    """Monster keys from a turkeys entry with "style": "grinner..." (all degrees, eased between keys):
    "lean": [[0, 0], ["w4", 40]]        bends forward at the waist (+ = toward what it faces)
    "head": [[0, turn, nod]]            turn + = to its own left, nod + = looking up (- = looking down)
    "jaw":  [["w3", 30]]                opens the mouth (0 shut, 35 wide)
    "grin": [["w6", 1.15]]              grin width (1 = normal, 1.15 = the widest)
    "arms": [["w2", raise_l, raise_r, spread]]   0 = hanging; 90 = straight forward; spread opens them sideways
    "eats": ["w5"]                      lunges down with the jaw wide and snaps it shut ON the word (+ chomp sound)
    "laughs": ["w3"]                    head back, jaw flapping for 1.2 s
    Its eyes never blink. The rig itself (pivots) is in render/creatures.py grinner()."""
    lean = [[at(k[0]), k[1]] for k in tk.get("lean", [])]
    head = [[at(k[0]), k[1], k[2] if len(k) > 2 else 0.0] for k in tk.get("head", [])]
    jaw = [[at(k[0]), k[1]] for k in tk.get("jaw", [])]
    arms = [[at(k[0]), k[1], k[2] if len(k) > 2 else k[1], k[3] if len(k) > 3 else 0.0] for k in tk.get("arms", [])]

    def val(keys, t, i=1, d=0.0):
        v = d
        for k in sorted(keys):
            if k[0] <= t:
                v = k[i]
        return v
    for w in tk.get("eats", []):
        t = at(w)
        l0, j0 = val(lean, t - 0.6), val(jaw, t - 0.6)
        lean += [[t - 0.6, l0], [t - 0.15, l0 + 38], [t + 0.25, l0 + 30], [t + 0.9, l0]]
        jaw += [[t - 0.6, j0], [t - 0.2, 40], [t - 0.02, 40], [t + 0.06, 0], [t + 0.9, j0]]
        S.effect(t, "sfx", name="chomp", gain=tk.get("chomp_gain", 1.0))
    for w in tk.get("laughs", []):
        t = at(w)
        n0 = val(head, t - 0.2, 2)
        tr = val(head, t - 0.2, 1)
        head += [[t - 0.2, tr, n0], [t + 0.15, tr, n0 + 18], [t + 1.2, tr, n0 + 14], [t + 1.6, tr, n0]]
        jaw += [[t - 0.1, 0]] + [[t + 0.15 * i, 22 if i % 2 else 6] for i in range(1, 9)] + [[t + 1.5, 0]]
    rot = {}
    if lean:
        rot["spine"] = [[k[0], -k[1], 0.0, 0.0] for k in sorted(lean)]
    if head:
        rot["head"] = [[k[0], k[2], 0.0, k[1]] for k in sorted(head)]
    if jaw:
        rot["jaw"] = [[k[0], -k[1], 0.0, 0.0] for k in sorted(jaw)]
    if arms:
        rot["arm_L"] = [[k[0], k[1], 0.0, -k[3]] for k in sorted(arms)]
        rot["arm_R"] = [[k[0], k[2], 0.0, k[3]] for k in sorted(arms)]
    scl = {}
    if tk.get("grin"):
        scl["grin"] = [[at(k[0]), k[1], 1.0, 1.0] for k in tk["grin"]]
    return {"joints": rot, "scale": scl}


def add_turkeys(S, b, at, actors):
    """beat["turkeys"]: [{"id": "t1", "at": [x, y, yaw] or actor name, "show": "w3" (default 0), "hide": "w9",
    "walk": [["w4", x, y], ...], "pecks": ["w12"], "scale": 1.0}] -> animated turkey props.
    Verbs: {"who": "dad", "do": "turkey", "id": "t1", "at": "w5"} hides the person and pops the turkey in at their
    spot; {"who": "jax", "do": "unturkey", "id": "t1", "at": ...} pops the person back and removes the turkey."""
    out = {}
    for tk in b.get("turkeys", []):
        show = at(tk["show"]) if "show" in tk else 0.0
        if isinstance(tk.get("at"), str) and tk["at"] in actors:
            a = actors[tk["at"]]
            x, y, yaw = a.value("root.x", show), a.value("root.y", show), a.value("root.yaw", show)
        else:
            x, y, yaw = (tk.get("at") or [0, 0, 0])[:3]
        vis = [[0.0, show <= 0.0]]
        if show > 0:
            vis.append([show, True])
        if "hide" in tk:
            vis.append([at(tk["hide"]), False])
        legs = [(at(w[0]), w[1], w[2]) for w in tk.get("walk", [])]
        keys = _turkey_keys((0.0, x, y, yaw), legs, [at(p) for p in tk.get("pecks", [])], S.duration,
                            speed=tk.get("speed", 5.5), z0=tk.get("z", 0.0))
        if tk.get("trail") in actors:                # glued to an actor's path (e.g. the person who poofed)
            src = actors[tk["trail"]]
            keys = [(t, src.value("root.x", t), src.value("root.y", t), src.value("root.yaw", t), z, pt)
                    for (t, _x, _y, _yw, z, pt) in keys]
        # cooties creatures: "z_keys" [["w3", -9], ["w5", 0]] (rise out of the sand / dive), "hover": 0.3 (buzzing
        # bob for fliers), "scale_keys" [["w9", 1], ["w11", 0.2]] (shrink / grow, x the base scale)
        zk = [(at(w), v) for w, v in tk.get("z_keys", [])]
        sk = [(at(w), v) for w, v in tk.get("scale_keys", [])]
        hov = tk.get("hover", 0.0)
        if zk or sk or hov:
            def _lerp(ks, t, dflt):
                if not ks:
                    return dflt
                if t <= ks[0][0]:
                    return ks[0][1]
                for (ta, va), (tb, vb) in zip(ks, ks[1:]):
                    if ta <= t <= tb:
                        u = (t - ta) / max(1e-6, tb - ta)
                        u = u * u * (3 - 2 * u)
                        return va + (vb - va) * u
                return ks[-1][1]
            base = tk.get("scale", 1.0)
            keys = [(t, x_, y_, yw, (_lerp(zk, t, z) if zk else z) + hov * math.sin(t * 2 * math.pi * 1.4), pt,
                     base * _lerp(sk, t, 1.0))
                    for (t, x_, y_, yw, z, pt) in keys]
        rig = None
        if str(tk.get("style", "")).startswith("kitty"):     # acting cat: see _kitty_rig
            z0_ = tk.get("z", 0.0)                  # no turkey rock; a softer walking bob around its own height
            keys = [(k_[0], k_[1], k_[2], k_[3], k_[4] if (zk or hov) else z0_ + (k_[4] - z0_) * 0.35, 0.0)
                    + tuple(k_[6:]) for k_ in keys]
            rig = _kitty_rig(S, tk, at)
        elif str(tk.get("style", "")).startswith("grinner"):  # the monster: see _grinner_rig
            z0_ = tk.get("z", 0.0)
            keys = [(k_[0], k_[1], k_[2], k_[3], k_[4] if (zk or hov) else z0_, 0.0) + tuple(k_[6:]) for k_ in keys]
            rig = _grinner_rig(S, tk, at)
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=yaw, scale=tk.get("scale", 1.0), path=keys,
                            vis=vis, style=tk.get("style", "turkey"), cid=tk["id"], rig=rig,
                            petted_by=tk.get("petted_by", [])))
        out[tk["id"]] = (x, y)
    return out


# ------------------------------------------------------------------ follower crowds

def add_followers(S, b, at, actors, cast, seed):
    """beat["followers"]: [{"leader": "jax", "n": 30, "cols": 5, "gap": 2.0, "row": 2.2, "back": 3.0,
    "leave": "w12", "gait": "walk", "avatars": [...]}] -> extras in a block BEHIND the leader that walk where he
    walks (same start/end, each a beat later), stand idle when he stands, and with "leave" turn around one by one
    and walk away. Formation is built against the leader's heading over the beat."""
    import random
    for k, fd in enumerate(b.get("followers", [])):
        L = actors[fd["leader"]]
        dur = S.duration
        x0, y0 = L.value("root.x", 0.0), L.value("root.y", 0.0)
        x1, y1 = L.value("root.x", dur), L.value("root.y", dur)
        moving = math.hypot(x1 - x0, y1 - y0) > 1.0
        hd = math.radians(L.value("root.yaw", 0.0)) if not moving else math.atan2(-(x1 - x0), (y1 - y0))
        fx, fy = -math.sin(hd), math.cos(hd)           # leader forward
        rx, ry = fy, -fx                               # leader right
        n, cols = fd.get("n", 20), fd.get("cols", 5)
        gap, row, back = fd.get("gap", 2.0), fd.get("row", 2.3), fd.get("back", 3.2)
        rng = random.Random(seed * 31 + k)
        pool = fd.get("avatars") or [a for a in crowd.EXTRAS if a not in set(cast.values())]
        leave = at(fd["leave"]) if "leave" in fd else None
        for i in range(n):
            r, c = i // cols, i % cols
            off_r = (c - (cols - 1) / 2) * gap + rng.uniform(-0.35, 0.35)
            off_b = back + r * row + rng.uniform(-0.3, 0.3)
            sx = x0 - fx * off_b + rx * off_r
            sy = y0 - fy * off_b + ry * off_r
            yaw = math.degrees(math.atan2(-fx, fy))
            a = S.actor(crowd._name(S), avatar=rng.choice(pool), x=sx, y=sy, yaw=yaw)
            a.extra = True
            a.face(0.0, rng.choice(("happy", "neutral", "joy", "smug")))
            if "appear" in fd:                          # pops in on a cue (one by one, front rows first)
                ta = at(fd["appear"]) + i * fd.get("appear_step", 0.03)
                a.visible = [(0.0, False), (ta, True)]
                if i % 6 == 0:
                    S.effect(ta, "sparkle", pos=(sx, sy, 5.0), n=1)
            if fd.get("loop"):                          # copy the leader's action (brushing teeth, waving...)
                A.loop(a, at(fd.get("loop_at", 0.0)) + rng.uniform(0, 0.2), leave if leave else dur, kind=fd["loop"])
            if moving:
                ex = x1 - fx * off_b + rx * off_r
                ey = y1 - fy * off_b + ry * off_r
                W.walk(a, 0.12 + 0.05 * r + rng.uniform(0, 0.12), ex, ey, scene=S, gait=fd.get("gait", "walk"),
                       stop_at_end=not fd.get("through", False))
            elif not fd.get("loop"):
                SI.hold(a, 0.0, leave if leave else dur, kind="alive")
            if leave is not None:                       # one by one: turn around and walk away
                tl = leave + (n - 1 - i) * fd.get("leave_step", 0.06) + rng.uniform(0, 0.1)
                ax, ay = a.value("root.x", tl), a.value("root.y", tl)
                W.walk(a, tl, ax - fx * 40 + rx * rng.uniform(-6, 6), ay - fy * 40 + ry * rng.uniform(-6, 6),
                       scene=S, stop_at_end=False)


def add_audience(S, b, at, cast, seed):
    """beat["audience"]: [{"at": [x, y], "rows": 2, "cols": 5, "gap": 3.0, "row": 3.4, "yaw": 0, "chair": "lawn_chair",
    "avatars": [...], "skip": [[r, c], ...], "faces": [...], "in_order": false, "arms_in": true}] -> extras already sitting in rows of chairs (an audience,
    a ceremony, a waiting room, a classroom outdoors). Row 0 is the front (nearest "at" toward yaw); "chair": null
    seats them on the ground. "avatars" defaults to the crowd pool minus the cast. They breathe, look about and react."""
    import random
    for k, ad in enumerate(b.get("audience", [])):
        rng = random.Random(seed * 53 + k)
        x0, y0 = ad["at"]
        yaw = ad.get("yaw", 0.0)
        hd = math.radians(yaw)
        fx, fy = -math.sin(hd), math.cos(hd)              # the way they face
        rx, ry = fy, -fx
        rows, cols = ad.get("rows", 2), ad.get("cols", 5)
        gap, row = ad.get("gap", 3.0), ad.get("row", 3.4)
        chair = ad.get("chair", "lawn_chair")
        pool = ad.get("avatars") or [a_ for a_ in crowd.EXTRAS if a_ not in set(cast.values())]
        faces = ad.get("faces") or ["neutral", "happy", "smug", "neutral"]
        skip = {tuple(q) for q in ad.get("skip", [])}
        n = 0
        for r in range(rows):
            for c in range(cols):
                if (r, c) in skip:
                    continue
                off_r = (c - (cols - 1) / 2) * gap + (gap / 2 if r % 2 else 0.0) * ad.get("stagger", 1)
                sx = x0 + rx * off_r - fx * r * row + rng.uniform(-0.15, 0.15)
                sy = y0 + ry * off_r - fy * r * row + rng.uniform(-0.15, 0.15)
                a = S.actor(crowd._name(S), avatar=pool[n % len(pool)] if ad.get("in_order") else rng.choice(pool),
                            x=sx, y=sy, yaw=yaw)
                a.extra = True
                n += 1
                h = 0.0
                if chair:
                    S.props.append(dict(kind="lib", prop=chair, name="audience_chair", said=False, pos=(sx, sy, 0.0),
                                        yaw=yaw, scale=1.0, size=propinfo.size(chair)))
                    h = propinfo.PROPS[chair]["seat"]
                done = SI.sit(a, -1.6 - rng.uniform(0, 0.3), seat=dict(x=sx, y=sy, yaw=yaw, h=h, box=False),
                              face=rng.choice(faces))
                if ad.get("arms_in", True):              # hands in laps, so elbows don't poke the next seat
                    a.move(done, 0.2, {"arms.raise": 6, "arms.swing": 18}, ease="smooth")
                SI.sit_idle(a, max(0.0, done) + 0.2, S.duration)


# ------------------------------------------------------------------ sinking (heavy = sinks into the floor)

def _sink_layer(a):
    """Additive root.z layer driven by a.sink_keys [(t, depth, dur)] (depth in studs below the floor)."""
    if getattr(a, "_sink_on", False):
        return
    a._sink_on = True

    @a.layer
    def fn(actor, t):
        d = actor.sink_start
        for (t0, depth, dur) in sorted(actor.sink_keys):
            if t >= t0 + dur:
                d = depth
            elif t > t0:
                u = (t - t0) / dur
                e = 1 - (1 - u) ** 3 + 0.12 * math.sin(math.pi * u) * (1 if depth > d else -1)   # small overshoot
                d = d + (depth - d) * min(1.1, e)
                break
            else:
                break
        return {"root.z": -d} if d else {}


# ------------------------------------------------------------------ cooties: bug stages + flying (2026-11-19)
# a.bug_keys [(t, stage, dur)] -> baked "bug" (0..3): 0-1 green spots climb the body (arm, torso, legs, head),
# 2 = antennae pop out, 3 = wings (flapping). Rendered by blender_render (_bug_kit).

CHEAT = 1.8      # hug / high five / draw: face a point this far toward the camera side (+y) of the partner, so
                 # both faces read on camera (stage "cheating out") instead of pure profiles


def _contact(S, a, b, t0, t1):
    """Intended body contact between a and b from t0 to t1 (hug, carry, high five): the collision check skips it."""
    if not hasattr(S, "contacts"):
        S.contacts = []
    S.contacts.append(((a.name, b.name), t0, t1))


def bug_to(a, t, stage, dur=0.6):
    if not hasattr(a, "bug_keys"):
        a.bug_keys = [(0.0, getattr(a, "bug_start", 0.0), 0.0)]
    a.bug_keys.append((t, max(0.0, min(3.0, stage)), dur))


def _fly_layer(a):
    """Additive root.z layer from a.fly_keys [(t, height, dur)]: eased take-off/landing, a buzz bob in the air."""
    if getattr(a, "_fly_on", False):
        return
    a._fly_on = True

    @a.layer
    def fn(actor, t):
        h = 0.0
        bob = 1.0
        for k in sorted(actor.fly_keys):
            t0, hh, dur = k[:3]
            ease = k[3] if len(k) > 3 else "out"
            if t >= t0 + dur:
                h = hh
                bob = 0.0 if ease in ("in", "linear") else 1.0
            elif t > t0:
                u = (t - t0) / dur                 # "linear": steady rise, no hover bob (running up stairs)
                h = h + (hh - h) * (u * u if ease == "in" else u if ease == "linear" else 1 - (1 - u) ** 3)
                bob = 0.0 if ease in ("in", "linear") else 1.0
                break
            else:
                break
        if h <= 0.01:
            return {}
        return {"root.z": h + bob * 0.25 * math.sin(t * 2 * math.pi * 1.6) * min(1.0, h / 1.5)}


def on_stairs(a, t0, t1, y0=30.0, rise=0.55, run=1.0):
    """Additive root.z from t0 to t1: the tread top under the person's feet, for a straight flight that starts at
    y0 (z 0) and climbs `rise` per `run` toward -y (negative run = climbs toward +y). Walk or run on it as usual."""
    @a.layer
    def fn(actor, t):
        if not t0 <= t <= t1:
            return {}
        k = math.floor((y0 - actor.value("root.y", t)) / run)
        return {"root.z": (k + 1) * rise} if k >= 0 else {}


def fly_to(a, t, h, dur=0.5, ease="out"):
    """ease "out" = glides and settles (take-off, hovering); "in" = gravity: starts slow, falls faster and faster."""
    if t <= 0.15 and dur <= 0.05:              # instant fly at the beat start = already up there on the first frame
        a.fly_keys = [(0.0, h, 0.0)]           #   (so cameras framed on frame 1 aim at the right height)
    else:
        if not hasattr(a, "fly_keys"):
            a.fly_keys = [(0.0, getattr(a, "fly_start", 0.0), 0.0)]
        a.fly_keys.append((t, h, dur, ease))
    _fly_layer(a)


def tumble(a, t0, t1, rate=540.0):
    """Spin head over heels from t0 to t1 (deg/s), arms and legs flailing: a body knocked out of the sky."""
    @a.layer
    def _tumble(actor, t):
        if t <= t0 or t >= t1:
            return {}
        u = t - t0
        f = math.sin(u * 2 * math.pi * 3.0)
        return {"torso.pitch": -rate * u, "arms.raise": (40 + 25 * f, 40 - 25 * f),
                "arms.swing": (60 * f, -60 * f), "legs.swing": (25 * f, -25 * f)}


def launch(S, a, t0, to, h=6.0, dur=0.9, spins=2, splash=None, face=None):
    """Blasted away: leaves the ground at full speed and slows (air drag) along a smooth arc that peaks early,
    flipping head over heels a whole number of times so it lands upright, arms and legs flailing; then it is at
    `to` (z 0). "splash": "goo" | "water" | "dust" | null = what it lands in (burst, sound, a small shake-free
    plop of particles). Pair with a shot "kick"/"shake" at t0 and at the landing for force."""
    sx, sy = a.value("root.x", t0), a.value("root.y", t0)
    tx, ty = float(to[0]), float(to[1])
    t1 = t0 + dur
    a.move(t0 - 0.002, 0.001, {"root.x": sx, "root.y": sy})        # hold the start, snap to the target on landing
    a.move(t1 - 0.001, 0.001, {"root.x": tx, "root.y": ty})
    turns = 360.0 * max(0, int(spins))

    def hor(u):                                                    # fast out of the blast, slowing down
        return 1 - (1 - u) ** 2.4

    @a.layer
    def _launch(actor, t):
        if t <= t0 or t >= t1:
            return {}
        u = (t - t0) / dur
        f = hor(u)
        z = h * math.sin(math.pi * u ** 0.7)                       # rises fast, hangs, drops
        w = math.sin(u * 2 * math.pi * 3.5)
        return {"root.x": (tx - sx) * f, "root.y": (ty - sy) * f, "root.z": z,
                "torso.pitch": -turns * (u ** 0.85),
                "arms.raise": (55 + 30 * w, 55 - 30 * w), "arms.swing": (70 * w, -70 * w),
                "legs.swing": (30 * w, -30 * w)}
    if face:
        A.pose(a, t0, "neutral", face=face)
    S.effect(t0, "sfx", name="whoosh", gain=0.6)
    if splash:
        col = {"goo": "#7dea3c", "water": "#7cc8ff", "dust": "#c9b28a"}.get(splash, splash)
        S.effect(t1, "sparks", pos=(tx, ty, 1.0), color=col, n=60, speed=10, up=1.4)
        S.effect(t1 + 0.04, "ring", pos=(tx, ty, 1.0), color=col, radius=4.5)
        S.effect(t1, "sfx", name={"goo": "goo_splash", "water": "splash"}.get(splash, "bodyfall"), gain=0.9)
    return t1


_HEIGHTS = {}


def _avatar_height(avatar):
    """A character's own height (avatar.json "height", 1.0 = normal), cached."""
    if avatar not in _HEIGHTS:
        h = 1.0
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        for sub in ("avatars_classic", "avatars"):
            p = os.path.join(root, "assets", sub, str(avatar), "avatar.json")
            if os.path.exists(p):
                try:
                    h = float(json.load(open(p, encoding="utf8")).get("height", 1.0) or 1.0)
                except (ValueError, OSError):
                    pass
                break
        _HEIGHTS[avatar] = h
    return _HEIGHTS[avatar]


GIRTH_AT = 2.6     # sunk this deep (studs) = full belly (girth 1.0)
BELLY = True       # plan.json "belly": false -> sinking does not grow a belly (e.g. grounded = sinks, not heavy)


def girth_to(a, t, g, dur=0.35):
    if not hasattr(a, "girth_keys"):
        a.girth_keys = [(0.0, min(1.0, getattr(a, "sink_start", 0.0) / GIRTH_AT), 0.0)]
    a.girth_keys.append((t, max(0.0, min(1.0, g)), dur))


def size_to(a, t, s, dur=0.35):
    if not hasattr(a, "size_keys"):
        a.size_keys = [(0.0, 1.0, 0.0)]
    a.size_keys.append((t, max(0.05, s), dur))


CONFETTI_AT = 2.4      # confetti bursts from about chest height


def sink_to(a, t, depth, dur=0.35):
    if not hasattr(a, "sink_keys"):
        a.sink_keys, a.sink_start = [], getattr(a, "sink_start", 0.0)
    a.sink_keys.append((t, depth, dur))
    _sink_layer(a)
    if BELLY:
        girth_to(a, t, depth / GIRTH_AT, dur)            # heavier = bigger belly (and back when lifted)


def _look_times(plan, b, v, T0, i):
    """Look values a set reads over time: "@w3+0.2" -> seconds in this beat, "clip:movies/fair/0001.jpg" -> the full
    path of a file in the clip folder (so a changed movie redraws its shots). Everything else is left alone."""
    if isinstance(v, dict):
        return {k: _look_times(plan, b, x, T0, i) for k, x in v.items()}
    if isinstance(v, list):
        return [_look_times(plan, b, x, T0, i) for x in v]
    if isinstance(v, str) and re.match(r"@w\d+", v):
        return round(_at(b, v[1:], T0), 4)
    if isinstance(v, str) and v.startswith("clip:"):
        return find_image(plan, v[5:], i)
    return v


def _rail_shot(S, sh, at, dur):
    """Shot {"at": 0, "rail": [[t, [x, y, z], [tx, ty, tz], fov], ...], "ease": "smooth" | "linear" | "out" | "spline",
    "sway": 0.06, "shake": ...}: the exact camera: it flies through these positions, looking at these targets
    (t = seconds or "wN"). One key = a still camera. "spline" = one flowing move through 3+ keys (no stop at each). "sway" = slow handheld drift in studs (0 = locked off)."""
    ks = [(at(k[0]), k[1], k[2], float(k[3]) if len(k) > 3 else 50.0) for k in sh["rail"]]
    t = at(sh.get("at", 0.0))
    t = 0.0 if t < 0.06 else t
    ease = sh.get("ease", "smooth")
    sway = float(sh.get("sway", 0.05))

    flat = [(k[0], list(k[1]) + list(k[2]) + [k[3]]) for k in ks]

    def slope(j, n):                                  # monotone tangents: flows through a key, never overshoots it
        if j in (0, len(flat) - 1):
            return 0.0
        (a, x), (b_, y), (c_, z) = flat[j - 1], flat[j], flat[j + 1]
        d0, d1 = (y[n] - x[n]) / max(1e-6, b_ - a), (z[n] - y[n]) / max(1e-6, c_ - b_)
        return 0.0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)

    def pose_at(u):
        if ease == "spline" and len(ks) > 2 and ks[0][0] < u < ks[-1][0]:
            j = next(j for j in range(1, len(flat)) if flat[j][0] >= u)
            (a, x), (c_, y) = flat[j - 1], flat[j]
            h = max(1e-6, c_ - a)
            w = (u - a) / h
            v = [(2 * w ** 3 - 3 * w * w + 1) * x[n] + (w ** 3 - 2 * w * w + w) * h * slope(j - 1, n)
                 + (3 * w * w - 2 * w ** 3) * y[n] + (w ** 3 - w * w) * h * slope(j, n) for n in range(7)]
            s = [sway * math.sin(u * 1.7 + 0.4), sway * math.sin(u * 1.1 + 2.0), sway * math.sin(u * 2.3 + 1.1)]
            return [q + d for q, d in zip(v[:3], s)], v[3:6], v[6]
        if u <= ks[0][0] or len(ks) == 1:
            p, q, f = ks[0][1:]
        elif u >= ks[-1][0]:
            p, q, f = ks[-1][1:]
        else:
            j = next(j for j in range(1, len(ks)) if ks[j][0] >= u)
            a, c = ks[j - 1], ks[j]
            w = (u - a[0]) / max(1e-6, c[0] - a[0])
            w = w * w * (3 - 2 * w) if ease == "smooth" else (1 - (1 - w) ** 3 if ease == "out" else w)
            p, q, f = [[x + (y - x) * w for x, y in zip(a[n], c[n])] for n in (1, 2)] + [a[3] + (c[3] - a[3]) * w]
        s = [sway * math.sin(u * 1.7 + 0.4), sway * math.sin(u * 1.1 + 2.0), sway * math.sin(u * 2.3 + 1.1)]
        return [x + d for x, d in zip(p, s)], q, f

    def orbit(u):
        p, q, f = pose_at(u)
        d = [a - c for a, c in zip(p, q)]
        L = max(0.01, math.sqrt(sum(x * x for x in d)))
        return dict(tx=q[0], ty=q[1], tz=q[2], dist=L, az=math.degrees(math.atan2(-d[0], d[1])),
                    el=math.degrees(math.asin(d[2] / L)), fov=f)
    base = orbit(t)
    c = S.cut(t, **base)
    c.layer(lambda u: {k: v - base[k] for k, v in orbit(max(u, t)).items()})
    c.info = dict(t=t, kind="rail", subjects=[], frame=base, fg=None)
    for sk in sh.get("shake", []):
        C.shake(c, at(sk[0]), at(sk[1]), amp=sk[2] if len(sk) > 2 else None)
    return c


def find_image(plan, ip, i=0):
    """A picture's png/jpg path, looked up in the clip folder, then the story_builder folder, then as given."""
    root_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    found = [c for c in (os.path.join(plan.clip, ip), os.path.join(root_, ip), ip) if os.path.exists(c)]
    if not found:
        raise SystemExit("beat %d: image not found: %s (looked in the clip folder and story_builder)" % (i, ip))
    return os.path.abspath(found[0])


def hold_item(a, item, t0, t1):
    if not hasattr(a, "held"):
        a.held = []
    a.held.append([item, round(t0, 3), round(t1, 3)])


def throw_item(S, a, t, d, at, beat_no=0):
    """{"who", "do": "throw", "item": "carrot", "at": "w3" (the release), "to": [x, y] (where it lands; default 14
    studs ahead), "h": 6 (arc height above the straight line), "dur": 1.0 (flight seconds), "from": "w0" (start
    holding it; default 0.9 s before the release), "scale": 2.2 (size in flight: food reads bigger in the air),
    "spin": 400 (deg/s tumble), "z_to": 0.3 (landing height), "stay": 3.0 (seconds it lies there after landing;
    -1 = to the end of the beat), "trail": "#ffd34d" (glowing sparks behind it; leave out for none), "land": "dust"
    (or "none"), "name": "carrot" (the prop's name for shots: "prop:carrot"; follow it with a shot
    {"track": "prop:carrot"}), "puffs": true (dotted white puffs along the arc), "face": "joy"}.
    The thrower winds the arm back 0.3 s before the release and whips it over; the item leaves the hand at "at"."""
    item = d.get("item", "apple")
    t_hold = at(d["from"]) if "from" in d else max(0.0, t - 0.9)
    if t_hold < t - 0.05:
        hold_item(a, item, t_hold, t)
        A.pose(a, t_hold, {"rarm.swing": 88, "rarm.raise": -4}, face=d.get("face"))
    A.pose(a, max(0.0, t - 0.3), {"rarm.swing": -55, "rarm.raise": -10, "torso.twist": 18, "torso.pitch": -6,
                                   "head.nod": -6}, face=d.get("face"))
    A.pose(a, t, {"rarm.swing": 165, "rarm.raise": -8, "torso.twist": -14, "torso.pitch": 10})
    A.pose(a, t + 0.6, "neutral")
    x0, y0, yw = a.value("root.x", t), a.value("root.y", t), a.value("root.yaw", t)
    fx_, fy_ = -math.sin(math.radians(yw)), math.cos(math.radians(yw))
    sx_, sy_, sz_ = x0 + fx_ * 0.9 + fy_ * 0.7, y0 + fy_ * 0.9 - fx_ * 0.7, 5.6
    tx, ty = d.get("to") or (x0 + fx_ * 14.0, y0 + fy_ * 14.0)
    zt = d.get("z_to", 0.3)
    T = max(0.2, d.get("dur", 1.0))
    H = d.get("h", 6.0)
    sc = d.get("scale", 2.2)
    spin = d.get("spin", 400.0)
    head = math.degrees(math.atan2(-(tx - sx_), ty - sy_))
    n = max(8, int(T * FPS))
    keys = []
    for j in range(n + 1):
        u = j / n
        grow = 1.0 + (sc - 1.0) * min(1.0, u / 0.12)
        keys.append((t + u * T, sx_ + (tx - sx_) * u, sy_ + (ty - sy_) * u, head,
                     sz_ + (zt - sz_) * u + 4 * H * u * (1 - u), spin * u * T, grow))
    nm = d.get("name", item)
    vis = [[0.0, False], [t, True]]
    stay = d.get("stay", 3.0)
    if stay is not None and stay >= 0:
        vis.append([t + T + stay, False])
    S.props.append(dict(kind="lib", prop=item, name=nm, said=True, pos=(sx_, sy_, sz_), yaw=head, scale=1.0,
                        size=tuple(v * sc for v in propinfo.size(item)), path=keys, vis=vis))
    S.effect(t, "sfx", name="whoosh", gain=0.55)
    if d.get("trail"):
        for j in range(1, n, max(1, n // 10)):
            k_ = keys[j]
            S.effect(k_[0], "sparks", pos=(k_[1], k_[2], k_[4]), color=d["trail"], n=5, speed=1.5, dur=0.5,
                     size=0.18, up=0.2, gravity=3.0)
    if d.get("puffs", True):                         # the reference's dotted white trail behind the food
        for j in range(2, n, max(1, n // 14)):
            k_ = keys[j]
            S.effect(k_[0], "dust", pos=(k_[1], k_[2], k_[4]), n=1, size=0.35 * max(1.0, sc / 2.2), spread=0.05)
    if d.get("land", "dust") != "none":
        S.effect(t + T, "dust", pos=(tx, ty, 0.1), n=7, size=0.6 * max(1.0, sc / 2), spread=1.6 * max(1.0, sc / 2))
        S.effect(t + T, "sfx", name="hit_soft", gain=0.5)


def _depth_at(a, t):
    d = getattr(a, "sink_start", 0.0)
    for (t0, depth, dur) in sorted(getattr(a, "sink_keys", [])):
        if t0 <= t:
            d = depth
    return d


# ------------------------------------------------------------------ build one beat

def build_beat(plan, i):
    global BELLY
    BELLY = plan.p.get("belly", True)
    b = plan.p["beats"][i]
    f0, f1 = frames_of(b["_t0"], b["_t1"])
    T0 = f0 / FPS
    S = anim.Scene("beat_%02d" % i, duration=(f1 - f0) / FPS, set_name=b.get("set", "baseplate"))
    if b.get("look"):
        S.look = _look_times(plan, b, b["look"], T0, i)
    cast = plan.p["cast"]
    who = set(b.get("place", {})) | {d["who"] for d in b.get("do", []) if "who" in d}
    actors = {}
    for k, name in enumerate(sorted(who)):
        x, y, yaw = (b.get("place", {}).get(name) or [-3.5 * (len(who) - 1) / 2 + 3.5 * k, 0.0, 0.0])[:3]
        actors[name] = S.actor(name, avatar=cast.get(name, name), x=x, y=y, yaw=yaw)
        if plan.p.get("heights"):                      # plan "heights": true = characters get their own height
            actors[name].base_size = _avatar_height(cast.get(name, name))   # (new_character --height: tall / small)
        gh = (plan.p.get("ghosts") or {}).get(name)       # "ghosts": {"spirit": "#ff8fd0"}: see-through glowing copy
        if gh:
            actors[name].ghost = gh if isinstance(gh, str) else gh.get("color", "#ff8fd0")
            actors[name].ghost_keys = [(0.0, 1.0, 0.0)]
        pl = b.get("place", {}).get(name) or []
        if len(pl) > 3 and pl[3]:                      # 4th value: already sunk this deep (studs)
            actors[name].sink_start = pl[3]
            actors[name].sink_keys = []
            _sink_layer(actors[name])
            if BELLY:
                girth_to(actors[name], 0.0, pl[3] / GIRTH_AT, 0.0)
    for name, g in (b.get("girth") or {}).items():      # "girth": {"mo": 0.8} = a big round belly all beat (0..1)
        if name in actors:
            girth_to(actors[name], 0.0, float(g), 0.0)
    for name, st in (b.get("bugs") or {}).items():      # "bugs": {"lily": 2} = starts the beat at that bug stage
        if name in actors:
            actors[name].bug_start = float(st)
            bug_to(actors[name], 0.0, float(st), 0.0)
    for name, h in (b.get("raised") or {}).items():     # "raised": {"kid": 1.5} = stands on something that high all
        if name in actors and h:                          #   beat (a stage, a bleacher row, a step); walks stay up there
            actors[name].sink_start = -float(h)
            actors[name].sink_keys = []
            _sink_layer(actors[name])
    for name, h in (b.get("flying") or {}).items():     # "flying": {"fogg": 5} = starts the beat in the air
        if name in actors:
            actors[name].fly_start = float(h)
            fly_to(actors[name], 0.0, float(h), 0.0)
    at = lambda v: _at(b, v, T0)  # noqa: E731
    dur = S.duration
    busy, falls, walkers, reactions = set(), [], [], []
    for d in b.get("do", []):
        verb = d["do"]
        t = at(d.get("at", 0.0))
        if verb == "sfx":
            S.effect(t, "sfx", name=d["name"], gain=d.get("gain", 0.8), dur=d.get("dur"))
            continue
        a = actors[d["who"]]
        busy.add(d["who"])
        if verb in ("walk", "run", "scurry", "carry", "creep"):
            gait = "walk" if verb == "walk" else verb
            W.walk(a, t, d["to"][0], d["to"][1], scene=S, gait=gait, stop_at_end=d.get("stop", verb != "run"))
            walkers.append((t, a))
            if d.get("plow"):                        # sunk and moving: floor chunks and dust kick up along the path
                px, py = a.value("root.x", t), a.value("root.y", t)
                tt = t + 0.15
                while tt < dur - 0.1:
                    qx, qy = a.value("root.x", tt), a.value("root.y", tt)
                    if math.hypot(qx - px, qy - py) > 0.9:
                        S.effect(tt, "dust", pos=(qx, qy, 0.0), n=6, spread=1.6, size=0.5)
                        px, py = qx, qy
                    tt += 0.3
                S.effect(t + 0.1, "sfx", name="whoosh", gain=0.35)
        elif verb == "fall":
            fall_now(S, a, t, face=d.get("face", "love"), direction=d.get("direction", 1))
            S.effect(t, "sfx", name="thud", gain=d.get("gain", 0.8))
            falls.append((t, a))
        elif verb == "drop":
            h = d.get("height", 8.0)
            drop_from(a, max(0.0, t - d.get("time", 0.7)), t, h)
            fall_now(S, a, t, face=d.get("face", "love"))
            S.effect(t, "sfx", name="thud", gain=1.0)
            S.effect(t, "impact", pos=(a.value("root.x", t), a.value("root.y", t), 0.3))
            falls.append((t, a))
        elif verb == "fall_back":
            FL.fall_back(a, t, scene=S)
            S.effect(t + 0.2, "sfx", name="thud", gain=0.8)
            falls.append((t + 0.2, a))
        elif verb == "slide":
            slide(a, t, d.get("dist", 6.0), d.get("dur", 0.55))
            S.effect(t + 0.1, "sfx", name="whoosh", gain=0.5)
        elif verb == "backwards":
            backwards(a, t, t + d.get("dur", 1.4), d.get("dist", 5.0))
        elif verb == "get_up":
            FL.get_up(a, t, scene=S)
        elif verb == "help_up":
            tg = actors[d["target"]]
            reach_down(a, t)
            FL.get_up(tg, t + 0.6, scene=S)
            straighten(a, t + 0.8)
            S.effect(t + 0.7, "sfx", name="boing", gain=0.4)
        elif verb == "jump":
            J.jump(a, t, dx=d.get("dx", 0.0), dy=d.get("dy", 0.0), height=d.get("height"), scene=S)
        elif verb == "hop":
            J.hop(a, t, scene=S)
        elif verb == "pose":
            A.pose(a, t, d["pose"], dur=d.get("dur"), face=d.get("face"))
            reactions.append((t, a))
        elif verb == "look":
            A.look(a, t, turn=d.get("turn", 0.0), nod=d.get("nod", 0.0))
        elif verb == "nod":
            A.nod(a, t)
        elif verb == "shock":
            A.shock(a, t)
            reactions.append((t, a))
        elif verb == "wave":
            A.wave(a, t, side=d.get("side", "r"), face=d.get("face", "happy"))
        elif verb == "point":
            A.point(a, t, at_xy=tuple(d.get("xy", (0.0, 8.0))), face=d.get("face"))
        elif verb == "face":
            a.face(t, d["face"])
        elif verb == "turn":
            W.turn(a, t, d.get("yaw", 0.0), scene=S)
        elif verb == "alive":
            SI.hold(a, t, at(d["until"]) if "until" in d else dur, kind="alive")
        elif verb == "still":                        # stops breathing / swaying from t on (dead, passed out, frozen)
            a.still_from = t
        elif verb == "slump":                        # goes limp where they are (seated, standing or lying): head
            sd = d.get("dur", 0.6)                   #   drops, arms hang, eyes close, then no idle motion at all
            seated_ = a.value("lleg.swing", t) > 45
            lying_ = abs(a.value("torso.pitch", t)) > 60
            if lying_:
                pose_ = {"head.nod": 0.0, "head.turn": d.get("turn", 25.0), "head.tilt": 8.0,
                         "larm.raise": 14.0, "rarm.raise": 14.0}
            else:
                pose_ = {"head.nod": 32.0, "head.tilt": d.get("tilt", 14.0), "head.turn": 0.0,
                         "torso.pitch": 14.0 if seated_ else 8.0, "torso.roll": 5.0,
                         "larm.swing": 8.0 if seated_ else 0.0, "rarm.swing": 8.0 if seated_ else 0.0,
                         "larm.raise": 3.0, "rarm.raise": 3.0, "larm.twist": 0.0, "rarm.twist": 0.0}
            a.move(t, sd, pose_, ease="smooth")
            a.face(t + sd * 0.3, d.get("face", "sleep"))
            a.still_from = t + sd
        elif verb == "turkey":                       # the person poofs into turkey `id` (its show time = t)
            a.show(t, False)
            S.effect(t, "sparkle", pos=(a.value("root.x", t), a.value("root.y", t), 2.5), n=4, area=1.2)
            S.effect(t, "dust", pos=(a.value("root.x", t), a.value("root.y", t), 0.0), n=9, spread=2.2)
            S.effect(t, "sfx", name="ui_pop", gain=0.6)
            S.effect(t, "sfx", name="sparkle", gain=0.4)
            reactions.append((t, a))
        elif verb == "unturkey":                     # the person pops back (turkey `id` hides at t)
            a.visible = [(0.0, False), (t, True)]
            S.effect(t, "sparkle", pos=(a.value("root.x", t), a.value("root.y", t), 2.5), n=5, area=1.5)
            S.effect(t, "sfx", name="sparkle", gain=0.6)
            reactions.append((t, a))
        elif verb == "sink":                         # {"to": depth studs (0 = standing on the floor), "dur"}
            sink_to(a, t, d.get("to", _depth_at(a, t) + d.get("by", 0.3)), d.get("dur", 0.35))
            if d.get("slam"):                        # "slam": true = a hard drop: thud, dust ring, floor impact
                px, py = a.value("root.x", t), a.value("root.y", t)
                S.effect(t + 0.05, "sfx", name="thud", gain=0.9)
                S.effect(t + 0.05, "dust", pos=(px, py, 0.0), n=9, spread=2.0)
                S.effect(t + 0.05, "impact", pos=(px, py, 0.05), style="ground", radius=2.0)
                reactions.append((t, a))
            else:
                S.effect(t, "sfx", name="hit_soft_light", gain=0.4)
        elif verb == "pop":                          # pop out of the floor like a cork: fast rise + hop + dust
            sink_to(a, t, 0.0, d.get("dur", 0.22))
            J.hop(a, t + d.get("dur", 0.22), scene=S)
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t, "dust", pos=(px, py, 0.0), n=8, spread=1.8)
            S.effect(t, "sfx", name="boing", gain=0.6)
            S.effect(t + 0.1, "sparkle", pos=(px, py, 4.5), n=2, area=1.0)
            reactions.append((t, a))
        elif verb == "hold":                         # {"item": any propinfo.HAND item, "until", "arm": "down"}
            t_end = at(d["until"]) if "until" in d else dur
            item = d.get("item", "phone")
            if d.get("image"):                       # a held prop with a picture on it (proplib SCREENS)
                item = "%s@%s" % (item, find_image(plan, d["image"], i))
            hold_item(a, item, t, t_end)
            item = item.split("@")[0]
            if item not in ("phone", "camera") and d.get("arm") != "down":   # classic Roblox tool hold
                A.pose(a, t, {"rarm.swing": 88, "rarm.raise": -4}, face=d.get("face"))
                if t_end < dur - 0.2:
                    A.pose(a, t_end, {"rarm.swing": 0, "rarm.raise": 0})
        elif verb == "throw":                        # wind up and throw a held item on a high arc (see throw_item)
            throw_item(S, a, t, d, at, i)
        elif verb == "selfie":                       # arm up, flash, click, sinks a notch
            A.pose(a, t - 0.25, {"rarm.swing": 150, "rarm.raise": -12, "head.nod": -12, "larm.swing": 0},
                   face=d.get("face", "smug"))
            hold_item(a, "phone", max(0.0, t - 0.45), t + 0.9)
            S.effect(t, "flash", color="#ffffff", half=1.5, peak=d.get("flash", 0.45), frames=5)
            S.effect(t, "sfx", name="ui_toggle", gain=0.6)
            if d.get("sink", 0.3):
                sink_to(a, t + 0.05, _depth_at(a, t) + d.get("sink", 0.3), 0.3)
                S.effect(t + 0.1, "sfx", name="hit_soft_light", gain=0.3)
            reactions.append((t, a))
        elif verb == "photo":                        # camera to the eye, flash; the target rises a notch
            A.pose(a, t - 0.3, {"rarm.swing": 95, "larm.swing": 95, "rarm.raise": 18, "larm.raise": 18,
                                "head.nod": 5}, face=d.get("face", "happy"))
            hold_item(a, d.get("item", "camera"), max(0.0, t - 0.5), t + 1.0)
            S.effect(t, "flash", color="#ffffff", half=2.0, peak=d.get("flash", 0.6), frames=6)
            S.effect(t, "sfx", name="ui_toggle", gain=0.7)
            if d.get("target") in actors:
                tg = actors[d["target"]]
                sink_to(tg, t + 0.08, max(0.0, _depth_at(tg, t) - d.get("lift", 0.4)), 0.35)
                S.effect(t + 0.1, "sparkle", pos=(tg.value("root.x", t), tg.value("root.y", t), 4.5), n=1)
                S.effect(t + 0.1, "sfx", name="rise", gain=0.4)
            reactions.append((t, a))
        elif verb == "loop":                         # repeated arm motion: scrub / stir / sharpen
            A.loop(a, t, at(d["until"]) if "until" in d else dur, kind=d.get("kind", "scrub"))
        elif verb == "sit":                          # {"on": "chair2" | "bench1" | "bed" | "swing1" | "floor", "h"}
            on = d.get("on", "floor")
            if on == "floor":
                st_ = dict(h=0.0)
            elif on == "here":                       # a seat that is part of the set: sit at "place", "h" = seat height
                st_ = dict(x=a.value("root.x", t), y=a.value("root.y", t), yaw=a.value("root.yaw", t), h=d.get("h", 2.0))
            else:
                st_ = propinfo.seat(b.get("set", "baseplate"), on, list(S.props) + list(b.get("props", [])))
            st_["box"] = False
            if d.get("seated"):                      # already sitting when the beat starts (settled before t)
                t = t - 1.6
            done = SI.sit(a, t, seat=st_, scene=S, face=d.get("face"))
            if on.startswith("swing"):
                done = U.hold_ropes(a, done)
            SI.sit_idle(a, done, at(d["until"]) if "until" in d else dur, amp=d.get("sway", 1.0))
            reactions.append((t, a))
        elif verb == "stand":
            SI.stand_up(a, t, face=d.get("face"))
        elif verb in ("lie", "sleep"):              # {"x", "y", "z" (bed top 2.5), "yaw"} or {"on": "bed"}
            if d.get("on") == "bed":
                lx, ly, lz, lyaw = -8.6, -3.6, 2.6, 0.0
            else:
                lx, ly = d.get("x", a.value("root.x", t)), d.get("y", a.value("root.y", t))
                lz, lyaw = d.get("z", 0.0), d.get("yaw", 0.0)
            tl = t - 1.0 if d.get("already") else t      # "already": true = lying there when the beat opens
            done = U.lie(a, tl, lx, ly, lz, lyaw, face="sleep" if verb == "sleep" else d.get("face"))
            if d.get("already") and (verb == "sleep" or d.get("face")):
                a.face(t, "sleep" if verb == "sleep" else d.get("face"))
            if verb == "sleep":
                U.sleep_layer(a, done, dur)
        elif verb == "eat":                          # pair with "hold" of a cookie / pizza_slice
            if d.get("item"):
                hold_item(a, d["item"], t, at(d["until"]) if "until" in d else dur)
            U.eat(a, t, at(d["until"]) if "until" in d else dur)
            reactions.append((t, a))
        elif verb == "rock_race":                    # {"to": [x, y], "dur": 2.0}: sits in a rocking chair that
            x0, y0 = a.value("root.x", t), a.value("root.y", t)  # rocks itself along to [x, y] (the maze, 2026-11-20)
            x1, y1 = d["to"]
            yaw = math.degrees(math.atan2(-(x1 - x0), (y1 - y0)))
            ride = d.get("dur", 2.0)
            done = SI.sit(a, t, seat=dict(x=x0, y=y0, yaw=yaw, h=1.6, box=False), scene=S, face=d.get("face"))
            cx, cy = a.value("root.x", done), a.value("root.y", done)
            a.move(done, ride, {"root.x": cx + (x1 - x0), "root.y": cy + (y1 - y0)}, ease="linear")
            n = max(2, int(ride / 0.2))
            for k in range(n):                       # rock back and forth while rolling
                a.move(done + k * ride / n, ride / n, {"torso.pitch": 10 if k % 2 else -8, "head.nod": 6 if k % 2 else -4},
                       ease="out")
            fy = math.radians(yaw)
            ox, oy = math.sin(fy) * 0.0, -math.cos(fy) * 0.0
            keys = [(0.0, x0, y0, yaw, 0.0, 0.0), (done, x0, y0, yaw, 0.0, 0.0)]
            for k in range(n + 1):
                tk = done + k * ride / n
                u = k / n
                keys.append((tk, x0 + (x1 - x0) * u + ox, y0 + (y1 - y0) * u + oy, yaw, 0.0, (9 if k % 2 else -9)))
            S.props.append(dict(kind="lib", prop="rocking_chair", name="rocking chair", said=True, pos=(x0, y0, 0.0),
                                yaw=yaw, scale=1.0, size=propinfo.size("rocking_chair"), path=keys))
            walkers.append((t, a))
        elif verb == "ride":                         # {"to": [x, y], "until": "w9"}: pedal a bike there
            U.ride(S, a, t, at(d["until"]) if "until" in d else dur, d["to"][0], d["to"][1])
            walkers.append((t, a))
        elif verb == "give":                         # {"to": "mia", "item": "cookie"}
            U.give(a, actors[d["to"]], t, d.get("item", "cookie"),
                   hold_to=at(d["until"]) if "until" in d else dur)
            busy.add(d["to"])
            reactions.append((t, a))
        elif verb == "bug":                          # {"to": 1 spots | 2 antennae | 3 wings, "dur"}
            st_ = float(d.get("to", 1))
            bug_to(a, t, st_, d.get("dur", 0.9 if st_ <= 1 else 0.3))
            px, py = a.value("root.x", t), a.value("root.y", t)
            if st_ <= 1:
                S.effect(t, "sfx", name=d.get("sfx", "hit_soft_light"), gain=0.5)
            else:
                S.effect(t, "sfx", name="boing" if st_ < 3 else "whoosh", gain=0.6)
                S.effect(t, "sparkle", pos=(px, py, 5.2 if st_ < 3 else 3.5), n=2, area=0.8)
            reactions.append((t, a))
        elif verb == "cure":                         # drawn cootie shot: spots/antennae/wings gone, lands
            bug_to(a, t, 0.0, 0.15)
            if getattr(a, "fly_keys", None):
                fly_to(a, t, 0.0, 0.45)
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t, "sparkle", pos=(px, py, 3.0), n=6, area=1.6)
            S.effect(t, "sfx", name="sparkle", gain=0.7)
            reactions.append((t, a))
        elif verb == "hug":                          # {"to": "mom", "until"}: both turn in and wrap their arms
            tg = actors[d["to"]]
            busy.add(d["to"])
            t_end = at(d["until"]) if "until" in d else min(dur, t + 1.6)
            hug = {"arms.swing": (88, 88), "arms.raise": (-30, -30), "arms.twist": (0, 0), "head.tilt": 8}
            _contact(S, a, tg, t - 0.4, t_end + 0.4)
            for p_, q_ in ((a, tg), (tg, a)):
                W.face(p_, t - 0.2, q_.value("root.x", t), q_.value("root.y", t) + CHEAT, scene=S)
                A.pose(p_, t, hug, face=d.get("face", "happy"))
                if t_end < dur - 0.2:
                    A.pose(p_, t_end, "neutral")
            S.effect(t + 0.1, "sfx", name="hit_soft_light", gain=0.35)
            reactions.append((t, a))
        elif verb == "high_five":                    # {"to": "red"}: hands meet overhead with a slap
            tg = actors[d["to"]]
            busy.add(d["to"])
            _contact(S, a, tg, t - 0.4, t + 0.6)
            for p_, q_, arm in ((a, tg, "rarm"), (tg, a, "larm")):
                W.face(p_, t - 0.25, q_.value("root.x", t), q_.value("root.y", t) + CHEAT, scene=S)
                A.pose(p_, t - 0.2, {arm + ".swing": 150, arm + ".raise": -18}, face=d.get("face", "happy"))
                A.pose(p_, t + 0.45, "neutral")
            mx = (a.value("root.x", t) + tg.value("root.x", t)) / 2
            my = (a.value("root.y", t) + tg.value("root.y", t)) / 2
            S.effect(t, "sfx", name="punch_light", gain=0.8)
            S.effect(t, "sparkle", pos=(mx, my, 6.0), n=2, area=0.6)
            reactions.append((t, a))
        elif verb == "draw":                         # {"on": "lily" (optional), "until"}: marker circles
            t_end = at(d["until"]) if "until" in d else min(dur, t + 1.2)
            hold_item(a, d.get("item", "marker"), t, t_end)
            if d.get("on") in actors:
                tg = actors[d["on"]]
                W.face(a, t - 0.2, tg.value("root.x", t), tg.value("root.y", t) + CHEAT, scene=S)
                _contact(S, a, tg, t - 0.2, t_end + 0.3)
                busy.add(d["on"])
            A.loop(a, t, t_end, kind="draw")
            if t_end < dur - 0.2:
                A.pose(a, t_end, "neutral")
            S.effect(t + 0.1, "sfx", name="ui_pop", gain=0.3)
        elif verb == "scoop":                        # {"who": "dad", "target": "lily"}: lifts them into his arms
            tg = actors[d["target"]]
            busy.add(d["target"])
            A.lift(a, t, "hold_forward")
            _contact(S, a, tg, t - 0.2, dur)
            yaw = math.radians(a.value("root.yaw", t))
            fx, fy = -math.sin(yaw), math.cos(yaw)
            U.lie(tg, t + 0.1, a.value("root.x", t) + fx * 1.5, a.value("root.y", t) + fy * 1.5, 3.0,
                  a.value("root.yaw", t) + 90.0, face=d.get("face"))
            S.effect(t, "sfx", name="whoosh", gain=0.4)
            reactions.append((t, a))
        elif verb == "fly":                          # {"h": 5 (studs), "dur", "ease": "in" = gravity fall,
            fd = d.get("dur", 0.6)                   #   "spin": deg/s tumble head over heels while it moves}
            fly_to(a, t, d.get("h", 5.0), fd, d.get("ease", "out"))
            if d.get("spin"):
                tumble(a, t, t + fd, d["spin"])
            if not d.get("quiet"):                   # "quiet": true = no whoosh (rising up stairs with "run", a lift)
                S.effect(t, "sfx", name="whoosh", gain=0.5)
        elif verb == "stairs":                       # feet ride the steps while they walk/run (2026-12-14: Leo sank
            on_stairs(a, t, at(d["until"]) if "until" in d else 1e9,   # through the stairwell when "fly" and "run"
                      d.get("y0", 30.0), d.get("rise", 0.55), d.get("run", 1.0))   # were timed apart). Defaults =
                                                                       # the stairwell set (flight climbs toward -y)
        elif verb == "drift":                        # {"to": [x, y], "dur", "ease"}: glide there without walking
            # (ghosts, floating, sliding on ice, being pulled); pair with fly for height
            tx, ty = d["to"]
            a.move(t, d.get("dur", 0.8), {"root.x": float(tx), "root.y": float(ty)}, ease=d.get("ease", "smooth"))
        elif verb == "launch":                       # {"to": [x, y], "h": peak height, "dur", "spins": flips}
            launch(S, a, t, d["to"], d.get("h", 6.0), d.get("dur", 0.9), d.get("spins", 2),
                   d.get("splash"), d.get("face"))
        elif verb == "land":
            fly_to(a, t, 0.0, d.get("dur", 0.45))
        elif verb == "hide":
            a.show(t, False)
        elif verb == "vanish":                       # gone forever: poof of sparkles and the person disappears
            a.show(t, False)
            S.effect(t, "sparkle", pos=(a.value("root.x", t), a.value("root.y", t), 2.5), n=6, area=1.6)
            S.effect(t, "sfx", name="ui_pop", gain=0.5)
        elif verb == "poof":                         # {"n": pieces}: bursts into confetti and is gone (until "unpoof")
            a.show(t, False)
            S.effect(t, "confetti", pos=(a.value("root.x", t), a.value("root.y", t), CONFETTI_AT), n=d.get("n", 26))
            S.effect(t, "sfx", name="ui_pop", gain=0.5)
        elif verb == "unpoof":                       # comes back in a puff of confetti
            a.show(t, True)
            S.effect(t, "confetti", pos=(a.value("root.x", t), a.value("root.y", t), CONFETTI_AT), n=d.get("n", 22))
            S.effect(t, "sfx", name="ui_pop", gain=0.5)
        elif verb == "shrink":                       # {"to": 0.5, "dur"}: the whole body gets that size (1.0 = normal)
            if d.get("quiet") and t <= 0.15:       # already that size from the first frame
                a.size_keys = [(0.0, max(0.05, d.get("to", 0.5)), 0.0)]
            else:
                size_to(a, t, d.get("to", 0.5), d.get("dur", 0.35))
            if not d.get("quiet"):                   # "quiet": already that size when the beat starts, no puff
                S.effect(t, "dust", pos=(a.value("root.x", t), a.value("root.y", t), 0.0), n=7, spread=1.6)
                S.effect(t, "sfx", name="fall", gain=0.5)
                reactions.append((t, a))
        elif verb == "glow":                         # ghosts only: {"to": 0..1, "dur"} fade the see-through glow
            if not getattr(a, "ghost", None):
                raise ValueError("beat %d: %s is not in \"ghosts\", so it cannot glow" % (i, d["who"]))
            a.ghost_keys.append((t, max(0.0, min(1.0, d.get("to", 1.0))), d.get("dur", 0.4)))
        elif verb == "snap":                         # {"xy": [x, y] aimed at}: a finger snap with the arm up
            A.point(a, t, at_xy=tuple(d.get("xy", (0.0, 8.0))), face=d.get("face"))
            S.effect(t + 0.12, "sfx", name="snap", gain=d.get("gain", 1.0))
        elif verb == "pet":                          # {"xy": [x, y] of the cat, "until"}: lean in, stroke the head, purr
            t_end = at(d["until"]) if "until" in d else min(dur, t + 1.2)
            px_, py_ = d["xy"]
            W.face(a, t - 0.2, px_, py_, scene=S)
            A.pose(a, t, {"torso.pitch": 18, "head.nod": 18, "rarm.swing": 62, "rarm.raise": 0},
                   face=d.get("face", "happy"))
            tt, up = t + 0.15, True
            while tt < t_end - 0.1:                  # little strokes: the hand rocks forward and back
                a.move(tt, 0.1, {"rarm.swing": 48 if up else 74}, ease="smooth")
                up, tt = not up, tt + 0.22
            A.pose(a, t_end, "neutral")
            S.effect(t + 0.1, "sparkle", pos=(px_, py_, 3.4), n=3, area=1.0)
            S.effect(t + 0.2, "sfx", name="purr", gain=d.get("purr", 0.7))
            reactions.append((t, a))
        elif verb == "show":
            a.visible = [(0.0, False), (t, True)]
        else:
            raise ValueError("unknown verb %r in beat %d" % (verb, i))
    for d in b.get("do", []):
        if d.get("do") == "turkey":                  # turkeys born from a person appear when the person vanishes
            for tk in b.get("turkeys", []):
                if tk["id"] == d.get("id"):
                    tk.setdefault("show", d.get("at", 0.0))
                    tk.setdefault("at", d["who"])
        if d.get("do") == "unturkey":
            for tk in b.get("turkeys", []):
                if tk["id"] == d.get("id"):
                    tk.setdefault("hide", d.get("at", 0.0))
    for name, a in actors.items():
        if name not in busy:
            SI.hold(a, 0.0, dur, kind="alive")
        else:
            U.alive_layer(a, 0.0, dur)               # busy characters never freeze between actions
    # held reaction poses relax back to rest after ~1.6 s unless something else moves the arms first
    UPPER = ("pose", "point", "wave", "shock", "selfie", "photo", "hold", "eat", "give", "sit", "lie", "sleep",
             "ride", "loop", "fall", "drop", "fall_back")
    evs = [(at(d.get("at", 0.0)), d) for d in b.get("do", []) if d.get("do") in UPPER and "who" in d]
    for t_, d in evs:
        if d["do"] != "pose" or d.get("keep"):
            continue
        nxt = min([u for u, e in evs if e["who"] == d["who"] and u > t_ + 0.01] + [dur])
        tr = t_ + d.get("hold", 1.6)
        if tr < nxt - 0.3 and tr < dur - 0.4:
            A.pose(actors[d["who"]], tr, "neutral")
    add_turkeys(S, b, at, actors)
    add_followers(S, b, at, actors, cast, i)
    add_audience(S, b, at, cast, i)
    for (na, nb, c0, c1) in b.get("contacts", []):  # intended touching: [["kai", "red", "w8", "w12"]] (holding hands)
        _contact(S, actors[na], actors[nb], at(c0), at(c1) if c1 != "end" else dur)
    for fr in b.get("frames", []):                   # invisible framing box for "prop:<name>" shots (aerials):
        S.props.append(dict(kind="frame", name=fr["name"], pos=tuple(fr["pos"]), size=tuple(fr["size"]), yaw=0))
    for sg in b.get("signs", []):                    # floating sign: {"text": "3 DAYS", "over": "lily" | "pos": [x,y,z],
        show = at(sg.get("show", 0.0))               #   "show": "w0", "hide": "w5", "color": "#facc15", "size": 1.0}
        if sg.get("over") in actors:
            o = actors[sg["over"]]
            top_ = o.bounds(max(show, 0.0))["top"]   # just above THEIR head top, sitting or standing (2026-12-14:
            pos = (o.value("root.x", show), o.value("root.y", show),      # a fixed 6.4 hid it behind a seated
                   sg.get("z", max(6.4, top_ + 0.6 + 0.85 * sg.get("size", 1.0) + 0.15)))   # Grandma's head)
        else:
            pos = tuple((list(sg.get("pos", [0, 0, 6])) + [6.0])[:3])
        vis = [[0.0, show <= 0.0]] + ([[show, True]] if show > 0 else [])
        if "hide" in sg:
            vis.append([at(sg["hide"]), False])
        yaw = sg.get("yaw")                          # which way the sign faces (yaw, like people). Default: toward
        if yaw is None:                              #   the world-angle shot on screen when it pops in (a sign seen
            yaw = 0.0                                #   from behind is a blank coloured box)
            for sh_ in b.get("shots", []):
                if sh_.get("world_az") and at(sh_.get("at", 0)) <= show + 1e-6:
                    yaw = float(sh_.get("az", 0))
        S.props.append(dict(kind="sign", text=sg["text"], pos=pos, vis=vis, show=show, color=sg.get("color", "#facc15"),
                            size=sg.get("size", 1.0), yaw=yaw, name="sign"))
        sz_ = sg.get("size", 1.0)                    # its box, so shots on the person it floats over keep it in frame
        w_, h_ = max(2.0, 0.85 * len(str(sg["text"])) * sz_ + 1.0) + 1.3, 1.7 * sz_ + 0.8   # (_sign in sets.py) + room
        S.sign_boxes = getattr(S, "sign_boxes", []) + [dict(
            over=sg.get("over"), t0=show, t1=at(sg["hide"]) if "hide" in sg else 1e9, text=sg["text"],
            box=dict(pos=(pos[0], pos[1], pos[2] - h_ / 2), size=(w_, 0.5, h_), yaw=yaw),
            real=dict(pos=(pos[0], pos[1], pos[2] - (h_ - 0.5) / 2), size=(w_ - 1.0, 0.5, h_ - 0.5), yaw=yaw))]
        S.effect(show, "sfx", name=sg.get("sfx", "ding"), gain=0.5)
    for pr in b.get("props", []):
        if pr.get("prop"):                           # prop library: {"prop": "cookie_jar", "on": "dining_table", "x"}
            if pr.get("on"):
                px, py, pz = propinfo.place_on(b.get("set", "baseplate"), pr["on"], pr.get("x"), pr.get("y"))
            else:
                px, py, pz = (list(pr["pos"]) + [0.0])[:3]
            nm = pr.get("name", pr["prop"])
            said = any(w and re.search(r"\b%s" % re.escape(w), b["text"].lower()) for w in nm.lower().split())
            lp = dict(kind="lib", prop=pr["prop"], name=nm, said=said, pos=(px, py, pz),
                      yaw=pr.get("yaw", 0), scale=pr.get("scale", 1.0),
                      size=tuple(v * pr.get("scale", 1.0) for v in propinfo.size(pr["prop"])))
            if pr.get("text"):          # words on a board / billboard ("\n" = new line); proplib LABELS says where
                lp["text"] = pr["text"]
                lp["text_color"] = pr.get("text_color")
            if pr.get("image"):         # a picture on a screen / billboard / poster (proplib SCREENS)
                lp["image"] = find_image(plan, pr["image"], i)
                if pr.get("image_glow") is not None:
                    lp["image_glow"] = pr["image_glow"]
            if pr.get("path"):          # moving prop: [[t, x, y, yaw(, z, pitch, scale)], ...], t = seconds or "wN"
                lp["path"] = [tuple([at(k[0]) if isinstance(k[0], str) else at(k[0])] + [float(v) for v in k[1:]])
                              for k in pr["path"]]
                for k_ in range(len(lp["path"])):    # pad z with the prop's own height so 4-value keys keep it
                    if len(lp["path"][k_]) == 4:
                        lp["path"][k_] = lp["path"][k_] + (pz,)
            if pr.get("carried_by"):    # {"carried_by": "cat1", "off": [x right, y forward, z up], "yaw": 0, "pitch": 0}:
                # the prop rides along with that creature (the cat's mouth, or dragged behind it), key for key
                cr = next((q for q in S.props if q.get("cid") == pr["carried_by"]), None)
                if cr is not None:
                    ox, oy, oz = (list(pr.get("off", [0.0, 1.8, 1.2])) + [0.0, 0.0, 0.0])[:3]
                    sc_ = cr.get("scale", 1.0)
                    path_ = []
                    for k_ in cr["path"]:
                        yr = math.radians(k_[3])
                        cz = k_[4] if len(k_) > 4 else 0.0
                        cp = k_[5] if len(k_) > 5 else 0.0
                        path_.append((k_[0], k_[1] + (ox * math.cos(yr) - oy * math.sin(yr)) * sc_,
                                      k_[2] + (ox * math.sin(yr) + oy * math.cos(yr)) * sc_, k_[3] + pr.get("yaw", 0),
                                      cz + oz * sc_ + pz, cp + pr.get("pitch", 0)))
                    lp["path"] = path_
                    lp["pos"] = (path_[0][1], path_[0][2], path_[0][4])
            if pr.get("show") is not None or pr.get("hide") is not None:      # {"show": "w3", "hide": "w9"}
                sh = at(pr["show"]) if pr.get("show") is not None else 0.0
                lp["vis"] = [[0.0, sh <= 0.0]] + ([[sh, True]] if sh > 0 else [])
                if pr.get("hide") is not None:
                    lp["vis"].append([at(pr["hide"]), False])
            S.props.append(lp)
            continue
        # simple boxes: {"pos": [x, y, z_bottom], "size": [...], "color"}
        nm = pr.get("name")
        said = bool(nm) and any(re.search(r"\b%s" % re.escape(w), b["text"].lower()) for w in nm.lower().split())
        S.props.append(dict(kind="box", pos=tuple(pr["pos"]), size=tuple(pr["size"]), color=pr.get("color", "#a3a2a5"),
                            yaw=pr.get("yaw", 0), name=nm, said=said))
    for fx in b.get("fx", []):                       # {"kind": "flash"|"dust"|"sparkle"|"impact"|"streaks"|"ring"|"arcs"|"bubble"|"sparks", "at": "w9", ...effect args}
        args = {k_: (tuple(v_) if isinstance(v_, list) else v_) for k_, v_ in fx.items() if k_ not in ("kind", "at")}
        S.effect(at(fx["at"]), fx["kind"], **args)
    # extras
    info = setinfo.get(S.set)
    life = b.get("life", [4, 2] if info.get("lanes") else [0, 0])
    if life[0] or life[1]:
        xs = [a.value("root.x", 0) for a in actors.values()] or [0]
        ys = [a.value("root.y", 0) for a in actors.values()] or [0]
        ko = (min(xs) - 8, min(ys) - 4, max(xs) + 8, max(ys) + 4)
        avoid = tuple(set(cast.values()))           # extras never look like a story character
        if life[0]:
            crowd.walkers(S, 0.0, dur, n=life[0], seed=11 + i, keep_out=ko, avoid=avoid)
        if life[1]:
            crowd.groups(S, 0.0, dur, n=life[1], seed=61 + i, avoid=avoid)
    if b.get("bus") is not None:
        bus_pass(S, at(b["bus"]), direction=b.get("bus_dir", 1))
    for ev_ in b.get("sfx", []):                     # [name, at, gain] or [name, at, gain, length_seconds]
        S.effect(at(ev_[1]), "sfx", name=ev_[0], gain=ev_[2], dur=ev_[3] if len(ev_) > 3 else None)
    # shots
    if plan.p.get("motion", MOTION) == "fluid":  # softer timing, living holds, elbows / knees, blinks (core/fluid.py)
        import fluid
        fluid.finish(plan, S, b, actors, at, T0, W)
    group = list(actors.values())
    if b.get("shots"):
        for sh in b["shots"]:
            if sh.get("rail"):                       # exact camera keys: pull out of a screen, a long dolly-in
                _rail_shot(S, sh, at, dur)
                continue
            if sh.get("track"):                      # follow a MOVING prop or creature through the air / along a path
                _track_shot(S, sh, at, i)
                continue
            on = sh.get("on")
            if isinstance(on, dict):                 # frame a spot (e.g. a turkey): invisible stand-in actor there
                px = S.actor("_spot%d" % len(S.actors), avatar="red", x=on["x"], y=on["y"], yaw=on.get("yaw", 0))
                px.visible = [(0.0, False)]
                px.extra = False
                if on.get("to"):                     # a MOVING stand-in ("to": [x, y], "gait": "run"): the camera can
                    W.walk(px, at(on.get("start", 0.0)), on["to"][0], on["to"][1], scene=S,   # follow a chase point
                           gait=on.get("gait", "run"), stop_at_end=False)
                else:
                    SI.hold(px, 0.0, dur, kind="dead")
                subj = px
                # a spot is usually a small creature: frame it wide from chest height (never inside it)
                sh = dict(sh, size="medium" if sh.get("size") in ("close", None) else sh["size"],
                          height="chest" if sh.get("height") == "ground" else sh.get("height", "chest"))
            else:
                def _res(n):                          # "prop:<name>" frames a prop (pos + size) like an actor
                    if isinstance(n, str) and n.startswith("prop:"):
                        pn = n[5:].lower()
                        for pr in S.props:
                            if pn in ((pr.get("name") or "").lower(), (pr.get("prop") or "").lower()):
                                return dict(pos=pr["pos"], size=pr["size"], yaw=pr.get("yaw", 0))
                        raise ValueError("beat %d: shot on unknown prop %r" % (i, n))
                    return actors[n]
                subj = [_res(n) for n in on] if isinstance(on, list) else (_res(on) if on else group)
            t = at(sh.get("at", 0.0))
            t = 0.0 if t < 0.06 else t
            t_next = min([at(o.get("at", 0.0)) for o in b["shots"] if at(o.get("at", 0.0)) > t + 0.06] + [dur])
            for sb in getattr(S, "sign_boxes", []):  # a sign over someone in this shot, up while it is on screen:
                over = actors.get(sb["over"])         #   frame the person AND the sign (2026-12-14: Grandma's
                inside = over is not None and (over is subj or (isinstance(subj, list) and over in subj))
                if inside and sb["t0"] < t_next - 0.1 and sb["t1"] > t + 0.1 and not sh.get("no_sign"):
                    subj = (list(subj) if isinstance(subj, list) else [subj]) + [sb["box"]]   # sign was cut off)
                    if sh.get("size", "medium") in ("close", "xclose"):
                        sh = dict(sh, size="medium")
            subj_list = subj if isinstance(subj, list) else [subj]
            others = [x for x in actors.values() if x not in subj_list]
            c = None
            base_az = sh.get("az", 0)
            for daz in (0, 45, -45, 90, -90, 135, -135):      # auto-rotate until no cast member blocks the lens
                c = C.shot(S, t, subj, size=sh.get("size", "medium"), height=sh.get("height", "chest"),
                           az=base_az + daz, move=sh.get("move", "push"), amount=sh.get("amount", 0.25),
                           follow=sh.get("follow", False), pose_t=at(sh["pose_at"]) if "pose_at" in sh else None,
                           world_az=sh.get("world_az", False), fov=sh.get("fov"), el=sh.get("el"))
                if not others or not _blocked(S, t, others):
                    break
                S.cuts.pop()
                c = None
            if c is None:
                c = C.shot(S, t, subj, size=sh.get("size", "medium"), height=sh.get("height", "chest"),
                           az=base_az, move=sh.get("move", "push"), amount=sh.get("amount", 0.25),
                           follow=sh.get("follow", False), world_az=sh.get("world_az", False),
                           fov=sh.get("fov"), el=sh.get("el"))
            if "kick" in sh:
                C.kick(c, at(sh["kick"]))
            if "punch" in sh:
                C.punch(c, at(sh["punch"]), sh.get("punch_amount", 0.13))
            for sk in sh.get("shake", []):          # "shake": [["w3", "w3+0.6", 0.03], ...]: a hard camera shake
                C.shake(c, at(sk[0]), at(sk[1]), amp=sk[2] if len(sk) > 2 else None)
    else:
        _auto_shots(S, i, group, falls, walkers, reactions, dur)
    return S


class _Tracker:
    """Stands in for an actor so the camera's damped follow can chase a prop's or creature's path."""

    def __init__(self, pr):
        self.keys = sorted(pr["path"], key=lambda k: k[0])
        self.z0 = (pr.get("pos") or (0, 0, 0))[2] if len(pr.get("pos") or ()) > 2 else 0.0
        self.hz = (pr.get("size") or (2.0, 2.0, 2.0))[2] * 0.5

    def pos(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            k0 = k1 = ks[0]
        elif t >= ks[-1][0]:
            k0 = k1 = ks[-1]
        else:
            j = next(j for j in range(1, len(ks)) if ks[j][0] >= t)
            k0, k1 = ks[j - 1], ks[j]
        u = 0.0 if k1[0] == k0[0] else (t - k0[0]) / (k1[0] - k0[0])
        z0 = k0[4] if len(k0) > 4 else self.z0
        z1 = k1[4] if len(k1) > 4 else self.z0
        return (k0[1] + (k1[1] - k0[1]) * u, k0[2] + (k1[2] - k0[2]) * u, z0 + (z1 - z0) * u + self.hz)

    def bounds(self, t):
        return {"head": self.pos(t)}


def _track_shot(S, sh, at, i):
    """Shot {"at", "track": "prop:<name>" | "creature:<id>", "box": [w, d, h], "size", "az", "height", "world_az", "follow": 0.35,
    "fov", "el", "shake"}: framed on the thing where it is at "at", then the camera chases it (x, y and z) so a
    thrown carrot or a walking lion stays in the picture. The LAST prop with that name is used (the throw's own)."""
    kind, _, nm = sh["track"].partition(":")
    nm = nm.lower()
    pr = None
    for q in S.props:
        if not q.get("path"):
            continue
        if kind == "creature" and (q.get("cid") or "").lower() == nm:
            pr = q
        elif kind == "prop" and nm in ((q.get("name") or "").lower(), (q.get("prop") or "").lower()):
            pr = q
    if pr is None:
        raise ValueError("beat %d: track shot on %r: no moving prop/creature with that name" % (i, sh["track"]))
    tr = _Tracker(pr)
    t = at(sh.get("at", 0.0))
    t = 0.0 if t < 0.06 else t
    p = tr.pos(t)
    sz = sh.get("box") or pr.get("size") or (2.0, 2.0, 2.0)       # "box": [w, d, h] for creatures (no size)
    tr.hz = sz[2] * 0.5
    p = tr.pos(t)
    c = C.shot(S, t, dict(pos=(p[0], p[1], p[2] - tr.hz), size=sz, yaw=0), size=sh.get("size", "medium"),
               height=sh.get("height", "chest"), az=sh.get("az", 0), move=sh.get("move", "hold"),
               amount=sh.get("amount", 0.0), world_az=sh.get("world_az", True), fov=sh.get("fov"), el=sh.get("el"))
    C._follow(S, c, tr, t, alpha=sh.get("follow", 0.35), lead=0.0, wz=1.0, dead=0.0)
    for sk in sh.get("shake", []):
        C.shake(c, at(sk[0]), at(sk[1]), amp=sk[2] if len(sk) > 2 else None)
    return c


def _blocked(S, t, others, samples=(0.05, 0.5)):
    """True when another character stands between the camera and the shot's target (start or 0.5 s in)."""
    for dt in samples:
        try:
            cam = S.camera_at(t + dt).sample(t + dt)
        except Exception:
            return False
        c, tg = cam["pos"], cam.get("target")
        if tg is None:
            continue
        d = [tg[k] - c[k] for k in range(3)]
        L2 = sum(v * v for v in d) or 1e-9
        for o in others:
            if not o.visible_at(t + dt):
                continue
            p = (o.value("root.x", t + dt), o.value("root.y", t + dt), 2.6 - getattr(o, "sink_start", 0.0))
            u = sum((p[k] - c[k]) * d[k] for k in range(3)) / L2
            if not 0.05 < u < 0.9:
                continue
            q = [c[k] + d[k] * u for k in range(3)]
            if sum((p[k] - q[k]) ** 2 for k in range(3)) ** 0.5 < 1.5:
                return True
    return False


def _auto_shots(S, i, group, falls, walkers, reactions, dur):
    """Coverage with a cut every <= 2.2 s. Hook beat (i == 0): punchy push + follow from frame 1."""
    cuts = [0.0]
    for t, a in falls:                       # a low kick shot 0.35 s before every impact
        cuts.append(max(0.0, t - 0.35))
    for t, a in reactions:
        cuts.append(max(0.0, t - 0.05))
    cuts = sorted(set(round(c, 2) for c in cuts if c < dur - 0.4))
    filled = []
    for k, c in enumerate(cuts):
        nxt = cuts[k + 1] if k + 1 < len(cuts) else dur
        filled.append(c)
        while nxt - filled[-1] > 2.2:
            filled.append(filled[-1] + min(2.0, (nxt - filled[-1]) / 2))
    out = []
    for c in filled:
        if not out or c - out[-1] > 0.45:
            out.append(c)
    for k, c in enumerate(out):
        fall = next(((t, a) for t, a in falls if c <= t < c + 1.0), None)
        walker = next((a for t, a in walkers if t <= c + 0.3), None)
        if fall:
            sh = C.shot(S, c, fall[1], size="wide", height="ground", az=50 if k % 2 else -50, move="hold",
                        pose_t=fall[0] + 0.3)
            C.kick(sh, fall[0])
            continue
        size, height, az = AUTO[(i * 3 + k) % len(AUTO)]
        subj = walker or (group if len(group) > 1 and size != "close" else (group[0] if group else None))
        if subj is None:
            continue
        hook = i == 0 and k == 0
        sh = C.shot(S, c, subj, size="medium" if hook else size, height=height, az=az,
                    move="push", amount=0.45 if hook else 0.25, follow=bool(walker))
        r = next((t for t, a in reactions if c <= t < c + 1.0), None)
        if r is not None:
            C.punch(sh, r, 0.13)


# ------------------------------------------------------------------ module interface for story_render / run.py

def load(clip):
    plan = Plan(clip)
    if plan.p.get("motion", MOTION) == "fluid":
        import fluid
        fluid.install(A, W, C)
    segs = plan.segments()

    def build(index=None):
        i = int(os.environ.get("SEG", "0")) if index is None else index
        return build_beat(plan, i)

    return FPS, segs, frames_of, build
