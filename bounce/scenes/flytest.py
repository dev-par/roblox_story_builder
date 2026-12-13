"""Aerial check: SET=<name> python bounce/run.py bounce/scenes/flytest.py --fps 24 --sheet-only --out <dir>
Two high cameras, 4 frames each: (0,40,25) looking at (0,-20,0), then (30,30,18) looking at the origin.
Override with CAMS="x,y,z,tx,ty,tz;..." (camera position then look-at point)."""
import math, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa

def build():
    name = os.environ.get("SET", "fly_forest")
    cams = [(0, 40, 25, 0, -20, 0), (30, 30, 18, 0, 0, 0)]
    if os.environ.get("CAMS"):
        cams = [tuple(float(v) for v in c.split(",")) for c in os.environ["CAMS"].split(";")]
    S = anim.Scene("flytest_" + name, duration=len(cams) * 4 / 24, set_name=name)
    if os.environ.get("LOOK"):
        import json
        lk = os.environ["LOOK"]
        S.look = json.loads(lk) if lk.startswith("{") else lk
    for i, (x, y, z, tx, ty, tz) in enumerate(cams):
        dx, dy, dz = x - tx, y - ty, z - tz
        d = math.sqrt(dx * dx + dy * dy + dz * dz)
        el = math.degrees(math.asin(dz / d))
        az = math.degrees(math.atan2(-dx, dy))
        S.cut(i * 4 / 24, tx=tx, ty=ty, tz=tz, dist=d, az=az, el=el, fov=50)
    return S
