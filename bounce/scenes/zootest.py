"""Zoo check: python bounce/run.py bounce/scenes/zootest.py --fps 24 --sheet-only -> each animal held 4 frames.
AZ=70 env var shows the side view; ONLY=frog,dragon limits the list."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa

# style, scale, (centre z, box size w,d,h)
ZOO = [("frog", 1, 1.4, (4.6, 4.0, 4.4)), ("frog:cool", 1, 1.4, (4.6, 4.0, 4.4)),
       ("gorilla", 1, 3.5, (7.5, 4.0, 7.2)), ("fox", 1, 1.8, (3.5, 5.0, 3.8)), ("lion", 1, 2.5, (4.5, 5.5, 5.4)),
       ("penguin", 1, 1.6, (3.0, 2.4, 3.2)), ("polar_bear", 1, 2.5, (4.0, 6.0, 5.2)),
       ("polar_bear:sleep", 1, 1.0, (6.0, 6.0, 4.2)), ("trex", 1, 5.0, (6.0, 12.0, 10.6)),
       ("dragon", 1, 5.0, (12.0, 22.0, 11.0)), ("dragon:bow", 1, 5.0, (12.0, 22.0, 11.0)),
       ("dragon:fly", 1, 6.0, (20.0, 22.0, 13.0)), ("shadow_beast", 1, 10.0, (26.0, 10.0, 22.0))]


def build():
    only = os.environ.get("ONLY")
    zoo = [z for z in ZOO if not only or z[0] in only.split(",")]
    az = float(os.environ.get("AZ", 20))
    S = anim.Scene("zootest", duration=4 * len(zoo) / 24, set_name=os.environ.get("SET", "baseplate"))
    for i, (style, sc, cz, size) in enumerate(zoo):
        x, y = float(os.environ.get("X0", 0)) + i * 60.0, float(os.environ.get("Y", 0))
        keys = [(t / 12.0, x, y, 0.0, 0.0, 0.0) for t in range(int(S.duration * 12) + 2)]
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=0.0, scale=sc, path=keys, style=style))
        C.shot(S, 4 * i / 24, dict(pos=(x, y, cz), size=tuple(v * float(os.environ.get("K", 1.0)) for v in size)), os.environ.get("SZ", "wide"), "chest", az, move="hold")
    return S
