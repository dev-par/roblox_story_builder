"""One command for a whole "In this world" Short (bounce engine). Run from the project folder.

    python make_video.py new <name> --script my_script.txt      start a video from YOUR script (or --text "...")
    python make_video.py new <name>                             empty folder; write script.txt yourself / with the skill
    python make_video.py voice <name> [--target 89]             makes the narration from script.txt (free voice by
                                                                default, see settings.json) -> vo.wav + word timings.
                                                                Your own recording at audio/vo_raw.mp3 always wins.
                                                                --redo makes a new voice even if one exists.
    python make_video.py check <name>                           every beat: picture matches the line, collisions
                                                                (incl. extras/creatures), hook motion, cut rate,
                                                                camera (back of head, blocked, tiny, edge, inside)
    python make_video.py preview <name>                         540x960 render + contact sheets (fast). Only the
                                                                beats that changed since the last render are drawn
                                                                again (--force draws all)
    python make_video.py review <name> [--beats 3,7]            small overview pictures of out.mp4 to look at
                                                                (whole video 1 frame/s, or those beats 4 frames/s)
    python make_video.py final <name>                           1080x1920 final -> bounce/clips/<name>/out.mp4
                                                                (8 samples, simpler "preview" lighting; videos made
                                                                before 2026-12-15 keep their 16 samples)
    python make_video.py final <name> --light final             richer light (ray tracing, finer shadows): about
                                                                twice as slow; for videos whose lighting needs it
    python make_video.py cast                                   list the characters you can use
    python make_video.py demo [--final]                         make the built-in test video (checks everything works)
    python make_video.py post <name>                            redo grade / captions / sound mix only
    python make_video.py dub <name>_es                          translated copy of a finished clip: needs
                                                                beats_es.json (one line per source beat); voice from
                                                                audio/vo_raw.* or the voice in settings.json; reuses the
                                                                source staging + music; then check + final as usual

Files in bounce/clips/<name>/: script.txt, plan.json (staging, see bounce/tools/plan_story.py), story.py (generated
stub; a hand-written story.py also works), audio/vo_raw.*, audio/music.wav (instrumental), timings.json, out.mp4.
Full rules: bounce/STORY_PIPELINE.md.
"""
import argparse
import glob
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(ROOT, "bounce")
CLIPS = os.path.join(B, "clips")
STUB = '''import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story  # noqa: E402
plan_story.FPS, plan_story.MOTION = 30, "fluid"     # the standard since 2026-12-15 (older clips keep their own story.py)
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
'''


def new_standard(d):
    """Made with today's stub (30 fps, fluid motion, 8 samples)? Older clips keep their old settings, so a small fix
    to one of them redraws only what changed."""
    p = os.path.join(d, "story.py")
    return os.path.exists(p) and "plan_story.MOTION" in open(p, encoding="utf8").read()


def clip_dir(name):
    return os.path.join(CLIPS, name)


def cmd_new(a):
    d = clip_dir(a.name)
    os.makedirs(os.path.join(d, "audio"), exist_ok=True)
    text = a.text or (open(a.script, encoding="utf8").read() if a.script else "")
    text = re.sub(r"\s+", " ", text).strip()
    if text:
        open(os.path.join(d, "script.txt"), "w", encoding="utf8").write(text)
    if not os.path.exists(os.path.join(d, "story.py")):
        open(os.path.join(d, "story.py"), "w").write(STUB)
    pp = os.path.join(d, "plan.json")
    if text and not os.path.exists(pp):
        # skeleton: one beat per sentence, to be staged (set, place, do) by the assistant
        sents = re.findall(r"[^.!?]+[.!?\"]*", text)
        beats = [dict(text=s.strip(), set="baseplate", place={}, do=[]) for s in sents if s.strip()]
        json.dump(dict(cast={}, beats=beats), open(pp, "w", encoding="utf8"), indent=2)
    print("ready:", d)
    print("next: stage plan.json (sets, places, actions), then: python make_video.py voice", a.name,
          "   (or put your own recording at audio/vo_raw.mp3 first)")


