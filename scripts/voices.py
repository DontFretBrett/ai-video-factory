"""Let a person pick a narrator by ear.

  python3 scripts/voices.py list                                       # free: voices on your ElevenLabs account
  python3 scripts/voices.py sample ID1 ID2 ID3 --text "A line from the script." --max-chars 400 --out samples

Every sample reads the same line, so the only difference is the voice. Existing samples are never bought again.
"""
import argparse
import json
import os
import re
import sys
import urllib.request

from _lib import secret

API = 'https://api.elevenlabs.io'


def call(path, body=None):
    h = {'xi-api-key': secret('ELEVENLABS_API_KEY', '~/.config/elevenlabs/api_key'), 'Content-Type': 'application/json'}
    return urllib.request.urlopen(urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers=h), timeout=90).read()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('command', choices=('list', 'sample'))
    p.add_argument('ids', nargs='*')
    p.add_argument('--text', default='')
    p.add_argument('--model', default='eleven_multilingual_v2')
    p.add_argument('--max-chars', type=int)
    p.add_argument('--out', default='voice-samples')
    a = p.parse_args()
    if a.command == 'list':
        for v in json.loads(call('/v1/voices'))['voices']:
            print(v['voice_id'], v['name'], ' '.join(str(x) for x in (v.get('labels') or {}).values()), sep='  ')
        return
    if not a.ids or not a.text:
        sys.exit('sample needs voice IDs and --text')
    for i in a.ids:
        if not re.fullmatch(r'[A-Za-z0-9]+', i):
            sys.exit(f'not a voice ID: {i}')
    todo = [(n, i) for n, i in enumerate(a.ids, 1) if not os.path.exists(f'{a.out}/{n}-{i}.mp3')]
    need = len(todo) * len(a.text)
    print(f'{need} characters to buy')
    if need and (a.max_chars is None or need > a.max_chars):
        sys.exit('Get approval, then pass --max-chars with at least that number')
    os.makedirs(a.out, exist_ok=True)
    for n, i in todo:
        audio = call(f'/v1/text-to-speech/{i}?output_format=mp3_44100_128', {'text': a.text, 'model_id': a.model})
        with open(f'{a.out}/{n}-{i}.mp3', 'wb') as f:
            f.write(audio)
        print('wrote', f'{a.out}/{n}-{i}.mp3')


if __name__ == '__main__':
    main()
