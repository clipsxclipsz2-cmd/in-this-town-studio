"""Render a segmented story clip end to end.

    python bounce/tools/story_render.py <clip_dir> [--res 540x960] [--samples 12] [--quality preview|final]
                                        [--segs 0,3,5] [--only-post]

<clip_dir>/story.py defines SEGMENTS and build(index); timings.json holds word times; audio/vo.wav the voice.
Steps: each segment -> run.py (frames in <clip>/segs/<i>/frames) -> joined into <clip>/frames (absolute numbering)
-> word captions (1-2 words, just below the middle) -> sfx.json from the segments' "sfx" effects + impacts
-> audio mix (audio_tools/mix.py) -> <clip>/out.mp4.
"""
import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
sys.path.insert(0, HERE)
import post  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--res", default="540x960")
ap.add_argument("--samples", type=int, default=12)
ap.add_argument("--quality", default=None)
ap.add_argument("--segs", default=None)
ap.add_argument("--only-post", action="store_true")
ap.add_argument("--no-post", action="store_true", help="render the segments only (team render stage)")
ap.add_argument("--ambience", action="store_true", help="add per-set ambience beds (off by default: user 2026-11-18)")
ap.add_argument("--jobs", type=int, default=3, help="segments rendered at the same time")
ap.add_argument("--grade", default="vivid", help="colour grade preset from grade.py, or none")
ap.add_argument("--music-db", default="21", help="music bed level under the voice, dB")
ap.add_argument("--renderer", default=None, help="threejs (studio default, settings.json) or blender (legacy)")
args = ap.parse_args()
clip = os.path.abspath(args.clip)
if not args.renderer:
    sys.path.insert(0, ROOT)
    import settings as _s0
    args.renderer = _s0.load().get("renderer", "threejs")

spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
FPS = story.FPS
segs = list(range(len(story.SEGMENTS))) if not args.segs else [int(s) for s in args.segs.split(",")]

# ------------------------------------------------------------------ 1. render segments
if not args.only_post:
    from concurrent.futures import ThreadPoolExecutor

    TJS = os.path.join(ROOT, "tools", "threejs")

    def render_seg_threejs(i):
        """The studio's renderer: bake the motion, export the scene from Blender (no rendering), draw in three.js."""
        out = os.path.join(clip, "segs", str(i))
        env = dict(os.environ, SEG=str(i), STUDIO=ROOT)
        r = subprocess.run([sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--fps", str(FPS),
                            "--curves", "--out", out], env=env, capture_output=True, text=True)
        if "baked" not in r.stdout:
            print("segment %d bake FAILED" % i, r.stdout[-1500:], r.stderr[-1500:], flush=True)
            return False
        sys.path.insert(0, ROOT)
        import settings as _st
        sys.path[:0] = [os.path.join(B, "core")]
        import setinfo
        set_name = story.SEGMENTS[i][3]
        look = (setinfo.SETS.get(set_name) or setinfo.SETS.get(set_name.replace("_night", "")) or {}).get("look", "day")
        if set_name.endswith("_night"):
            look = "night"
        tag = "_%s_%d" % (os.path.basename(clip), i)
        work = os.path.join(TJS, "seg" + tag)
        r = subprocess.run([_st.blender_exe(), "-b", "--python", os.path.join(TJS, "export_gltf.py"), "--",
                            os.path.join(out, "bake.json"), work, "--res", "1080x1920"], env=env,
                           capture_output=True, text=True)
        if not os.path.exists(os.path.join(work, "scene.glb")):
            print("segment %d export FAILED" % i, r.stdout[-1500:], r.stderr[-1500:], flush=True)
            return False
        fdir_i = os.path.join(out, "frames")
        shutil.rmtree(fdir_i, ignore_errors=True)
        r = subprocess.run(["node", os.path.join(TJS, "capture.js"), tag, fdir_i, look], cwd=TJS,
                           capture_output=True, text=True)
        shutil.rmtree(work, ignore_errors=True)
        ok = bool(glob.glob(os.path.join(fdir_i, "*.png")))
        print("segment %d %s %s (three.js, %s) %s" % (i, story.SEGMENTS[i][0], "ok" if ok else "FAILED", look,
                                                     r.stdout.strip()), flush=True)
        if not ok:
            print(r.stdout[-1500:], r.stderr[-1500:], flush=True)
        return ok

    def render_seg(i):
        if args.renderer == "threejs":
            return render_seg_threejs(i)
        out = os.path.join(clip, "segs", str(i))
        cmd = [sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--fps", str(FPS),
               "--res", args.res, "--samples", str(args.samples), "--sheet-only", "--out", out]
        if args.quality:
            cmd += ["--quality", args.quality]
        env = dict(os.environ, SEG=str(i))
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        ok = "done ->" in r.stdout
        print("segment %d %s %s" % (i, story.SEGMENTS[i][0], "ok" if ok else "FAILED"), flush=True)
        if not ok:
            print(r.stdout[-2000:], r.stderr[-2000:], flush=True)
        return ok

    with ThreadPoolExecutor(max(1, args.jobs)) as ex:
        results = list(ex.map(render_seg, segs))
    if not all(results):
        sys.exit(1)
    if args.no_post:                    # studio team: the render stage stops here, the mix stage does the rest
        print("rendered (no post):", clip)
        sys.exit(0)

