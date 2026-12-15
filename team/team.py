"""The studio team: hands each episode from stage to stage through queue folders.

    py team/team.py status                         what is in every queue
    py team/team.py request "optional idea"        ask the writer for a new episode (team/queue/write/)
    py team/team.py handoff <slug> <stage>         move an episode on: stage | render | mix | upload (checks it first)
    py team/team.py render [--profile preview]     render worker: renders every episode in team/queue/render
    py team/team.py mix                            mix worker: captions + f4b music + Adam voice -> out.mp4
    py team/team.py upload [--dry-run]             upload worker: posts ONLY episodes the owner approved
    py team/team.py approve <slug> [--privacy public|unlisted|private]   the owner's ok to post (default public)
    py team/team.py run [--profile preview] [--watch]   render -> mix -> upload until the queues are empty
    py team/team.py retry <slug>                   put a failed episode back where it failed

Who does what
    writer   (Claude, .claude/agents/town-writer.md)  idea -> scripts/<slug>.md, clip folder, meta.json -> handoff stage
    stager   (Claude, .claude/agents/town-stager.md)  plan.json, voice_speedup, Adam voice, check = 0 -> handoff render
    render   (this script)  Blender frames for each segment, in a render queue with N slots
    mix      (this script)  join frames, grade, captions, sound effects, f4b music under the Adam voice, encode
    upload   (this script)  posts through make_video.py upload, never without `approve`

A ticket is team/queue/<stage>/<slug>.json. Settings live in settings.json under "team".
"""
import argparse
import datetime
import glob
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
Q = os.path.join(HERE, "queue")
LOGS = os.path.join(HERE, "logs")
CLIPS = os.path.join(ROOT, "bounce", "clips")
STAGES = ["write", "stage", "render", "mix", "upload", "done", "failed"]
PY = sys.executable
sys.path.insert(0, ROOT)
import settings as _settings  # noqa: E402

DEFAULTS = dict(render_slots=3, render_at_once=1, renderer="threejs", segment_jobs=None, render_profile="final",
                watch_seconds=60)
PROFILES = {
    "final": ["--res", "1080x1920", "--samples", "24", "--quality", "final"],
    "preview": ["--res", "540x960", "--samples", "8"],
}


def cfg():
    s = _settings.load()
    c = dict(DEFAULTS, **(s.get("team") or {}))
    c["render_at_once"] = max(1, min(int(c["render_at_once"]), int(c["render_slots"])))
    c["segment_jobs"] = str(c["segment_jobs"] or s.get("render_jobs", 3))
    c["music"] = s.get("music") or ""
    return c


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def path(stage, slug):
    return os.path.join(Q, stage, slug + ".json")


def find(slug):
    for st in STAGES:
        for p in (path(st, slug), os.path.join(Q, st, "_active", slug + ".json")):
            if os.path.exists(p):
                return st, p
    return None, None


def load(p):
    return json.load(open(p, encoding="utf8"))


def save(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    json.dump(t, open(tmp, "w", encoding="utf8"), indent=2)
    os.replace(tmp, p)


def move(t, src, stage, note=""):
    t["stage"] = stage
    t.setdefault("history", []).append(dict(stage=stage, at=now(), note=note))
    dst = path(stage, t["slug"])
    save(dst, t)
    if os.path.abspath(src) != os.path.abspath(dst) and os.path.exists(src):
        os.remove(src)
    print("  %-28s -> %s %s" % (t["slug"], stage, ("(" + note + ")") if note else ""), flush=True)
    return dst


def claim(stage):
    """Take the oldest ticket in a queue (moved into _active so two workers never take the same one)."""
    act = os.path.join(Q, stage, "_active")
    os.makedirs(act, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(Q, stage, "*.json")), key=os.path.getmtime):
        dst = os.path.join(act, os.path.basename(p))
        try:
            os.replace(p, dst)
        except OSError:
            continue
        return load(dst), dst
    return None, None


