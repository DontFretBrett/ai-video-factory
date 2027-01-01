"""Check what this computer can do before you start.  python3 scripts/doctor.py"""
import glob
import importlib.util
import os
import platform
import shutil
import subprocess
import sys


def out(*a):
    try:
        return subprocess.run(a, capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ''


def main():
    bad = []

    def row(ok, name, note, need=True):
        print(f"{'ok  ' if ok else 'MISS' if need else 'opt '}  {name:22} {note}")
        if need and not ok:
            bad.append(name)

    print('Required')
    row(sys.version_info >= (3, 12), 'Python 3.12+', platform.python_version() + ('' if sys.version_info >= (3, 12) else ' is too old; see "Get started" in the README'))
    row(importlib.util.find_spec('numpy') is not None, 'numpy', 'pip install -r requirements.txt')
    row(importlib.util.find_spec('PIL') is not None, 'Pillow', 'pip install -r requirements.txt')
    node = out('node', '--version')
    row(bool(node) and int(node.lstrip('v').split('.')[0]) >= 22, 'Node 22+', node or 'https://nodejs.org')
    for t in ('ffmpeg', 'ffprobe'):
        row(bool(shutil.which(t)), t, 'macOS: brew install ffmpeg · Debian/Ubuntu: apt install ffmpeg')
    enc = out('ffmpeg', '-hide_banner', '-encoders')
    row('libx264' in enc, 'ffmpeg libx264', 'needed for every export')

    print('\nOptional (each unlocks something)')
    row('libvpx-vp9' in enc, 'ffmpeg libvpx-vp9', 'people cut out of video with transparency', False)
    shells = [p for d in ('~/Library/Caches/ms-playwright', '~/.cache/ms-playwright')
              for p in glob.glob(os.path.expanduser(d) + '/chromium_headless_shell-*/*/*headless*shell*') if os.access(p, os.X_OK)]
    row(bool(shells), 'headless browser', 'found' if shells else 'HyperFrames downloads one, or: npx playwright install chromium', False)
    row(bool(shutil.which('uvx')), 'uv / uvx', 'runs whisper and depth models without installing them', False)
    row(platform.system() == 'Darwin' and bool(shutil.which('swiftc')), 'macOS Vision cut-outs', 'scripts/mac (other systems: use rembg)', False)
    for env, f, use in (('ELEVENLABS_API_KEY', '~/.config/elevenlabs/api_key', 'AI narration (paid)'), ('FAL_KEY', None, 'AI video clips and lip sync (paid)')):
        have = bool(os.environ.get(env)) or bool(f and os.path.exists(os.path.expanduser(f)))
        row(have, env, use + (' · set' if have else ' · not set'), False)
    print('\n' + ('Ready.' if not bad else 'Install first: ' + ', '.join(bad)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
