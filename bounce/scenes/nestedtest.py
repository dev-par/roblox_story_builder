"""Aerial tests for nested_stage: custom camera positions. VIEWS="h,el,az,fov;..." (h studs above target at AT, el deg
(90 = straight down), az, fov) or the default list. Position view: P="x,y,z>tx,ty,tz,fov;..." explicit cameras."""
import json, math, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa

def build():
    name = os.environ.get("SET", "nested_stage")
    S = anim.Scene("nestedtest_" + name, duration=1, set_name=name)
    if os.environ.get("LOOK"):
        lk = os.environ["LOOK"]
        S.look = json.loads(lk) if lk.startswith("{") else lk
    ax, ay, ayaw = (float(v) for v in os.environ.get("AT", "0,0,0").split(","))
    hd = math.radians(ayaw)
    a1 = S.actor("leo", avatar=os.environ.get("WHO", "red"), x=ax, y=ay, yaw=ayaw)
    a2 = S.actor("mia", avatar="mia", x=ax + 2.5 * math.cos(hd), y=ay + 2.5 * math.sin(hd), yaw=ayaw - 30)
    if os.environ.get("SOLO"):
        S.actors.remove(a2)
    for a in (a1, a2):                              # AZ=<studs>: raise the pair (stairs, void floor)
        a.ch["root.z"].default = float(os.environ.get("AZ", 0))
    shots = []
    if os.environ.get("P"):                       # explicit camera: "x,y,z>tx,ty,tz,fov;..."
        for item in os.environ["P"].split(";"):
            a, b = item.split(">")
            x, y, z = (float(v) for v in a.split(","))
            tx, ty, tz, fov = (float(v) for v in b.split(","))
            dx, dy, dz = x - tx, y - ty, z - tz
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            el = math.degrees(math.asin(dz / dist))
            az = math.degrees(math.atan2(-dx, dy))
            shots.append(dict(tx=tx, ty=ty, tz=tz, dist=dist, az=az, el=el, fov=fov))
    else:
        views = os.environ.get("VIEWS", "140,89,0,65;350,89,0,65;800,89,0,65;1800,89,0,65;4000,89,0,65;1800,72,0,65")
        for item in views.split(";"):
            h, el, az, fov = (float(v) for v in item.split(","))
            shots.append(dict(tx=0, ty=0, tz=0, dist=h / math.sin(math.radians(el)), az=az, el=el, fov=fov))
    S.duration = len(shots) * 4 / 24
    for i, v in enumerate(shots):
        S.cut(i * 4 / 24, roll=0.0, sx=0.0, sy=0.0, **v)
    return S
