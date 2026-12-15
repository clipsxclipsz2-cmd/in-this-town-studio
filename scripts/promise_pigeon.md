# In This Town, Every Promise Gets a Pigeon 🕊️💔
length: 52.8 s with Kokoro Adam at speed 0.8, pauses kept up to 0.6 s | words: 156
voice note: bounce/clips/promise_pigeon/script.txt has extra "..." pauses at the sad beats (same words).
  `make_video.py voice` keeps pauses up to settings.json "max_pause" (0.6 s), so re-running it is safe.
voice: Kokoro am_adam (free, offline) - a deep voice, so it plays like the Green Hat Kid remembering this years later
rule: every time you make a promise, a pigeon follows you until you keep it
narrator's twist: the Green Hat Kid has one pigeon that never leaves, and he never made a promise
cast: Green Hat Kid (greenhat), Grandma (grandma), Dad (dad), Mayor (mayor), neighbour kids (jax, mia)
score: 16/18

How it's different from the other stories (firefly_laugh, demo):
- No "lost kid in a blizzard" rescue, no "I was the only one who couldn't do the rule".
- The emotion is grief and love, not loneliness: a pigeon nobody can explain, and the twist is that it was
  Grandpa's promise all along. The rule itself becomes the goodbye.

## Timed script
Clip 1 (0:00-0:10): In this town, every time you make a promise, a pigeon follows you until you keep it. The mayor? Three hundred pigeons. Election year.
    we see: a pigeon drops from the sky onto a kid's shoulder (big motion frame 1), then the mayor buried in a flock (low angle).
Clip 2 (0:10-0:20): My dad promised to fix the fence. Six weeks, one very angry pigeon. When you finally keep it... poof. It flies away.
    we see: dad at the fence, pigeon pecking his hat; he hammers the last board, poof + sparkles, pigeon flies off.
Clip 3 (0:20-0:30): But me? I had one pigeon that never left. Grey, with a bent feather. It showed up the night Grandpa fell asleep... and didn't wake up.
    we see: slow push-in on the Green Hat Kid, one grey pigeon on his hat; bedroom at night, empty armchair, kid crying.
Clip 4 (0:30-0:40): I never promised anything. The kids called me Pigeon Boy. Liar. I yelled at it. I cried at it. It just sat on my hat.
    we see: jax and mia point and laugh (high-angle lonely shot); kid angry, then crying; pigeon stays put on his hat.
Clip 5 (0:40-0:50): Then, on Christmas Eve, Grandma slipped in the snow outside. Nobody heard her. But the pigeon pecked me awake, and I ran out and held her until help came.
    we see: snow_village night, grandma falls; kid asleep in bed, pigeon pecks him; he runs out, hugs her in the snow.
Clip 6 (0:50-1:00): Grandma looked at the pigeon and smiled. Your grandpa promised he'd always look after us. It was never my pigeon. It was his... and some promises never have to end.
    we see: warm light inside, grandma holding the pigeon, smiling with tears; kid hugs her; pigeon on the windowsill under the string lights.

## Clean copy
In this town, every time you make a promise, a pigeon follows you until you keep it. The mayor? Three hundred pigeons. Election year.
My dad promised to fix the fence. Six weeks, one very angry pigeon. When you finally keep it... poof. It flies away.
But me? I had one pigeon that never left. Grey, with a bent feather.
It showed up the night Grandpa fell asleep... and didn't wake up.
I never promised anything. The kids called me Pigeon Boy. Liar. I yelled at it. I cried at it. It just sat on my hat.
Then, on Christmas Eve, Grandma slipped in the snow outside. Nobody heard her.
But the pigeon pecked me awake, and I ran out and held her until help came.
Grandma looked at the pigeon and smiled. Your grandpa promised he'd always look after us.
It was never my pigeon. It was his...
and some promises never have to end.

## Pictures
| sentence | objects | places | actions | engine has it? |
|---|---|---|---|---|
| pigeon follows you | pigeon | sunny_village | drop from sky, follow | yes (turkey style "pigeon", scale 0.35) |
| mayor, three hundred pigeons | pigeon crowd | sunny_village | crowd follows | yes |
| dad fixes the fence, poof | fence, hammer | driveway / sunny_village | poof + fly away | fence/hammer: check props, else "to build" |
| one grey pigeon, bent feather | pigeon on hat | sunny_village | push-in | yes |
| Grandpa fell asleep | armchair, Grandpa | bedroom (night) | cry | Grandpa: no cast member -> show empty chair, or build one with new-character |
| kids call me Pigeon Boy | - | school_front | point, laugh, angry, cry | yes |
| Grandma slipped in the snow | - | snow_village | fall | yes |
| pigeon pecked me awake | bed | bedroom | sleep, wake | yes |
| ran out and held her | - | snow_village | run, hug | yes |
| Grandma holding the pigeon, smiling | pigeon | bedroom / dining_room (warm) | smile, love, hug | yes |

## meta.json (copy into bounce/clips/promise_pigeon/meta.json after `make_video.py new promise_pigeon`)
```json
{
  "title": "In This Town, Every Promise Gets a Pigeon 🕊️💔",
  "description": "In this town, a pigeon follows you until you keep your promise... but mine never left. 🕊️\n\n#inthistown #roblox #shorts #robloxstory #animation #grandpa",
  "tags": ["roblox", "in this town", "roblox story", "roblox animation", "shorts", "story", "emotional"],
  "keywords": ["promise", "pigeon"]
}
```
