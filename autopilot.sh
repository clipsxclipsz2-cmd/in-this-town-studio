#!/usr/bin/env bash
# Optional: make and post one new episode with no questions (Mac/Linux). Schedule it with cron, e.g. daily at 4 pm:
#   0 16 * * *  /path/to/in-this-town-studio/autopilot.sh >> /path/to/in-this-town-studio/autopilot.log 2>&1
cd "$(dirname "$0")"
claude -p "Run the autopilot skill: make and post today's IN THIS TOWN episode." \
  --allowedTools "Bash(python *)" "Bash(ffmpeg *)" "Bash(ffprobe *)" Read Write Edit Glob Grep Skill
