"""Cut quotes out of long footage: edges snap to the quietest moment nearby, picture gets handles, sound gets cleaned.

  python3 scripts/cut_clips.py cuts.json clips --size 1920x1080 --fps 30

cuts.json: {"guest-claim": {"file": "sources/interview.mp4", "in": 73.72, "out": 79.42}, ...}
Writes <id>.mp4 (silent, with extra picture before and after so a shot can never run out), <id>.wav (exactly the quote)
and clips.json. "pre" is how many seconds of picture come before the quote: start the video there to stay in sync.
"""
import argparse
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from _lib import duration, load, pcm, run, save

CLEAN = ('highpass=f=85,afftdn=nr=10:nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3600:t=q:w=1:g=2.5,'
         'acompressor=threshold=-22dB:ratio=3:attack=6:release=140:makeup=2')


def snap(path, t, total, reach=.07):
    """Move a cut up to `reach` seconds to the quietest 20 ms, preferring to stay close."""
    if t < reach + .03 or t > total - reach - .03:
        return t
    x, w, hop = pcm(path, 16000, t - reach, 2 * reach), 320, 80
    e = [np.mean(x[i:i + w] ** 2) for i in range(0, len(x) - w, hop)]
    if not e:
        return t
    mid = (len(x) / 2 - w / 2) / hop
    k = min(range(len(e)), key=lambda i: 10 * np.log10(e[i] + 1e-9) + abs(i - mid) * .35)
    return round(t - reach + (k * hop + w / 2) / 16000, 3)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cuts')
    p.add_argument('out')
    p.add_argument('--size', default='1920x1080')
    p.add_argument('--fps', type=int, default=30)
    p.add_argument('--before', type=float, default=.5)
    p.add_argument('--after', type=float, default=1.4)
    a = p.parse_args()
    w, h = a.size.split('x')
    os.makedirs(a.out, exist_ok=True)

    def one(item):
        k, c = item
        f, total = c['file'], duration(c['file'])
        s, e = snap(f, c['in'], total), snap(f, c['out'], total)
        if not 0 <= s < e <= total + .05:
            raise SystemExit(f'{k}: in/out {s}-{e} is outside the {total:.1f}s source')
        lead, tail, d = min(a.before, s), min(a.after, max(0, total - e)), e - s
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{s - lead:.3f}', '-i', f, '-t', f'{lead + d + tail:.3f}', '-an', '-vf',
            f'fps={a.fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1,format=yuv420p',
            '-c:v', 'libx264', '-crf', 14, '-preset', 'fast', '-g', 15, '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
            os.path.join(a.out, k + '.mp4'))
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-i', f, '-t', f'{d:.3f}', '-vn', '-af',
            f'{CLEAN},loudnorm=I=-17:TP=-2:LRA=7,aresample=48000,afade=t=in:d=0.015,afade=t=out:st={max(0, d - .03):.3f}:d=0.03', '-ac', 1,
            os.path.join(a.out, k + '.wav'))
        return k, {'file': f, 'in': s, 'out': e, 'dur': round(d, 3), 'pre': round(lead, 3), 'picture': round(lead + d + tail, 3)}

    with ThreadPoolExecutor(4) as ex:
        meta = dict(ex.map(one, load(a.cuts).items()))
    save(os.path.join(a.out, 'clips.json'), meta)
    for k, m in meta.items():
        print(f"{k}: {m['dur']:.2f}s of speech, {m['pre']:.2f}s before, {m['picture'] - m['pre'] - m['dur']:.2f}s after")


if __name__ == '__main__':
    main()
