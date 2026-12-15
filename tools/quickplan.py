"""Turn a compact story spec into plan.json with safe, front-facing cameras (three.js friendly).

    from quickplan import beat, build
    build("clip_name", cast={...}, beats=[beat("line.", "set", {"kid": (0, 0.5, 0)}, main="kid", do=[...]), ...])

Every beat gets a medium shot on `main` from the front, plus a close-up halfway through long lines, so no wide angled
camera lands inside a building (the empty-frame bug). Actions are plan_story verbs, e.g. ("kid", "face", "sad", 0).
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def beat(text, set_name, place, main, do=(), life=(1, 0), sfx=None, shots=None, **extra):
    acts = []
    for d in do:
        who, verb, arg, at = d                     # (who, verb, arg or None, at)
        a = {"who": who, "do": verb, "at": at}
        if verb == "face":
            a["face"] = arg
        elif verb in ("run", "walk"):
            a["to"] = list(arg)
        elif verb == "pose":
            a["pose"] = arg
        elif verb == "look":
            a["turn"] = arg
        elif verb == "help_up":
            a["target"] = arg
        elif verb == "point":
            a["xy"] = list(arg)
        elif verb == "sit":
            a["on"] = arg
        acts.append(a)
    n = len(text.split())
    b = dict(text=text, set=set_name, place={k: list(v) for k, v in place.items()}, do=acts, life=list(life))
    if shots is None:
        follow = any(a["do"] in ("run", "walk") and a["who"] == main for a in acts)
        shots = [{"on": main, "size": "medium", "height": "chest", "az": 0, "at": 0, "follow": follow}]
        if n >= 7:
            shots.append({"on": main, "size": "close", "height": "chest", "az": 12, "at": "w%d" % (n // 2)})
    b["shots"] = shots
    if sfx:
        b["sfx"] = sfx
    b.update(extra)
    return b


def build(name, cast, beats, speedup=1.04, gaps=None):
    d = os.path.join(ROOT, "bounce", "clips", name)
    text = " ".join(b["text"] for b in beats)
    if not os.path.exists(os.path.join(d, "story.py")):
        subprocess.run([sys.executable, os.path.join(ROOT, "make_video.py"), "new", name, "--text", text], cwd=ROOT,
                       check=True, capture_output=True)
    open(os.path.join(d, "script.txt"), "w", encoding="utf8").write(text)
    plan = dict(voice_speedup=speedup, cast=cast, beats=beats)
    if gaps:
        words = text.split()
        plan["gaps"] = [{"before": next(i for i in range(1, len(words)) if words[i - 1] == after), "seconds": s}
                        for after, s in gaps]
    json.dump(plan, open(os.path.join(d, "plan.json"), "w", encoding="utf8"), indent=1)
    print(name, len(text.split()), "words,", len(beats), "beats")
    return d