def make_voice(d):
    sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
    import make_voice as MV
    MV.make(d)
    return True


def cmd_voice(a):
    d = clip_dir(a.name)
    if not os.path.exists(os.path.join(d, "script.txt")):
        sys.exit("no script.txt in %s yet: run  python make_video.py new %s --script your_script.txt" % (d, a.name))
    have = glob.glob(os.path.join(d, "audio", "vo_raw.*"))
    if not have or a.redo:
        make_voice(d)
    sys.path.insert(0, ROOT)
    import settings
    pitch = float(settings.load()["voice"].get("pitch", 0) or 0)      # semitones up (settings.json: voice.pitch)
    env = dict(os.environ)
    vj = os.path.join(d, "voice.json")              # per-video voice: {"pitch": 9.3, "tape_pitch": 3.6}: the narrator's
    if os.path.exists(vj):                          #   pitch, and (tape voice) how much of it also speeds the voice up
        import json as _json
        clipv = _json.load(open(vj, encoding="utf8"))
        env["VO_TAPE_PITCH"] = str(clipv.get("tape_pitch", pitch))
        pitch = float(clipv.get("pitch", pitch))
    if getattr(a, "min_speed", None):
        env["VO_MIN_SPEED"] = str(a.min_speed)       # e.g. 0.85 = slower read
    if settings.load()["voice"].get("tape"):
        env["VO_TAPE"] = "1"                         # speed and pitch rise together, natural pauses kept
    if getattr(a, "fit", False):
        env["VO_FIT"] = "1"                          # tape voice: also speed up (pitch kept) to reach --target
    if getattr(a, "pauses", None):
        env["VO_PAUSES"] = a.pauses                  # e.g. "11:0.5,18:0.4" = silence (s) after those word numbers
    subprocess.run([sys.executable, os.path.join(B, "tools", "vo_prep.py"), d, os.path.join(d, "script.txt"),
                    str(a.target), str(getattr(a, "pause", None) or (1.2 if env.get("VO_TAPE") else 0.22)), str(pitch)],
                   check=True, env=env)


def cmd_dub(a):
    d = clip_dir(a.name)
    cfg = glob.glob(os.path.join(d, "beats_*.json"))
    if not cfg:
        sys.exit("write " + os.path.join(d, "beats_es.json") + " first (see bounce/tools/dub.py)")
    c = json.load(open(cfg[0], encoding="utf8"))
    open(os.path.join(d, "script.txt"), "w", encoding="utf8").write(" ".join(c["beats"]))
    os.makedirs(os.path.join(d, "audio"), exist_ok=True)
    if not glob.glob(os.path.join(d, "audio", "vo_raw.*")):
        make_voice(d)   # tip: pick a voice that speaks the language in settings.json first
    subprocess.run([sys.executable, os.path.join(B, "tools", "dub.py"), d], check=True)


