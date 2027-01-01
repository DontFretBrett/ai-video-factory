"""Turn a cut-out (PNG with transparency) into a printed-paper sticker: halftone photo, white die-cut edge.

  python3 scripts/sticker.py cutout.png sticker.png [--height 1000] [--crop 0,0,1,0.7] [--colour]

--crop is left,top,right,bottom as fractions. Also writes <name>-silhouette.png for "guess who" reveals.
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter, ImageOps


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('src')
    p.add_argument('dst')
    p.add_argument('--height', type=int, default=1000)
    p.add_argument('--crop', default='0,0,1,1')
    p.add_argument('--colour', action='store_true', help='keep the original colours instead of halftone black and white')
    a = p.parse_args()
    im = Image.open(a.src).convert('RGBA')
    b = [float(v) for v in a.crop.split(',')]
    im = im.crop((int(b[0] * im.width), int(b[1] * im.height), int(b[2] * im.width), int(b[3] * im.height)))
    im = im.resize((round(im.width * a.height / im.height), a.height), Image.LANCZOS)
    pad = 26
    c = Image.new('RGBA', (im.width + 2 * pad, a.height + 2 * pad), (0, 0, 0, 0))
    c.paste(im, (pad, pad))
    alpha = c.split()[3].point(lambda v: 0 if v < 90 else min(255, int((v - 90) * 1.6)))
    if a.colour:
        face = c.convert('RGB')
    else:
        base = Image.new('RGB', c.size, (128, 128, 128))
        base.paste(c.convert('RGB'), mask=alpha)
        g = ImageOps.autocontrast(base.convert('L'), cutoff=1, mask=alpha.point(lambda v: 255 if v > 200 else 0))
        x = np.clip((np.asarray(g.filter(ImageFilter.UnsharpMask(3, 90, 2))).astype(float) / 255 - .5) * 1.12 + .53, 0, 1)
        yy, xx = np.mgrid[0:x.shape[0], 0:x.shape[1]]
        u, v = (xx + yy) / 2 ** .5, (xx - yy) / 2 ** .5
        screen = (np.cos(2 * np.pi * u / 7) + np.cos(2 * np.pi * v / 7)) / 4 + .5
        y = .05 + .95 * (.7 * x + .3 / (1 + np.exp(-(x * 1.15 - .08 - screen) * 9)))
        face = Image.fromarray(np.stack([y * 250 + 4, y * 245 + 6, y * 236 + 10], -1).clip(0, 255).astype('uint8'))
    edge = alpha.filter(ImageFilter.MaxFilter(23)).filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 150 else int(v * .8))
    out = Image.new('RGBA', c.size, (255, 255, 255, 0))
    out.paste(Image.new('RGBA', c.size, (255, 253, 247, 255)), mask=edge)
    out.paste(face, mask=alpha)
    out.save(a.dst)
    sil = Image.new('RGBA', c.size, (13, 13, 18, 0))
    sil.putalpha(alpha.filter(ImageFilter.GaussianBlur(.8)))
    sil.save(a.dst.rsplit('.', 1)[0] + '-silhouette.png')
    print(a.dst, out.size)


if __name__ == '__main__':
    main()
