"""Write down what a reference video says: speech-to-text for the words and their timing, fixed with the video's own
on-screen captions for the spelling (made-up words, names). Runs on your computer, free.

    python tools/ref_transcript.py reference_videos/meow.MP4 --out ../projects/my-videos/meow_rebuild
    python tools/ref_transcript.py VIDEO --out DIR [--model small.en] [--no-captions] [--sheet]

Writes into DIR:
    script.txt          the cleaned script, ready to voice (one paragraph; tidy it into lines by hand if you like)
    words.tsv           every word: start, end, heard, caption read, kept, note
    changes.md          what the captions changed, and every word still worth a human check (bleeps, misses)
    reference_sheet.jpg (with --sheet) a 12x5 grid of frames across the whole video

How it combines the two:
  1. faster-whisper hears the words, with a start and end time for each.
  2. Only for the words the captions can improve (not in the dictionary, heard with low confidence, or swear
     words), EasyOCR reads 3 frames across the word. The caption is the text in the band where the captions usually
     sit (found automatically: the height where read text matches heard words most often), near the middle.
  3. For each heard word, the closest caption word at that moment (spelling similarity) wins when they differ but
     are close (e.g. heard "hustling", caption "HUSSING" -> "hussing"). Capitalisation and punctuation follow the
     speech. A bleeped caption ("F*CKING") is kept as heard and flagged. Words never seen in a caption are flagged.
Needs: pip install faster-whisper easyocr  (optional extras, only for rebuilding reference videos).
"""
import argparse
import difflib
import os
import re
import subprocess
import sys
import tempfile

import numpy as np


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def hear(video, model_name):
    import soundfile as sf
    from faster_whisper import WhisperModel
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "a.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ac", "1", "-ar", "16000", wav], check=True)
        audio = sf.read(wav, dtype="float32")[0]        # an array: avoids the PyAV version clash in decode_audio
    m = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(audio, beam_size=5, word_timestamps=True, vad_filter=True)
    return [(w.word.strip(), w.start, w.end, w.probability) for s in segs for w in s.words if w.word.strip()]


def frame_at(cap, t, width=540):
    import cv2
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
    ok, img = cap.read()
    if not ok:
        return None
    h, w = img.shape[:2]
    return cv2.resize(img, (width, int(h * width / w)))


def read_frames(video, words, which):
    """{word index: [boxes read in frame 1, frame 2, frame 3]} for the words in `which` (3 frames across the word, so
    a spelling that reads the same twice is trusted). Box: (text, x_centre_frac, y_centre_frac, height_frac, conf)."""
    import cv2
    import easyocr
    reader = easyocr.Reader(["en"], gpu=False, verbose=False)
    cap = cv2.VideoCapture(video)
    out = {}
    for n, i in enumerate(sorted(which)):
        _, s, e = words[i][:3]
        mid = (s + e) / 2
        frames = []
        for t in (mid - 0.12, mid, mid + 0.12):
            img = frame_at(cap, max(0.0, t))
            boxes = []
            if img is not None:
                H, W = img.shape[:2]
                for box, text, conf in reader.readtext(img):
                    xs = [p[0] for p in box]; ys = [p[1] for p in box]
                    boxes.append((text, (min(xs) + max(xs)) / 2 / W, (min(ys) + max(ys)) / 2 / H,
                                  (max(ys) - min(ys)) / H, conf))
            frames.append(boxes)
        out[i] = frames
        if n % 10 == 0:
            print("  read %d/%d words" % (n, len(which)), flush=True)
    return out


SWEARS = {"fuck", "fucking", "fucked", "shit", "goddamn", "damn", "bitch", "ass", "hell"}


def worth_reading(words, known):
    """Only the words the captions can improve: not in the dictionary (names, made-up words), heard with low
    confidence, or swear words (the original may bleep them). Ordinary, clearly heard words are skipped: that is
    what keeps a 2-minute video to about a minute."""
    out = set()
    for i, (w, s, e, p) in enumerate(words):
        nw = norm(w).replace("'", "")
        if not nw or nw.isdigit():
            continue
        if (known is not None and nw not in known and nw.rstrip("s") not in known) or p < 0.6 or nw in SWEARS:
            out.add(i)
    return out


def caption_band(words, seen):
    """The height (fraction of the frame) where read text most often matches the heard word."""
    ys = []
    for i, (w, *_) in enumerate(words):
        for text, x, y, h, conf in [b for fr in seen.get(i, []) for b in fr]:
            if any(difflib.SequenceMatcher(None, norm(w), norm(t)).ratio() > 0.8 for t in text.split()) and norm(w):
                ys.append(y)
    if not ys:
        return None
    hist, edges = np.histogram(ys, bins=20, range=(0, 1))
    k = int(np.argmax(hist))
    return (edges[k] + edges[k + 1]) / 2


def style_like(heard, cap):
    """The caption's letters with the heard word's capitalisation and punctuation."""
    core = norm(cap)
    m = re.match(r"^(\W*)(.*?)(\W*)$", heard)
    lead, body, tail = m.group(1), m.group(2), m.group(3)
    if body[:1].isupper():
        core = core[:1].upper() + core[1:]
    return lead + core + tail


