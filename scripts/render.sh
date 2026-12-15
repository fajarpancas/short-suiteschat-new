#!/bin/bash
# Usage: render.sh <out-name-without-ext>   -> $TUTORIAL_WORK/out/<name>.mp4 (60 fps, delivery quality)
set -euo pipefail
W="${TUTORIAL_WORK:-/tmp/suiteschat-tutorial}"
cd "$W/hf"
npx --yes hyperframes@0.10.43 check
mkdir -p "$W/out"
npx --yes hyperframes@0.10.43 render --fps 60 --quality delivery --video-frame-format png -o "$W/out/$1.mp4"
ffprobe -v error -show_entries stream=codec_name,r_frame_rate,duration -of csv=p=0 "$W/out/$1.mp4"