def _story(d):
    import importlib.util
    spec = importlib.util.spec_from_file_location("story_" + os.path.basename(d), os.path.join(d, "story.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _prop_xyz(path, t):
    """Position of a moving prop at time t from its path [(t, x, y, yaw[, z]), ...] (clamped at the ends)."""
    keys = sorted(path, key=lambda k: k[0])
    pt = lambda k: (k[1], k[2], k[4] if len(k) > 4 else 0.0)
    if t <= keys[0][0]:
        return pt(keys[0])
    for k0, k1 in zip(keys, keys[1:]):
        if t <= k1[0]:
            u = (t - k0[0]) / max(1e-6, k1[0] - k0[0])
            return tuple(a + (b - a) * u for a, b in zip(pt(k0), pt(k1)))
    return pt(keys[-1])


def _hook_action(S, secs=1.0, fps=24):
    """Does something big happen in the hook's first second? Any of: a person moves 2.5+ studs (run, fall, launch,
    crowd surge; measured as the farthest point from where they started, so a fall-and-bounce counts), a moving
    prop travels 2.5+ studs (crash, thrown object, vehicle), or a body visibly changes size (girth 0.3+)."""
    fr = S.bake(fps)["frames"][:int(secs * fps)]
    people = size = 0.0
    for n in fr[0]["actors"]:
        p0, g0 = fr[0]["actors"][n]["loc"], fr[0]["actors"][n].get("girth", 0.0)
        for f in fr:
            people = max(people, math.dist(p0, f["actors"][n]["loc"]))
            size = max(size, abs(f["actors"][n].get("girth", 0.0) - g0))
    props = 0.0
    for p in S.props:
        if p.get("path") and len(p["path"]) > 1:
            q0 = _prop_xyz(p["path"], 0.0)
            props = max(props, max(math.dist(q0, _prop_xyz(p["path"], j / fps)) for j in range(len(fr))))
    ok = people >= 2.5 or props >= 2.5 or size >= 0.3
    return ok, "people move max %.1f studs, props %.1f, size change %.2f" % (people, props, size)


def cmd_check(a):
    """Build every beat without rendering. Problems: collisions, a hook with no motion in its first second,
    shots longer than 3 s, unknown sets."""
    d = clip_dir(a.name)
    sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
    import setinfo
    st = _story(d)
    bad = 0
    sys.path.insert(0, os.path.join(B, "tools"))
    pp = os.path.join(d, "plan.json")
    if os.path.exists(pp):                  # the picture shows what the line says (user rule 2026-11-19)
        sys.path.insert(0, os.path.join(B, "tools"))
        import picture_check
        for i, missing, waived, warn in picture_check.check_plan(json.load(open(pp, encoding="utf8"))):
            for word, need in missing:
                bad += 1
                print("beat %2d PICTURE: the line says %r but the beat stages none of: %s" % (i, word, need))
            for word, why in waived:
                print("beat %2d picture waiver %r: %s   <- show the user" % (i, word, why))
            for x in warn:
                print("beat %2d picture warning: %s" % (i, x))
    for i, seg in enumerate(st.SEGMENTS):
        name, t0, t1, set_name = seg[:4]
        os.environ["SEG"] = str(i)
        S = st.build(i)
        msgs = []
        if set_name.replace("_night", "") not in setinfo.SETS and set_name not in setinfo.SETS:
            msgs.append("unknown set %r: build it (render/setlib) first" % set_name)
        for t, x, y, ov in S.collisions():
            msgs.append("bodies overlap: %s + %s at %.2fs (%.2f studs)" % (x, y, t, ov))
        import shot_check                     # camera + extras/creature checks (OLD_VIDEO_ISSUES.md 10-18)
        msgs += shot_check.check(S)
        cuts = sorted([c[0] for c in S.cuts] + [S.duration])
        for c0, c1 in zip(cuts, cuts[1:]):
            if c1 - c0 > 3.05:
                msgs.append("shot %.1f-%.1fs is %.1fs long (max 3 s)" % (c0, c1, c1 - c0))
        if i == 0:
            ok, what = _hook_action(S)
            if not ok:
                msgs.append("HOOK: nothing big happens in the first second (%s): stage this premise's own action "
                            "at w0 (a fall, crowd surge, crash, prop flying in, growing...)" % what)
        if msgs or a.all:                    # by default only beats with problems are printed (saves reading)
            print("beat %2d %-14s %5.2f-%5.2f %-16s %s" % (i, name, t0, t1, set_name, "ok" if not msgs else ""))
        for m in msgs:
            print("    - " + m)
        bad += len(msgs)
    import standard_check                   # moves and acts like santa_and_mom (the standard for every new video)
    msgs, notes = standard_check.check(d, st)
    for m in notes + msgs:
        print(m)
    bad += len(msgs)
    print("%d beats checked, %d problem(s)" % (len(st.SEGMENTS), bad))


def cmd_review(a):
    """Overview pictures of out.mp4 to look at, as few and as small as still readable: the whole video at 1 frame a
    second (one picture per minute), or with --beats 3,7 only those beats at 4 frames a second."""
    d = clip_dir(a.name)
    vid = os.path.join(d, "out.mp4")
    if not os.path.exists(vid):
        sys.exit("no out.mp4 yet: run preview first")
    rdir = os.path.join(d, "review")
    os.makedirs(rdir, exist_ok=True)
    for f in glob.glob(os.path.join(rdir, "*.jpg")):
        os.remove(f)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid],
                               capture_output=True, text=True).stdout or 0)
    parts = []
    if a.beats:
        st = _story(d)
        for b in [int(x) for x in a.beats.split(",")]:
            name, t0, t1 = st.SEGMENTS[b][:3]
            parts.append(("beat%02d_%s" % (b, name), t0, t1 - t0, 4, 8))
    else:
        t = 0.0
        while t < dur - 0.5:
            parts.append(("whole_%03d-%03ds" % (t, min(dur, t + 60)), t, min(60.0, dur - t), 1, 10))
            t += 60.0
    for label, t0, ln, fps, cols in parts:
        n = max(1, int(ln * fps))                  # whole frames only: a part-frame would add an empty row
        cols = min(cols, n)
        rows = math.ceil(n / cols)
        ln = n / fps
        out = os.path.join(rdir, label + ".jpg")
        vf = ("fps=%d,scale=150:-1,drawtext=text='%%{pts\\:hms}':x=4:y=4:fontsize=13:fontcolor=white:box=1:"
              "boxcolor=black@0.5,tile=%dx%d" % (fps, cols, rows))
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.2f" % t0, "-t", "%.2f" % ln, "-i", vid,
                            "-vf", vf, "-frames:v", "1", out], capture_output=True, text=True)
        if r.returncode:              # an ffmpeg without drawtext: same sheet without the time stamps
            vf = "fps=%d,scale=150:-1,tile=%dx%d" % (fps, cols, rows)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.2f" % t0, "-t", "%.2f" % ln, "-i", vid,
                            "-vf", vf, "-frames:v", "1", out], check=True)
        print("%s  (from %.1f s, %d frame(s) a second)" % (out, t0, fps))