# ------------------------------------------------------------------ checks before a stage may start
def ready_for(stage, slug):
    d = os.path.join(CLIPS, slug)
    need = []
    if stage in ("stage", "render", "mix", "upload"):
        need += [os.path.join(d, f) for f in ("script.txt", "meta.json", "plan.json")]
    if stage in ("render", "mix", "upload"):
        need += [os.path.join(d, "audio", "vo.wav"), os.path.join(d, "timings.json")]
    if stage in ("mix",):
        need += [os.path.join(d, "segs")]
    if stage == "upload":
        need += [os.path.join(d, "out.mp4")]
    problems = ["missing " + os.path.relpath(p, ROOT) for p in need if not os.path.exists(p)]
    if stage == "render" and os.path.exists(os.path.join(d, "plan.json")):
        plan = load(os.path.join(d, "plan.json"))
        if "voice_speedup" not in plan:
            problems.append('plan.json has no "voice_speedup": Adam is sped up per story (calm 1.04, normal 1.06, '
                            'fast 1.08-1.12); set it and redo the voice')
    if stage == "mix":
        m = cfg()["music"]
        mp = m if os.path.isabs(m) else os.path.join(ROOT, m)
        if not m or not os.path.exists(mp):
            problems.append('settings.json "music" must point at assets/music/f4b.mp3 (it goes under every video)')
    return problems


def cmd_handoff(a):
    st, p = find(a.slug)
    t = load(p) if p else dict(slug=a.slug, created=now(), history=[])
    probs = ready_for(a.stage, a.slug)
    if a.stage == "render":                        # the staging check must be clean before frames are drawn
        r = subprocess.run([PY, os.path.join(ROOT, "make_video.py"), "check", a.slug], cwd=ROOT,
                           capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or ["?"])[-1]
        if not last.startswith("0 problem"):
            probs.append("make_video.py check: " + last)
    if probs:
        print("not ready for %s:" % a.stage)
        for x in probs:
            print("  - " + x)
        sys.exit(1)
    move(t, p or path(a.stage, a.slug), a.stage, a.note or "handoff")


def cmd_request(a):
    slug = "request_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    save(path("write", slug), dict(slug=slug, idea=a.idea or "", created=now(), stage="write",
                                   history=[dict(stage="write", at=now(), note="requested")]))
    print("writer request:", path("write", slug))


def cmd_status(a):
    c = cfg()
    print("render: %d slots, %d at a time, renderer %s, profile %s" % (c["render_slots"], c["render_at_once"],
                                                                         c["renderer"], c["render_profile"]))
    for st in STAGES:
        items = [(os.path.basename(p)[:-5], "") for p in sorted(glob.glob(os.path.join(Q, st, "*.json")))]
        items += [(os.path.basename(p)[:-5], " (working)") for p in glob.glob(os.path.join(Q, st, "_active", "*.json"))]
        extra = ""
        if st == "upload":
            items = [(s, w + ("" if load(path(st, s)).get("approved") else " (waiting for the owner's ok)")
                      if os.path.exists(path(st, s)) else w) for s, w in items]
        print("%-7s %s" % (st, ", ".join(s + w for s, w in items) if items else "-") + extra)


def run_logged(cmd, log):
    os.makedirs(LOGS, exist_ok=True)
    with open(log, "a", encoding="utf8") as f:
        f.write("\n[%s] %s\n" % (now(), " ".join(cmd)))
        f.flush()
        r = subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    return r.returncode


def fail(t, p, why):
    t["error"] = why
    t["failed_at_stage"] = t.get("stage")
    move(t, p, "failed", why)


# ------------------------------------------------------------------ render: one queue, N slots
def cmd_render(a):
    c = cfg()
    prof = a.profile or c["render_profile"]
    slots = queue_slots = list(range(1, c["render_slots"] + 1))
    free = list(slots)
    lock = threading.Lock()
    done = 0

    def one(t, p):
        with lock:
            slot = free.pop(0)
        try:
            d = os.path.join(CLIPS, t["slug"])
            t0 = time.time()
            print("  slot %d: rendering %s (%s)" % (slot, t["slug"], prof), flush=True)
            cmd = [PY, os.path.join(ROOT, "bounce", "tools", "story_render.py"), d] + PROFILES[prof] + \
                  ["--jobs", c["segment_jobs"], "--no-post"]
            rc = run_logged(cmd, os.path.join(LOGS, t["slug"] + "_render.log"))
            t["render"] = dict(slot=slot, profile=prof, seconds=round(time.time() - t0), renderer=c["renderer"])
            if rc:
                fail(t, p, "render failed (team/logs/%s_render.log)" % t["slug"])
            else:
                move(t, p, "mix", "slot %d, %ds" % (slot, t["render"]["seconds"]))
        finally:
            with lock:
                free.append(slot)
                free.sort()

    with ThreadPoolExecutor(c["render_at_once"]) as ex:
        futs = []
        while True:
            t, p = claim("render")
            if not t:
                break
            futs.append(ex.submit(one, t, p))
            done += 1
        for f in futs:
            f.result()
    return done