def _dictionary():
    for p in ("/usr/share/dict/words", "/usr/dict/words"):
        if os.path.exists(p):
            return {w.strip().lower() for w in open(p, errors="ignore")}
    return None                                         # no word list (Windows): stability alone decides


JUNK_TAIL = set("lIi1|!y.,")                            # "day!" is often read as "dayl", "cucumber." as "cucumbery"


def combine(words, seen, band):
    """Keep the heard word unless the caption shows a steady, made-up spelling of it (see the module docstring)."""
    known = _dictionary()
    def caption_tokens(boxes):
        return [t for text, x, y, h, conf in boxes
                if (band is None or abs(y - band) <= 0.08) and abs(x - 0.5) <= 0.3 for t in text.split() if t.strip()]
    rows = []
    for i, (w, s, e, p) in enumerate(words):
        nw = norm(w)
        if i not in seen:
            rows.append((s, e, w, "", w, ""))           # ordinary, clearly heard word: not read
            continue
        frames = [caption_tokens(fr) for fr in seen[i]]
        reads = {}                                      # in how many of the word's 3 frames each token was read
        for fr in frames:
            for c in set(norm(c) for c in fr):
                reads[c] = reads.get(c, 0) + 1
        caps = [c for fr in frames for c in fr]
        kept, note, best = w, "", ""
        if not caps:
            note = "no caption read"
        else:
            r, best = max((difflib.SequenceMatcher(None, nw, norm(c)).ratio(), c) for c in caps)
            nb = norm(best)
            bare_w, bare_b = nw.replace("'", ""), nb.replace("'", "")
            neighbours = [norm(words[j][0]) for j in (i - 1, i + 1) if 0 <= j < len(words)]
            noise = (bare_b == bare_w                                        # only an apostrophe differs
                     or (bare_b[:-1] == bare_w and best[-1] in JUNK_TAIL)    # punctuation misread as a letter
                     or (bare_w in bare_b and len(bare_b) > len(bare_w))     # glued to a neighbour / extra letter
                     or bare_b in bare_w                                     # letters dropped by the reader
                     or any(len(n) >= 2 and (nb.endswith(n) or nb.startswith(n)) for n in neighbours))
            made_up = known is None or bare_b not in known
            if "*" in best and r >= 0.4:
                note = "bleeped in caption"
            elif nb == nw or not nb or noise:
                pass
            elif r >= 0.6 and abs(len(nb) - len(nw)) <= 2 and reads.get(nb, 0) >= 2 and made_up:
                kept = style_like(w, best)
                note = "caption spelling"
            elif r >= 0.5 and reads.get(nb, 0) >= 2 and made_up:
                note = "unsure"
        rows.append((s, e, w, best, kept, note))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="small.en")
    ap.add_argument("--no-captions", action="store_true", help="speech only (a video with no on-screen captions)")
    ap.add_argument("--sheet", action="store_true", help="also save a 60-frame picture grid of the video")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    print("hearing the words...", flush=True)
    words = hear(a.video, a.model)
    if a.no_captions:
        seen, band = {}, None
    else:
        which = worth_reading(words, _dictionary())
        print("reading the captions at %d of %d words (names, made-up or unclear words)..." % (len(which), len(words)),
              flush=True)
        seen = read_frames(a.video, words, which)
        band = caption_band(words, seen)
        print("captions sit at %s of the frame height" % ("%.0f%%" % (band * 100) if band else "?"))
    rows = combine(words, seen, band) if not a.no_captions else [(s, e, w, "", w, "") for w, s, e, p in words]
    with open(os.path.join(a.out, "words.tsv"), "w") as f:
        f.write("start\tend\theard\tcaption\tkept\tnote\n")
        for s, e, w, c, k, n in rows:
            f.write("%.2f\t%.2f\t%s\t%s\t%s\t%s\n" % (s, e, w, c, k, n))
    script = " ".join(k for *_, k, _ in rows)
    script = re.sub(r"\s+([,.!?])", r"\1", script).strip()
    open(os.path.join(a.out, "script.txt"), "w").write(script + "\n")
    changed = [r for r in rows if r[5] == "caption spelling"]
    check = [r for r in rows if r[5] in ("bleeped in caption", "unsure")]
    blind = sum(1 for r in rows if r[5] == "no caption read")
    with open(os.path.join(a.out, "changes.md"), "w") as f:
        f.write("# %s\n\n%d words. %d spelled from the captions, %d worth a check, %d with no caption read.\n\n"
                % (os.path.basename(a.video), len(rows), len(changed), len(check), blind))
        f.write("## Spelled from the captions\n\n" + "".join("- %.1fs heard `%s` -> `%s`\n" % (s, w, k)
                                                          for s, e, w, c, k, n in changed))
        f.write("\n## Worth a check (listen at that time)\n\n" + "".join(
            "- %.1fs `%s` (caption read `%s`): %s\n" % (s, w, c, n) for s, e, w, c, k, n in check))
    if a.sheet:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    a.video], capture_output=True, text=True).stdout)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf",
                        "fps=%f,scale=120:213,tile=12x5" % (60 / dur), "-frames:v", "1",
                        os.path.join(a.out, "reference_sheet.jpg")], check=True)
    print("done: %d words, %d from captions, %d to check -> %s" % (len(rows), len(changed), len(check), a.out))


if __name__ == "__main__":
    sys.exit(main())
