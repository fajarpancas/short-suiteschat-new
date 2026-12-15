#!/bin/bash
# Word-level timings for every VO mp3 -> $TUTORIAL_WORK/vo/words/<id>.json (used for karaoke subtitles + sync points)
set -euo pipefail
W="${TUTORIAL_WORK:-/tmp/suiteschat-tutorial}"
cd "$W/hf"
mkdir -p "$W/vo/words"
for f in "$W"/vo/*.mp3; do
  id=$(basename "$f" .mp3)
  [ -f "$W/vo/words/$id.json" ] && continue
  npx --yes hyperframes@0.10.43 transcribe "$f" --json >/dev/null 2>&1
  cp "$W/vo/transcript.json" "$W/vo/words/$id.json"
  echo "done $id"
done