def cmd_mix(a):
    n = 0
    while True:
        t, p = claim("mix")
        if not t:
            return n
        n += 1
        probs = ready_for("mix", t["slug"])
        if probs:
            fail(t, p, "; ".join(probs))
            continue
        d = os.path.join(CLIPS, t["slug"])
        t0 = time.time()
        rc = run_logged([PY, os.path.join(ROOT, "bounce", "tools", "story_render.py"), d, "--only-post"],
                        os.path.join(LOGS, t["slug"] + "_mix.log"))
        if rc or not os.path.exists(os.path.join(d, "out.mp4")):
            fail(t, p, "mix failed (team/logs/%s_mix.log)" % t["slug"])
            continue
        t["mix"] = dict(seconds=round(time.time() - t0), music=cfg()["music"], out=os.path.relpath(
            os.path.join(d, "out.mp4"), ROOT))
        move(t, p, "upload", "out.mp4 ready, %ds" % t["mix"]["seconds"])


def cmd_upload(a):
    n = 0
    for p in sorted(glob.glob(os.path.join(Q, "upload", "*.json"))):
        t = load(p)
        slug = t["slug"]
        mv = [PY, os.path.join(ROOT, "make_video.py"), "upload", slug]
        if a.dry_run:
            print("  dry run for %s:" % slug, flush=True)
            subprocess.run(mv + ["--dry-run"], cwd=ROOT)
            continue
        ok = t.get("approved")
        if not ok:
            print("  %s is waiting for the owner's ok:  py team/team.py approve %s" % (slug, slug))
            continue
        n += 1
        rc = run_logged(mv + ["--privacy", ok.get("privacy", "public")], os.path.join(LOGS, slug + "_upload.log"))
        up = os.path.join(CLIPS, slug, "uploaded.json")
        t["upload"] = load(up) if os.path.exists(up) else None
        if rc:
            fail(t, p, "upload failed (team/logs/%s_upload.log)" % slug)
        else:
            move(t, p, "done", "posted (%s)" % ok.get("privacy"))
    return n


def cmd_approve(a):
    st, p = find(a.slug)
    if st != "upload" or not p.endswith(os.path.join("upload", a.slug + ".json")):
        sys.exit("%s is not waiting in the upload queue (it is in: %s)" % (a.slug, st))
    t = load(p)
    t["approved"] = dict(privacy=a.privacy, at=now(), by="owner")
    save(p, t)
    print("approved %s to post as %s; the upload worker posts it on its next run" % (a.slug, a.privacy))


def cmd_retry(a):
    st, p = find(a.slug)
    if st != "failed":
        sys.exit("%s is not in failed (it is in: %s)" % (a.slug, st))
    t = load(p)
    back = t.pop("failed_at_stage", None) or "render"
    t.pop("error", None)
    move(t, p, back, "retry")


def cmd_run(a):
    c = cfg()
    while True:
        did = cmd_render(a) + cmd_mix(a)
        cmd_upload(argparse.Namespace(dry_run=False))
        if not a.watch:
            break
        if not did:
            time.sleep(c["watch_seconds"])
    cmd_status(a)


def main():
    for st in STAGES:
        os.makedirs(os.path.join(Q, st), exist_ok=True)
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    r = sub.add_parser("request"); r.add_argument("idea", nargs="?")
    h = sub.add_parser("handoff"); h.add_argument("slug"); h.add_argument("stage", choices=["stage", "render", "mix", "upload"])
    h.add_argument("--note")
    for n in ("render", "run"):
        x = sub.add_parser(n); x.add_argument("--profile", choices=list(PROFILES))
        if n == "run":
            x.add_argument("--watch", action="store_true")
    sub.add_parser("mix")
    u = sub.add_parser("upload"); u.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("approve"); p.add_argument("slug")
    p.add_argument("--privacy", choices=["public", "unlisted", "private"], default="public")
    rt = sub.add_parser("retry"); rt.add_argument("slug")
    a = ap.parse_args()
    dict(status=cmd_status, request=cmd_request, handoff=cmd_handoff, render=cmd_render, mix=cmd_mix,
         upload=cmd_upload, approve=cmd_approve, retry=cmd_retry, run=cmd_run)[a.cmd](a)


if __name__ == "__main__":
    main()
