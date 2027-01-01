"""Transcribe short windows of long interviews with word times, so you can choose exact in and out points.

  uvx --python 3.12 --with numpy --from mlx-whisper python scripts/clip_words.py windows.json clips/words    # Apple silicon
  uvx --python 3.12 --with numpy --from faster-whisper python scripts/clip_words.py windows.json clips/words # anything else

windows.json: {"guest-claim": {"file": "sources/interview.mp4", "start": 74, "dur": 11}, ...}
Writes <out>/<id>.json with times in seconds from the start of the SOURCE file.

Speech-to-text guesses. Jargon, names and numbers need a human check: two words that sound alike look identical to it,
and it prefers the common one. Put known terms in --prompt, then verify the spelling against the topic, not the model.
"""
import argparse
import os
import tempfile

from _lib import load, run, save


def transcriber(model, prompt):
    try:
        import mlx_whisper
        repo = model or 'mlx-community/whisper-large-v3-turbo'
        return lambda wav: [w for s in mlx_whisper.transcribe(wav, path_or_hf_repo=repo, word_timestamps=True, initial_prompt=prompt,
                                                               condition_on_previous_text=False)['segments'] for w in s['words']]
    except ImportError:
        from faster_whisper import WhisperModel
        m = WhisperModel(model or 'medium', device='auto', compute_type='int8')
        return lambda wav: [{'word': w.word, 'start': w.start, 'end': w.end}
                            for s in m.transcribe(wav, word_timestamps=True, initial_prompt=prompt)[0] for w in s.words]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('windows')
    p.add_argument('out')
    p.add_argument('--model')
    p.add_argument('--prompt', help='names and jargon to expect')
    a = p.parse_args()
    hear = transcriber(a.model, a.prompt)
    with tempfile.TemporaryDirectory() as d:
        for k, w in load(a.windows).items():
            wav = os.path.join(d, 'w.wav')
            run('ffmpeg', '-v', 'error', '-y', '-ss', w['start'], '-t', w['dur'], '-i', w['file'], '-vn', '-ac', 1, '-ar', 16000, wav)
            words = [{'w': q['word'].strip(), 's': round(q['start'] + w['start'], 3), 'e': round(q['end'] + w['start'], 3)} for q in hear(wav)]
            save(os.path.join(a.out, k + '.json'), {'file': w['file'], 'words': words})
            print(f'\n{k}: ' + ' '.join(f"{q['w']}<{q['s']:.2f}>" for q in words), flush=True)


if __name__ == '__main__':
    main()
