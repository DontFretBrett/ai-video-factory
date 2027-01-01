"""Keep this public repo clean. Runs in CI and before every commit worth making.

  python3 scripts/check_repo.py

Fails on: personal paths, e-mail addresses, credential-looking strings, media that should not be here, files over 1 MB,
broken relative links in Markdown, and skills that break the Agent Skills format. Needs nothing but Python and git.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAD = [
    ('personal path', re.compile(r'(?:/Users/|/home/|C:\\Users\\)(?!runner\b|you\b|name\b)[A-Za-z0-9._-]+')),
    ('e-mail address', re.compile(r'[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|example\.(?:com|org))[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:com|org|net|io|dev|co|ai|me|edu)\b')),  # noqa: E501
    ('credential', re.compile(r'\b(?:sk_[a-f0-9]{32,}|sk-[A-Za-z0-9_-]{24,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|AKIA[0-9A-Z]{16}|AIza[\w-]{35}|'
                              r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}:[0-9a-f]{32})\b|-----BEGIN [A-Z ]*PRIVATE KEY')),
]
MEDIA = ('.mp4', '.mov', '.webm', '.mkv', '.wav', '.mp3', '.m4a', '.aac', '.ttf', '.otf', '.woff', '.woff2', '.env')
TEXT = ('.md', '.py', '.js', '.mjs', '.html', '.json', '.yml', '.yaml', '.sh', '.swift', '.txt', '.toml', '.css', '.example', '')
LINK = re.compile(r'\]\((?!https?:|mailto:|#)([^)\s]+)\)')


def front(text):
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    return dict(re.findall(r'^(\w[\w-]*):\s*(.+)$', m.group(1), re.M)) if m else {}


def problems(root=ROOT, files=None):
    if files is None:
        files = subprocess.run(['git', '-C', root, 'ls-files', '-co', '--exclude-standard'], capture_output=True, text=True, check=True).stdout.splitlines()
    out = []
    for f in files:
        path = os.path.join(root, f)
        if not os.path.isfile(path):
            continue
        ext = os.path.splitext(f)[1].lower()
        if ext in MEDIA or os.path.basename(f) == '.env':
            out.append(f'{f}: {ext or ".env"} files do not belong in the repo')
        if os.path.getsize(path) > 1_000_000:
            out.append(f'{f}: larger than 1 MB')
        if ext not in TEXT or os.path.basename(f) == 'package-lock.json':
            continue
        text = open(path, encoding='utf-8', errors='replace').read()
        for name, rx in BAD:
            for m in rx.finditer(text):
                shown = m.group(0)[:6] + '…' if name == 'credential' else m.group(0)
                out.append(f'{f}:{text.count(chr(10), 0, m.start()) + 1}: {name}: {shown}')
        if ext == '.md':
            for link in LINK.findall(re.sub(r'```.*?```', '', text, flags=re.S)):
                if not os.path.exists(os.path.normpath(os.path.join(root, os.path.dirname(f), link.split('#')[0]))):
                    out.append(f'{f}: broken link {link}')
        if os.path.basename(f) == 'SKILL.md':
            h, folder = front(text), os.path.basename(os.path.dirname(f))
            if h.get('name') != folder or not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', folder) or len(folder) > 64:
                out.append(f'{f}: "name" must equal the folder name, in lowercase with dashes')
            if not 40 <= len(h.get('description', '')) <= 1024:
                out.append(f'{f}: "description" must be 40-1024 characters')
            if text.count('\n') > 500:
                out.append(f'{f}: over 500 lines; move detail into references/')
    return out


if __name__ == '__main__':
    bad = problems()
    print('\n'.join(bad) if bad else 'clean')
    sys.exit(1 if bad else 0)
