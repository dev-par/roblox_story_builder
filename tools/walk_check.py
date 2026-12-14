"""Walk-through check: finds people whose body passes through scenery or props while they move.

`make_video.py check` only sees people bumping into people. This builds each segment's real scene in Blender (the
same code as the render, with the render switched off), then for every moving actor, every few frames, drops short
rays down through their body outline (shoulders and front/back). A ray that hits something solid between knee and
head height means the body is inside that object.

    .venv/bin/python tools/walk_check.py bounce/clips/<name> [--segs 3,7] [--step 3] [--all-actors]

Prints one line per (segment, actor, object) with the time range. Run it after `preview` (it reads segs/N/bake.json).
Extras (x0, x1 ...) are skipped unless --all-actors.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "bounce"))

INNER = r'''
import bpy, sys, json, math
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:]
bake_path, out_path, step, all_actors = args[0], args[1], int(args[2]), args[3] == "1"
# Build the scene with the render's own code, minus its last step (drawing every frame). Replacing
# bpy.ops.render.render does not stick in Blender 5, so the old version drew every frame first (~10 min a video).
_src = open(r"%(BR)s").read()
_call = "bpy.ops.render.render(animation=True)"
assert _src.count(_call) == 1, "blender_render.py changed: update walk_check"
_src = _src.replace(_call, "pass  # walk_check: build only")
sys.argv = [sys.argv[0], "--", bake_path, out_path + "_frames", "--res", "54x96", "--samples", "1"]
try:
    exec(compile(_src, r"%(BR)s", "exec"), {"__file__": r"%(BR)s", "__name__": "__main__"})
except SystemExit:
    pass
bake = json.load(open(bake_path))
names = list(bake["actors"].keys())
def top(o):
    while o.parent:
        o = o.parent
    return o
skip_roots = set()
for o in bpy.data.objects:
    t = top(o).name
    for a in names:
        if t == a or t.startswith(a + "_") or t.startswith(a + "."):
            skip_roots.add(t)
SKIP_WORDS = ("cam", "face_fill", "sign", "caption", "fx_", "dust", "spark", "confetti", "ring", "flash", "light",
              "_held", "hold", "glow", "soundwave", "shadow")
def hidden(o):
    # not drawn at this frame (cutaway walls, props shown later): the ray still hits it, so ignore it here
    o = getattr(o, "original", o)
    return o.hide_render or any(c.hide_render for c in o.users_collection)
def skip(o):
    t = top(o).name
    if t in skip_roots or hidden(o):
        return True
    n = o.name.lower()
    return any(w in n for w in SKIP_WORDS) or o.type != "MESH"
dg = bpy.context.evaluated_depsgraph_get()
scene = bpy.context.scene
fps = bake["fps"]
frames = bake["frames"]
hits = {}
for fi in range(0, len(frames), step):
    fr = frames[fi]
    scene.frame_set(fi + 1)
    dg = bpy.context.evaluated_depsgraph_get()
    for a, st in fr["actors"].items():
        if not all_actors and a.startswith("x") and a[1:].isdigit():
            continue
        if not st.get("vis", True):
            continue
        prev = frames[max(0, fi - step)]["actors"].get(a)
        if prev is None:
            continue
        dx = st["loc"][0] - prev["loc"][0]; dy = st["loc"][1] - prev["loc"][1]
        if math.hypot(dx, dy) < 1.5 * step / fps:           # only bodies walking (>1.5 studs/s): sitting/rocking is not a walk
            continue
        x, y, z = st["loc"]; yaw = st["yaw"]
        fx, fy = -math.sin(yaw), math.cos(yaw)              # facing
        sx, sy = fy, -fx                                     # side
        for (u, v) in ((0, 0), (0.85, 0), (-0.85, 0), (0, 0.45), (0, -0.45)):
            px, py = x + sx * u + fx * v, y + sy * u + fy * v
            origin = Vector((px, py, z + 4.6))
            d = Vector((0, 0, -1)); left = 4.6
            while left > 0:
                ok, loc, nrm, idx, ob, mat = scene.ray_cast(dg, origin, d, distance=left)
                if not ok:
                    break
                hz = loc.z - z
                if skip(ob) or hz < 0.7:
                    left -= (origin.z - loc.z) + 0.02
                    origin = Vector((px, py, loc.z - 0.02))
                    if hz < 0.7:
                        break
                    continue
                key = (a, top(ob).name if top(ob).name not in ("", None) else ob.name, ob.name)
                t = round(fi / fps, 2)
                h = hits.setdefault("%%s|%%s|%%s" %% key, [t, t, 0])
                h[1] = t; h[2] += 1
                break
json.dump(hits, open(out_path, "w"))
print("WALKCHECK_DONE")
'''


def main():
    import run as R
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--segs", default=None)
    ap.add_argument("--step", type=int, default=3)
    ap.add_argument("--all-actors", action="store_true")
    ap.add_argument("--jobs", type=int, default=4, help="segments checked at the same time")
    a = ap.parse_args()
    clip = os.path.abspath(a.clip)
    segs = sorted(int(os.path.basename(os.path.dirname(p))) for p in glob.glob(os.path.join(clip, "segs", "*", "bake.json")))
    missing = []
    if a.segs:
        want = {int(s) for s in a.segs.split(",")}
        missing = sorted(want - set(segs))
        segs = [s for s in segs if s in want]
    br = os.path.join(ROOT, "bounce", "render", "blender_render.py")
    tmp = tempfile.mkdtemp()
    script = os.path.join(tmp, "inner.py")
    open(script, "w").write(INNER % {"BR": br})
    exe = R.blender_exe()

    def one(s):
        bake = os.path.join(clip, "segs", str(s), "bake.json")
        out = os.path.join(tmp, "hits_%d.json" % s)
        for _ in range(2):                    # Blender can abort on startup when several start at once: retry once
            r = subprocess.run([exe, "-b", "--python", script, "--", bake, out, str(a.step),
                                "1" if a.all_actors else "0"], capture_output=True, text=True)
            if "WALKCHECK_DONE" in r.stdout:
                return s, json.load(open(out)), None
        return s, None, (r.stdout + r.stderr)[-1500:]

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max(1, a.jobs)) as ex:
        results = list(ex.map(one, segs))
    total = 0
    failed = []
    for s, hits, err in results:
        if hits is None:
            print("seg %d: check failed\n%s" % (s, err))
            failed.append(s)
            continue
        for k, (t0, t1, n) in sorted(hits.items(), key=lambda kv: kv[1][0]):
            who, root, ob = k.split("|")
            print("seg %2d  %-9s through %-28s (%s)  %.2f-%.2f s" % (s, who, root, ob, t0, t1))
            total += 1
    for s in missing:
        print("seg %d: no such segment (no segs/%d/bake.json)" % (s, s))
    asked = len(segs) + len(missing)
    print("%d/%d segment(s) checked%s%s" % (
        len(segs) - len(failed), asked,
        ", %d failed (%s)" % (len(failed), ",".join(map(str, failed))) if failed else "",
        ", %d missing (%s)" % (len(missing), ",".join(map(str, missing))) if missing else ""))
    print("%d walk-through problem(s)" % total)
    if failed or missing or not asked:
        print("INCOMPLETE: this is not a clean result")
        sys.exit(1)


if __name__ == "__main__":
    main()