def _render(a, extra):
    d = clip_dir(a.name)
    subprocess.run([sys.executable, os.path.join(B, "tools", "story_render.py"), d] + extra
                   + (["--anyway"] if getattr(a, "anyway", False) else []), check=True)


def cmd_demo(a):
    """The test video: copies examples/demo into bounce/clips/demo, then voice, check and a quick render."""
    import shutil
    d = clip_dir("demo")
    os.makedirs(os.path.join(d, "audio"), exist_ok=True)
    for f in ("script.txt", "plan.json"):
        shutil.copy(os.path.join(ROOT, "examples", "demo", f), os.path.join(d, f))
    if not os.path.exists(os.path.join(d, "story.py")):
        open(os.path.join(d, "story.py"), "w").write(STUB)
    a.name, a.target, a.redo = "demo", 15.0, False
    print("1/3 making the voice...")
    cmd_voice(a)
    print("2/3 checking the staging...")
    cmd_check(a)
    print("3/3 drawing the video (about 1-5 minutes)...")
    if a.final:
        _render(a, ["--res", "1080x1920", "--samples", "8", "--quality", "preview", "--jobs", a.jobs])
    else:
        _render(a, ["--res", "540x960", "--samples", "8", "--jobs", "4"] + (["--force"] if a.force else []))
    print()
    print("YOUR TEST VIDEO IS READY: " + os.path.join(d, "out.mp4"))


