# The studio team

Five teammates make each episode. Two are Claude (they need judgment), three are plain scripts (they don't).

```
 team/queue/write   ->  WRITER (Claude: .claude/agents/town-writer.md)
                         reads the scout notes in Obsidian + my-notes/what-works.md
                         makes scripts/<slug>.md, bounce/clips/<slug>/ (script.txt, meta.json)
 team/queue/stage   ->  STAGER + ADAM VOICE (Claude: .claude/agents/town-stager.md)
                         plan.json, "voice_speedup" for this story, Adam narration, check = 0 problems
 team/queue/render  ->  RENDER (script: py team/team.py render)
                         one queue, 3 slots; three.js draws each clip, 3 segments at once
 team/queue/mix     ->  MIX (script: py team/team.py mix)
                         join frames, grade, captions, sound effects, f4b.mp3 under the Adam voice -> out.mp4
 team/queue/upload  ->  UPLOAD (script: py team/team.py upload)
                         waits for the owner: py team/team.py approve <slug> [--privacy public|unlisted|private]
 team/queue/done, team/queue/failed
```

Each episode is one ticket, `team/queue/<stage>/<slug>.json`, with its history. A worker moves a ticket into
`<stage>/_active/` while it works on it, so two workers never take the same one. Logs: `team/logs/<slug>_<stage>.log`.

## Commands
```
py team/team.py status
py team/team.py request "optional idea"           a job for the writer
py team/team.py handoff <slug> stage|render|mix|upload
py team/team.py run [--profile preview] [--watch] render -> mix -> (upload only if approved)
py team/team.py upload --dry-run                  show what would be posted
py team/team.py approve <slug> --privacy public   the owner's ok (only when they said yes)
py team/team.py retry <slug>
```

## Guard rails (the handoff refuses otherwise)
- **render** needs script.txt, meta.json, plan.json with `"voice_speedup"`, audio/vo.wav, timings.json, and
  `make_video.py check` = 0 problems.
- **mix** needs settings.json `"music"` to exist (assets/music/f4b.mp3 under every video).
- **upload** never posts without `approve`.

## Settings (settings.json -> "team")
| key | default | what |
|---|---|---|
| render_slots | 3 | slots in the render queue |
| render_at_once | 1 | how many renders run at the same time (max = slots) |
| renderer | threejs | the only renderer: Blender just builds and exports the scene, three.js draws it (tools/threejs) |
| render_profile | final | `final` 1080x1920 or `preview` 540x960 |
| segment_jobs | render_jobs | Blender segments per clip at the same time |
| watch_seconds | 60 | how often `run --watch` looks for new work |

three.js test on this PC (2026-12-15, 77-frame segment, capture only): one at a time 22.2 s for two jobs,
2 at once 12.6 s (1.76x), 3 at once 13.8 s for three jobs (2.4x). So for three.js drafts set render_at_once 2-3.
