"""Narration with ElevenLabs: timed TTS lines → trimmed clips + word timings → narration track + captions.

  python3 narrate.py cost narration.json               # free: how many characters a prepare would bill
  python3 narrate.py prepare narration.json --max-chars 2500   # generate (cached), trim → <out>/<id>.wav, words.json
  python3 narrate.py mix narration.json timeline.json  # place lines → <name>.narration.wav, .srt, .vtt, .captions.json

narration.json:
  {"voice_id": "...", "model_id": "eleven_multilingual_v2",
   "voice_settings": {"stability": .6, "similarity_boost": .75, "style": .05, "use_speaker_boost": true, "speed": .95},
   "out": "narration_clips",
   "lines": {"hook": {"text": "Choosing infrastructure for your AI agent?",
                      "captions": {"wide": ["Choosing infrastructure for your AI agent?"],
                                   "narrow": ["Choosing infrastructure", "for your AI agent?"]}}, ...}}
timeline.json:
  {"name": "promo-16x9", "duration": 63, "caption_style": "wide", "lines": [["hook", 0.25], ["evidence", 4.3], ...]}

A line may add "say": "…" when the spoken text needs phonetic spelling; captions keep "text" (same word count).
prepare refuses to run without --max-chars, so nothing is billed by surprise.

API key: $ELEVENLABS_API_KEY or ~/.config/elevenlabs/api_key. Generation is cached by voice+text+settings+context,
so re-timing a line is free. Changing a line also re-bills the line after it, because context is part of the cache key.
"""
import base64
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

from _lib import secret

API = 'https://api.elevenlabs.io'


def key():
    return secret('ELEVENLABS_API_KEY', '~/.config/elevenlabs/api_key')


def post(path, body):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(),
                                 headers={'xi-api-key': key(), 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def duration(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                capture_output=True, text=True, check=True).stdout)


def speech_segments(path, min_len=0.25):
    """(start, end) of speech, ignoring isolated islands shorter than min_len (e.g. a clipped next-line 'S')."""
    log = subprocess.run(['ffmpeg', '-i', path, '-af', 'silencedetect=n=-45dB:d=0.2', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    segs, cur = [], 0.0
    for line in log.splitlines():
        if 'silence_start: ' in line:
            segs.append((cur, float(line.split('silence_start: ')[1].split()[0])))
        elif 'silence_end: ' in line:
            cur = float(line.split('silence_end: ')[1].split()[0])
    total = duration(path)
    if cur < total:
        segs.append((cur, total))
    return [(a, b) for a, b in segs if b - a >= min_len]


def words_from_alignment(al):
    words, cur, start, end = [], '', None, None
    for ch, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if ch.isspace():
            if cur:
                words.append({'w': cur, 's': start, 'e': end})
            cur, start = '', None
            continue
        start = s if start is None else start
        cur += ch
        end = e
    if cur:
        words.append({'w': cur, 's': start, 'e': end})
    return words


def jobs(cfg_path):
    """Every line with its request body, cache path and whether it still has to be bought."""
    cfg = json.load(open(cfg_path))
    base = os.path.dirname(os.path.abspath(cfg_path))
    cache = os.path.join(base, 'narration_cache')
    todo, prev = [], ''
    for lid, line in cfg['lines'].items():
        body = {'text': line.get('say', line['text']), 'model_id': cfg['model_id'],
                'voice_settings': {**cfg['voice_settings'], **line.get('voice_settings', {})}, 'previous_text': prev}
        h = hashlib.sha1(json.dumps([cfg['voice_id'], body], sort_keys=True).encode()).hexdigest()[:16]
        mp3 = os.path.join(cache, f'{h}.mp3')
        todo.append((lid, line, body, mp3, os.path.join(cache, f'{h}.align.json'), not os.path.exists(mp3)))
        prev = line['text']
    return cfg, base, cache, todo


def cost(cfg_path):
    _, _, _, todo = jobs(cfg_path)
    new = sum(len(b['text']) for _, _, b, _, _, buy in todo if buy)
    print(f'{new} characters to buy; {sum(not t[5] for t in todo)} of {len(todo)} lines already cached')
    return new


def prepare(cfg_path, *flags):
    limit = int(flags[flags.index('--max-chars') + 1]) if '--max-chars' in flags else None
    new = cost(cfg_path)
    if new and limit is None:
        sys.exit('Get approval for that cost, then pass --max-chars N')
    if limit is not None and new > limit:
        sys.exit(f'{new} characters is over the approved limit of {limit}; nothing was generated')
    cfg, base, cache, todo = jobs(cfg_path)
    out = os.path.join(base, cfg.get('out', 'narration_clips'))
    os.makedirs(out, exist_ok=True)
    os.makedirs(cache, exist_ok=True)
    meta = {}
    for lid, line, body, mp3, al_path, buy in todo:
        if buy:
            data = post(f"/v1/text-to-speech/{cfg['voice_id']}/with-timestamps?output_format={cfg.get('output_format', 'mp3_44100_128')}", body)
            json.dump(data['alignment'], open(al_path, 'w'))
            open(mp3, 'wb').write(base64.b64decode(data['audio_base64']))
        words = words_from_alignment(json.load(open(al_path)))
        segs = speech_segments(mp3)
        start, end = max(0.0, segs[0][0] - 0.04), segs[-1][1] + 0.12
        wav = os.path.join(out, f'{lid}.wav')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-af',
                        f'atrim={start:.3f}:{end:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={end - start - 0.1:.3f}:d=0.1,aresample=48000',
                        '-ac', '1', wav], check=True)
        words = [{'w': w['w'], 's': round(w['s'] - start, 3), 'e': round(w['e'] - start, 3)} for w in words if w['s'] < end]
        if 'say' in line:
            shown = line['text'].split()
            if len(shown) != len(words):
                sys.exit(f'{lid}: "say" has {len(words)} words but "text" has {len(shown)}; they must match for captions')
            for q, x in zip(words, shown):
                q['w'] = x
        meta[lid] = {'text': line['text'], 'duration': round(end - start, 3), 'words': words}
        print(f'{lid:12} {end - start:5.2f}s  {line["text"]}')
    json.dump(meta, open(os.path.join(out, 'words.json'), 'w'), indent=1)
    print(f'new characters billed this run: {new}')


