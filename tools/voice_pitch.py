"""How high does a narrator sit? Compare a reference video's voice with ours and say what pitch to use.

    python tools/voice_pitch.py REFERENCE.mp4 bounce/clips/<name>
    python tools/voice_pitch.py any_audio_or_video ...          just measure each one

Measures the median pitch (F0) of the voiced parts of each file (autocorrelation, 70-400 Hz, louder 40 % of the
frames only, so music and silence count less). With a clip folder second, it reads the clip's current pitch
(voice.json, else settings.json) and prints the `voice.json` that brings our narrator to the reference's pitch.
Keep tape_pitch where the length already matches the reference; only "pitch" needs to change.
A reference with loud music under the voice measures less reliably: check the numbers look like a voice (a male
narrator pitched up sits around 170-280 Hz).
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

SR = 16000
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768


def median_f0(x):
    n, hop = int(0.04 * SR), int(0.01 * SR)
    lo, hi = int(SR / 400), int(SR / 70)
    starts = range(0, len(x) - n, hop)
    rms = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in starts])
    thr = np.percentile(rms, 60)
    out = []
    for i, r in zip(starts, rms):
        if r < thr:
            continue
        f = x[i:i + n] - x[i:i + n].mean()
        ac = np.correlate(f, f, "full")[n - 1:]
        if ac[0] <= 0:
            continue
        ac = ac / ac[0]
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.55:
            out.append(SR / k)
    return float(np.median(out)) if out else 0.0, len(out)


def clip_pitch(clip):
    vj = os.path.join(clip, "voice.json")
    if os.path.exists(vj):
        v = json.load(open(vj))
        return v.get("pitch", 0.0), v.get("tape_pitch"), "voice.json"
    s = json.load(open(os.path.join(HERE, "settings.json"))).get("voice", {})
    return s.get("pitch", 0.0), None, "settings.json"


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if len(args) == 2 and os.path.isdir(args[1]):
        ref, clip = args
        vo = os.path.join(clip, "audio", "vo.wav")
        if not os.path.exists(vo):
            sys.exit("no %s yet: run make_video.py voice first" % vo)
        fr, nr = median_f0(load(ref))
        fo, no = median_f0(load(vo))
        p, tp, src = clip_pitch(clip)
        need = p + 12 * math.log2(fr / fo)
        print("reference  %.0f Hz  (%d voiced frames)" % (fr, nr))
        print("ours       %.0f Hz  (%d voiced frames, pitch %.1f from %s)" % (fo, no, p, src))
        print("difference %+.1f semitones" % (12 * math.log2(fr / fo)))
        print("put in %s/voice.json:" % clip)
        print(json.dumps({"pitch": round(need, 1), "tape_pitch": tp if tp is not None else p}))
        print("then: python make_video.py voice <name> (no --redo) and measure again")
        return
    for a in args:
        f, n = median_f0(load(a))
        print("%-40s %.0f Hz  (%d voiced frames)" % (os.path.basename(a), f, n))


if __name__ == "__main__":
    main()
