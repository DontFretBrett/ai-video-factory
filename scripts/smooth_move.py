"""Slow, shake-free camera move on a still or a clip. FFmpeg's zoompan snaps to whole pixels and wobbles; this does not.

  python3 scripts/smooth_move.py in.jpg out.mp4 --seconds 4 --zoom 1.06 [--pan 0.02,0] [--size 1920x1080] [--fps 30]

Output is silent. --pan is the drift as a fraction of the frame, right and down. Needs opencv-python (requirements-extra.txt).
"""
import argparse
import subprocess
import sys


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('src')
    p.add_argument('dst')
    p.add_argument('--seconds', type=float, default=4, help='stills only')
    p.add_argument('--zoom', type=float, default=1.06)
    p.add_argument('--pan', default='0,0')
    p.add_argument('--size', default='1920x1080')
    p.add_argument('--fps', type=float, default=30)
    a = p.parse_args()
    import cv2
    import numpy as np
    W, H = (int(v) for v in a.size.split('x'))
    px, py = (float(v) for v in a.pan.split(','))
    if a.zoom < 1:
        sys.exit('--zoom must be 1 or more')
    still = cv2.imread(a.src)
    cap = None if still is not None else cv2.VideoCapture(a.src)
    if cap is not None and not cap.isOpened():
        sys.exit(f'cannot read {a.src}')
    fps = a.fps if cap is None else cap.get(cv2.CAP_PROP_FPS)
    n = round(a.seconds * fps) if cap is None else int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264',
                           '-crf', '15', '-pix_fmt', 'yuv420p', a.dst], stdin=subprocess.PIPE)
    margin = 1 + 2 * max(abs(px), abs(py))           # enough overscan that a pan never shows an edge
    for i in range(n):
        if cap is None:
            f = still
        else:
            ok, f = cap.read()
            if not ok:
                break
        t = i / max(1, n - 1)
        e = t * t * (3 - 2 * t)                      # ease in and out
        h, w = f.shape[:2]
        k = max(W / w, H / h) * margin * (1 + (a.zoom - 1) * e)
        cx, cy = w / 2 + px * w * (e - .5), h / 2 + py * h * (e - .5)
        m = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
        ff.stdin.write(cv2.warpAffine(f, m, (W, H), flags=cv2.INTER_LANCZOS4 if k > .7 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg failed')
    print(a.dst)


if __name__ == '__main__':
    main()
