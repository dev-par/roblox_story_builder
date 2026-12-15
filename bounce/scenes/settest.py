"""Set check: SET=<name> python bounce/run.py bounce/scenes/settest.py --fps 24 ... -> 6 angles, 4 frames each.
AT=x,y,yaw moves the test pair (WHO=<avatar> picks the first one), CROWD=0 drops the walkers, ANGLES picks angles.
Render the 3rd frame of each (--frames 3-3, 7-7, ... 23-23): a one-frame cut between angles comes out motion-blurred."""
import json, math, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C, crowd  # noqa

def build():
    name = os.environ.get("SET", "school_hall")
    S = anim.Scene("settest_" + name, duration=6 / 24, set_name=name)
    if os.environ.get("LOOK"):                 # LOOK=dusk|night|day: test a set under another look
        lk = os.environ["LOOK"]
        S.look = json.loads(lk) if lk.startswith("{") else lk
    ax, ay, ayaw = (float(v) for v in os.environ.get("AT", "0,0,0").split(","))   # AT=x,y,yaw: where the pair stands
    hd = math.radians(ayaw)
    leo = S.actor("leo", avatar=os.environ.get("WHO", "red"), x=ax, y=ay, yaw=ayaw)
    mia = S.actor("mia", avatar="mia", x=ax + 2.5 * math.cos(hd), y=ay + 2.5 * math.sin(hd), yaw=ayaw - 30)
    if os.environ.get("CROWD", "1") != "0":    # CROWD=0: no walkers (small rooms)
        crowd.walkers(S, 0.0, 1.5, n=5, seed=3)
        crowd.groups(S, 0.0, 1.5, n=3, seed=4)
    angles = (("wide", "chest", 0), ("medium", "chest", 30), ("medium", "chest", 180),
              ("wide", "high", 60), ("close", "chest", -40), ("wide", "ground", 120))
    if os.environ.get("ANGLES"):               # ANGLES="wide,high,0;medium,chest,90" to test other angles
        angles = [(a.split(",")[0], a.split(",")[1], float(a.split(",")[2])) for a in os.environ["ANGLES"].split(";")]
    S.duration = len(angles) * 4 / 24
    for i, (size, h, az) in enumerate(angles):
        size = float(size) if size.replace(".", "").isdigit() else size      # "0.2,high,0" = the pair fills 0.2 of the frame
        C.shot(S, i * 4 / 24, [leo, mia], size=size, height=h, az=az, move="hold")
    return S
