---
name: autopilot
description: Fully automatic "IN THIS TOWN" episode: pick a fresh idea, write the script and meta.json, stage it, voice it, check, render and post it to YouTube Shorts / TikTok / Instagram with no questions. Use when the user says "autopilot", "make and post a video", "make today's video", "do everything", or when a scheduled task asks for the daily video.
---

# Autopilot: idea -> posted video, no stops

The user asked for the whole thing to happen by itself. Don't stop to ask; make the choices yourself and report
at the end. Still follow every rule of the other skills (quality is the point).

1. **Ready?** `python setup_check.py`. If something is missing, stop and tell the user (setup skill).
   `python uploader/AutomaticVideoUploader.py --check-credentials`: note which accounts are ready.
2. **Idea:** read `my-notes/what-works.md`, the titles of every `bounce/clips/*/meta.json` and every
   `scripts/*.md` (never repeat a rule, a climax or a twist: if the last story was "lost kid in a blizzard",
   pick a different crisis and a different feeling). Follow the "Emotional stories" rules in `town-story-scripts`.
   Follow `town-story-scripts` Phase 1 internally, score the 10, take the best one the engine can show TODAY
   (scorecard row 9 = 2: nothing to build).
3. **Script:** `town-story-scripts` Phase 2 + section 8 checklist. Save `scripts/<slug>.md`.
4. **Build:** `python make_video.py new <slug> --text "..."`, write `meta.json`, stage `plan.json`
   (`make-town-video` step 3; narrator `greenhat`; town scenes in `sunny_village`, night/climax in `snow_village`).
5. **Voice + check:** set `"voice_speedup"` in plan.json for this story's mood (calm 1.04, normal 1.06, fast or
   chaotic 1.08 to 1.12; see `make-town-video` step 4), then `python make_video.py voice <slug> --target 60`, then
   `check` until 0 problems.
6. **Preview and look** at the contact sheets yourself; fix what's wrong (one or two rounds).
7. **Final + post:** `python make_video.py upload` happens inside `python make_video.py auto <slug> --target 60`
   (voice -> check -> final -> upload). Run it in the background; it can take 5-30 minutes.
   Default privacy is in `uploader/.env` (DEFAULT_PRIVACY). If the user said "don't post" add `--no-upload`.
8. **Report:** the title, the file `bounce/clips/<slug>/out.mp4`, the links from `uploaded.json`, accounts that
   were skipped (no keys) and that you could not listen to the voice. Add one line to `my-notes/what-works.md`:
   date, slug, title, rule (the user fills in views later).

If anything fails twice, stop and report what happened instead of posting something broken.
