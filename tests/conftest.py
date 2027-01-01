import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'scripts')


def ff(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *[str(x) for x in a]], check=True)


@pytest.fixture
def script():
    """Run a script the way a person would."""
    def go(name, *args, ok=True, env=None, cwd=None):
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, name), *[str(a) for a in args]], capture_output=True, text=True, cwd=cwd,
                           env={**os.environ, **(env or {})})
        if ok is not None:
            assert (p.returncode == 0) == ok, p.stdout + p.stderr
        return p.stdout + p.stderr
    return go


@pytest.fixture(scope='session')
def media(tmp_path_factory):
    """A moving 8-second picture with a voice-like tone that pauses, plus music."""
    d = tmp_path_factory.mktemp('media')
    ff('-f', 'lavfi', '-i', 'testsrc2=s=1920x1080:r=30:d=8', '-f', 'lavfi', '-i',
       "aevalsrc='0.3*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*5*t))*lt(mod(t,2),1.6)':s=48000:d=8", '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p',
       '-c:a', 'aac', '-ac', '2', d / 'talk.mp4')
    ff('-i', d / 'talk.mp4', '-vn', '-ac', '1', d / 'voice.wav')
    ff('-f', 'lavfi', '-i', 'aevalsrc=0.3*sin(2*PI*330*t)+0.2*sin(2*PI*495*t):s=48000:d=8', '-ac', '2', d / 'music.wav')
    return d


@pytest.fixture
def write(tmp_path):
    def go(name, data):
        p = tmp_path / name
        p.write_text(json.dumps(data))
        return p
    return go
