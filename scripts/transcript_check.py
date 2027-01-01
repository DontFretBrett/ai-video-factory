"""Listen to the finished file and compare it with the script: catches missing, doubled and clipped words.

  uvx --python 3.12 --with numpy --from mlx-whisper python scripts/transcript_check.py video.mp4 script.txt

Differences are leads, not verdicts: names and numbers are often just spelled another way. Listen to each one.
"""
import difflib
import os
import re
import sys
import tempfile

from _lib import run


def words(s):
    return re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('’', "'").replace('-', ' ').replace(',', '')).split()


def compare(script, heard):
    a, b = words(script), words(heard)
    m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    diffs = [(' '.join(a[max(0, i - 2):j + 1]), ' '.join(b[max(0, k - 2):n + 1])) for t, i, j, k, n in m.get_opcodes() if t != 'equal']
    return m.ratio(), diffs


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    from clip_words import transcriber
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, 'a.wav')
        run('ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-vn', '-ac', 1, '-ar', 16000, wav)
        heard = ' '.join(w['word'].strip() for w in transcriber(None, None)(wav))
    ratio, diffs = compare(open(sys.argv[2], encoding='utf-8').read(), heard)
    print(f'match {ratio:.3f}')
    for s, h in diffs:
        print(f'  script: {s}\n  heard:  {h}')


if __name__ == '__main__':
    main()
