"""Small helpers shared by the scripts. Python 3.12+, FFmpeg on PATH."""
import json
import os
import subprocess
import sys

import numpy as np


def run(*args, **kw):
    """Run a command, return the completed process, and show FFmpeg's own message if it fails."""
    p = subprocess.run([str(a) for a in args], capture_output=True, **kw)
    if p.returncode:
        err = p.stderr if isinstance(p.stderr, str) else p.stderr.decode(errors='replace')
        sys.exit(f'command failed: {args[0]} …\n{err[-1500:]}')
    return p


def pcm(path, sr=16000, start=None, dur=None):
    """Mono float samples in -1..1."""
    cut = (['-ss', f'{start:.4f}'] if start is not None else []) + (['-t', f'{dur:.4f}'] if dur is not None else [])
    raw = run('ffmpeg', '-v', 'error', *cut, '-i', path, '-vn', '-ac', '1', '-ar', sr, '-f', 'f32le', '-').stdout
    return np.frombuffer(raw, '<f4').astype(float)


def db(x):
    return float(20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-9)) if len(x) else -180.0


def probe(path):
    return json.loads(run('ffprobe', '-v', 'error', '-show_entries',
                          'format=duration,size:stream=codec_type,codec_name,width,height,channels,pix_fmt,avg_frame_rate',
                          '-of', 'json', path, text=True).stdout)


def duration(path):
    return float(probe(path)['format']['duration'])


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)


def secret(env, *files):
    """Read a credential from the environment or a local file. Never print it."""
    if os.environ.get(env):
        return os.environ[env].strip()
    for f in files:
        f = os.path.expanduser(f)
        if os.path.exists(f):
            return open(f, encoding='utf-8').read().strip()
    sys.exit(f'{env} is not set. Put it in your shell environment{" or " + files[0] if files else ""}. '
             'Do not paste it into a chat, a prompt or a file in this repo.')
