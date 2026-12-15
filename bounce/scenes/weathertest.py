"""Weather check (snow, rain, leaves) on game_square, a medium and a wide camera each, 4 frames per variant:
    LOOK=twilight python bounce/run.py bounce/scenes/weathertest.py --fps 24 --blur 0.5 --samples 12 --out <dir> --frames 3-3
Render frame 3, 7, 11, ... 23 (the 3rd of each 4: a one-frame cut is motion-blurred otherwise).
Order: snow medium, snow wide, rain medium, rain wide, leaves medium, leaves wide.  KINDS=snow,rain,leaves, ARGS='{"n":900}' (json,
merged into every effect) tune it.  The area is centred on the stage at (0, -15)."""
import json, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim  # noqa

FR = 4 / 24


def build():
    kinds = os.environ.get("KINDS", "snow,rain,leaves").split(",")
    extra = json.loads(os.environ.get("ARGS", "{}"))
    S = anim.Scene("weathertest", duration=len(kinds) * 2 * FR, set_name="game_square")
    if os.environ.get("LOOK"):
        S.look = os.environ["LOOK"]
    for nm, av, x in (("kid", "red", -1.2), ("mia", "mia", 1.4)):
        a = S.actor(nm, avatar=av, x=x, y=-16.5, yaw=0)
        a.ch["root.z"].default = 1.5
    cams = (dict(tx=0, ty=-16.5, tz=4.5, dist=12, az=0, el=4, fov=50),
            dict(tx=0, ty=-8, tz=8, dist=42, az=15, el=8, fov=50))
    i = 0
    for k in kinds:
        for cam in cams:
            t = i * FR
            S.cut(t, **cam)
            S.effect(t, k, pos=(0, -13, 0), dur=FR, **extra)
            i += 1
    return S
