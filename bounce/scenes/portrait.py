"""A portrait still for pictures inside a video (a school photo, a hero poster, a WANTED poster, a face on the news):
    WHO=red FACE=happy BG=#3b6fd8 python bounce/run.py bounce/scenes/portrait.py --fps 24 --res 600x750
-> bounce/out/portrait_<WHO>/frames/0003.png: the character chest-up from the front, in front of a plain coloured
backdrop. Use the png as a prop "image" (proplib SCREENS: tv_screen, billboard, picture). POSE=flex_r / hips /
point / ... and SIZE=medium (more of the body; the default is head and shoulders) are optional. Render with --res in the shape of where it goes
(600x750 for a poster or photo, 960x540 for a TV or billboard)."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C, act as A  # noqa


def build():
    who = os.environ.get("WHO", "red")
    S = anim.Scene("portrait_" + who, duration=4 / 24, set_name="baseplate")
    S.look = os.environ.get("LOOK", "day")
    a = S.actor(who, avatar=who, x=0, y=0, yaw=0)
    A.pose(a, 0, os.environ.get("POSE", "neutral"), face=os.environ.get("FACE", "happy"))
    S.props.append(dict(kind="box", pos=(0, -4.0, 0), size=(60, 0.5, 40), color=os.environ.get("BG", "#3b6fd8"), yaw=0))
    if os.environ.get("SIZE"):                   # SIZE=medium/wide: more of the body
        C.shot(S, 0, a, size=os.environ["SIZE"], height="chest", az=0, move="hold")
    else:                                        # default: head and shoulders, like a school photo
        C.shot(S, 0, dict(pos=(0, 0, 1.3), size=(3.6, 2.0, 3.0)), size="medium", height=4.0, az=0, move="hold")
    return S
