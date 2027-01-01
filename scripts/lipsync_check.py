"""Prove that footage in a render still matches its source: compare movement in the face area, frame by frame.

  python3 scripts/lipsync_check.py render.mp4 checks.json [--fps 30]

checks.json: {"guest-claim": {"source": "sources/interview.mp4", "source_at": 73.72, "render_at": 12.0,
                              "dur": 4.5, "crop": "420:420:1040:80"}, ...}
"crop" is w:h:x:y around the face in a 1920x1080 frame. Reports the offset in frames and the match strength (0-1).
Within 2 frames is good. A strength under 0.5 means the check could not tell, not that the clip is out of sync.
"""
import argparse
import re
import sys

import numpy as np

from _lib import load, run


def motion(path, at, dur, crop, fps):
    vf = f'fps={fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,crop={crop},scale=64:64,format=gray'
    raw = run('ffmpeg', '-v', 'error', '-ss', f'{max(0, at):.4f}', '-i', path, '-t', f'{dur:.3f}', '-an', '-vf', vf, '-f', 'rawvideo', '-').stdout
    return np.abs(np.diff(np.frombuffer(raw, np.uint8).reshape(-1, 64, 64).astype(float), axis=0)).mean((1, 2))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('render')
    p.add_argument('checks')
    p.add_argument('--fps', type=int, default=30)
    a = p.parse_args()
    late, slack = [], 9
    for k, c in load(a.checks).items():
        if not re.fullmatch(r'\d+:\d+:\d+:\d+', c['crop']):
            sys.exit(f'{k}: crop must be w:h:x:y')
        pad = slack / a.fps
        if c['source_at'] < pad:
            c = {**c, 'source_at': c['source_at'] + pad, 'render_at': c['render_at'] + pad, 'dur': c['dur'] - pad}
        x = motion(a.render, c['render_at'], c['dur'], c['crop'], a.fps)
        y = motion(c['source'], c['source_at'] - pad, c['dur'] + 2 * pad, c['crop'], a.fps)
        z = lambda v: (v - v.mean()) / (v.std() + 1e-9)
        n = len(x)
        fits = [(float((z(x) * z(y[o:o + n])).mean()), o - slack) for o in range(len(y) - n + 1)]
        if n < 10 or not fits:
            print(f'{k}: too short to check')
            continue
        m, o = max(fits)
        verdict = 'could not tell' if m < .5 else 'ok' if abs(o) <= 2 else 'OUT OF SYNC'
        late += [k] if verdict == 'OUT OF SYNC' else []
        print(f'{k}: {o:+d} frames, match {m:.2f}  {verdict}')
    sys.exit(1 if late else 0)


if __name__ == '__main__':
    main()
