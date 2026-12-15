"""Vivid colour grade applied to rendered frames (post, no re-render needed).

    python bounce/tools/grade.py <src_dir> <dst_dir> [--preset vivid] [--jobs N]

Target look (user references 2026-11-18): saturated, contrasty, warm-lit Roblox renders - bright colour that
reads instantly on a phone, never flat or washed. Order of operations, in display (sRGB) space:
  1. local contrast ("clarity"): luminance detail against a wide blur, so shapes separate from the background
  2. S-curve contrast pivoting on mid grey, with a slightly deeper black point
  3. vibrance: muted colours get a big chroma boost, already-strong colours a small one (no clipping skin/red)
  4. warmth on everything that is not sky-blue (warm subjects against a cool sky = complementary contrast)
"""
import argparse
import glob
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

PRESETS = {
    # v2 (user 2026-11-18: "slightly brighter, slightly less contrast and saturation, don't change it a lot")
    "vivid": dict(clarity=0.35, clarity_sigma=0.022, contrast=0.30, black=0.012, gamma=0.93, vibrance=0.55,
                  sat=1.05, warm=0.04, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
    "vivid_v1": dict(clarity=0.45, clarity_sigma=0.022, contrast=0.42, black=0.025, gamma=1.0, vibrance=0.75,
                     sat=1.12, warm=0.05, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
}


def grade(rgb, p):
    """rgb float32 HxWx3 in 0..1 (sRGB) -> graded."""
    x = rgb
    L = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # 1. clarity
    sig = p["clarity_sigma"] * x.shape[1]
    blur = cv2.GaussianBlur(L, (0, 0), sig)
    Ln = np.clip(L + p["clarity"] * (L - blur) * (1 - np.abs(2 * L - 1)), 0, 1)
    x = x * ((Ln + 1e-4) / (L + 1e-4))[..., None]
    # 2. contrast S-curve + black point
    s = x * x * (3 - 2 * x)
    x = x + p["contrast"] * (s - x)
    x = (x - p["black"]) / (1 - p["black"])
    x = np.clip(x, 0, 1) ** p.get("gamma", 1.0)          # gamma < 1 lifts the mids (brighter, no clipping)
    # 3. vibrance + saturation
    L = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    mx, mn = x.max(2, keepdims=True), x.min(2, keepdims=True)
    sat = (mx - mn) / (mx + 1e-4)
    green = np.clip((x[..., 1:2] - np.maximum(x[..., 0:1], x[..., 2:3])) * 4, 0, 1)
    k = p["sat"] * (1 + p["vibrance"] * 4 * sat * (1 - sat)) - p["green_damp"] * green
    x = L + (x - L) * k
    x[..., 0:1] += p["green_warm"] * green * x[..., 1:2]          # grass toward yellow-green, like the refs
    # 4. warm the non-sky, cool the deep shadows a touch
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    sky = np.clip((b - np.maximum(r, g)) * 5, 0, 1)
    w = p["warm"] * (1 - sky) * np.clip(L[..., 0] * 2, 0, 1)
    x[..., 0] = r * (1 + w)
    x[..., 2] = b * (1 - w)
    sh = p["shadow_cool"] * np.clip(1 - L[..., 0] * 3, 0, 1)
    x[..., 2] += sh
    return np.clip(x, 0, 1)


def _one(job):
    src, dst, preset = job
    im = cv2.imread(src, cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255
    out = grade(im, PRESETS[preset])
    cv2.imwrite(dst, (out[..., ::-1] * 255 + 0.5).astype(np.uint8))


def grade_files(pairs, preset="vivid", jobs=None):
    # threads, not processes: numpy/cv2 release the GIL, and this is safe to call from any script on Windows
    with ThreadPoolExecutor(jobs or max(1, (os.cpu_count() or 2) - 1)) as ex:
        list(ex.map(_one, [(s, d, preset) for s, d in pairs]))


# ------------------------------------------------------------------ timed picture effects (post_fx.json)
# A clip may hold post_fx.json: [{"t0": s, "t1": s, "kind": "cold" | "peephole" | "warm", "amount": 1.0}, ...]
# (times in seconds of the whole video). story_render applies them to the graded frames inside each window.
def fx_cold(x, a=1.0):
    """Cold night: less saturation, blue shadows and mids, a touch darker (the "monster is here" half)."""
    L = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = L + (x - L) * (1 - 0.35 * a)
    x = x * np.array([1 - 0.10 * a, 1 - 0.02 * a, 1 + 0.10 * a], np.float32)
    x = x + np.array([0.0, 0.01, 0.04], np.float32) * a * (1 - L)
    return np.clip(x * (1 - 0.06 * a), 0, 1)


def fx_warm(x, a=1.0):
    """Warm memory / safe home: richer, golden."""
    x = x * np.array([1 + 0.08 * a, 1 + 0.02 * a, 1 - 0.08 * a], np.float32)
    return np.clip(x, 0, 1)


def fx_peephole(x, a=1.0):
    """Looking through a door peephole: strong barrel (fisheye) bulge, a round view with a soft black edge."""
    h, w = x.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy, R = w / 2, h * 0.47, min(w, h) * 0.47
    dx, dy = (xx - cx) / R, (yy - cy) / R
    r = np.sqrt(dx * dx + dy * dy)
    k = 0.55 * a
    f = (1 + k * r * r) / (1 + k)
    mx, my = (cx + dx * R * f).astype(np.float32), (cy + dy * R * f).astype(np.float32)
    out = cv2.remap(x, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    edge = np.clip((1.0 - r) / 0.12, 0, 1)[..., None]
    rim = np.clip(1 - np.abs(r - 0.99) / 0.03, 0, 1)[..., None] * 0.25
    return np.clip(out * edge + rim * np.array([0.55, 0.5, 0.42], np.float32), 0, 1)


def fx_glitch(x, a=1.0):
    """Broken-signal glitch (a video being interrupted): colour channels split sideways, random slices slip, a few
    bright bars and scan lines. Changes every frame (seeded by the picture)."""
    h, w = x.shape[:2]
    rng = np.random.default_rng(int(float(x[::16, ::16].sum()) * 1000) % (2 ** 32))
    out = x.copy()
    for _ in range(int(3 + 7 * a)):
        y0 = int(rng.integers(0, h - 8))
        y1 = min(h, y0 + int(rng.integers(h // 90, max(h // 90 + 1, int(h * 0.09)))))
        out[y0:y1] = np.roll(out[y0:y1], int(rng.integers(-1, 2) * rng.uniform(0.02, 0.13) * w * a), axis=1)
    d = max(1, int(w * 0.014 * a * rng.uniform(0.6, 1.4)))
    out[..., 0] = np.roll(out[..., 0], d, axis=1)
    out[..., 2] = np.roll(out[..., 2], -d, axis=1)
    for _ in range(int(2 * a)):
        y0 = int(rng.integers(0, h - 6))
        out[y0:y0 + max(2, h // 220)] = out[y0:y0 + max(2, h // 220)] * 0.4 + np.array([0.35, 0.95, 1.0], np.float32) * 0.6
    out[::4] *= 1 - 0.22 * a
    return np.clip(out * (1 + 0.15 * a), 0, 1)


def fx_screen_edge(x, a=1.0):
    """A thin glowing cyan border, as if this picture is one of the monitors (the "every town you visit" montage)."""
    h, w = x.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / w
    line = np.clip(1 - np.abs(d - 0.012) / 0.005, 0, 1)
    glow = np.exp(-np.maximum(d - 0.012, 0) / 0.02) * 0.35
    k = (np.clip(line + glow, 0, 1) * a)[..., None]
    x = np.where((d < 0.008)[..., None], x * (1 - a) + 0.02 * a, x)
    return np.clip(x * (1 - k) + np.array([0.45, 0.95, 1.0], np.float32) * k, 0, 1)


def fx_black(x, a=1.0):
    """Fade / cut to black (amount 1 = fully black)."""
    return x * (1 - a)


POST_FX = {"cold": fx_cold, "warm": fx_warm, "peephole": fx_peephole, "glitch": fx_glitch, "screen_edge": fx_screen_edge,
           "black": fx_black}


def apply_post_fx(pairs, fps, fx_list, jobs=None):
    """pairs: (src, dst) with dst named NNNN.png (1-based frame number). Re-writes dst in place where an effect covers
    that frame's time."""
    def one(dst):
        n = int(os.path.splitext(os.path.basename(dst))[0])
        t = (n - 1) / fps
        hit = [e for e in fx_list if e["t0"] <= t < e["t1"]]
        if not hit:
            return
        im = cv2.imread(dst, cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255
        for e in hit:
            im = POST_FX[e["kind"]](im, e.get("amount", 1.0))
        cv2.imwrite(dst, (im[..., ::-1] * 255 + 0.5).astype(np.uint8))
    with ThreadPoolExecutor(jobs or max(1, (os.cpu_count() or 2) - 1)) as ex:
        list(ex.map(one, [d for _, d in pairs]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--preset", default="vivid")
    ap.add_argument("--jobs", type=int, default=None)
    a = ap.parse_args()
    os.makedirs(a.dst, exist_ok=True)
    fs = sorted(glob.glob(os.path.join(a.src, "*.png")))
    grade_files([(f, os.path.join(a.dst, os.path.basename(f))) for f in fs], a.preset, a.jobs)
    print("graded", len(fs))
