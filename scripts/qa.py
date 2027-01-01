"""Measurable checks on a finished export. Prints one line per check and exits non-zero on failure.

  python3 qa.py video.mp4 --size 1080x1350 --duration 63 \
      [--lufs -14] [--soundtrack mix.wav] [--narration name.narration.wav --captions name.captions.json] \
      [--phone-sheet out.png --at 3,7,13.5,26]

Checks: container/streams, duration, size, loudness (--lufs ±0.7) and true peak (≤ −1.0 dBTP), audio offset
against the soundtrack, black or frozen stretches, last frame not blank, stray short sounds in the narration, captions covering speech.
--phone-sheet writes frames scaled to a 390-pt phone width (780 px) for you to look at.
Tone, pronunciation and taste still need a human listen.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile

import numpy as np


def sh(*a, **k):
    return subprocess.run(a, capture_output=True, **k)


def pcm(path, sr=8000):
    raw = sh('ffmpeg', '-loglevel', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(sr), '-f', 's16le', '-').stdout
    return np.frombuffer(raw, '<i2').astype(float)


def db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('video')
    p.add_argument('--size', required=True)
    p.add_argument('--duration', type=float, required=True)
    p.add_argument('--lufs', type=float, default=-14, help='loudness target: -14 for YouTube, -16 for quieter web video')
    p.add_argument('--max-freeze', type=float, default=2.5, help='longest still picture to accept, in seconds')
    p.add_argument('--soundtrack')
    p.add_argument('--narration')
    p.add_argument('--captions')
    p.add_argument('--phone-sheet')
    p.add_argument('--at', default='')
    a = p.parse_args()
    fails = []

    def check(name, ok, detail):
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
        if not ok:
            fails.append(name)

    info = json.loads(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,codec_name,width,height,channels',
                         '-of', 'json', a.video, text=True).stdout)
    v = next(s for s in info['streams'] if s['codec_type'] == 'video')
    au = [s for s in info['streams'] if s['codec_type'] == 'audio']
    check('size', f"{v['width']}x{v['height']}" == a.size, f"{v['width']}x{v['height']}")
    dur = float(info['format']['duration'])
    check('duration', abs(dur - a.duration) < 0.1, f'{dur:.2f}s')
    check('audio stream', len(au) == 1 and au[0].get('channels') == 2, str([(s['codec_name'], s.get('channels')) for s in au]))

    log = sh('ffmpeg', '-hide_banner', '-i', a.video, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-', text=True).stderr
    tail = log[log.rfind('Summary:'):]
    lufs, peak = float(tail.split('I:')[1].split()[0]), float(tail.split('Peak:')[1].split()[0])
    check('loudness', abs(lufs - a.lufs) <= 0.7, f'{lufs} LUFS (target {a.lufs:g})')
    check('true peak', peak <= -1.0, f'{peak} dBTP')

    if a.soundtrack:
        x, y = pcm(a.video), pcm(a.soundtrack)
        n = min(len(x), len(y))
        lags = list(range(-400, 401, 2))
        c = [np.dot(x[max(0, l):n + min(0, l)], y[max(0, -l):n - max(0, l)]) for l in lags]
        off = lags[int(np.argmax(c))] / 8
        check('audio sync', abs(off) <= 5, f'{off:.0f} ms vs soundtrack')

    log = sh('ffmpeg', '-hide_banner', '-nostats', '-i', a.video, '-an', '-vf', f'scale=480:-2,blackdetect=d=0.4,freezedetect=n=-60dB:d={a.max_freeze}',
             '-f', 'null', '-', text=True).stderr
    black, still = re.findall(r'black_start:([\d.]+)', log), re.findall(r'freeze_start: ([\d.]+)', log)
    check('no black gaps', not black, f'{black or "none"}')
    check('no frozen picture', not still, f'{still or "none"} over {a.max_freeze:g}s')

    raw = sh('ffmpeg', '-loglevel', 'error', '-sseof', '-0.2', '-i', a.video, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-').stdout
    last = np.frombuffer(raw, np.uint8)
    check('last frame not blank', len(last) > 0 and last.std() > 3, f'contrast {last.std() if len(last) else 0:.1f}')

    if a.narration:
        sr = 16000
        x = pcm(a.narration, sr)
        win = int(0.01 * sr)
        loud = np.array([db(x[i:i + win] / 32768) > -45 for i in range(0, len(x) - win, win)])
        bursts, i = [], 0
        while i < len(loud):
            if loud[i]:
                j = i
                while j < len(loud) and loud[j]:
                    j += 1
                if (j - i) < 25 and not loud[max(0, i - 20):i].any() and not loud[j:j + 20].any():
                    bursts.append(round(i / 100, 2))
                i = j
            else:
                i += 1
        check('no stray short sounds', not bursts, f'{bursts or "none"}')
        if a.captions:
            caps = json.load(open(a.captions))
            speech = np.array([loud[k:k + 5].any() for k in range(0, len(loud), 5)])   # 50 ms cells
            cov = np.zeros(len(speech), bool)
            for c in caps:
                cov[int(c['s'] / .05):int(c['e'] / .05) + 1] = True
            unc = float((speech & ~cov).sum() * .05)
            empty = [c['text'] for c in caps if not speech[int(c['s'] / .05):int(c['e'] / .05)].any()]
            check('speech captioned', unc <= 0.1, f'{unc:.2f}s uncaptioned')
            check('captions over speech', not empty, f'{empty or "all"}')

    if a.phone_sheet and a.at:
        with tempfile.TemporaryDirectory() as d:
            ts = [float(t) for t in a.at.split(',')]
            for k, t in enumerate(ts):
                sh('ffmpeg', '-loglevel', 'error', '-y', '-ss', str(t), '-i', a.video, '-frames:v', '1', '-vf', 'scale=780:-1', f'{d}/f{k:02}.png')
            sh('ffmpeg', '-loglevel', 'error', '-y', '-i', f'{d}/f%02d.png', '-vf', f'tile={len(ts)}x1:padding=6:color=black',
               '-frames:v', '1', a.phone_sheet)
        print(f'phone-width sheet → {a.phone_sheet} (look at it)')

    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
