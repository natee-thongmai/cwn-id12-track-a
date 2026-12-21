#!/bin/sh
set -eu
cd "${1:-.}"
for phase in train eval; do
  [ -f "frames/${phase}_0001.jpg" ] || { echo "missing $phase frames" >&2; exit 1; }
  ffmpeg -v error -y -framerate 1 -i "frames/${phase}_%04d.jpg" -vf scale=1280:-2 -c:v libx264 -crf 28 -preset slow -pix_fmt yuv420p -f mp4 "${phase}.tmp.mp4"
  ffprobe -v error "${phase}.tmp.mp4"
  mv "${phase}.tmp.mp4" "${phase}.mp4"
done
