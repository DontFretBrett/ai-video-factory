"""Build a YouTube thumbnail from one or two cut-outs and a few words, and preview it at the sizes people really see.

  python3 scripts/thumbnail.py thumb.json thumbnail.jpg

thumb.json:
  {"headline": "THEY SET A DATE", "font": "assets/fonts/Bold.ttf", "background": "assets/plate.jpg" or ["#ff5a2a", "#4a0010"],
   "people": [{"image": "refs/a-cut.png", "big": "2027", "label": "First milestone"},
              {"image": "refs/b-cut.png", "big": "2030", "label": "Second milestone"}]}

Writes a 1280x720 JPG under 2 MB plus <name>-small.png. If you cannot read it in the small one, fix it.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from _lib import load

W, H = 1920, 1080


def fit(font, text, width, size):
    while size > 20:
        f = ImageFont.truetype(font, size)
        if f.getlength(text) <= width:
            return f
        size -= 4
    return ImageFont.truetype(font, 20)


def box(draw, text, font, cx, top, fill, ink):
    l, t, r, b = draw.textbbox((0, 0), text, font=font)
    w, h = r - l + 72, b - t + 44
    x = min(max(cx - w / 2, 0), W - w)
    draw.rectangle((x, top, x + w, top + h), fill=fill)
    draw.text((x + 36 - l, top + 22 - t), text, font=font, fill=ink)
    return top + h


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    c, dst = load(sys.argv[1]), sys.argv[2]
    font, people = c['font'], c['people']
    if not 1 <= len(people) <= 2:
        sys.exit('use one or two people; more faces are unreadable at phone size')
    bg = c.get('background', ['#1f7ae0', '#06122e'])
    if isinstance(bg, str):
        im = ImageOps.fit(Image.open(bg).convert('RGB'), (W, H), Image.LANCZOS)
    else:
        m = ImageOps.invert(Image.radial_gradient('L')).resize((int(W * 1.5), int(H * 1.5))).crop((W // 4, H // 4, W // 4 + W, H // 4 + H))
        im = Image.composite(Image.new('RGB', (W, H), bg[0]), Image.new('RGB', (W, H), bg[1]), m)
    slot = W / len(people)
    for i, q in enumerate(people):
        p = Image.open(q['image']).convert('RGBA')
        p = p.crop(p.getbbox())
        k = min(780 / p.height, slot * 1.0 / p.width)
        p = p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS)
        pad = Image.new('RGBA', (p.width + 60, p.height + 60), (0, 0, 0, 0))
        pad.paste(p, (30, 30))
        a = pad.split()[3]
        x, y = int(slot * (i + .5) - pad.width / 2), int(130 + (780 - p.height)) - 30
        im.paste((0, 0, 0), (x, y + 14), a.filter(ImageFilter.GaussianBlur(20)).point(lambda v: int(v * .6)))
        im.paste((255, 255, 255), (x, y), a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1)))
        im.paste(pad, (x, y), pad)
    shade = Image.linear_gradient('L').resize((W, 520)).point(lambda v: min(235, int(v * 1.5)))
    im.paste((6, 5, 10), (0, H - 520), shade)
    d = ImageDraw.Draw(im)
    for i, q in enumerate(people):
        cx = slot * (i + .5)
        if q.get('big'):
            f = fit(font, q['big'], slot * .8, 290)
            d.text((cx, 920), q['big'], font=f, fill=c.get('accent', '#ffe500'), anchor='ms', stroke_width=14, stroke_fill='#07090d')
        if q.get('label'):
            f = fit(font, q['label'].upper(), slot * .62, 84)          # stays clear of the duration badge, bottom right
            box(d, q['label'].upper(), f, cx, 942, '#ffffff', '#07090d')
    if c.get('headline'):
        box(d, c['headline'].upper(), fit(font, c['headline'].upper(), W * .8, 138), W / 2, 0, c.get('accent', '#ffe500'), '#07090d')
    im = im.resize((1280, 720), Image.LANCZOS)
    for quality in (93, 88, 82, 75):
        im.save(dst, quality=quality, subsampling=0)
        if os.path.getsize(dst) < 2_000_000:
            break
    small = Image.new('RGB', (360 + 168 + 48, 234), (24, 24, 24))
    small.paste(im.resize((360, 202), Image.LANCZOS), (16, 16))
    small.paste(im.resize((168, 94), Image.LANCZOS), (392, 16))
    small.save(os.path.splitext(dst)[0] + '-small.png')
    print(f'{dst}: 1280x720, {os.path.getsize(dst) // 1024} KB. Now look at {os.path.splitext(dst)[0]}-small.png')


if __name__ == '__main__':
    main()
