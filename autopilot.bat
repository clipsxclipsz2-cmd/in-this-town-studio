@echo off
REM Optional: make and post one new episode with no questions (Windows).
REM Schedule it: Task Scheduler > Create Basic Task > Daily > Start a program > this file.
cd /d "%~dp0"
claude -p "Run the autopilot skill: make and post today's IN THIS TOWN episode." --allowedTools "Bash(python *)" "Bash(ffmpeg *)" "Bash(ffprobe *)" Read Write Edit Glob Grep Skill >> autopilot.log 2>&1
