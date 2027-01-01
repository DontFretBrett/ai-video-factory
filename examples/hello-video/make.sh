#!/bin/bash
# Render the example from start to finish.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd)
work=$here/build/project; mkdir -p "$work/assets"
cp "$here/index.html" "$work/index.html"
gsap=3.15.1
if ! grep -q "GSAP $gsap" "$work/assets/gsap.min.js" 2>/dev/null; then
  tmp=$(mktemp -d); (cd "$tmp" && npm pack --silent "gsap@$gsap" >/dev/null && tar xzf "gsap-$gsap.tgz")
  cp "$tmp/package/dist/gsap.min.js" "$work/assets/"; rm -rf "$tmp"
fi
python3 "$root/scripts/score.py" "$here/arrangement.json" "$here/build/score.wav"
ffmpeg -v error -y -i "$here/build/score.wav" -af "loudnorm=I=-14:TP=-2.5:LRA=9,aresample=48000" "$work/assets/mix.wav"
cd "$work"
"$root/scripts/hf.sh" check
"$root/scripts/hf.sh" render --quality looks --fps 30 --output "$here/build/hello.mp4"
python3 "$root/scripts/qa.py" "$here/build/hello.mp4" --size 1920x1080 --duration 16 --soundtrack assets/mix.wav
ffmpeg -v error -y -i "$here/build/hello.mp4" -vf "select='eq(n,27)+eq(n,95)+eq(n,215)+eq(n,312)+eq(n,358)+eq(n,450)',scale=640:-2,tile=3x2:padding=6:color=white" -fps_mode vfr -frames:v 1 -q:v 3 "$here/build/sheet.jpg"
echo "Done: $here/build/hello.mp4"
