"""The standard for every new video, whatever its mood or pace (user, 2026-12-15): smooth movement with bending elbows and
knees, and characters with their own expressions that blink and talk. It says nothing about HOW MUCH anyone moves: a calm or
still video passes as it is.

    problems, notes = check(clip_dir)            python bounce/tools/standard_check.py bounce/clips/<name>

make_video.py check prints these with the other problems, and story_render.py will not draw a whole video while there are any
(--anyway draws it regardless: only when the user asks). What it wants:
- FLUID    the smooth animation is on (story.py from make_video.py new, or plan_story.FPS, plan_story.MOTION = 30, "fluid")
- FACES    every character in "cast" has their own expressions, with blink and half-open-mouth pictures (tools/draw_face.py
           draws them all together)
A character whose face is never seen (helmet, robot, mask): plan top level "no_faces": {"<avatar>": "wears a helmet"}; it is
printed for the user. Clips from before the standard (OLD) are only checked if their plan says "motion": "fluid".
"""
import glob
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OLD = set("angry_words demo dream_monster fourth_wall fw_feeds golden_glove huss_pigeon hussing_games meow monster_game "
          "monster_game_part2 not_in_this_town powers_full powers_open powers_part2 skip_a_cat three_knocks three_knocks_v2 "
          "throwing_food".split())


def _story(d):
    spec = importlib.util.spec_from_file_location("std_" + os.path.basename(d), os.path.join(d, "story.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def check(d, st=None):
    d = os.path.abspath(d)
    pp = os.path.join(d, "plan.json")
    if not os.path.exists(pp) or glob.glob(os.path.join(d, "beats_*.json")):      # no plan, or a translated copy
        return [], []
    plan = json.load(open(pp, encoding="utf8"))
    if os.path.basename(d) in OLD and plan.get("motion") != "fluid":
        return [], []
    if st is None:
        _story(d)                                        # sets plan_story.MOTION
    import plan_story
    src = open(os.path.join(d, "story.py"), encoding="utf8").read()
    default = plan_story.MOTION if "MOTION" in src else None
    bad, notes = [], []
    if plan.get("motion", default) != "fluid":
        bad.append('FLUID: the smooth animation is off. story.py needs: plan_story.FPS, plan_story.MOTION = 30, "fluid"')
    excused = plan.get("no_faces", {})
    for av in sorted({v.get("avatar") if isinstance(v, dict) else v for v in plan.get("cast", {}).values()} - {None}):
        fd = os.path.join(ROOT, "assets", "avatars_classic", av, "faces")
        if glob.glob(os.path.join(fd, "*~shut.png")) and glob.glob(os.path.join(fd, "*~small.png")):
            continue
        if av in excused:
            notes.append("no faces waiver %r: %s   <- show the user" % (av, excused[av]))
        else:
            bad.append("FACES: %s has no expressions of their own that blink and talk. Draw a set (on a COPY if an older video uses them): "
                       "tools/draw_face.py <name> <look options>, see CHARACTERS.md" % av)
    return bad, notes


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    b_, n_ = check(sys.argv[1])
    print("\n".join(n_ + b_ + ["%d problem(s) against the standard" % len(b_)]))
    sys.exit(bool(b_))
