"""Bounce engine runner: scene script -> baked JSON -> Blender frames -> captions -> MP4 + contact sheet.

    python bounce/run.py bounce/scenes/demo.py                    # 24 fps, 540x960 preview
    python bounce/run.py bounce/scenes/demo.py --fps 24 --res 1080x1920 --samples 32 --out bounce/out/demo_final
    python bounce/run.py bounce/scenes/walk.py --sheet-only        # bake + render, sheet of every frame, no mp4
    python bounce/run.py bounce/scenes/walk.py --curves            # also plot the channel curves (no Blender)

A scene script defines build() -> anim.Scene (see scenes/demo.py).
Outputs in --out (default bounce/out/<scene name>): bake.json, frames/0001.png..., sheet_NN.jpg, out.mp4,
curves.png.
"""
import argparse
import glob
import importlib.util
import json
import math
import os
import subprocess
import sys


def _settings():
    """The project's settings.py (finds Blender on Windows, Mac and Linux)."""
    import importlib.util
    p = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "settings.py"))
    spec = importlib.util.spec_from_file_location("settings", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "core"))
sys.path.insert(0, os.path.join(HERE, "moves"))
sys.path.insert(0, os.path.join(HERE, "tools"))
import anim  # noqa: E402



def blender_exe():
    return _settings().blender_exe()


def render_key(data, cmd_opts, legacy=False):
    """A fingerprint of everything that decides a segment's pictures: the baked scene, the render options, the
    drawing code (bounce/render), the characters' files and faces, and any file the scene names. Same key = the
    frames on disk are still right, so the segment can be reused instead of drawn again."""
    import hashlib
    h = hashlib.sha1(json.dumps(data, sort_keys=True).encode())
    h.update(json.dumps(cmd_opts).encode())

    def stamp(path):
        if os.path.isfile(path):
            st = os.stat(path)
            h.update(("%s %d %d" % (path, st.st_size, st.st_mtime_ns)).encode())
        elif os.path.isdir(path):
            for dp, dn, fn in sorted(os.walk(path)):
                dn.sort()
                for f in sorted(fn):
                    if "~" in f and not data.get("fluid"):
                        continue               # blink / half-mouth pictures: only "fluid" videos show them
                    if not f.endswith((".pyc", ".DS_Store")):
                        stamp(os.path.join(dp, f))
    # The drawing code counts for every shot, but a saved set (render/setlib/<name>.py/.json, the ones with a .json)
    # only for shots that name it: saving film_town.json used to redraw every shot of every video.
    names = set()

    def strings(v):
        if isinstance(v, dict):
            for x in v.values():
                strings(x)
        elif isinstance(v, list):
            for x in v:
                strings(x)
        elif isinstance(v, str) and len(v) < 200:
            names.add(v)
            if v.endswith("_night"):
                names.add(v[:-6])              # apartment_night draws with apartment.py
    strings({k: v for k, v in data.items() if k != "frames"})
    rdir = os.path.join(HERE, "render")
    sdir = os.path.join(rdir, "setlib")
    set_files = {os.path.splitext(f)[0] for f in os.listdir(sdir) if f.endswith(".json")}
    for dp, dn, fn in sorted(os.walk(rdir)):
        dn.sort()
        for f in sorted(fn):
            stem = os.path.splitext(f)[0]
            if f.endswith((".pyc", ".DS_Store")) or (not legacy and dp == sdir and stem in set_files
                                                       and stem not in names):
                continue
            stamp(os.path.join(dp, f))
    kits = os.path.join(HERE, "kits")          # shared builders some sets use (bounce/kits): count only for those sets
    for n_ in sorted(names & set_files):
        p_ = os.path.join(sdir, n_ + ".py")
        if os.path.exists(p_) and "bounce_kits" in open(p_, encoding="utf8").read():
            for f in sorted(os.listdir(kits)):
                if f.endswith(".py"):
                    stamp(os.path.join(kits, f))
    stamp(os.path.join(ROOT, "assets", "generated", "faces"))
    for av in sorted(set((data.get("actors") or {}).values())):
        stamp(os.path.join(ROOT, "assets", "avatars_classic", str(av)))

    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, str) and ("/" in v or "\\" in v) and len(v) < 400 and os.path.isfile(v):
            stamp(v)
    walk({k: v for k, v in data.items() if k != "frames"})
    return h.hexdigest()


