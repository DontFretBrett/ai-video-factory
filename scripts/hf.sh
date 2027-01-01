#!/bin/sh
# HyperFrames at a pinned version, telemetry off, reusing a headless browser if one is installed.
#   scripts/hf.sh check | snapshot --at 1,3.5 | render --quality looks --fps 30 --output out.mp4   (run inside the project folder)
export DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1
if [ -z "$HYPERFRAMES_BROWSER_PATH" ]; then
  for d in "$HOME/Library/Caches/ms-playwright" "$HOME/.cache/ms-playwright"; do
    for f in "$d"/chromium_headless_shell-*/*/chrome-headless-shell "$d"/chromium_headless_shell-*/*/headless_shell; do
      [ -x "$f" ] && HYPERFRAMES_BROWSER_PATH=$f
    done
  done
  [ -n "$HYPERFRAMES_BROWSER_PATH" ] && export HYPERFRAMES_BROWSER_PATH
fi
exec npx -y "hyperframes@${HYPERFRAMES_VERSION:-0.8.184}" "$@"
