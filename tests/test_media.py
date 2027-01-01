import json
import re

from conftest import ff


def test_cut_clips_keeps_sync_and_handles(script, media, write, tmp_path):
    cuts = write('cuts.json', {'a': {'file': str(media / 'talk.mp4'), 'in': 2.0, 'out': 5.6}, 'start': {'file': str(media / 'talk.mp4'), 'in': 0.0, 'out': 1.6}})
    script('cut_clips.py', cuts, tmp_path / 'clips')
    m = json.loads((tmp_path / 'clips' / 'clips.json').read_text())
    assert abs(m['a']['in'] - 2.0) <= .08 and abs(m['a']['out'] - 5.6) <= .08
    assert m['a']['pre'] == .5 and m['a']['picture'] > m['a']['dur'] + 1.5
    assert m['start']['pre'] == 0
    checks = write('checks.json', {'a': {'source': str(media / 'talk.mp4'), 'source_at': m['a']['in'], 'render_at': m['a']['pre'], 'dur': 2.5, 'crop': '600:600:600:200'}})
    assert ' ok' in script('lipsync_check.py', tmp_path / 'clips' / 'a.mp4', checks)
    late = write('late.json', {'a': {'source': str(media / 'talk.mp4'), 'source_at': m['a']['in'] + 6 / 30, 'render_at': m['a']['pre'], 'dur': 2.5, 'crop': '600:600:600:200'}})
    assert 'OUT OF SYNC' in script('lipsync_check.py', tmp_path / 'clips' / 'a.mp4', late, ok=False)


def test_mix_then_qa(script, media, tmp_path):
    out = script('mix.py', '--voice', media / 'voice.wav', '--music', media / 'music.wav', '--out', tmp_path / 'mix.wav')
    lufs, peak = float(re.search(r'(-[\d.]+) LUFS', out)[1]), float(re.search(r'true peak (-[\d.]+)', out)[1])
    assert abs(lufs + 14) < 1 and peak <= -1.5
    script('export.py', 'swap-audio', media / 'talk.mp4', tmp_path / 'v.mp4', '--audio', tmp_path / 'mix.wav')
    out = script('qa.py', tmp_path / 'v.mp4', '--size', '1920x1080', '--duration', 8, '--soundtrack', tmp_path / 'mix.wav')
    assert 'FAIL' not in out
    assert 'different' in script('frame_diff.py', media / 'talk.mp4', tmp_path / 'v.mp4')


def test_qa_catches_black_freeze_and_wrong_size(script, tmp_path):
    ff('-f', 'lavfi', '-i', 'color=black:s=640x360:r=30:d=4', '-f', 'lavfi', '-i', 'sine=d=4', '-ac', '2', '-pix_fmt', 'yuv420p', tmp_path / 'bad.mp4')
    out = script('qa.py', tmp_path / 'bad.mp4', '--size', '1920x1080', '--duration', 9, ok=False)
    for name in ('size', 'duration', 'no black gaps', 'no frozen picture', 'last frame not blank'):
        assert f'FAIL  {name}' in out


def test_frame_diff_finds_only_the_changed_moment(script, media, tmp_path):
    ff('-i', media / 'talk.mp4', '-vf', "drawbox=x=300:y=300:w=900:h=300:color=white:t=fill:enable='between(t,3,4)'", '-c:v', 'libx264', '-preset', 'ultrafast',
       '-crf', '14', '-c:a', 'copy', tmp_path / 'fixed.mp4')
    out = script('frame_diff.py', media / 'talk.mp4', tmp_path / 'fixed.mp4')
    spans = re.findall(r'([\d.]+)-([\d.]+)s \(match', out)
    assert len(spans) == 1 and abs(float(spans[0][0]) - 3) < .1 and abs(float(spans[0][1]) - 4) < .1
    assert 'sound: identical' in out


def test_exports(script, media, tmp_path):
    for kind, extra, size in (('phone', [], '1280x720'), ('short', ['--start', 1, '--seconds', 3, '--centre', .95], '1080x1920')):
        dst = tmp_path / f'{kind}.mp4'
        script('export.py', kind, media / 'talk.mp4', dst, *extra)
        assert f'PASS  size: {size}' in script('qa.py', dst, '--size', size, '--duration', 3 if extra else 8, ok=None)
        assert 'exists' in script('export.py', kind, media / 'talk.mp4', dst, *extra, ok=False)


def test_score_writes_music_and_refuses_wrong_notes(script, write, tmp_path):
    arr = {'bpm': 120, 'duration': 4, 'prog': ['Am', 'F'], 'arp': [0, 4], 'pulse': [0, 4], 'bells': [[.5, 76, .05]]}
    assert 'in key' in script('score.py', write('a.json', arr), tmp_path / 'a.wav')
    arr['bells'] = [[.5, 70, .05]]
    assert 'out-of-chord' in script('score.py', write('b.json', arr), tmp_path / 'b.wav', ok=False)
    assert not (tmp_path / 'b.wav').exists()


def test_smooth_move_has_no_jumps(script, tmp_path):
    import numpy as np
    import pytest
    pytest.importorskip('cv2')
    ff('-f', 'lavfi', '-i', 'testsrc2=s=1280x720:d=1', '-frames:v', '1', tmp_path / 's.png')
    script('smooth_move.py', tmp_path / 's.png', tmp_path / 'm.mp4', '--seconds', 2, '--pan', '0.04,0', '--size', '640x360')
    import subprocess
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(tmp_path / 'm.mp4'), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 360, 640).astype(float)
    step = np.abs(np.diff(f, axis=0)).mean((1, 2))
    assert len(f) == 60 and step.max() < 4 * np.median(step) + 1