def load_scene(path):
    spec = importlib.util.spec_from_file_location("scene_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--blur", type=float, default=0.0)  # reference: no motion blur
    ap.add_argument("--dof", type=float, default=0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--frames", default=None, help="a-b (1-based) render only these")
    ap.add_argument("--curves", action="store_true", help="plot channel curves only, no render")
    ap.add_argument("--sheet-only", action="store_true")
    ap.add_argument("--force", action="store_true", help="draw again even if nothing changed")
    ap.add_argument("--quality", default=None, help="preview | final (renderer default: auto by resolution)")
    ap.add_argument("--look", default=None, help="look preset override: day | night | interior")
    args = ap.parse_args()

    sc = load_scene(args.scene)
    out = args.out or os.path.join(HERE, "out", sc.name)
    os.makedirs(out, exist_ok=True)
    data = sc.bake(args.fps)
    bake = os.path.join(out, "bake.json")
    anim.save(data, bake)
    if args.curves or not args.sheet_only:       # story segments (--sheet-only) skip the curve plot
        import plot_curves
        plot_curves.plot(sc, os.path.join(out, "curves.png"), fps=30)
    print("baked", len(data["frames"]), "frames ->", bake)
    if args.curves:
        return

    # Reuse: if nothing that decides the pictures changed since the last full render of this folder, keep its
    # frames (a re-render after a small plan change then only draws the segments that changed). --force redraws.
    opts = [args.res, args.samples, args.blur, args.dof, args.quality, args.look]
    key = render_key(data, opts)
    kfile = os.path.join(out, "render_key.txt")
    old = glob.glob(os.path.join(out, "frames", "*.png"))
    have = open(kfile).read().strip() if os.path.exists(kfile) else None
    if have and have != key and have == render_key(data, opts, legacy=True):
        open(kfile, "w").write(key)          # made before set files were scoped (2026-12-14): same pictures
        have = key
    if (not args.frames and not args.force and have == key
            and len(old) == len(data["frames"])):
        print("reused", len(old), "frames (unchanged)")
        print("done ->", out)
        return
    if os.path.exists(kfile):
        os.remove(kfile)

    fdir = os.path.join(out, "frames")
    if os.path.isdir(fdir) and not args.frames:
        for f in glob.glob(os.path.join(fdir, "*.png")):
            os.remove(f)
    pre = ["--python", os.path.join(ROOT, "blender", "fluid_limbs.py")] if data.get("fluid") else []   # elbows, knees
    cmd = [blender_exe(), "-b"] + pre + ["--python", os.path.join(HERE, "render", "blender_render.py"), "--", bake, fdir,
           "--res", args.res, "--samples", str(args.samples), "--blur", str(args.blur), "--dof", str(args.dof)]
    if args.frames:
        cmd += ["--frames", args.frames]
    if args.quality:
        cmd += ["--quality", args.quality]
    if args.look:
        cmd += ["--look", args.look]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if "RENDERED" not in r.stdout:
        print(r.stdout[-4000:])
        print(r.stderr[-4000:])
        sys.exit("render failed")
    import post
    post.captions(fdir, data)
    post.sheet(fdir, out, data["fps"])
    if not args.sheet_only:
        post.encode(fdir, os.path.join(out, "out.mp4"), data["fps"])
    if not args.frames:
        open(kfile, "w").write(key)
    print("done ->", out)


if __name__ == "__main__":
    main()
