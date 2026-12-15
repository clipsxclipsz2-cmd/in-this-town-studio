# Sample episode: "In This Town, Laughing Turns You Into a Firefly"

A full staged episode (24 shots, passes `make_video.py check` with 0 problems). To make it on your computer:

    python make_video.py new firefly_laugh --script examples/firefly_laugh/script.txt
    copy examples/firefly_laugh/plan.json and meta.json into bounce/clips/firefly_laugh/
    python make_video.py voice firefly_laugh --target 60
    python make_video.py check firefly_laugh
    python make_video.py final firefly_laugh
    python make_video.py upload firefly_laugh --dry-run

(Or just tell Claude: "make the firefly example".)
