"""Open silent gaps in the narration for sound clips that must not play over the voice.

    python bounce/tools/vo_gaps.py <clip_dir>

Reads plan.json "gaps": [{"before": "<word index in the whole script>", "seconds": 1.7}, ...] and rewrites
audio/vo.wav and timings.json with the silence inserted (run it right after `make_video.py voice`; it remembers what
it did in audio/.gaps_done so a second run does nothing). Put the clip in the beat as an sfx at the gap:
plan "sfx": [["meme/huss", "wN+0.1", 0.5]] where wN is the last word before the gap, or use seconds.
"""
import json
import os
import sys
import wave

import numpy as np

clip = sys.argv[1]
plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
gaps = sorted(plan.get("gaps", []), key=lambda g: g["before"])
done_p = os.path.join(clip, "audio", ".gaps_done")
tp = os.path.join(clip, "timings.json")
tm = json.load(open(tp))
if os.path.exists(done_p) and json.load(open(done_p)) == dict(gaps=gaps, words=len(tm["words"])):
    sys.exit("gaps already in place")
wp = os.path.join(clip, "audio", "vo.wav")
with wave.open(wp) as f:
    sr, ch, sw = f.getframerate(), f.getnchannels(), f.getsampwidth()
    x = np.frombuffer(f.readframes(f.getnframes()), np.int16)
parts, last, shift = [], 0, 0.0
times = [list(t) for t in tm["times"]]
for g in gaps:
    i = int(g["before"])
    cut = (times[i - 1][1] + times[i][0]) / 2 - shift if i > 0 else 0.0   # midway between the two words
    cut_s = int(round((cut) * sr)) * ch
    parts += [x[last:cut_s], np.zeros(int(g["seconds"] * sr) * ch, np.int16)]
    last = cut_s
    for k in range(i, len(times)):
        times[k] = [times[k][0] + g["seconds"], times[k][1] + g["seconds"]]
    shift += g["seconds"]          # later cuts are measured in the original audio
parts.append(x[last:])
y = np.concatenate(parts)
with wave.open(wp, "w") as f:
    f.setnchannels(ch); f.setsampwidth(sw); f.setframerate(sr)
    f.writeframes(y.astype(np.int16).tobytes())
tm["times"] = [[round(a, 3), round(b, 3)] for a, b in times]
tm["duration"] = round(tm["duration"] + sum(g["seconds"] for g in gaps), 3)
json.dump(tm, open(tp, "w"), indent=0)
json.dump(dict(gaps=gaps, words=len(tm["words"])), open(done_p, "w"))
print("inserted %d gap(s), new length %.2fs" % (len(gaps), tm["duration"]))
