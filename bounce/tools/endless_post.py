"""Sound, captions, mp4 and loop checks for bounce/scenes/endless_town.py and endless_globe.py.

    python bounce/tools/endless_post.py CLIP voice TAKE.mp3 "start:len,start:len,..."   the phrases to use, in order
    python bounce/tools/endless_post.py CLIP ramble TAKE.mp3 "in:there:end,..."        one run-on take, kept as spoken (see below)
    python bounce/tools/endless_post.py CLIP video                                    CLIP/raw/NNNN.png -> CLIP/out.mp4
    python bounce/tools/endless_post.py CLIP check                                    is it really endless? (numbers)

One phrase every BEAT seconds, so a whole number of phrases fills the loop and the sound comes round with the picture.
ramble: the whole take instead of even phrases. Give each line's start, its "there's" and its end (seconds in the take). Pauses
are shortened to `pause`, the rest is sped up just enough to fill the loop, lines get steadily louder and the last "this town"
loudest (`punch`, from `punch_at` in the take). `start_at` = frames to turn the sound round by, so the file starts at an ordinary
line: a big last line right before the restart tells everyone the video ended. Writes CLIP/audio/<vo>.json, which times the captions.
check needs one extra picture, raw/<N + 1>.png, which must equal frame 1.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post  # noqa: E402

C, cmd = sys.argv[1], sys.argv[2]
CFG = dict(period=75, phrases=20, spoken=1.29, semis=0.5, raw="raw", out="out.mp4", vo="vo.wav", there_at=0.64, towns=12, ratio=3.17, spin=45,
           pause=0.1, punch=1.35, punch_at=None, start_at=0)
if os.path.exists(os.path.join(C, "endless.json")):        # per-clip settings; `--cfg other.json` = another version
    CFG.update(json.load(open(os.path.join(C, "endless.json"))))
if "--cfg" in sys.argv:
    CFG.update(json.load(open(os.path.join(C, sys.argv[sys.argv.index("--cfg") + 1]))))
FPS, SR, N = 30, 48000, CFG["period"] * CFG["towns"]      # `towns` towns, `period` frames each (--period in the scene)
BEAT = N / FPS / CFG["phrases"]
SPOKEN, SEMIS = CFG["spoken"], CFG["semis"]                    # every phrase lasts this long; pitch matched to the reference narrator (184 Hz)
RAW, A = os.path.join(C, CFG["raw"]), os.path.join(C, "audio")
if cmd == "voice":
    take, spans = sys.argv[3], [tuple(map(float, x.split(":"))) for x in sys.argv[4].split(",")]
    p = 2 ** (SEMIS / 12)
    out = np.zeros(int(N / FPS * SR), np.float32)
    phrases = []
    for st, ln in spans:
        flt = "asetrate=%d,aresample=%d,atempo=%.5f" % (SR * p, SR, ln / p / SPOKEN)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, st - 0.02)), "-t", str(ln + 0.06), "-i", take, "-af",
                              "aresample=%d," % SR + flt, "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).copy()
        k = int(0.012 * SR)
        x[:k] *= np.linspace(0, 1, k)
        x[-k:] *= np.linspace(1, 0, k)
        phrases.append(x * (0.11 / np.sqrt((x ** 2).mean())))
    for b in range(round(N / FPS / BEAT)):
        x, i = phrases[b % len(phrases)], int((b * BEAT + 0.04) * SR)
        out[i:i + len(x)] += x[:len(out) - i]
    out *= min(1.0, 0.89 / np.abs(out).max())
    import soundfile as sf
    sf.write(os.path.join(A, CFG["vo"]), out, SR)
    print("voice: %d phrases, one every %.2f s, longest %.2f s" % (b + 1, BEAT, max(map(len, phrases)) / SR))
elif cmd == "ramble":
    import soundfile as sf
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[3], "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32).copy()
    lines = [tuple(map(float, q.split(":"))) for q in sys.argv[4].split(",")]
    h = SR // 100
    e = np.array([np.sqrt((x[k:k + h] ** 2).mean()) for k in range(0, len(x) - h, h)])
    on = np.flatnonzero(e > e.max() * 0.05)
    t = np.arange(len(x)) / SR                                 # loudness: level every line, then build up to the last words
    lev = [np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) for a, _, b in lines]
    g = np.interp(t, [(a + b) / 2 for a, _, b in lines], [0.1 * (1 + 0.2 * i / (len(lines) - 1)) / v for i, v in enumerate(lev)])
    pa = CFG["punch_at"] or lines[-1][1]
    x *= g * np.interp(t, [pa - 0.05, pa + 0.05], [1, CFG["punch"]])
    keep, a = [], on[0]                                        # 10 ms blocks to keep: every pause cut to `pause`
    lim = round(CFG["pause"] * 100)
    for p, q in zip(on[:-1], on[1:]):
        if q - p - 1 > lim:
            keep.append((a, p + 1 + lim // 2))
            a = q - (lim - lim // 2)
    keep.append((a, on[-1] + 4))
    parts, f = [], int(0.005 * SR)
    for a, b in keep:
        y = x[a * h:b * h].copy()
        y[:f] *= np.linspace(0, 1, f)
        y[-f:] *= np.linspace(1, 0, f)
        parts.append(y)
    y, total = np.concatenate(parts), N / FPS
    tempo = len(y) / SR / (total - CFG["pause"])
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "atempo=%.5f" % tempo,
                                      "-f", "f32le", "-"], input=y.tobytes(), capture_output=True, check=True).stdout, np.float32)
    out = np.zeros(int(total * SR), np.float32)
    out[:len(y)] = y[:len(out)]
    out = np.tanh(out / 0.8) * 0.8                             # soft limit for the loud last words
    out *= min(1.0, 0.89 / np.abs(out).max())

    def at(s):                                                 # take time -> loop time
        k, n = s * 100, 0.0
        for a, b in keep:
            n += min(max(k - a, 0), b - a)
        return n / 100 / tempo
    cues = [[round(at(v), 3), w] for i, (a, m, _) in enumerate(lines) for v, w in ((a, 0), (m, 1 if i < len(lines) - 1 else 2))]
    cues[0][0] = 0.0
    turn = CFG["start_at"] / FPS
    out = np.roll(out, -round(turn * SR))
    cues = sorted([round(float((v - turn + 0.04) % total - 0.04), 3), w] for v, w in cues)
    cues[0][0] = 0.0
    sf.write(os.path.join(A, CFG["vo"]), out, SR)
    json.dump(cues, open(os.path.join(A, CFG["vo"] + ".json"), "w"))
    print("ramble: tempo x%.3f, %d pauses shortened, ends %.2f of %.2f s" % (tempo, len(keep) - 1, len(y) / SR, total), cues)
elif cmd == "video":
    sw = CFG["there_at"]        # seconds into the phrase: "there's"
    cue = os.path.join(A, CFG["vo"] + ".json")                 # a ramble: captions follow the take itself
    cues = json.load(open(cue)) if os.path.exists(cue) else None
    W, H = Image.open(os.path.join(RAW, "0001.png")).size
    chunks = []
    for words, width in (((["And in this town,"], 0.8), (["there's this ", "town,"], 0.86), (["there's ", "THIS TOWN!"], 0.94)) if cues else
                         ((["In this town,"], 0.66), (["there's this ", "town."], 0.86))):
        st = dict(post.STYLES["word"])
        full = "".join(words)
        cap = 30.0 / 540 * W
        f = post._font("word", cap)
        cap *= width * W / f.getlength(full)
        f = post._font("word", round(min(cap, (0.08 if "THIS" in full else 0.058) * W) * 4) / 4)
        tot, sw_px, y = f.getlength(full), int(st["stroke"] * W), 0.665 * H
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        post._render(lay, [(full, (W - tot) / 2, y, f, 0.0, sw_px)], (255, 255, 255))
        if len(words) > 1:
            d = post.ImageDraw.Draw(lay)
            d.text(((W - tot) / 2 + f.getlength(words[0]), y), words[1], font=f, anchor="ls", fill=(255, 206, 31, 255))
        chunks.append(lay)
    fr = os.path.join(C, "frames")
    os.makedirs(fr, exist_ok=True)

    def one(n):
        t = ((n - 1) / FPS) % BEAT
        im = Image.open(os.path.join(RAW, "%04d.png" % n)).convert("RGBA")
        if cues:
            t = (n - 1) / FPS
            which = [w for s, w in cues if s <= t + 0.02][-1]
        else:
            which = 0 if t < sw else 1
        im.alpha_composite(chunks[which])
        cv2.imwrite(os.path.join(fr, "%04d.png" % n), np.asarray(im.convert("RGB"))[..., ::-1], post.PNG_FAST)
    with ThreadPoolExecutor(10) as ex:
        list(ex.map(one, range(1, N + 1)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(fr, "%04d.png"), "-i",
                    os.path.join(A, CFG["vo"]), "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-t", str(N / FPS), "-movflags", "+faststart",
                    os.path.join(C, CFG["out"])], check=True)
    print("made", os.path.join(C, CFG["out"]))
elif cmd == "check":
    load = lambda n: cv2.imread(os.path.join(RAW, "%04d.png" % n))
    small = lambda n: cv2.resize(load(n), (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32)
    with ThreadPoolExecutor(10) as ex:
        S = list(ex.map(small, range(1, N + 2)))
    d = np.array([np.abs(S[i + 1] - S[i]).mean() for i in range(N)])
    print("seam: frame %d vs frame 1 differ by %.2f / 255 (next-door frames: %.2f)" % (N + 1, np.abs(S[N] - S[0]).mean(), d.mean()))
    loc = d / np.array([np.median(np.r_[d[max(0, i - 5):i], d[i + 1:i + 6]]) for i in range(N)])
    print("biggest jump between next-door frames: %.2fx its neighbours, at frame %d (above ~1.3 = a pop)" % (loc.max(), loc.argmax() + 1))
    sift, ratio, spin = cv2.SIFT_create(2500), [], []
    for n in range(1, N - 4, 15):
        a, b = (cv2.resize(load(q), (540, 960), interpolation=cv2.INTER_AREA) for q in (n, n + 5))
        (ka, da), (kb, db) = sift.detectAndCompute(a, None), sift.detectAndCompute(b, None)
        g = [x for x, y in cv2.BFMatcher().knnMatch(da, db, k=2) if x.distance < 0.7 * y.distance]
        M, _ = cv2.estimateAffinePartial2D(np.float32([ka[x.queryIdx].pt for x in g]), np.float32([kb[x.trainIdx].pt for x in g]),
                                           ransacReprojThreshold=1.5)
        ratio.append(np.hypot(M[0, 0], M[1, 0])), spin.append(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    r = np.array(ratio)
    print("zoom per 5 frames: %.4f +- %.4f (aim %.4f); turn %.2f +- %.2f deg (aim %.2f)" % (
        r.mean(), r.std(), CFG["ratio"] ** (5 / CFG["period"]), np.mean(spin), np.std(spin), CFG["spin"] * 5 / CFG["period"]))
