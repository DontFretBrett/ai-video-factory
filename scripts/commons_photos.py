"""Download photos you may reuse from Wikimedia Commons and record who to credit.

  python3 scripts/commons_photos.py photos.json assets/photos credits.json

photos.json: {"short-name": "Exact file title on Commons.jpg", ...}
Only CC BY, CC0 and public-domain files are kept. ShareAlike (CC BY-SA) is skipped, because it can require you to license
your edited work the same way. A free licence covers the photographer's copyright, not the person's own rights: do not
imply that someone endorses you, and keep every claim about them sourced.
"""
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from _lib import load, save

API = 'https://commons.wikimedia.org/w/api.php?'
OK = re.compile(r'^(CC BY \d|CC0|Public domain|PD)', re.I)


def get(url):
    for n in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'video-photo-fetch/1.0 (generic client)'}), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or n == 4:
                raise
            time.sleep(6)


def allowed(licence):
    return bool(OK.match(licence or '')) and 'SA' not in licence.upper().replace('USA', '')


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    want, folder, credit_file = load(sys.argv[1]), sys.argv[2], sys.argv[3]
    os.makedirs(folder, exist_ok=True)
    credits = load(credit_file) if os.path.exists(credit_file) else {}
    q = {'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size', 'iiurlwidth': 1920,
         'titles': '|'.join('File:' + t for t in want.values())}
    pages = {p['title'][5:]: p for p in json.loads(get(API + urllib.parse.urlencode(q)))['query']['pages'].values()}
    for name, title in want.items():
        if not re.fullmatch(r'[\w-]+', name):
            sys.exit(f'use letters, digits and dashes for names: {name}')
        info = (pages.get(title) or {}).get('imageinfo')
        if not info:
            print('MISSING', name, title)
            continue
        i, meta = info[0], info[0]['extmetadata']
        text = lambda k: re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', (meta.get(k) or {}).get('value', '')))).strip()
        if not allowed(text('LicenseShortName')):
            print('SKIPPED', name, text('LicenseShortName') or 'no licence given')
            continue
        with open(os.path.join(folder, name + '.jpg'), 'wb') as f:
            f.write(get(i['thumburl'] if i['width'] > 1920 else i['url']))
        credits[name] = {'title': title, 'artist': text('Artist') or 'Unknown', 'licence': text('LicenseShortName'),
                         'licence_url': text('LicenseUrl'), 'page': i['descriptionurl']}
        print('saved', name, '|', credits[name]['artist'][:60], '|', credits[name]['licence'])
        time.sleep(1)
    save(credit_file, credits)


if __name__ == '__main__':
    main()
