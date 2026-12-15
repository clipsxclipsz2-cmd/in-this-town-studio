---
name: make-town-video
description: Make a finished vertical "In this town..." Roblox-style story Short from an idea or a script, start to finish (script, characters, staging, voice, checks, render, and posting it if the user wants). Use when the user says "make a video", gives an "in this town / in this world" idea, pastes a script, or says "render it". Talks to the user like a beginner and does all the commands for them.
---

# Make a town story video

The user talks; you do the work. Keep them posted in short, friendly lines ("Writing the script...", "Now drawing
the video, this part takes a while"). Never show them JSON or code unless they ask.

## 0. Ready?

If `settings.json` is missing or a command says something isn't installed, use the `setup` skill first.

## 1. The story

- **They pasted a script:** use it word for word. Only change it if they ask. If a line names something the engine
  can't show (see step 3), tell them which line and suggest a small rewording.
- **They gave an idea:** write the script with the `town-story-scripts` skill. Show them the script (just the text,
  plus the title) and ask "Want me to make this, or change anything?" Wait for a yes.
- **They have nothing:** use `town-story-scripts` to pitch 3 ideas and let them pick.
- **Length:** 60 seconds (the series format: six 10-second blocks, 150-165 words).
- Pick a short folder name: lowercase, underscores (`nose_grows`).

## 2. Start it

```
python make_video.py new <name> --text "<the whole script>"
python make_video.py cast
```

That makes `bounce/clips/<name>/` with `script.txt` and a starter `plan.json` (one beat per sentence).
Write `bounce/clips/<name>/meta.json` now (title, description, tags, keywords: format in `town-story-scripts`
section 7). The narrator is the **Green Hat Kid** (avatar `greenhat`) unless the user says otherwise.
Look at `assets/cast_lineup.jpg` to choose who plays whom. Ask the user only if they care ("Want to pick the
characters, or should I?"). Need someone who doesn't exist (a coach, a robot kid)? Use the `new-character` skill.

## 3. Stage it: write plan.json

Before the first video in a session, read:
1. `bounce/STORY_PIPELINE.md` (all rules: hooks, sets, props, verbs, checks): the whole file.
2. The docstring at the top of `bounce/tools/plan_story.py` (the plan.json format and every verb).
3. `examples/demo/plan.json` (a small working example).

Then fill in every beat:
- `"cast"`: role -> character name (`{"leo": "red", "mia": "mia"}`).
- Each beat: `"set"` (the place the line names: sunny_village = the town by day, snow_village = snowy Christmas
  night street for climaxes, school_front, school_hall, cafeteria, bedroom, driveway, park,
  playground, dining_room, doctor_office, north_pole, baseplate, ...), `"place"` (where everyone stands:
  `[x, y, yaw]`, yaw 0 faces the camera), `"do"` (actions on words: `"at": "w3"` = the 4th word of that beat).
- **Beat 1 is the hook:** the rule happening with big motion from the first frame (run, fall, crash, crowd...).
- Every object, place and action a line names must be on screen (props, `hold`, verbs). See STORY_PIPELINE.
- Shots are automatic. Add `"shots"` only to fix a problem. Sizes are `wide`, `medium`, `close`, `xclose`.
- Busy places get extras automatically; `"life": [walkers, groups]` changes it (`[0, 0]` = nobody).
- If no set fits a place in the script, you can build one (STORY_PIPELINE "Making and keeping new sets"), or pick
  the closest set. Tell the user which.

## 4. Voice

```
python make_video.py voice <name> --target <seconds>
```

Uses the voice in settings.json (free Microsoft voice by default; falls back to free Kokoro if that fails).
`--target` is the length they wanted. If the user recorded their own voice, put it at
`bounce/clips/<name>/audio/vo_raw.mp3` first; it always wins. `--redo` makes a fresh voice after a script change.

**Adam's speed (the owner's rule):** the Adam voice is usually sped up a little. Pick a speed-up for each story and put it
in plan.json as `"voice_speedup"` before running `voice`: about 1.04 for calm or sad stories, 1.06 (the default from
settings.json) for most, 1.08 to 1.12 for fast, chaotic or comedy stories. It changes tempo, not pitch. If the voice
is still longer than `--target`, it is sped up more (up to 1.25). Tell the user which speed-up you picked.

## 5. Check and fix (repeat until 0 problems)

```
python make_video.py check <name>
```

Fix **every** problem it lists in plan.json, then run it again. What the tags mean and how to fix each is in
STORY_PIPELINE section 5 (PICTURE, BACK, BLOCK, INSIDE, EDGE, TINY, CLIP, HOOK). Typical fixes: turn people to face
the camera, move them apart, give a shot a different `az` or size, fewer extras (`life`).

## 6. Preview and look

Tell the user: "Making a quick preview so I can check how it looks (a minute or two)."

```
python make_video.py preview <name>
```

Then **look at the contact sheets yourself**: `bounce/clips/<name>/sheet_01.jpg`, `sheet_02.jpg`, ... (one row = a
few seconds). Check: the right place for each line, faces visible, nobody tiny or cut off, no camera inside a wall,
the hook moves. Fix what's wrong in plan.json, then check + preview again. One or two rounds is normal.

You can offer the preview to the user too: `bounce/clips/<name>/out.mp4` (small, quick quality).

## 7. Final

Tell the user: "Now drawing the full-quality video. This is the slow part: roughly 5-30 minutes depending on the
length and your computer. I'll tell you when it's done."

```
python make_video.py final <name>
```

Run it in the background if you can. If the computer struggles, set `"render_jobs": 1` in settings.json.

## 8. Done!

- Tell them the file: `bounce/clips/<name>/out.mp4` (1080x1920, ready for YouTube Shorts / TikTok). Open the
  folder for them if you can.
- Say what you checked (the pictures) and what you could not (you can't hear it): ask them to listen to the voice.
- **Music (optional):** without a music file, a soft background bed is made automatically. For real music: free
  instrumental tracks from the YouTube Audio Library (studio.youtube.com -> Audio library) or pixabay.com/music.
  Save it as `bounce/clips/<name>/audio/music.mp3` (no singing!), then run `python make_video.py post <name>` (a
  few seconds; it only redoes the sound and captions).
- Want changes? Small sound/caption changes: `post`. Picture changes: edit plan.json, `check`, then `final` again.

## 9. Post it (YouTube Shorts, TikTok, Instagram Reels)

Posting is public, so **ask first** ("Want me to post it to YouTube, TikTok and Instagram?") unless the user
already asked to post it (or runs the autopilot). Then:

```
python make_video.py upload <name> --dry-run          shows the title, text, tags and which accounts are ready
python make_video.py upload <name>                    posts it; links are saved in bounce/clips/<name>/uploaded.json
```

Options: `--platforms youtube,tiktok`, `--privacy unlisted`, `--schedule "2026-12-20 17:00"` (YouTube schedules
by itself; for TikTok/Instagram the computer must stay on until then). A video is never posted twice (`--again`
overrides). Accounts without keys are skipped: if none are ready, help them with `uploader/SETUP_KEYS.md`
(they paste keys into `uploader/.env` themselves, never in the chat). TikTok in draft mode lands in their TikTok
inbox: they tap Post in the app.
