#!/bin/bash
# Cut the subject out of a photo. macOS 14+.   scripts/mac/cutout_photo.sh photo.jpg cutout.png
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); bin=${TMPDIR:-/tmp}/avf-cutout
[ "$bin" -nt "$here/cutout.swift" ] || swiftc -O -o "$bin" "$here/cutout.swift"
"$bin" "$1=$2"
