"""Mirror props check: python bounce/run.py bounce/scenes/mirrortest.py --fps 24 --sheet-only
Env: SET (default game_square), LOOK (day|twilight|...), GLASS (mirror_glass | mirror_glass_see), MON=1 puts a grinner
3 studs behind the glass. Each view holds 4 frames (render the 3rd: --frames 3-3 ...)."""
import json, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C, propinfo  # noqa

GLASS = os.environ.get("GLASS", "mirror_glass")
VIEWS = [("front", 0), ("back", 155), ("side", 60), ("side", 70), ("side", 70), ("front", 0), ("close", 20)]


def build():
    S = anim.Scene("mirrortest", duration=1, set_name=os.environ.get("SET", "game_square"))
    if os.environ.get("LOOK"):
        S.look = json.loads(os.environ["LOOK"]) if os.environ["LOOK"].startswith("{") else os.environ["LOOK"]
    pitch = [0, 0, 0, 15, -15, 0, 0]
    ts = [i * 4 / 24 for i in range(7)]
    S.props.append(dict(kind="lib", prop="mirror_stand", name="mirror_stand", pos=(0, 0, 0), yaw=0, size=propinfo.size("mirror_stand")))
    keys = [(0, 0, 0, 0, 5.0, 0)] + [(t, 0, 0, 0, 5.0, p) for t, p in zip(ts, pitch)] + [(2, 0, 0, 0, 5.0, 0)]
    keys = sorted({k[0]: k for k in keys}.values())
    S.props.append(dict(kind="lib", prop=GLASS, name=GLASS, pos=(0, 0, 5.0), yaw=0, size=propinfo.size(GLASS), path=keys))
    S.props.append(dict(kind="lib", prop="nail", name="nail", pos=(2.6, 0.5, 0.3), yaw=0, size=propinfo.size("nail")))
    S.props.append(dict(kind="lib", prop="hammer", name="hammer", pos=(5, 2, 0), yaw=0, size=propinfo.size("hammer")))
    S.props.append(dict(kind="lib", prop="cloth_sheet", name="cloth_sheet", pos=(-7, 1, 3), yaw=0, size=propinfo.size("cloth_sheet")))
    S.props.append(dict(kind="lib", prop="tear", name="tear", pos=(-6, 0, 0), yaw=0, size=propinfo.size("tear")))
    if os.environ.get("MON"):
        S.props.append(dict(kind="turkey", pos=(0, -3.2, 0), yaw=0, scale=0.6, style="grinner", rig={},
                            path=[(t / 2.0, 0, -3.2, 0, 0, 0) for t in range(6)]))
    S.duration = len(VIEWS) * 4 / 24
    box = dict(pos=(0, 0, 0), size=(6.0, 2.4, 9.9))
    for i, (nm, az) in enumerate(VIEWS):
        if nm == "close":
            C.shot(S, ts[i], dict(pos=(0, 0, 4), size=(3, 1, 3)), size="medium", height="chest", az=az, move="hold")
        else:
            C.shot(S, ts[i], box, size="medium", height="chest", az=az, move="hold")
    return S
