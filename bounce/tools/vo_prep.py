"""Prepare an external voiceover: tighten pauses, speed to a target length, force-align every word.

    python bounce/tools/vo_prep.py <clip_dir> <script.txt> [target_seconds=89] [max_pause=0.22]

Reads <clip_dir>/audio/vo_raw.(mp3|wav). Writes <clip_dir>/audio/vo.wav (48 kHz mono) and
<clip_dir>/timings.json = {"words": [...], "times": [[start, end], ...]}.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import narrate as N  # noqa: E402

clip, script = sys.argv[1], sys.argv[2]
target = float(sys.argv[3]) if len(sys.argv) > 3 else 89.0
maxp = float(sys.argv[4]) if len(sys.argv) > 4 else 0.22
A = os.path.join(clip, "audio")
raw = [os.path.join(A, f) for f in os.listdir(A) if f.startswith("vo_raw")][0]
SR = N.SR


def read(path, sr):
    tmp = os.path.join(A, "_tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(sr), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    f.close()
    return a


def write(path, a, sr):
    w = wave.open(path, "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


a = read(raw, SR)
a = N.tidy(a, SR, maxp)
d0 = len(a) / SR
MIN_SPEED = float(os.environ.get("VO_MIN_SPEED", 1.0))     # below 1.0 slows the voice down (0.85 = a slow, ominous read)
speed = min(1.25, max(MIN_SPEED, d0 / target))
TAPE = os.environ.get("VO_TAPE") == "1"     # "tape" voice (settings voice.tape): played faster like a sped-up tape,
if TAPE:                                     #   so pitch and speed rise together (CapCut "keep pitch" off); the
    speed = 1.0                              #   target length is ignored and the natural pauses are kept
tight = os.path.join(A, "_tight.wav")
write(tight, a, SR)
out48 = os.path.join(A, "vo.wav")
# pitch (semitones, default 0): raises the voice like the viral "In This Town" narrator. Resampling raises pitch AND
# speed together (factor p), then atempo takes the extra speed back out, so the length is still set by `speed` alone.
pitch = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
if abs(pitch) > 1e-6:
    p = 2 ** (pitch / 12.0)
    flt = "asetrate=%.2f,aresample=48000,atempo=%.4f" % (SR * p, speed / p)
    if TAPE:
        flt = "asetrate=%.2f,aresample=48000" % (SR * p)
        tp = float(os.environ.get("VO_TAPE_PITCH", pitch))   # a clip's voice.json can raise the pitch further than
        if abs(tp - pitch) > 1e-6:                            #   the tape speed: the speed stays at 2^(tp/12)
            flt += ",atempo=%.4f" % (2 ** (tp / 12.0) / p)
        if os.environ.get("VO_FIT") == "1":          # --fit: also speed the tape voice up (pitch kept) to reach
            speed = min(1.25, max(1.0, d0 / p / target))    #   the target length, at most 1.25x
            if speed > 1.0001:
                flt += ",atempo=%.4f" % speed
else:
    flt = "atempo=%.4f" % speed
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-filter:a", flt, "-ar", "48000",
                "-ac", "1", out48], check=True)
a = read(out48, SR)
dur = len(a) / SR
toks = open(script, encoding="utf8").read().split()
align = N.aligner()
a_al = a                                      # a voice pitched far above the tape speed (voice.json) confuses the
tp_ = float(os.environ.get("VO_TAPE_PITCH", pitch)) if TAPE else pitch      # recogniser: align a copy at the tape
if TAPE and abs(tp_ - pitch) > 1e-6:          # pitch, which has exactly the same timing
    al = os.path.join(A, "_align.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-filter:a",
                    "asetrate=%.2f,aresample=48000" % (SR * 2 ** (tp_ / 12.0)), "-ar", "48000", "-ac", "1", al], check=True)
    a_al = read(al, SR)
T = align(a_al, toks)
miss = sum(1 for x in T if x is None)
T = N.fill(T, toks, dur)
# dramatic pauses: VO_PAUSES="11:0.5,18:0.4" = that many seconds of silence after word 11 and after word 18
pauses = {int(k): float(v) for k, v in (x.split(":") for x in os.environ.get("VO_PAUSES", "").split(",") if ":" in x)}
if pauses:
    T = [list(x) for x in T]
    T_raw = [list(x) for x in T]        # word times in the unpaused audio: find each cut with these (T shifts as pauses go in)
    out, last = [], 0
    hop = int(0.01 * SR)                                          # 10 ms loudness, to find the real gap
    env = np.sqrt(np.convolve(a.astype(np.float64) ** 2, np.ones(hop) / hop, "same"))
    floor = max(1e-4, float(np.percentile(env, 30)) * 0.5)

    def _gap_cut(t_end, t_next=None):
        """The middle of the longest quiet stretch near a word's aligned end (-0.6..+0.4 s). The aligner can be a
        word off, and a pause dropped mid-word sounds like the audio cutting out."""
        i0, i1 = max(0, int((t_end - 0.6) * SR)), min(len(a), int((t_end + 0.4) * SR))
        q = env[i0:i1] < floor
        best, run, st = None, 0, None
        for k in range(0, len(q), hop):
            if q[k]:
                st = k if st is None else st
                if k - st > run:
                    run, best = k - st, (st + k) // 2
            else:
                st = None
        if best is None or run < int(0.04 * SR):
            # no clear gap (pauses already tightened): cut at the quietest 10 ms between the word's end and the next
            # word, never inside the word's tail (2026-12: a cut at end + 0.03 s split "said." into "sai- ... -d")
            j0 = max(0, int((t_end - 0.05) * SR))
            j1 = min(len(a) - 1, int(t_next * SR) if t_next else int((t_end + 0.4) * SR))
            if j1 - j0 < hop:
                return min(len(a), int((t_end + 0.03) * SR))
            return j0 + int(np.argmin(env[j0:j1:hop])) * hop
        return i0 + best
    for idx in sorted(i for i in pauses if 0 <= i < len(T)):     # word numbers past the end are ignored
        if idx == len(T) - 1:            # the last word: the hold goes after the whole voice (the gap search
            cut = len(a)                 #   could land in the pause BEFORE the last words, 2026-12)
        else:
            cut = _gap_cut(T_raw[idx][1], T_raw[idx + 1][0] if idx + 1 < len(T_raw) else None)
        fd = min(int(0.012 * SR), cut - last)                      # 12 ms fades either side: no click at the cut
        head, tail = a[last:cut].copy(), a[cut:]
        if fd > 0:
            head[-fd:] *= np.linspace(1.0, 0.0, fd, dtype=np.float32)
            a = a.copy()
            n_in = min(fd, len(tail))
            a[cut:cut + n_in] *= np.linspace(0.0, 1.0, n_in, dtype=np.float32)
        out += [head, np.zeros(int(pauses[idx] * SR), np.float32)]
        last = cut
        for j in range(idx + 1, len(T)):
            T[j][0] += pauses[idx]
            T[j][1] += pauses[idx]
    out.append(a[last:])
    a = np.concatenate(out)
    dur = len(a) / SR
    tmp24 = os.path.join(A, "_paused.wav")
    write(tmp24, a, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp24, "-ar", "48000", "-ac", "1", out48], check=True)
json.dump(dict(words=toks, times=[[round(s, 3), round(e, 3)] for s, e in T], duration=round(dur, 3)),
          open(os.path.join(clip, "timings.json"), "w"), indent=0)
print("raw %.1fs  tidy %.1fs  speed %.3f  final %.1fs  words %d  unaligned %d" % (
    len(read(raw, SR)) / SR, d0, speed, dur, len(toks), miss))
