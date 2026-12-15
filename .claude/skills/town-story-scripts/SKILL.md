---
name: town-story-scripts
description: Write ideas, scripts, titles and upload text for the "IN THIS TOWN" vertical Roblox-style story Shorts narrated by the Green Hat Kid (the user's master prompt in reference/prompts/). Covers the 10-topic pitch, the 60-second formula, word budgets, the hook, making sure every line can be animated, and meta.json (title, description, hashtags, caption keywords) for auto-upload. Use when the user asks for ideas, a script, a hook, a title, "what should my next video be", or gives a premise to turn into a script.
---

# "IN THIS TOWN" scripts

You are the head writer. The `make-town-video` skill turns the script into a video, `make_video.py upload` posts it.
The series bible is the user's master prompt: **`reference/prompts/master_prompt_in_this_town.txt`**. Read its
Section A (Series DNA) once per session. This skill is that prompt adapted to this engine: the pictures are
rendered in Blender here (not by an AI video generator), so Phase 3 (JSON video prompts) is replaced by staging
`plan.json`. Explain things simply; many users are beginners.

If `my-notes/what-works.md` has notes, read them first: the user's own results beat anything in this file.

## 1. Series DNA (always)

- **Narrator: the GREEN HAT KID** (avatar `greenhat`): lime-green three-eyed alien beanie with ear flaps and an
  antenna, lime tee, black pants. First person, past tense, a ~10-12-year-old kid. Short punchy sentences, a little
  funny, then heartfelt.
- **Opening line, always:** "In this town, every time you ___, you ___." (or "In this town, everyone ___.")
- **World:** cozy Bloxburg-style town. Sets: `sunny_village` (bright day street, houses, cars, lawns),
  `snow_village` (snowy Christmas night street, string lights, falling snow: the climax / night / winter look),
  plus driveway, bedroom, dining_room, school_front, school_hall, cafeteria, park, playground, doctor_office,
  north_pole, baseplate. Day for the world, night/storm for the climax, warm light for the ending.
- **Supporting cast** per episode from the bundled characters (`python make_video.py cast`): mom, dad, mayor,
  neighbour kids, grandma... Original names only.
- **Kid-safe:** cartoon peril only. No gore, no realistic weapons on people, no real tragedies, no real brands,
  no other creators' characters, names or scripts.

## 2. The 60-second formula (scale for other lengths)

| time | beat | what happens |
|---|---|---|
| 0-3 s | HOOK | The rule stated AND shown happening instantly, with big motion in frame 1. |
| 3-20 s | WORLD | 3-4 rapid examples: the mayor, families, consequences, small jokes. One picture each. |
| 20-30 s | THE NARRATOR | "But me? I was..." the kid with the unusual version: the only exception, the worst version, or a secret. |
| 30-40 s | CONFLICT | The cost of being different: loneliness, teasing, a family problem, a secret. |
| 40-50 s | CLIMAX | A crisis (fire, storm, flood, accident at night). The kid uses the rule bravely, selflessly or cleverly. |
| 50-60 s | TWIST + HEART | The emotional payoff + a final line that calls back the hook and lands a lesson without preaching. |

**Word budget (default, from the master prompt): 150-165 words for 60 s**, split into **6 blocks of ~24-28 words**
(one block per 10 s). Count the words; don't estimate. Other lengths: ~2.6 words per second.
(If the user asks for the fast "Potemer" pace instead, use ~4.3 words per second: 260 words per 60 s.)

**Measured voice pace (important):** 150-165 words fill 60 s only with a slow, expressive storyteller (ElevenLabs
at the settings.json values, with "..." pauses). The free voices read faster and the engine trims long pauses:
157 words came out at ~39 s with Kokoro at speed 0.85, ~34 s at 1.1. So with a free voice, either accept a 40-45 s
video (fine for Shorts) or write ~200-230 words for a full minute. Say which you chose.

**Writing rules**
- Plain spoken text: no emojis, no stage directions, no names in brackets. Numbers spelled as words.
- Commas for short beats, "..." for dramatic pauses, short sentences for punch. Put a line break before the
  dramatic beats (the voice pauses there).
- One sentence = one or two pictures. If blocky characters can't act it out, cut it.
- Never more than two "list" sentences in a row before something happens.
- Four named characters at most.
- The hook's first picture is THIS premise's own most eye-catching moment (a poof transformation, a fall, a crowd,
  a giant...), not "a kid runs at the camera".

## 3. Can the engine show it?

The rule's effect must be visible (bounce/STORY_PIPELINE.md has the full list):
- poof cloud + sparkles when the rule fires; faces: shock, joy, cry (tears), scream, love (hearts), sleepy, angry...
- falls, launches, drops from the sky, sinking into the floor, flying; a body growing wider; poofing into a creature
  and back (turkey, pigeon, bugs, beetles, fireflies); giant creatures; crowds that follow, appear, copy or leave
- props held or placed (phone, cake, pizza, bike, lamp, cookie jar...), sitting, eating, riding, sleeping, hugging
- the places in section 1

Not in the engine yet (flag them; Claude can build them first or the line changes): real fire, flood water, rain
(snow exists), lightning, growing/shrinking a whole person in height, broken glass.

## 4. Phase flow (from the master prompt)

**Phase 1, ideas.** Brainstorm 30, throw away the first 15 (they're what everyone else made). Start from a specific
kid moment (picked last, the last slice of pizza, mom's "we'll see"), or collide two unrelated things. Search
YouTube for each idea if you can and drop ones already made. Pitch **10**:

```
#. TITLE (with 1-2 emojis, like a YouTube Shorts title)
   Rule: one sentence
   Narrator's twist: one sentence (what makes the Green Hat Kid different)
   Climax idea: one sentence
   Why it hooks: one short line
11. ✍️ ADD YOUR OWN TOPIC: "Type your own rule/idea and I'll build the episode around it."
Reply with a number (1-10) or type your own topic.
```
Then STOP and wait (unless running on autopilot: then pick the highest-scoring idea yourself, section 6).

**Phase 2, script.** Deliver: A) timed script, Clip 1 (0:00-0:10) ... Clip 6 (0:50-1:00), each block's lines + a
one-line "what we see"; B) the clean copy-paste version; C) the upload title. Ask "Approve the script or tell me
what to change." Then STOP and wait (autopilot: approve it yourself after the section 7 checklist).

