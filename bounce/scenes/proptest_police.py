"""Police car check (flashing roof lights): python bounce/run.py bounce/scenes/proptest_police.py --fps 24 --sheet-only
--> 6 frames at night: the red and blue lights swap every 3 frames. SET=city_center for the street."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa


def build():
    S = anim.Scene("proptest_police", duration=6 / 24, set_name=os.environ.get("SET", "baseplate"))
    S.look = "city_night"
    y = 0.0 if os.environ.get("SET") != "city_center" else 3.6
    S.props.append(dict(kind="lib", prop="police_car", name="cop", pos=(0, y, 0), yaw=-20, size=(9.0, 4.4, 3.6)))
    for i, az in enumerate((0, 0, 0, 0, 40, 40)):
        C.shot(S, i / 24, dict(pos=(0, y, 0), size=(14.0, 7.0, 4.5)), size="medium", height=3.0, az=az, move="hold")
    return S
