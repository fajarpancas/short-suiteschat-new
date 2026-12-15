#!/bin/bash
# Usage: init_workdir.sh [WORK_DIR]   (default /tmp/suiteschat-tutorial)
# Creates the work dir: copies working copies of the editable scripts + templates + brand assets,
# and the HyperFrames project skeleton (WORK/hf).
set -euo pipefail
SK="$(cd "$(dirname "$0")/.." && pwd)"
W="${1:-${TUTORIAL_WORK:-/tmp/suiteschat-tutorial}}"
mkdir -p "$W"/{vo/words,clips,cut,flows,recordings,hf/assets/vo,hf/assets/cut}
# editable per-video copies (never edit the skill's scripts for one video)
for f in gen.py build_master.py mkcut.py marks.py inputsfx.py; do cp -n "$SK/scripts/$f" "$W/$f"; done
cp -n "$SK/templates/segments.example.json" "$W/segments.json"
cp -n "$SK/templates/narration.example.json" "$W/narration.json"
cp -n "$SK/templates/patches.example.json" "$W/patches.json"
cp -n "$SK/templates/flows/"*.yaml "$W/flows/"
cp -n "$SK/templates/hf/"* "$W/hf/"
cp -n "$SK/assets/"{bgm.mp3,sfx_logo.mp3,sfx_notif.mp3,sfx_whoosh.mp3,sfx_tap.mp3,sfx_fly.mp3,mark.png,mark_red.png,word.png,login-lockup.png,login-lockup-dark.png} "$W/hf/assets/"
mkdir -p "$W/hf/assets/fonts"; cp -n "$SK/assets/fonts/"*.ttf "$W/hf/assets/fonts/"
cp -n "$SK/assets/suiteschat-splash.json" "$W/splash.json"
echo "workdir ready: $W"
echo "export TUTORIAL_WORK=$W"
