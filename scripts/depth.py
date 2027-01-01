"""Make a depth map for each still, so a flat picture can move like a 3D scene (2.5D parallax).

  uvx --python 3.12 --with torch --with transformers --with pillow --with numpy python scripts/depth.py out/ plate1.png plate2.png

Writes out/<name>.jpg (16:9, 2560x1440) and out/<name>-d.jpg (white = near). Downloads a small model on first use.
Sample the depth map in a shader and shift each pixel by depth x camera movement; keep the movement under about 8 %.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageOps


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    import torch
    from transformers import pipeline
    model = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf', device='mps' if torch.backends.mps.is_available() else 'cpu')
    os.makedirs(sys.argv[1], exist_ok=True)
    for f in sys.argv[2:]:
        k = os.path.splitext(os.path.basename(f))[0]
        im = ImageOps.fit(Image.open(f).convert('RGB'), (2560, 1440), Image.LANCZOS)
        im.save(f'{sys.argv[1]}/{k}.jpg', quality=93)
        d = np.asarray(model(im.resize((1280, 720)))['depth']).astype(float)
        d = (d - d.min()) / (d.max() - d.min() + 1e-9)
        # grow near objects a little and blur, or edges tear when the camera moves
        Image.fromarray((d * 255).astype('uint8')).resize((960, 540), Image.BICUBIC).filter(ImageFilter.MaxFilter(5)).filter(
            ImageFilter.GaussianBlur(5)).save(f'{sys.argv[1]}/{k}-d.jpg', quality=92)
        print(k, flush=True)


if __name__ == '__main__':
    main()
