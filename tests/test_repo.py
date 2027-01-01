import glob
import json
import os
import re

from PIL import Image, ImageDraw

import check_repo
import commons_photos
import transcript_check
from conftest import ROOT


def test_this_repo_is_clean():
    assert check_repo.problems() == []


def test_checker_catches_what_it_should(tmp_path):
    (tmp_path / 'a.md').write_text('see /Users/' + 'someone/x, mail me@' + 'private.com, [x](gone.md), key sk_' + 'a' * 48)
    (tmp_path / 'b.mp4').write_bytes(b'')
    os.makedirs(tmp_path / 'skills/Bad')
    (tmp_path / 'skills/Bad/SKILL.md').write_text('---\nname: other\ndescription: short\n---\n')
    out = '\n'.join(check_repo.problems(str(tmp_path), ['a.md', 'b.mp4', 'skills/Bad/SKILL.md']))
    for word in ('personal path', 'e-mail', 'broken link', 'credential', '.mp4', '"name"', '"description"'):
        assert word in out
    assert 'a' * 20 not in out, 'never print the secret itself'


def test_versions_agree_and_every_skill_is_reachable():
    plugin = json.load(open(f'{ROOT}/.claude-plugin/plugin.json'))
    assert f"## [{plugin['version']}]" in open(f'{ROOT}/CHANGELOG.md').read()
    readme = open(f'{ROOT}/README.md').read()
    for s in glob.glob(f'{ROOT}/skills/*/SKILL.md'):
        assert os.path.relpath(s, ROOT) in readme


def test_docs_only_mention_scripts_that_exist():
    for f in glob.glob(f'{ROOT}/**/*.md', recursive=True):
        if 'node_modules' not in f:
            for s in re.findall(r'(?<![\w/])scripts/((?:mac/)?\w+\.(?:py|sh))', open(f).read()):
                assert os.path.exists(f'{ROOT}/scripts/{s}'), (f, s)


def test_workflows_pin_actions_and_limit_permissions():
    for f in glob.glob(f'{ROOT}/.github/workflows/*.yml'):
        text = open(f).read()
        assert 'permissions:' in text and 'pull_request_target' not in text
        for ref in re.findall(r'uses:\s*\S+@(\S+)', text):
            assert re.fullmatch(r'[0-9a-f]{40}', ref), (f, ref)


def test_licence_filter():
    for ok in ('CC BY 2.0', 'CC BY 4.0', 'CC0', 'Public domain'):
        assert commons_photos.allowed(ok)
    for no in ('CC BY-SA 4.0', 'CC BY-NC 2.0', 'Fair use', '', None):
        assert not commons_photos.allowed(no)


def test_transcript_compare():
    ratio, diffs = transcript_check.compare("It's the abliterated model, released twice.", "It's the obliterated model released twice")
    assert .7 < ratio < 1 and len(diffs) == 1 and 'obliterated' in diffs[0][1]


def test_new_project(script, tmp_path):
    script('new_project.py', tmp_path / 'v', '--format', '9:16', '--budget', 10)
    p = json.loads((tmp_path / 'v/project.json').read_text())
    assert (p['width'], p['height'], p['repair_reserve_usd']) == (1080, 1920, 2)
    assert 'already exists' in script('new_project.py', tmp_path / 'v', ok=False)
    assert 'outside' in script('new_project.py', f'{ROOT}/oops', ok=False)
    assert not os.path.exists(f'{ROOT}/oops')


def font():
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'):
        if os.path.exists(f):
            return f
    raise AssertionError('no test font')


def test_sticker_and_thumbnail(script, tmp_path, write):
    im = Image.new('RGBA', (500, 800), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((100, 20, 400, 380), fill=(210, 160, 130, 255))
    d.rectangle((40, 380, 460, 800), fill=(40, 60, 90, 255))
    im.save(tmp_path / 'p.png')
    script('sticker.py', tmp_path / 'p.png', tmp_path / 's.png', '--height', 400)
    assert Image.open(tmp_path / 's.png').size[1] == 452 and (tmp_path / 's-silhouette.png').exists()
    people = [{'image': str(tmp_path / 'p.png'), 'big': '2040', 'label': 'First thing'}, {'image': str(tmp_path / 'p.png'), 'big': '2050', 'label': 'Second thing'}]
    script('thumbnail.py', write('t.json', {'headline': 'They set a date', 'font': font(), 'people': people}), tmp_path / 't.jpg')
    assert Image.open(tmp_path / 't.jpg').size == (1280, 720) and os.path.getsize(tmp_path / 't.jpg') < 2_000_000
    assert (tmp_path / 't-small.png').exists()
