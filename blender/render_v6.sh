#!/usr/bin/env bash
# Animatic v6.0 (client updates, 23 Nov): the comms close-up (02-2) and the hero stop shot (06). Resumable.
set -uo pipefail
cd "$(dirname "$0")/.."
RES="${1:-1280x720}"; SAMPLES="${2:-8}"
PY=/opt/venv-blender/bin/python; OUT=blender/out
for s in c1 z1; do
  tag=shot$s
  echo "=== $tag $(date +%H:%M:%S)"
  $PY blender/previz.py --shot $s --res "$RES" --samples "$SAMPLES" --out "$OUT" --save-blend blender/scenes 2>&1 | grep -E "^DONE|Error|Traceback|hero:"
  ffmpeg -v error -y -framerate 24 -start_number 1 -i "$OUT/$tag/%04d.jpg" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart "public/blender/$tag.mp4" && echo "encoded $tag"
  [ -f "$OUT/$tag/tracks.json" ] && cp "$OUT/$tag/tracks.json" "public/blender/$tag.tracks.json"
done
echo "ALL DONE $(date +%H:%M:%S)"
