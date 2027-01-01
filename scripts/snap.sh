#!/bin/bash
# Contact sheets of exact moments, one browser per batch, in parallel. Run inside the project folder.
#   scripts/snap.sh look 1,3.5,7 12,14.2,18     → build/look1.jpg build/look2.jpg
set -u
here=$(cd "$(dirname "$0")" && pwd); p=$1; shift; i=0; mkdir -p build/snap
for b in "$@"; do i=$((i+1)); (
  d=$PWD/build/snap/$p$i; rm -rf "$d"
  "$here/hf.sh" snapshot --no-end --describe false --timeout 20000 --at "$b" -o "$d" >"build/snap/$p$i.log" 2>&1
  n=$(find "$d" -name 'frame*.png' 2>/dev/null | wc -l | tr -d ' ')
  [ "$n" -gt 0 ] || { echo "$p$i: no frames, see build/snap/$p$i.log"; exit 1; }
  ffmpeg -v error -y -pattern_type glob -i "$d/frame*.png" -vf "scale=850:-2,tile=3x$(((n+2)/3)):padding=6" -frames:v 1 "build/$p$i.jpg"; echo "build/$p$i.jpg: $n frames"
) & done; wait