# ------------------------------------------------------------------ 2. join frames
fdir = os.path.join(clip, "frames")
os.makedirs(fdir, exist_ok=True)
for f in glob.glob(os.path.join(fdir, "*.png")):
    os.remove(f)
import foley  # noqa: E402
sfx, pairs, amb = [], [], []
prev_set = None
for i, (name, t0, t1, set_name, fn) in enumerate(story.SEGMENTS):
    f0, f1 = story.frames_of(t0, t1)
    src = sorted(glob.glob(os.path.join(clip, "segs", str(i), "frames", "*.png")))
    if len(src) != f1 - f0:
        print("segment %d has %d frames, expected %d" % (i, len(src), f1 - f0))
    for k, s in enumerate(src[: f1 - f0]):
        pairs.append((s, os.path.join(fdir, "%04d.png" % (f0 + k + 1))))
    bake = json.load(open(os.path.join(clip, "segs", str(i), "bake.json")))
    base = f0 / FPS
    fx, bed = foley.segment(bake, base, set_name, prev_set)
    sfx += fx
    if bed and args.ambience:          # ambience beds read as hiss/noise to the user: off unless asked for
        amb.append(bed)
    prev_set = set_name
    for e in bake.get("effects", []):
        if e["kind"] == "sfx":
            sfx.append([round(base + e["t"], 3), e["name"], e.get("gain", 1.0), e.get("dur")])
if args.grade != "none":
    import grade
    grade.grade_files(pairs, args.grade)
else:
    for s, d in pairs:
        shutil.copyfile(s, d)
sfx.sort(key=lambda e: e[0])
json.dump(sfx, open(os.path.join(clip, "sfx.json"), "w"))
json.dump(amb, open(os.path.join(clip, "amb.json"), "w"))

# ------------------------------------------------------------------ 3. word captions (one word at a time, lowercase)
tm = json.load(open(os.path.join(clip, "timings.json")))
words, times = tm["words"], tm["times"]
cp = os.path.join(clip, "captions.json")       # a dub (tools/dub.py): staging keeps the source words, captions
if os.path.exists(cp):                         # show the spoken language
    c = json.load(open(cp, encoding="utf8"))
    words, times = c["words"], c["times"]
sys.path.insert(0, ROOT)
import settings as _settings  # noqa: E402
CAP_STYLE = _settings.load().get("captions", "bold")
_plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8")) if os.path.exists(
    os.path.join(clip, "plan.json")) else {}
STOP = set("""a an the and or but so if in on at to of for with from by as is are was were be been it its this that
these those i me my we our you your he him his she her they them their there here then than when what who how why
every each time all any some one two three just very really too not no yes do does did had has have can could would
should will into out up down over about after before again only also every everyone everybody town world""".split())
_meta_p = os.path.join(clip, "meta.json")
_meta = json.load(open(_meta_p, encoding="utf8")) if os.path.exists(_meta_p) else {}
keys = {k.lower() for k in (_plan.get("keywords") or _meta.get("keywords") or [])}
if not keys and words:                          # auto: the rule's own words (first sentence), like the reference
    first = []
    for w in words:
        first.append(w)
        if w.rstrip('"').endswith((".", "!", "?")):
            break
    keys = {w.strip('".,!?;:').lower() for w in first if len(w.strip('".,!?;:')) >= 4
            and w.strip('".,!?;:').lower() not in STOP}
caps = []
for k, w in enumerate(words):
    t0 = times[k][0]
    t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
    text = w.strip('".,!?;:¿¡')
    if not text:
        continue
    if CAP_STYLE == "classic":
        caps.append([t0, t1, text.lower(), "word"])
    else:
        caps.append([t0, t1, text.upper(), "bold_key" if text.lower() in keys else "bold"])
data = dict(fps=FPS, captions=caps, effects=[])
post.captions(fdir, data)

# ------------------------------------------------------------------ 4. audio + encode
subprocess.run([sys.executable, os.path.join(ROOT, "audio_tools", "mix.py"), "%.3f" % tm["duration"]], cwd=clip,
               check=True, env=dict(os.environ, MUSIC_DB=args.music_db))
post.sheet(fdir, clip, FPS, per=FPS * 3, cols=8, w=120)
silent = os.path.join(clip, "silent.mp4")
post.encode(fdir, silent, FPS)
out = os.path.join(clip, "out.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", os.path.join(clip, "audio", "final_audio.wav"),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
print("done ->", out)
