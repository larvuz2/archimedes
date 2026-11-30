#!/usr/bin/env bash
# Clay passes for photoreal generation (v6.4+): the Blender shots as untextured grey geometry, same camera and motion, no
# materials, sky or spray (blender/previz.py --clay). Seedance takes only the camera and motion from these; the look comes from
# a frame of an approved photoreal shot. Resumable.  Usage: blender/render_clay.sh 07 09 r2 t1
set -uo pipefail
cd "$(dirname "$0")/.."
PY=/opt/venv-blender/bin/python; OUT=blender/out; mkdir -p public/blender/clay
for s in "$@"; do
  tag=shot${s}_clay
  echo "=== $tag $(date +%H:%M:%S)"
  $PY blender/previz.py --shot $s --clay --res 1280x720 --samples 6 --out "$OUT" 2>&1 | grep -E "^DONE|Error:|Traceback"
  ffmpeg -v error -y -framerate 24 -start_number 1 -i "$OUT/$tag/%04d.jpg" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart "public/blender/clay/shot${s}.mp4" && echo "encoded $tag"
done
echo "ALL DONE $(date +%H:%M:%S)"
