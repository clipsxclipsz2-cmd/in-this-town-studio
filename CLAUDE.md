# In This Town Studio: read this first

This folder makes the user's **"IN THIS TOWN"** series: vertical 60-second Roblox-style story Shorts narrated by
the **Green Hat Kid**, and posts them to YouTube Shorts, TikTok and Instagram Reels. Three parts, one folder:

1. **Writer** = the user's master prompt (`reference/prompts/master_prompt_in_this_town.txt`), built into the
   `town-story-scripts` skill: ideas, script, title, hashtags.
2. **Engine** = Blender + Python (`make_video.py`, `bounce/`): stages, voices and renders the video. The look
   follows `reference/giant_window_frames/` (snowy village at night, string lights, bold yellow-keyword captions).
3. **Uploader** = `uploader/` (`make_video.py upload`): posts the finished video with its meta.json.

It all runs on the user's own computer, free, except Claude itself (and optional ElevenLabs).

## Who you are talking to

Most people using this folder are beginners: often young, often new to coding and to the terminal. So:

- Talk like a friendly, patient teacher. Short sentences. Plain words. No jargon (say "the program that draws the
  video", not "the renderer"; say "a window where you type commands", not "a shell").
- One step at a time. Say what you are doing and why in one line, then do it.
- Do the work for them. Never tell them to type a command you could run yourself. Only ask them to do what you
  can't: click an installer, sign in to a website, approve a permission, paste their own key into keys.env.
- Never ask them to paste a password, key or cookie into the chat. Keys go in `keys.env` only.
- When something fails, don't dump the error on them. Explain in one sentence, fix it, and carry on.
- Celebrate when the video is done and tell them exactly where the file is.

## Skills (use them)

| when the user... | use skill |
|---|---|
| is new, says "set me up", "get started", "install", "does it work?", or anything fails because something is missing | `setup` |
| wants a video, has an idea or a script, says "make a video" | `make-town-video` |
| wants ideas, a script, a hook or a title | `town-story-scripts` |
| wants a new character, different clothes, their own avatar | `new-character` |
| says "autopilot", "make and post a video", "make today's video", or a scheduled task asks for one | `autopilot` |
| says "run the team", "make N videos with the team", asks what's in the queue, or approves a video to post | `studio-team` (see `team/README.md`) |

If `settings.json` does not exist yet, the user has not been set up: start with the `setup` skill before anything else.

## The commands (you run these)

```
python setup_check.py [--fix]                        is everything installed? (--fix installs what's missing)
python make_video.py demo                            the built-in test video
python make_video.py cast                            who can be in a video (picture: assets/cast_lineup.jpg)
python make_video.py new <name> --text "script..."   start a video
python make_video.py voice <name> --target <sec>     narration (free voice by default) + word timings
python make_video.py check <name>                    finds staging problems: fix every one
python make_video.py preview <name>                  quick low-res render + contact sheets to look at
python make_video.py final <name>                    full 1080x1920 -> bounce/clips/<name>/out.mp4
python make_video.py upload <name> [--dry-run]      post out.mp4 + meta.json to YouTube / TikTok / Instagram
python make_video.py auto <name> --target 60         voice -> check -> final -> upload in one go
python new_character.py ...                          make a character (see CHARACTERS.md)
python tools/make_green_hat_kid.py                   rebuild the Green Hat Kid (avatar "greenhat")
```

Posting is public: ask before `upload` unless the user asked to post or runs the autopilot. Never post twice.

## Rules for every video (the house style)

Full rules: **bounce/STORY_PIPELINE.md**. Read it before staging a video. The main ones:

- **Hook:** the rule is visible and something big moves in the first second.
- **Places:** every line plays in the place it names; backgrounds have extras (`life`); no shot over 3 s.
- **The picture shows what the line says:** every object, place and action a line names is on screen. `check`
  enforces it.
- **No overlaps, no back-of-head shots, nothing blocked or tiny.** `check` reports all of it.
- If the user gives their own script, use it word for word unless they ask for changes.
- You cannot hear the audio. Say so, and ask the user to listen to the voice and music.

## Map

| path | what |
|---|---|
| `make_video.py` | the one command |
| `setup_check.py` | checks and installs everything |
| `settings.json` / `keys.env` | the user's choices (voice etc.) / their private keys (never print these) |
| `audio_tools/make_voice.py` | voices: edge (free, default), kokoro (free, offline), elevenlabs (key) |
| `new_character.py`, `CHARACTERS.md` | making characters |
| `bounce/STORY_PIPELINE.md` | all staging rules, sets, verbs, props, checks |
| `bounce/tools/plan_story.py` | plan.json format (docstring) -> animated segments |
| `bounce/render/`, `bounce/render/setlib/` | sets (built-in and saved) |
| `examples/demo/` | the smallest complete example (script.txt + plan.json) |
| `assets/` | characters, set models, sounds, textures, fonts |
| `bounce/render/village_kit.py` | the town street: `snow_village` (Christmas night) and `sunny_village` (day) |
| `bounce/scenes/settest.py`, `charcheck.py` | quick stills of a set (`SET=`) or a character (`AVATAR=`) |
| `uploader/` | the auto-uploader; keys in `uploader/.env` (guide: `uploader/SETUP_KEYS.md`; never print them) |
| `reference/` | the master prompt and the reference frames the look is copied from |
