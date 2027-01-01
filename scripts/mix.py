"""Mix voice, music and effects: music ducks under the voice, loudness and peak land on target.

  python3 scripts/mix.py --voice voice.wav --music music.wav --sfx sfx.wav --out mix.wav [--lufs -14] [--music-gain .35]

Prints how far the voice sits above the music (aim for 10-14 dB) and the finished loudness.
"""
import argparse
import os
import tempfile

import numpy as np

from _lib import db, duration, pcm, run


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--voice', required=True)
    p.add_argument('--music', required=True)
    p.add_argument('--sfx')
    p.add_argument('--out', required=True)
    p.add_argument('--lufs', type=float, default=-14)
    p.add_argument('--music-gain', type=float, default=.35)
    p.add_argument('--sfx-gain', type=float, default=.75)
    a = p.parse_args()
    dur = max(duration(a.voice), duration(a.music))
    with tempfile.TemporaryDirectory() as d:
        v, m = os.path.join(d, 'v.wav'), os.path.join(d, 'm.wav')
        fx = ['-i', a.sfx] if a.sfx else []
        g = ('[0:a]aformat=channel_layouts=stereo,apad,atrim=0:{d},highpass=f=80,equalizer=f=3500:t=q:w=1:g=2,'
             'acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume=2,asplit=3[v][key][vo];'
             '[1:a]aformat=channel_layouts=stereo,volume={mg}[m];'
             '[m][key]sidechaincompress=threshold=0.045:ratio=3.2:attack=25:release=450,asplit=2[md][mo];').format(d=f'{dur:.3f}', mg=a.music_gain)
        g += f'[2:a]aformat=channel_layouts=stereo,volume={a.sfx_gain}[f];[v][md][f]amix=inputs=3:normalize=0' if a.sfx else '[v][md]amix=inputs=2:normalize=0'
        # the AAC encoder adds about 1 dB of peak, so leave room for it here
        g += f',loudnorm=I={a.lufs}:TP=-2.5:LRA=9,aresample=48000,atrim=0:{dur:.3f}[o]'
        run('ffmpeg', '-y', '-v', 'error', '-i', a.voice, '-i', a.music, *fx, '-filter_complex', g, '-map', '[o]', a.out, '-map', '[vo]', v, '-map', '[mo]', m)
        x, y = pcm(v), pcm(m)
    n, w = min(len(x), len(y)), 1600
    talk = [i for i in range(0, n - w, w) if db(x[i:i + w]) > -40]
    if talk:
        gap = np.array([db(x[i:i + w]) - db(y[i:i + w]) for i in talk])
        print(f'voice over music: median {np.median(gap):.1f} dB, lowest tenth {np.percentile(gap, 10):.1f} dB (aim for 10-14)')
    log = run('ffmpeg', '-hide_banner', '-nostats', '-i', a.out, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-', text=True).stderr
    t = log[log.rfind('Summary:'):]
    print(f"{a.out}: {t.split('I:')[1].split()[0]} LUFS, true peak {t.split('Peak:')[1].split()[0]} dBTP")


if __name__ == '__main__':
    main()
