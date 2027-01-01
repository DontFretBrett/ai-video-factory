"""Make delivery copies from a finished master. Never overwrites.

  python3 scripts/export.py phone   master.mp4 exports/v1-phone.mp4           # small 720p copy to text or email
  python3 scripts/export.py youtube master.mp4 exports/v1-youtube.mp4         # 1080p at a sensible size
  python3 scripts/export.py short   master.mp4 exports/short1.mp4 --start 42 --seconds 20 --centre .62
  python3 scripts/export.py swap-audio master.mp4 exports/v2.mp4 --audio mix.wav   # new sound, picture untouched

"short" crops a 9:16 slice; --centre is where the person is, 0 left to 1 right. Burned-in captions will be cut off, so
render Shorts from a version without captions or lay the scene out again in 9:16.
"""
import argparse
import os
import sys

from _lib import probe, run

X = ['-pix_fmt', 'yuv420p', '-ar', 48000, '-ac', 2, '-movflags', '+faststart']


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('kind', choices=('phone', 'youtube', 'short', 'swap-audio'))
    p.add_argument('src')
    p.add_argument('dst')
    p.add_argument('--start', type=float, default=0)
    p.add_argument('--seconds', type=float, default=20)
    p.add_argument('--centre', type=float, default=.5)
    p.add_argument('--audio')
    a = p.parse_args()
    if os.path.exists(a.dst):
        sys.exit(f'{a.dst} exists; use a new version name')
    os.makedirs(os.path.dirname(os.path.abspath(a.dst)), exist_ok=True)
    v = next(s for s in probe(a.src)['streams'] if s['codec_type'] == 'video')
    fit = lambda long: f"scale={f'{long}:-2' if v['width'] >= v['height'] else f'-2:{long}'}:flags=lanczos,setsar=1"
    ff = ['ffmpeg', '-v', 'error', '-n']
    if a.kind == 'phone':
        run(*ff, '-i', a.src, '-vf', fit(1280), '-c:v', 'libx264', '-profile:v', 'high', '-crf', 24, '-c:a', 'aac', '-b:a', '128k', *X, a.dst)
    elif a.kind == 'youtube':
        run(*ff, '-i', a.src, '-vf', fit(1920), '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-crf', 17, '-maxrate', '16M', '-bufsize', '32M',
            '-c:a', 'aac', '-b:a', '256k', *X, a.dst)
    elif a.kind == 'short':
        if v['width'] < v['height']:
            sys.exit('the source is already vertical')
        run(*ff, '-ss', a.start, '-i', a.src, '-t', a.seconds, '-vf',
            f"crop=ih*9/16:ih:'min(max(iw*{a.centre}-ih*9/32,0),iw-ih*9/16)':0,scale=1080:1920:flags=lanczos,setsar=1",
            '-c:v', 'libx264', '-crf', 18, '-c:a', 'aac', '-b:a', '192k', *X, a.dst)
    else:
        if not a.audio:
            sys.exit('swap-audio needs --audio')
        run(*ff, '-i', a.src, '-i', a.audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', 48000, '-movflags', '+faststart', a.dst)
    print(f'{a.dst}: {os.path.getsize(a.dst) / 1048576:.1f} MiB')


if __name__ == '__main__':
    main()
