#!/bin/bash
# master.mp4 + timeline -> cut-outs -> index.html. Re-run after ANY change to segments/narration/gen.py.
set -euo pipefail
W="${TUTORIAL_WORK:-/tmp/suiteschat-tutorial}"; cd "$W"
python3 build_master.py | head -1
python3 mkcut.py
python3 gen.py
(cd hf && npx --yes hyperframes@0.10.43 check 2>&1 | tail -5)
