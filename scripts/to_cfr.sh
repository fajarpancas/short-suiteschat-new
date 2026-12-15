#!/bin/bash
# Usage: to_cfr.sh in.mp4 out_cfr.mp4  -> constant 30 fps, no audio (required: all source times assume CFR 30 fps)
set -euo pipefail
ffmpeg -v error -y -i "$1" -an -vf fps=30 -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p "$2"