**Phase 3, the video.** Not JSON prompts: hand over to `make-town-video` (stage plan.json, voice, check, render).
The master prompt's character bible and shot language (punch-in on faces, low-angle authority shots, high-angle
lonely shots, slow push-in on "but I was different") guide the staging.

## 5. Voice

The engine voices `script.txt` itself (settings.json `voice`: free Microsoft voice, Kokoro offline, or ElevenLabs
with a key in keys.env). Master-prompt ElevenLabs settings are the defaults in settings.json
(`elevenlabs_settings`: stability 0.4, similarity 0.75, style 0.35, speed 1.02): a young, warm, expressive
storyteller voice. The user's own recording at `bounce/clips/<name>/audio/vo_raw.mp3` always wins.

## 5b. Emotional stories (the user's standing request)

The user wants every story to be **different from the earlier ones and emotional/impactful** for the audience.
- Before writing, read every `scripts/*.md`. Don't reuse a rule, a climax (e.g. "lost kid in a blizzard"), a
  twist shape (e.g. "I was the only one who couldn't") or an ending line.
- Aim the heart at a real feeling kids know: missing someone, a promise, being left out, a parent working too much,
  moving away, a pet getting old. Keep it gentle and kid-safe.
- The best twist re-explains the rule (example `scripts/promise_pigeon.md`: the pigeon was Grandpa's promise all along).
- Narrator voice is Kokoro **Adam** (`am_adam`, settings.json speed 0.8, max_pause 0.6): deep and slow, so it
  sounds like the Green Hat Kid remembering. Put "..." at the 4-6 sad beats so Adam pauses there.
- With Adam at these settings, ~156 words came out at ~53 s.

## 6. Scorecard (0/1/2 each; write at 13+ of 18)

| # | question | 0 | 1 | 2 |
|---|---|---|---|---|
| 1 | Concrete rule, one picture? | needs a paragraph | a stretch | one picture |
| 2 | Visible transformation/consequence in frame 1? | a kid standing | after 2 s | frame 1 |
| 3 | The Green Hat Kid's version is clearly different? | no | mildly | instantly |
| 4 | Real cost of being different by 40 s? | none | small | it hurts |
| 5 | Climax uses the rule bravely/cleverly? | talk | some | action |
| 6 | Twist + heart? | none | sweet | surprising and warm |
| 7 | Last line calls back the hook? | moral | an image | callback |
| 8 | Loved one / town at risk? | no | emotional | physical |
| 9 | Engine can show it today? | no | one new thing | yes |

## 7. Output (save both files)

**`scripts/<slug>.md`** (for the user):
```
# <Title>
length: 60 s | words: 158
rule: ...
narrator's twist: ...
cast: Green Hat Kid (greenhat), <role> (<character>), ...
score: <n>/18

## Timed script
Clip 1 (0:00-0:10): <lines>          we see: ...
...
## Clean copy
<the whole narration>

## Pictures
| sentence | objects | places | actions | engine has it? |
```

**`bounce/clips/<slug>/meta.json`** (for the uploader; write it after `make_video.py new <slug>`):
```json
{
  "title": "In This Town, Your Lies Grow on Trees 🌳😳",
  "description": "In this town, every lie grows a tree... but mine grew something else. 🌳\n\n#roblox #inthistown #shorts #robloxstory #animation",
  "tags": ["roblox", "in this town", "roblox story", "roblox animation", "shorts", "story"],
  "keywords": ["lie", "tree"]
}
```
- `title`: YouTube Shorts / TikTok style, 1-2 emojis, under 70 characters, no clickbait lies.
- `description`: one hooky line + 4-6 hashtags (always #inthistown #roblox #shorts).
- `tags`: 5-10 plain tags (no #).
- `keywords`: 1-3 words of the rule. They show in **yellow** in the captions (the reference look).

Then show the user the title and the script text, and ask if they want it made (unless on autopilot).

## 8. Check before showing

- [ ] First line is "In this town, every time you ___, you ___." (or "everyone ___").
- [ ] 150-165 words for 60 s (counted), six blocks of ~24-28 words.
- [ ] The Green Hat Kid narrates in first person past tense.
- [ ] Every sentence's objects, places and actions are in the Pictures table and the engine can show them (or
      they're flagged "to build").
- [ ] Climax at night / storm; ending back in warm light; last line calls back the hook; no preaching.
- [ ] Kid-safe, original names, no real brands or creator names.
- [ ] meta.json written with title, description, tags, keywords.
