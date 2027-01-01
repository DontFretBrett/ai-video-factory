"""After a small fix, prove nothing else changed: compare every frame of two renders.

  python3 scripts/frame_diff.py before.mp4 after.mp4 [--threshold .985]

Lists the time spans that look different. Also says whether the sound is identical.
"""
import argparse
import os
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor

from _lib import duration, run


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('before')
    p.add_argument('after')
    p.add_argument('--threshold', type=float, default=.985)
    a = p.parse_args()
    d1, d2 = duration(a.before), duration(a.after)
    if abs(d1 - d2) > .05:
        print(f'lengths differ: {d1:.2f}s and {d2:.2f}s')
    parts, total = 4, min(d1, d2)
    step = total / parts
    with tempfile.TemporaryDirectory() as tmp:
        def part(i):
            log = f'{i}.txt'
            cut = ['-ss', f'{i * step:.4f}', '-t', f'{step:.4f}']
            g = '[0:v]scale=640:-2,settb=AVTB,setpts=PTS-STARTPTS[a];[1:v]scale=640:-2,settb=AVTB,setpts=PTS-STARTPTS[b];[a][b]ssim=stats_file=' + log
            run('ffmpeg', '-v', 'error', *cut, '-i', os.path.abspath(a.before), *cut, '-i', os.path.abspath(a.after), '-an', '-filter_complex', g,
                '-f', 'null', '-', cwd=tmp)
            vals = [float(m) for m in re.findall(r'All:([\d.]+)', open(os.path.join(tmp, log)).read())]
            return [(i * step + n * step / max(1, len(vals)), v) for n, v in enumerate(vals)]
        with ThreadPoolExecutor(parts) as ex:
            frames = [f for p_ in ex.map(part, range(parts)) for f in p_]
    spans = []
    for t, v in frames:
        if v < a.threshold:
            if spans and t - spans[-1][1] < .2:
                spans[-1][1], spans[-1][2] = t, min(spans[-1][2], v)
            else:
                spans.append([t, t, v])
    print(f'{len(frames)} frames compared')
    print('different: ' + (', '.join(f'{s:.2f}-{e:.2f}s (match {v:.3f})' for s, e, v in spans) or 'nothing visible'))
    md5 = [run('ffmpeg', '-v', 'error', '-i', f, '-map', '0:a?', '-c', 'copy', '-f', 'md5', '-').stdout if has_audio(f) else b'' for f in (a.before, a.after)]
    print('sound: ' + ('identical' if md5[0] == md5[1] else 'different'))


def has_audio(f):
    return bool(run('ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', f).stdout.strip())


if __name__ == '__main__':
    main()
