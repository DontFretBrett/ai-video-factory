"""Start a video project folder.

  python3 scripts/new_project.py ~/videos/my-video --format 16:9 --budget 0

Creates the folder layout, project.json, BRIEF.md and qa.md from templates/. Refuses to touch an existing folder.
Keep projects outside this repo: footage, voices and drafts are yours, not the factory's.
"""
import argparse
import os
import shutil
import sys

from _lib import load, save

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = {'16:9': (1920, 1080), '9:16': (1080, 1920), '4:5': (1080, 1350), '1:1': (1080, 1080)}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('folder')
    p.add_argument('--format', choices=SIZES, default='16:9')
    p.add_argument('--fps', type=int, default=30)
    p.add_argument('--budget', type=float, default=0, help='most you will spend on paid services, in US dollars')
    a = p.parse_args()
    d = os.path.abspath(os.path.expanduser(a.folder))
    if os.path.exists(d):
        sys.exit(f'{d} already exists; choose a new name')
    if os.path.commonpath([d, ROOT]) == ROOT:
        sys.exit('Create projects outside the ai-video-factory repo, so your footage never ends up in a commit')
    for s in ('assets', 'sources', 'refs', 'audio', 'prompts', 'clips', 'src', 'build', 'exports', 'logs'):
        os.makedirs(os.path.join(d, s))
    cfg = load(os.path.join(ROOT, 'templates', 'project.json'))
    w, h = SIZES[a.format]
    cfg.update(name=os.path.basename(d), aspect_ratio=a.format, width=w, height=h, fps=a.fps, budget_usd=a.budget,
               repair_reserve_usd=round(a.budget * .2, 2))
    save(os.path.join(d, 'project.json'), cfg)
    for f in ('BRIEF.md', 'qa.md', 'sources.json'):
        shutil.copy(os.path.join(ROOT, 'templates', f), d)
    with open(os.path.join(d, '.gitignore'), 'w') as f:
        f.write('.env\n.env.*\nsources/\nclips/\nbuild/\nexports/\nnarration_cache/\nnarration_clips/\n*.mp4\n*.mov\n*.wav\n*.mp3\n.hyperframes/\n.DS_Store\n')
    print(f'created {d}\nNext: fill in BRIEF.md, then ask your assistant to follow skills/video-factory/SKILL.md')


if __name__ == '__main__':
    main()
