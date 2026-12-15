"""Character check: AVATAR=<name> [SET=snow_village] python bounce/run.py bounce/scenes/charcheck.py --sheet-only
-> one still per angle (front close, 3/4, side, back, full body) to check a new character."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C  # noqa

def build():
    av = os.environ.get("AVATAR", "greenhat")
    S = anim.Scene("charcheck_" + av, duration=5 / 24, set_name=os.environ.get("SET", "snow_village"))
    kid = S.actor("kid", avatar=av, x=0.0, y=0.0, yaw=0)
    for i, (size, h, az) in enumerate((("close", "chest", 0), ("medium", "chest", 35), ("close", "chest", 90),
                                       ("close", "high", 150), ("wide", "chest", -20))):
        C.shot(S, i / 24, kid, size=size, height=h, az=az, move="hold")
    return S
