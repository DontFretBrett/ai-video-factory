#!/bin/bash
# Cut the person out of a clip, with transparency, so text can sit behind them. macOS only.
#   scripts/mac/cutout_video.sh clips/guest.mp4 clips/guest-cut.webm
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); bin=${TMPDIR:-/tmp}/avf-matte
[ "$bin" -nt "$here/matte.swift" ] || swiftc -O -o "$bin" "$here/matte.swift"
read -r size rate < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$1" | awk -F, '{print $1"x"$2, $3}')
"$bin" "$1" | ffmpeg -v error -y -i "$1" -f rawvideo -pix_fmt gray -s "$size" -r "$rate" -i - -filter_complex \
  "[1:v]tmix=frames=3:weights='1 2 1',gblur=sigma=1.2,curves=all='0/0 0.25/0.08 0.75/0.95 1/1'[m];[0:v][m]alphamerge,format=yuva420p" \
  -an -c:v libvpx-vp9 -crf 14 -b:v 0 -row-mt 1 -cpu-used 3 -g 15 -auto-alt-ref 0 "$2"
echo "$2"