def ts(t, sep):
    m, s = divmod(t, 60)
    return f'{int(m // 60):02}:{int(m % 60):02}:{int(s):02}{sep}{int(round((s % 1) * 1000)):03}'


def mix(cfg_path, tl_path):
    cfg, tl = json.load(open(cfg_path)), json.load(open(tl_path))
    base = os.path.dirname(os.path.abspath(cfg_path))
    out = os.path.join(base, cfg.get('out', 'narration_clips'))
    meta = json.load(open(os.path.join(out, 'words.json')))
    inputs, filters, caps = [], [], []
    for i, (lid, at) in enumerate(tl['lines']):
        m = meta[lid]
        inputs += ['-i', os.path.join(out, f'{lid}.wav')]
        filters.append(f'[{i}:a]adelay={int(at * 1000)}:all=1[v{i}]')
        phrases, k = cfg['lines'][lid]['captions'][tl['caption_style']], 0
        assert ' '.join(phrases) == m['text'], f'{lid}: caption phrases must rejoin to the spoken text'
        for p in phrases:
            n = len(p.split())
            ws = m['words'][k:k + n]
            caps.append({'s': round(at + ws[0]['s'] - 0.05, 3), 'e': round(at + ws[-1]['e'] + 0.25, 3), 'text': p})
            k += n
        nxt = tl['lines'][i + 1][1] if i + 1 < len(tl['lines']) else tl['duration']
        if at + m['duration'] > nxt - 0.15:
            print(f'WARNING {lid} ends at {at + m["duration"]:.2f}s, next line at {nxt:.2f}s')
    for a, b in zip(caps, caps[1:]):
        a['e'] = min(a['e'], b['s'] - 0.02)
    n = len(tl['lines'])
    filters.append(''.join(f'[v{i}]' for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={tl['duration']},atrim=0:{tl['duration']}[o]")
    name = os.path.join(base, tl['name'])
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inputs, '-filter_complex', ';'.join(filters), '-map', '[o]', '-ac', '2',
                    name + '.narration.wav'], check=True)
    json.dump(caps, open(name + '.captions.json', 'w'), indent=1, ensure_ascii=False)
    with open(name + '.srt', 'w') as f:
        f.writelines(f"{i}\n{ts(c['s'], ',')} --> {ts(c['e'], ',')}\n{c['text']}\n\n" for i, c in enumerate(caps, 1))
    with open(name + '.vtt', 'w') as f:
        f.write('WEBVTT\n\n' + ''.join(f"{ts(c['s'], '.')} --> {ts(c['e'], '.')}\n{c['text']}\n\n" for c in caps))
    print(f'{len(caps)} captions → {tl["name"]}.srt/.vtt/.captions.json, narration → {tl["name"]}.narration.wav')


if __name__ == '__main__':
    cmd, *args = sys.argv[1:]
    {'cost': lambda: cost(*args), 'prepare': lambda: prepare(*args), 'mix': lambda: mix(*args)}[cmd]()
