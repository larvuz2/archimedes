#!/usr/bin/env bash
# Clay passes for photoreal generation (v6.4+): the Blender shots as untextured grey geometry, same camera and motion, no
# materials, sky or spray (blender/previz.py --clay). Seedance takes only the camera and motion from these; the look comes from
# the approved frame. Resumable.  Usage: blender/render_clay.sh 07 09 r2 t1 10 10:ir 10h i1 z1
# "10:ir" renders the shot's thermal camera (its IR plate uses a different camera); a plate that starts mid-scene (first_frame)
# is encoded from its first rendered frame, so the clay video lines up frame for frame with the plate.
set -uo pipefail
cd "$(dirname "$0")/.."
PY=/opt/venv-blender/bin/python; OUT=blender/out; mkdir -p public/blender/clay
for spec in "$@"; do
  s=${spec%%:*}; ir=""; suffix=""
  [ "$spec" != "$s" ] && ir="--ir" && suffix="_ir"
  tag=shot${s}${suffix}_clay
  echo "=== $tag $(date +%H:%M:%S)"
  $PY blender/previz.py --shot $s --clay $ir --res 1280x720 --samples 6 --out "$OUT" 2>&1 | grep -E "^DONE|Error:|Traceback"
  first=$(ls "$OUT/$tag" | grep -E '^[0-9]{4}\.jpg$' | sort | head -1 | sed 's/\.jpg//; s/^0*//')
  ffmpeg -nostdin -v error -y -framerate 24 -start_number "$first" -i "$OUT/$tag/%04d.jpg" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p \
    -movflags +faststart "public/blender/clay/shot${s}${suffix}.mp4" && echo "encoded $tag from frame $first"
done
echo "ALL DONE $(date +%H:%M:%S)"
