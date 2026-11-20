"""Turn Blender renders into web/print assets. python blender/make_assets.py"""
import os, glob, subprocess, numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, 'renders')
A = os.path.join(ROOT, 'web', 'assets')
for d in ('img', 'seq', 'video', 'print', 'model'):
    os.makedirs(os.path.join(A, d), exist_ok=True)


def ffmpeg():
    g = glob.glob(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg-*/bin/ffmpeg.exe'))
    return g[0] if g else 'ffmpeg'


def content_box(im, pad=0.12, aspect=None):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(2), a.min(2)
    sat = (mx - mn) / (mx + 1e-4)
    mask = (sat > 0.28) | (mx < 0.55)
    ys, xs = np.where(mask)
    x0, x1, y0, y1 = np.percentile(xs, 0.5), np.percentile(xs, 99.5), np.percentile(ys, 0.5), np.percentile(ys, 99.5)
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = w * (1 + 2 * pad), h * (1 + 2 * pad)
    if aspect:
        if w / h > aspect:
            h = w / aspect
        else:
            w = h * aspect
    W, H = im.size
    w, h = min(w, W), min(h, H)
    x0 = min(max(0, cx - w / 2), W - w)
    y0 = min(max(0, cy - h / 2), H - h)
    return tuple(int(v) for v in (x0, y0, x0 + w, y0 + h))


def alpha_crop(im, pad=0.06):
    bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    x0, y0, x1, y1 = bb
    p = int(max(x1 - x0, y1 - y0) * pad)
    return im.crop((max(0, x0 - p), max(0, y0 - p), min(im.width, x1 + p), min(im.height, y1 + p)))


def save(im, name, w=None, q=84):
    if w and im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    p = os.path.join(A, 'img', name)
    if name.endswith('.webp'):
        im.save(p, quality=q, method=6)
    else:
        im.convert('RGB').save(p, quality=q, optimize=True, progressive=True)
    print('->', name, im.size)
    return im


def stills():
    S = lambda n: Image.open(os.path.join(R, f'still_{n}.png'))
    save(S('heroweb'), 'hero.jpg', 1920)
    p = S('portrait')
    save(p.crop(content_box(p, 0.10, 4 / 5)), 'portrait.jpg', 1200)
    save(S('explode'), 'explode.jpg', 1920)
    save(S('focus'), 'focus.jpg', 1920)
    save(S('plug'), 'plug.jpg', 1920)
    a = S('array')
    save(a, 'array.jpg', 1920)
    save(alpha_crop(S('cutout')), 'cutout.webp', 1100, 88)
    save(alpha_crop(S('cutex')), 'cutex.webp', 1100, 88)
    # print-resolution PNG copies for poster / brochure
    for n in ('portrait', 'explode', 'plug', 'array', 'focus', 'heroweb'):
        im = S(n)
        if n == 'portrait':
            im = im.crop(content_box(im, 0.10, 3 / 4))
        im.convert('RGB').save(os.path.join(ROOT, 'print', f'{n}.jpg'), quality=92)
    alpha_crop(S('cutex')).save(os.path.join(ROOT, 'print', 'cutex.png'))
    alpha_crop(S('cutout')).save(os.path.join(ROOT, 'print', 'cutout.png'))


def seq():
    fr = sorted(glob.glob(os.path.join(R, 'explode', 'f_*.png')))
    for i, f in enumerate(fr):
        out = os.path.join(A, 'seq', f'e_{i:03d}.webp')
        if os.path.exists(out):
            continue
        Image.open(f).convert('RGB').resize((1280, 720), Image.LANCZOS).save(out, quality=78, method=5)
    print('seq', len(fr))


def loop():
    fr = os.path.join(R, 'loop', 'f_%04d.png')
    if not os.path.exists(os.path.join(R, 'loop', 'f_0119.png')):
        print('loop not ready'); return
    out = os.path.join(A, 'video', 'loop.mp4')
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-framerate', '24', '-i', fr, '-vf', 'scale=1280:-2',
                    '-c:v', 'libx264', '-crf', '22', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
    Image.open(os.path.join(R, 'loop', 'f_0000.png')).convert('RGB').resize((1280, 720)).save(os.path.join(A, 'img', 'hero_loop.jpg'), quality=82)
    print('loop ok')


if __name__ == '__main__':
    import sys
    what = sys.argv[1:] or ['stills', 'seq', 'loop']
    for w in what:
        globals()[w]()
