#!/usr/bin/env bash
# Refresh the README preview (docs/preview.mp4, docs/preview.gif, docs/preview.jpg) from a rendered video.
# Usage: update_preview.sh <rendered.mp4> [gif_start_seconds=80.4] [gif_seconds=8] [poster_seconds=86.5]
set -euo pipefail
SRC="${1:?usage: update_preview.sh <rendered.mp4> [gif_start] [gif_seconds] [poster_seconds]}"
GS="${2:-80.4}"; GL="${3:-8}"; PS="${4:-86.5}"
DOCS="$(cd "$(dirname "$0")/.." && pwd)/docs"
mkdir -p "$DOCS"
ffmpeg -v error -y -i "$SRC" -vf "scale=720:-2,fps=30" -c:v libx264 -crf 27 -preset slow -pix_fmt yuv420p \
  -c:a aac -b:a 96k -movflags +faststart "$DOCS/preview.mp4"
ffmpeg -v error -y -ss "$PS" -i "$SRC" -frames:v 1 -vf scale=540:-2 -q:v 3 "$DOCS/preview.jpg"
ffmpeg -v error -y -ss "$GS" -t "$GL" -i "$SRC" \
  -vf "fps=12,scale=300:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" \
  "$DOCS/preview.gif"
ls -la "$DOCS"