def cmd_cast():
    """Every character you can put in a video (assets/avatars_classic/<name>)."""
    base = os.path.join(ROOT, "assets", "avatars_classic")
    names = sorted(n for n in os.listdir(base) if os.path.exists(os.path.join(base, n, "avatar.json")))
    roles = {}
    for n in names:
        spec = os.path.join(ROOT, "avatars_classic", n + ".json")
        if os.path.exists(spec):
            roles[n] = json.load(open(spec, encoding="utf8")).get("role", "")
    print("%d characters (picture of all of them: assets/cast_lineup.jpg; after adding characters: python tools/cast_picture.py):" % len(names))
    for n in names:
        print("  %-12s %s" % (n, roles.get(n, "")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["new", "voice", "check", "preview", "final", "post", "dub", "cast", "demo",
                                       "review"])
    ap.add_argument("name", nargs="?")
    ap.add_argument("--script")
    ap.add_argument("--text")
    ap.add_argument("--target", type=float, default=89.0)
    ap.add_argument("--fit", action="store_true",
                    help="voice: with the tape voice, also speed it up (up to 1.25x, pitch kept) to reach --target")
    ap.add_argument("--jobs", default=None)
    ap.add_argument("--redo", action="store_true", help="voice: make a new voice even if one exists")
    ap.add_argument("--min-speed", type=float, default=None, help="voice: slowest speed (0.85 = slow, ominous)")
    ap.add_argument("--pause", type=float, default=None, help="voice: longest natural pause kept, seconds (default 0.22, or 1.2 with the tape voice)")
    ap.add_argument("--pauses", default=None, help='voice: extra silence after words, e.g. "11:0.5,18:0.4"')
    ap.add_argument("--final", action="store_true", help="demo: full quality 1080x1920")
    ap.add_argument("--all", action="store_true", help="check: also list the beats that are ok")
    ap.add_argument("--beats", default=None, help="review: only these beats, e.g. 3,7 (4 frames a second)")
    ap.add_argument("--force", action="store_true", help="preview/final: draw every segment again, even unchanged")
    ap.add_argument("--anyway", action="store_true", help="preview/final: draw even if the video is below the standard")
    ap.add_argument("--res", default="1080x1920", help="final: picture size (1080x1920 gets YouTube's 1080p)")
    ap.add_argument("--samples", default=None, help="final: render samples (default 8; 16 for clips from before 2026-12-15)")
    ap.add_argument("--light", default="preview", choices=["preview", "final"],
                    help="final: lighting. preview (default, 2026-12-14: half the time, near-identical look) or final "
                         "(ray tracing + finer shadows, about twice as slow)")
    a = ap.parse_args()
    if a.cmd == "cast":
        return cmd_cast()
    if a.jobs is None:
        sys.path.insert(0, ROOT)
        import settings
        a.jobs = str(settings.load().get("render_jobs", 3))
    if a.cmd == "demo":
        return cmd_demo(a)
    if not a.name:
        ap.error("give the video's name, e.g.  python make_video.py %s my_video" % a.cmd)
    if a.cmd == "new":
        cmd_new(a)
    elif a.cmd == "voice":
        cmd_voice(a)
    elif a.cmd == "check":
        cmd_check(a)
    elif a.cmd == "review":
        cmd_review(a)
    elif a.cmd == "preview":
        _render(a, ["--res", "540x960", "--samples", "8", "--jobs", "4"])
        subprocess.run([sys.executable, os.path.join(B, "tools", "frame_qc.py"), clip_dir(a.name)])
    elif a.cmd == "final":
        a.samples = a.samples or ("8" if new_standard(clip_dir(a.name)) else "16")
        _render(a, ["--res", a.res, "--samples", str(a.samples), "--quality", a.light, "--jobs", a.jobs]
                + (["--force"] if a.force else []))
    elif a.cmd == "dub":
        cmd_dub(a)
    elif a.cmd == "post":
        _render(a, ["--only-post"])


if __name__ == "__main__":
    main()
