"""Make a sound effect with ElevenLabs (text to sound effect) and save it where the mixer finds it.

    python tools/make_sfx.py "a single short cute cat meow, close up, no background" --name meow --n 4 --dur 1.2
    python tools/make_sfx.py --echo meow --name meowbig      echoing copies of existing takes (no credits): a
                                                             huge sound that rings across a town

Writes assets/sfx/<name>_0.wav .. <name>_<n-1>.wav (mono 48 kHz, silence trimmed, peak -3 dB) and lists each
take's length and loudness. The mixer (audio_tools/mix.py) plays a random take every time a beat's sfx (or a
creature's meow) uses <name>; a synth sound of that name stays as the fallback. Needs ELEVENLABS_API_KEY in
keys.env (it uses sound-effect credits). Made sounds are the user's: the take names are git-ignored.
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import settings  # noqa: E402

SFX = os.path.join(ROOT, "assets", "sfx")
SR = 48000


def generate(text, dur, influence, key):
    body = {"text": text, "prompt_influence": influence}
    if dur:
        body["duration_seconds"] = dur
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=json.dumps(body).encode(),
                                 headers={"xi-api-key": key, "Content-Type": "application/json",
                                          "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def to_wav(mp3, out):
    tmp = out + ".mp3"
    open(tmp, "wb").write(mp3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ac", "1", "-ar", str(SR), out], check=True)
    os.remove(tmp)
    w = wave.open(out)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    w.close()
    env = np.abs(x)
    thr = env.max() * 0.03
    on = np.where(env > thr)[0]
    if len(on):                                        # trim silence (keep 10 ms before, 60 ms after)
        x = x[max(0, on[0] - int(0.01 * SR)): min(len(x), on[-1] + int(0.06 * SR))]
    x = x / max(1e-6, np.abs(x).max()) * 0.708         # peak -3 dB
    w = wave.open(out, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
    w.close()
    return len(x) / SR, 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def ignore(name):
    gi = os.path.join(ROOT, ".gitignore")
    line = "assets/sfx/%s_*.wav" % name
    have = open(gi, encoding="utf8").read().splitlines() if os.path.exists(gi) else []
    if line not in have:
        open(gi, "a", encoding="utf8").write("\n%s\n" % line)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text", nargs="?", help="what the sound is, in plain words")
    ap.add_argument("--echo", help="instead of generating: make echoing copies of assets/sfx/<ECHO>_*.wav")
    ap.add_argument("--name", required=True, help="the sfx name the mixer uses (e.g. meow)")
    ap.add_argument("--n", type=int, default=3, help="how many takes")
    ap.add_argument("--dur", type=float, default=None, help="seconds (0.5-22); leave out to let it choose")
    ap.add_argument("--influence", type=float, default=0.6, help="0-1: how literally to follow the words")
    ap.add_argument("--start", type=int, default=0, help="first take number (keep earlier takes)")
    a = ap.parse_args()
    if a.echo:
        import glob
        os.makedirs(SFX, exist_ok=True)
        ignore(a.name)
        for i, src in enumerate(sorted(glob.glob(os.path.join(SFX, a.echo + "_[0-9]*.wav")))):
            out = os.path.join(SFX, "%s_%d.wav" % (a.name, i))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af",
                            "apad=pad_dur=1.4,aecho=0.85:0.8:110|240|420|650:0.5|0.36|0.24|0.14,"
                            "highpass=f=180,dynaudnorm=p=0.9", "-ac", "1", "-ar", str(SR), out], check=True)
            print(out)
        return
    if not a.text:
        sys.exit("say what the sound is, or use --echo NAME")
    key = settings.key("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("no ELEVENLABS_API_KEY in keys.env")
    os.makedirs(SFX, exist_ok=True)
    ignore(a.name)
    for i in range(a.start, a.start + a.n):
        out = os.path.join(SFX, "%s_%d.wav" % (a.name, i))
        d, db = to_wav(generate(a.text, a.dur, a.influence, key), out)
        print("%s  %.2f s  %.1f dB" % (out, d, db))


if __name__ == "__main__":
    main()
