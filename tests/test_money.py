"""Nothing may be bought without an approved limit, and nothing may be bought twice."""
import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from conftest import SCRIPTS, ff


@pytest.fixture
def server(tmp_path):
    ff('-f', 'lavfi', '-i', "aevalsrc='0.4*sin(2*PI*200*t)*gt(t,0.2)*lt(t,1.5)':s=44100:d=1.8", tmp_path / 'tts.mp3')
    audio = (tmp_path / 'tts.mp3').read_bytes()
    calls = []

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def reply(self, data, raw=False):
            b = data if raw else json.dumps(data).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b)

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            calls.append((self.path, body, self.headers.get('Authorization')))
            base = f'http://127.0.0.1:{self.server.server_port}'
            if 'text-to-speech' in self.path:
                t = body['text']
                s = [.2 + 1.3 * i / len(t) for i in range(len(t))]
                self.reply({'audio_base64': base64.b64encode(audio).decode(), 'alignment': {
                    'characters': list(t), 'character_start_times_seconds': s, 'character_end_times_seconds': [x + .01 for x in s]}})
            else:
                self.reply({'request_id': 'r1', 'status_url': base + '/status', 'response_url': base + '/result'})

        def do_GET(self):
            calls.append((self.path, None, self.headers.get('Authorization')))
            base = f'http://127.0.0.1:{self.server.server_port}'
            answers = {'/status': {'status': 'COMPLETED'}, '/result': {'video': {'url': base + '/file.mp4'}}}
            self.reply(answers.get(self.path, b'video'), raw=self.path not in answers)

    s = HTTPServer(('127.0.0.1', 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{s.server_port}', calls
    s.shutdown()


def test_fal_job_budget_receipts_and_key_handling(script, server, tmp_path):
    url, calls = server
    env = {'FAL_QUEUE_URL': url, 'FAL_KEY': 'test-key'}
    (tmp_path / 'project.json').write_text('{"budget_usd": 1.0}')
    (tmp_path / 'p.json').write_text('{"prompt": "a street"}')
    job = lambda take, cost, **k: script('fal_job.py', 'submit', take, '--endpoint', 'x/y', '--payload', 'p.json', '--estimate', cost, env=env, cwd=tmp_path, **k)
    job('S01', .6)
    assert len(calls) == 1
    assert 'already submitted' in job('S01', .1, ok=False)
    assert 'over budget' in job('S02', .5, ok=False)
    assert len(calls) == 1, 'a refused job must not reach the network'
    assert '$0.60' in script('fal_job.py', 'spent', cwd=tmp_path)
    script('fal_job.py', 'fetch', 'S01', '--every', .1, env=env, cwd=tmp_path)
    assert (tmp_path / 'clips' / 'S01.mp4').read_bytes() == b'video'
    assert next(a for p, _, a in calls if p == '/file.mp4') is None, 'the key must not go to the download host'
    assert 'test-key' not in ''.join(f.read_text() for f in (tmp_path / 'logs').iterdir())


def test_narration_limit_cache_and_captions(server, tmp_path, monkeypatch, capsys):
    import importlib
    import sys
    monkeypatch.syspath_prepend(SCRIPTS)
    narrate = importlib.import_module('narrate')
    url, calls = server
    monkeypatch.setattr(narrate, 'API', url)
    monkeypatch.setenv('ELEVENLABS_API_KEY', 'test-key')
    cfg = {'voice_id': 'v', 'model_id': 'm', 'voice_settings': {}, 'lines': {
        'a': {'text': 'Hello there viewer.', 'captions': {'wide': ['Hello there', 'viewer.']}},
        'b': {'text': 'Meet Nguyen today.', 'say': 'Meet Win today.', 'captions': {'wide': ['Meet Nguyen today.']}}}}
    p = tmp_path / 'n.json'
    p.write_text(json.dumps(cfg))
    for flags in ((), ('--max-chars', '5')):
        with pytest.raises(SystemExit):
            narrate.prepare(str(p), *flags)
    assert not calls
    narrate.prepare(str(p), '--max-chars', '100')
    assert len(calls) == 2
    narrate.prepare(str(p))
    assert len(calls) == 2, 'cached lines are free'
    (tmp_path / 't.json').write_text(json.dumps({'name': 'x', 'duration': 5, 'caption_style': 'wide', 'lines': [['a', .2], ['b', 2.5]]}))
    narrate.mix(str(p), str(tmp_path / 't.json'))
    srt = (tmp_path / 'x.srt').read_text()
    assert 'Nguyen' in srt and 'Win ' not in srt and srt.count('-->') == 3
    assert 'test-key' not in capsys.readouterr().out
    sys.modules.pop('narrate', None)


def test_voices_needs_a_limit(script, tmp_path):
    out = script('voices.py', 'sample', 'abc', '--text', 'hello', ok=False, env={'ELEVENLABS_API_KEY': 'x'}, cwd=tmp_path)
    assert 'Get approval' in out
