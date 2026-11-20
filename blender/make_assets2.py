"""v2 (trough) renders -> web + print assets. python blender/make_assets2.py [stills seq loop labels]"""
import os, sys, json, glob, re, subprocess
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_assets as MA

ROOT = MA.ROOT
R = os.path.join(ROOT, 'renders', 'v2')
A = MA.A
PR = os.path.join(ROOT, 'print')


def S(n):
    return Image.open(os.path.join(R, f'still_{n}.png'))


def stills():
    MA.save(S('hero'), 'hero.jpg', 1920)
    p = S('portrait')
    MA.save(p.crop(MA.content_box(p, 0.06, 4 / 5)), 'portrait.jpg', 1200)
    MA.save(S('explode'), 'explode.jpg', 1920)
    MA.save(S('tube'), 'focus.jpg', 1920)
    MA.save(S('plug'), 'plug.jpg', 1920)
    MA.save(S('field'), 'array.jpg', 1920)
    MA.save(S('track'), 'track.jpg', 1920)
    MA.save(MA.alpha_crop(S('cutout')), 'cutout.webp', 1300, 88)
    MA.save(MA.alpha_crop(S('cutex')), 'cutex.webp', 1300, 88)
    for n, src in (('portrait', 'portrait'), ('explode', 'explode'), ('tube', 'tube'), ('plug', 'plug'), ('field', 'field'), ('hero', 'hero')):
        im = S(src)
        if n == 'portrait':
            im = im.crop(MA.content_box(im, 0.06, 3 / 4))
        im.convert('RGB').save(os.path.join(PR, f'v2_{n}.jpg'), quality=92)
    MA.alpha_crop(S('cutout')).save(os.path.join(PR, 'v2_cutout.png'))
    MA.alpha_crop(S('cutex')).save(os.path.join(PR, 'v2_cutex.png'))


def seq():
    out = os.path.join(A, 'seq')
    for f in glob.glob(os.path.join(out, 'e_*.webp')):
        os.remove(f)
    fr = sorted(glob.glob(os.path.join(R, 'explode', 'f_*.png')))
    for i, f in enumerate(fr):
        Image.open(f).convert('RGB').resize((1280, 720), Image.LANCZOS).save(os.path.join(out, f'e_{i:03d}.webp'), quality=80, method=5)
    print('seq', len(fr))


def loop():
    src = os.path.join(R, 'loop', 'f_%04d.png')
    subprocess.run([MA.ffmpeg(), '-y', '-loglevel', 'error', '-framerate', '24', '-i', src, '-vf', 'scale=1280:-2',
                    '-c:v', 'libx264', '-crf', '22', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                    os.path.join(A, 'video', 'loop.mp4')], check=True)
    Image.open(os.path.join(R, 'loop', 'f_0000.png')).convert('RGB').resize((1280, 720)).save(os.path.join(A, 'img', 'hero_loop.jpg'), quality=82)
    print('loop ok')


def labels():
    """Push projected label points of the exploded still into site.js (scroll callouts) and poster markers."""
    L = json.load(open(os.path.join(R, 'still_explode_labels.json')))
    order = ['receiver', 'mirror', 'rib', 'drive', 'coupler', 'dome', 'pcm', 'rail']
    sides = ['R', 'L', 'L', 'R', 'R', 'L', 'L', 'R']
    p = os.path.join(ROOT, 'web', 'js', 'site.js')
    s = open(p, encoding='utf8').read()
    lines = []
    for i, (k, sd) in enumerate(zip(order, sides)):
        x, y = L[k]
        lines.append(f"    {{ k: '{k}', p: [{x:.3f}, {y:.3f}], side: '{sd}', n: '{i + 1:02d}', t: 'a.c{i + 1}t', d: 'a.c{i + 1}' }},")
    s = re.sub(r"  const CALL = \[\n.*?\n  \];", "  const CALL = [\n" + "\n".join(lines) + "\n  ];", s, flags=re.S)
    open(p, 'w', encoding='utf8').write(s)
    p = os.path.join(PR, 'poster.html')
    s = open(p, encoding='utf8').read()
    pts = ','.join(f"{i + 1}:[{L[k][0]:.3f},{L[k][1]:.3f}]" for i, k in enumerate(['receiver', 'mirror', 'rib', 'drive', 'coupler', 'dome', 'pcm', 'rail']))
    s = re.sub(r"const P=\{[^}]*\};", "const P={" + pts + "};", s)
    open(p, 'w', encoding='utf8').write(s)
    print('labels', L)


if __name__ == '__main__':
    for w in sys.argv[1:] or ['stills', 'seq', 'loop', 'labels']:
        globals()[w]()
