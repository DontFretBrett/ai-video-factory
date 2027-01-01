"""Run one paid fal.ai job safely: budget checked first, receipt saved, never submitted twice.

  python3 scripts/fal_job.py submit S01_take1 --endpoint minimax/h3-max/image-to-video --payload prompts/S01.json \\
      --estimate 0.40 --project project.json [--upload image_url=refs/S01.jpg]
  python3 scripts/fal_job.py fetch S01_take1          # poll, download to clips/, log the cost
  python3 scripts/fal_job.py spent                    # what this project has committed so far

Run it from the project folder. Needs FAL_KEY in the environment. --upload puts a local file into the payload as a data
URI (fine for images and short audio). A timeout does not mean the job failed or was free: run fetch, do not resubmit.
"""
import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.request

from _lib import load, secret

QUEUE = os.environ.get('FAL_QUEUE_URL', 'https://queue.fal.run')


def write_new(path, data):
    """Create a file or fail: an existing receipt is never replaced."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'x', encoding='utf-8') as f:
        json.dump(data, f, indent=1)


def call(url, body=None):
    if not url.startswith(QUEUE.rstrip('/') + '/'):
        sys.exit('refusing to send the key to an unexpected address')
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                               headers={'Authorization': 'Key ' + secret('FAL_KEY'), 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=120) as f:
        return json.load(f)


def committed():
    d = 'logs'
    return sum(load(os.path.join(d, f))['estimate_usd'] for f in sorted(os.listdir(d)) if f.endswith('.intent.json')) if os.path.isdir(d) else 0


def submit(a):
    intent, receipt = f'logs/{a.take}.intent.json', f'logs/{a.take}.receipt.json'
    if os.path.exists(intent):
        sys.exit(f'{a.take} was already submitted. Use fetch, or choose a new take name.')
    budget, spent = load(a.project)['budget_usd'], committed()
    if spent + a.estimate > budget + 1e-9:
        sys.exit(f'over budget: ${spent:.2f} committed + ${a.estimate:.2f} > ${budget:.2f}. Nothing was submitted.')
    body = load(a.payload)
    for u in a.upload:
        field, path = u.split('=', 1)
        mime = mimetypes.guess_type(path)[0] or 'application/octet-stream'
        body[field] = f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()
    secret('FAL_KEY')
    # written before the request, so an interrupted submission is never repeated by accident
    write_new(intent, {'endpoint': a.endpoint, 'payload': a.payload, 'estimate_usd': a.estimate, 'at': time.strftime('%Y-%m-%dT%H:%M:%S')})
    try:
        job = call(f"{QUEUE.rstrip('/')}/{a.endpoint}", body)
    except urllib.error.HTTPError as e:
        sys.exit(f'{e.code} from fal: {e.read().decode(errors="replace")[:400]}\nCheck your fal dashboard before trying again under a new take name.')
    write_new(receipt, {k: job.get(k) for k in ('request_id', 'status_url', 'response_url')})
    print(f'submitted {a.take} (estimate ${a.estimate:.2f}, committed ${spent + a.estimate:.2f} of ${budget:.2f})')


def fetch(a):
    job, out = load(f'logs/{a.take}.receipt.json'), f'clips/{a.take}.mp4'
    if os.path.exists(out):
        sys.exit(f'{out} already exists')
    end = time.time() + a.wait
    while True:
        s = call(job['status_url'])['status']
        if s == 'COMPLETED':
            break
        if s not in ('IN_QUEUE', 'IN_PROGRESS'):
            sys.exit(f'job ended as {s}; see the fal dashboard')
        if time.time() > end:
            sys.exit(f'still {s}. Run fetch again later; do not submit again.')
        time.sleep(a.every)
    r = call(job['response_url'])
    url = (r.get('video') or {}).get('url')
    if not url:
        sys.exit('finished, but the response has no video: ' + json.dumps(r)[:400])
    os.makedirs('clips', exist_ok=True)
    with urllib.request.urlopen(url, timeout=300) as f, open(out, 'xb') as g:   # no key sent to the download host
        g.write(f.read())
    print('saved', out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('submit')
    s.add_argument('take')
    s.add_argument('--endpoint', required=True)
    s.add_argument('--payload', required=True)
    s.add_argument('--estimate', type=float, required=True)
    s.add_argument('--project', default='project.json')
    s.add_argument('--upload', action='append', default=[])
    f = sub.add_parser('fetch')
    f.add_argument('take')
    f.add_argument('--wait', type=float, default=1200)
    f.add_argument('--every', type=float, default=5)
    sub.add_parser('spent')
    a = p.parse_args()
    if a.cmd == 'spent':
        print(f'${committed():.2f} committed (estimates; compare with your fal usage page)')
        return
    if not re.fullmatch(r'[\w-]+', a.take) or (a.cmd == 'submit' and (a.estimate <= 0 or not re.fullmatch(r'[\w./-]+', a.endpoint))):
        sys.exit('check the take name (letters, digits, dashes), the endpoint and the estimate')
    {'submit': submit, 'fetch': fetch}[a.cmd](a)


if __name__ == '__main__':
    main()
