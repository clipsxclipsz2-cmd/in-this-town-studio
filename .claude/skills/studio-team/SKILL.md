---
name: studio-team
description: Run the studio team (writer, stager + Adam voice, render queue, mix, upload) to make one or more "IN THIS TOWN" episodes through the team/queue folders. Use when the user says "run the team", "make N videos with the team", "start the writer/stager", "render the queue", "what's in the queue", or approves a video for posting.
---

# Studio team

Five roles, passing work through `team/queue/<stage>/<slug>.json` (details: `team/README.md`).

| role | who | how to start it |
|---|---|---|
| writer | Claude subagent `town-writer` | Agent tool, subagent_type `town-writer` |
| stager + Adam voice | Claude subagent `town-stager` | Agent tool, subagent_type `town-stager` |
| render (3 slots) | script | `py team/team.py render` |
| mix (f4b + Adam) | script | `py team/team.py mix` |
| upload | script | `py team/team.py upload` (only approved episodes) |

## Making N episodes
1. `py team/team.py request "idea"` once per episode (the idea is optional).
2. Run `town-writer` once per request (they can run in parallel: different slugs).
3. Run `town-stager` once per episode in `team/queue/stage` (parallel is fine).
4. `py team/team.py run` in the background: renders (one at a time by default, 3 slots), mixes, then stops at
   upload. Use `--profile preview` for a fast low-res test.
5. Show the owner the finished `bounce/clips/<slug>/out.mp4` files. **Nothing is posted until the owner approves it**:
   `py team/team.py approve <slug> --privacy public` (only after the owner says yes in chat), then `py team/team.py upload`.

## Rules
- f4b.mp3 plays under every video (settings.json "music"; the mix stage refuses without it).
- Adam is sped up per story (plan.json "voice_speedup"; the render handoff refuses without it). Voice model unchanged.
- `team.render_at_once` in settings.json: 1 by default (Blender fills the GPU). three.js drafts gained ~1.8x with 2 at
  once and ~2.4x with 3 at once on this PC (2026-12-15 test).
- After each request, log it in the vault (In This Town Studio folder) and link it from the hub note.
