"""Prop check for the stage, fridge and paper-list props: SET=game_square python bounce/run.py bounce/scenes/proptest_monster.py --fps 24
--sheet-only -> the rules stone, a paper_list with 11 lines, an open fridge with a kid inside (one still each)."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa

LIST = ("EVERY GAME IT PLAYED:\nHIDE & SEEK - 4 SEC\nSPELLING BEE - BACKWARDS\nROCK PAPER SCISSORS - ALL 3\n"
        "CHESS - 6 MOVES\nRACE - 1 INCH\n\nRULES:\n1. THE KID PICKS THE GAME\n2. IT ALWAYS PLAYS FAIR\n"
        "3. IF IT LOSES, IT LEAVES")


def build():
    S = anim.Scene("proptest_monster", duration=3 / 24, set_name=os.environ.get("SET", "game_square"))
    S.props.append(dict(kind="lib", prop="paper_list", name="list", pos=(20, 20, 0.5), yaw=0, scale=1.0,
                        size=(5.2, 0.1, 7.6), text=LIST))
    S.props.append(dict(kind="lib", prop="fridge_open", name="fridge", pos=(-20, 20, 0), yaw=0, scale=1.0,
                        size=(4.4, 3.4, 7.4)))
    S.actor("kid", avatar="ben", x=-20, y=20.0, yaw=0)
    C.shot(S, 0 / 24, dict(pos=(-16, 2.0, 0.5), size=(10.0, 2.0, 7.5)), size="medium", height=4.5, az=0, move="hold")
    C.shot(S, 1 / 24, dict(pos=(20, 20, 0.5), size=(5.2, 0.5, 7.6)), size="medium", height=4.5, az=0, move="hold")
    C.shot(S, 2 / 24, dict(pos=(-19, 20, 0), size=(9.0, 4.0, 7.4)), size="medium", height=4.0, az=20, move="hold")
    return S
