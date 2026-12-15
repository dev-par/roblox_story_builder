"""Quick look at a story's staging before the slow render: a few small pictures a second of every beat, on overview sheets.

    python bounce/tools/story_stills.py bounce/clips/<name> [--segs 0,3,5] [--fps 4] [--res 360x640] [--samples 8]

Writes <clip>/stills/<beat>/frames and <clip>/stills/sheet_NN.jpg (8 pictures a row, each labelled beat + second).
No captions, grade or sound. Nothing in <clip>/segs is touched, so a later story_render is not affected."""
import argparse
import glob
import importlib.util
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--segs")
ap.add_argument("--fps", type=int, default=4)
ap.add_argument("--res", default="360x640")
ap.add_argument("--samples", default="8")
ap.add_argument("--jobs", type=int, default=3)
a = ap.parse_args()
clip = os.path.abspath(a.clip)
out = os.path.join(clip, "stills")
os.makedirs(out, exist_ok=True)
scene = os.path.join(out, "story.py")
open(scene, "w").write("""import os, sys
sys.path.insert(0, %r)
import plan_story
plan_story.FPS = %d
FPS, SEGMENTS, frames_of, _build = plan_story.load(%r)


def build(i=None):                                             # few pictures a second: the first camera still starts at 0
    S = _build(i)
    if S.cuts and 0 < S.cuts[0][0] < 1.0 / FPS:
        S.cuts[0] = (0.0, S.cuts[0][1])
    return S
""" % (HERE, a.fps, clip))
spec = importlib.util.spec_from_file_location("story", scene)
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
segs = [int(s) for s in a.segs.split(",")] if a.segs else list(range(len(st.SEGMENTS)))


def one(i):
    r = subprocess.run([sys.executable, os.path.join(B, "run.py"), scene, "--fps", str(a.fps), "--res", a.res, "--samples", a.samples,
                        "--sheet-only", "--out", os.path.join(out, str(i))], env=dict(os.environ, SEG=str(i)), capture_output=True, text=True)
    print(i, (r.stdout + r.stderr).strip().splitlines()[-1][-110:], flush=True)


with ThreadPoolExecutor(a.jobs) as ex:
    list(ex.map(one, segs))
from PIL import Image, ImageDraw  # noqa: E402
w = 250
h = int(w * int(a.res.split("x")[1]) / int(a.res.split("x")[0]))
cells = [(i, f) for i in segs for f in sorted(glob.glob(os.path.join(out, str(i), "frames", "*.png")))]
for f in glob.glob(os.path.join(out, "sheet_*.jpg")):
    os.remove(f)
for n in range(0, len(cells), 24):
    S = Image.new("RGB", (8 * w, 3 * h))
    for k, (i, f) in enumerate(cells[n:n + 24]):
        im = Image.open(f).convert("RGB").resize((w, h))
        ImageDraw.Draw(im).text((5, 5), "beat %d  %.2fs" % (i, (int(os.path.basename(f)[:4]) - 1) / a.fps), fill="yellow")
        S.paste(im, (k % 8 * w, k // 8 * h))
    S.save(os.path.join(out, "sheet_%02d.jpg" % (n // 24 + 1)), quality=88)
print("sheets:", len(range(0, len(cells), 24)), out)
