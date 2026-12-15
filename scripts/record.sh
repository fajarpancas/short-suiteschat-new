#!/bin/bash
# Usage: record.sh <simulator-udid> <flow.yaml> <out.mp4> [prelaunch.yaml]
# Records the iOS Simulator while Maestro drives the app. Each `evalScript http.get(.../mark?n=NAME)` in the
# flow is logged with a wall-clock timestamp to $TUTORIAL_WORK/marks.log (see reference.md "timestamps").
set -uo pipefail
export PATH="$PATH:$HOME/.maestro/bin"
W="${TUTORIAL_WORK:-/tmp/suiteschat-tutorial}"; SK="$(cd "$(dirname "$0")" && pwd)"
U="$1"; FLOW="$2"; OUT="$3"; PRE="${4:-}"
: > "$W/marks.log"
python3 "$SK/marks.py" & MP=$!
sleep 1
[ -n "$PRE" ] && maestro --device "$U" test "$PRE" > "$W/pre.log" 2>&1
xcrun simctl io "$U" recordVideo --codec=h264 --force "$OUT" > "$W/rec.log" 2>&1 & RP=$!
echo "$(python3 -c 'import time;print(f"{time.time():.3f}")') rec_started" >> "$W/marks.log"
sleep 2
maestro --device "$U" test "$FLOW" > "$W/maestro.log" 2>&1
echo "maestro exit $?" >> "$W/maestro.log"
sleep 1
kill -INT $RP; wait $RP
kill $MP
echo "recorded -> $OUT ; marks -> $W/marks.log"
