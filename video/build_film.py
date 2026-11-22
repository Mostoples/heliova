"""Heliova cinematic film + vertical reel.
python video/build_film.py [en|id] [cards|app|music|film|reel|all]
Needs: renders/<shot>/f_*.png from blender/render_all.sh, local server on :8765 serving web/ (for app capture).
"""
import os, sys, glob, json, math, subprocess, asyncio, wave
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ROOT, 'video')
R = os.path.join(ROOT, 'renders')
LANG = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('en', 'id') else 'en'
WHAT = sys.argv[2:] if len(sys.argv) > 2 else ['all']
B = os.path.join(V, 'build', LANG)
os.makedirs(B, exist_ok=True)
FPS = 24


def ffmpeg():
    g = glob.glob(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg-*/bin/ffmpeg.exe'))
    return g[0] if g else 'ffmpeg'


FF = ffmpeg()


def run(args):
    r = subprocess.run([FF, '-y', '-hide_banner', '-loglevel', 'error'] + args)
    if r.returncode:
        raise SystemExit('ffmpeg failed: ' + ' '.join(args[-3:]))


# ---------------------------------------------------------------- text
T = {
    'en': {
        'intro_t': 'Heliova', 'intro_s': 'An AIoT-enabled plug-and-play concentrated solar power system',
        'macro': ('01 · The opportunity', 'The sun delivers', '4.8 kWh/m² every day.', 'Most of it is never harvested.'),
        'reveal': ('02 · Meet Heliova', 'A power plant', 'that fits in a hexagon.', 'Self-contained, smart, plug-and-play.'),
        'focus': ('03 · Concentrate', '48 mirror facets.', '~200 suns, one focus.', 'CPV-T receiver: electricity + usable heat.'),
        'explode': ('04 · Anatomy', 'Every part,', 'engineered to snap.', 'Tracker · receiver · AIoT node · battery · PCM tank'),
        'plug': ('05 · Plug & play', 'Six magnetic sides.', 'Online in under 3 s.', '48 V DC bus + CAN data, auto-discovery.'),
        'app': ('06 · AIoT', 'A brain in every pod.', 'A fleet in your pocket.', 'Live digital twin · AI cloud nowcasting · predictive care'),
        'array': ('07 · Modular scalability', 'From one rooftop', 'to a village grid.', '1 → 7 → 19 → 37 pods, tracking in sync.'),
        'outro_t1': 'Bend sunlight.', 'outro_t2': 'Plug in the future.', 'outro_s': 'I2ASPO 2026 · Team Heliova',
        'reel_hook': ('Diesel still lights', 'thousands of islands.'),
        'reel_cta': ('Try the live demo', 'heliova-apps.web.app'),
    },
    'id': {
        'intro_t': 'Heliova', 'intro_s': 'Sistem energi surya terkonsentrasi plug-and-play berbasis AIoT',
        'macro': ('01 · Peluang', 'Matahari memberi', '4,8 kWh/m² setiap hari.', 'Sebagian besar tak pernah dipanen.'),
        'reveal': ('02 · Kenalkan Heliova', 'Pembangkit listrik', 'dalam sebuah heksagon.', 'Mandiri, cerdas, plug-and-play.'),
        'focus': ('03 · Konsentrasi', '48 faset cermin.', '~200 matahari, satu fokus.', 'Receiver CPV-T: listrik + panas siap pakai.'),
        'explode': ('04 · Anatomi', 'Setiap bagian,', 'dirancang untuk tersambung.', 'Tracker · receiver · node AIoT · baterai · tangki PCM'),
        'plug': ('05 · Plug & play', 'Enam sisi magnetik.', 'Online kurang dari 3 dtk.', 'Bus DC 48 V + data CAN, deteksi otomatis.'),
        'app': ('06 · AIoT', 'Otak di setiap pod.', 'Armada di saku Anda.', 'Digital twin live · prakiraan awan AI · perawatan prediktif'),
        'array': ('07 · Skalabilitas modular', 'Dari satu atap', 'hingga jaringan desa.', '1 → 7 → 19 → 37 pod, melacak serempak.'),
        'outro_t1': 'Pusatkan sinar surya.', 'outro_t2': 'Sambungkan masa depan.', 'outro_s': 'I2ASPO 2026 · Tim Heliova',
        'reel_hook': ('Diesel masih menerangi', 'ribuan pulau.'),
        'reel_cta': ('Coba demo langsung', 'heliova-apps.web.app'),
    }
}[LANG]

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:__W__px;height:__H__px;background:transparent;font-family:'Plus Jakarta Sans',sans-serif;color:#0D1A33;overflow:hidden}
.card{position:absolute;left:96px;bottom:96px;max-width:1000px;padding:34px 40px 34px;border-radius:30px;background:rgba(255,255,255,.90);
 box-shadow:0 30px 70px rgba(40,90,200,.22),0 0 0 1.5px rgba(255,255,255,1) inset}
.chip{display:inline-flex;align-items:center;gap:10px;font-size:19px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#1646D6;margin-bottom:16px}
.chip i{width:10px;height:10px;border-radius:50%;background:#2F7BFF;box-shadow:0 0 0 6px rgba(47,123,255,.15)}
h1{font-size:64px;line-height:1.02;letter-spacing:-.04em;font-weight:800}
.g{background:linear-gradient(100deg,#1646D6,#2F7BFF 55%,#FF9A1F);-webkit-background-clip:text;color:transparent}
p{font-size:24px;color:#44526E;font-weight:600;margin-top:16px}
.logo{position:absolute;right:70px;top:56px;display:flex;align-items:center;gap:14px;font-weight:800;font-size:32px;letter-spacing:-.02em}
.logo img{width:50px}
.full{position:absolute;inset:0;display:grid;place-items:center;text-align:center;background:radial-gradient(ellipse at 50% 45%,#fff,#F3F7FD 60%,#E6EEFA)}
.full .mark{width:150px;margin:0 auto 28px;filter:drop-shadow(0 20px 40px rgba(47,123,255,.45))}
.full h2{font-size:120px;font-weight:800;letter-spacing:-.05em;line-height:1}
.full h3{font-size:92px;font-weight:800;letter-spacing:-.045em;line-height:1.02}
.full p{font-size:28px;margin-top:22px}
.full .k{font-family:'JetBrains Mono';font-size:20px;color:#8693AC;margin-top:30px;letter-spacing:.06em}
.grid{position:absolute;inset:0;background-image:radial-gradient(rgba(47,123,255,.18) 1.2px,transparent 1.4px);background-size:34px 34px;-webkit-mask-image:radial-gradient(circle at 50% 50%,#000,transparent 70%)}
"""
import base64
LOGO = 'data:image/svg+xml;base64,' + base64.b64encode(open(os.path.join(ROOT, 'web', 'assets', 'logo.svg'), 'rb').read()).decode()


def card_html(key, w=1920, h=1080, vertical=False):
    c, t1, t2, s = T[key]
    dot = lambda x: x[:-1] + '<span style="margin-left:-.13em">.</span>' if x.endswith('.') else x
    t1, t2 = dot(t1), dot(t2)
    extra = ''
    if key == 'app' and not vertical:
        extra = '.card{width:660px;max-width:none;bottom:auto;top:320px;left:70px}h1{font-size:50px}'
    if vertical:
        extra = '.card{left:60px;right:60px;bottom:auto;top:150px;max-width:none}h1{font-size:76px}p{font-size:30px}.chip{font-size:22px}'
    return f"""<html><head><style>{CSS.replace("__W__", str(w)).replace("__H__", str(h))}{extra}</style></head><body>
<div class="card"><div class="chip"><i></i>{c}</div><h1>{t1}<br><span class="g">{t2}</span></h1><p>{s}</p></div>
<div class="logo"><img src="{LOGO}">Heliova</div></body></html>"""


def full_html(kind, w=1920, h=1080):
    if kind == 'intro':
        body = f"""<div class="full"><div class="grid"></div><div><img class="mark" src="{LOGO}"><h2>{T['intro_t']}</h2><p>{T['intro_s']}</p><div class="k">I2ASPO 2026</div></div></div>"""
    else:
        body = f"""<div class="full"><div class="grid"></div><div><img class="mark" src="{LOGO}"><h3>{T['outro_t1'][:-1]}<span style="margin-left:-.13em">.</span><br><span class="g">{T['outro_t2'][:-1]}<span style="margin-left:-.13em">.</span></span></h3><p>{T['outro_s']}</p><div class="k">heliova-apps.web.app</div></div></div>"""
    return f"<html><head><style>{CSS.replace("__W__", str(w)).replace("__H__", str(h))}</style></head><body>{body}</body></html>"


async def _cards():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 1920, 'height': 1080})
        for k in ('macro', 'reveal', 'focus', 'explode', 'plug', 'app', 'array'):
            await pg.set_content(card_html(k), wait_until='networkidle')
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=os.path.join(B, f'card_{k}.png'), omit_background=True)
        for k in ('intro', 'outro'):
            await pg.set_content(full_html(k), wait_until='networkidle')
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=os.path.join(B, f'full_{k}.png'))
        # vertical reel cards
        pv = await br.new_page(viewport={'width': 1080, 'height': 1920})
        for k in ('reveal', 'focus', 'plug', 'app', 'array'):
            await pv.set_content(card_html(k, 1080, 1920, True), wait_until='networkidle')
            await pv.wait_for_timeout(300)
            await pv.screenshot(path=os.path.join(B, f'vcard_{k}.png'), omit_background=True)
        hook = f"""<html><head><style>{CSS.replace("__W__", "1080").replace("__H__", "1920")}</style></head><body><div class="full"><div class="grid"></div><div style="padding:0 70px"><img class="mark" src="{LOGO}" style="width:120px"><h3 style="font-size:96px">{T['reel_hook'][0]}<br><span class="g">{T['reel_hook'][1]}</span></h3></div></div></body></html>"""
        await pv.set_content(hook, wait_until='networkidle'); await pv.wait_for_timeout(300)
        await pv.screenshot(path=os.path.join(B, 'v_hook.png'))
        cta = f"""<html><head><style>{CSS.replace("__W__", "1080").replace("__H__", "1920")}</style></head><body><div class="full"><div class="grid"></div><div style="padding:0 70px"><img class="mark" src="{LOGO}" style="width:140px"><h3 style="font-size:84px">{T['outro_t1']}<br><span class="g">{T['outro_t2']}</span></h3><p style="font-size:34px">{T['reel_cta'][0]}</p><div class="k" style="font-size:30px;color:#1646D6">{T['reel_cta'][1]}</div></div></div></body></html>"""
        await pv.set_content(cta, wait_until='networkidle'); await pv.wait_for_timeout(300)
        await pv.screenshot(path=os.path.join(B, 'v_cta.png'))
        await br.close()
    print('cards ok')


# ---------------------------------------------------------------- app capture
STAGE = """<html><head><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1920px;height:1080px;overflow:hidden;background:radial-gradient(900px 600px at 70%% 45%%,rgba(47,123,255,.16),transparent 70%%),#F3F7FD}
.dev{position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;border-radius:26px;overflow:hidden;background:#fff;box-shadow:0 50px 120px rgba(30,70,180,.28),0 0 0 1px rgba(13,26,51,.06)}
.bar{height:40px;background:#F6F8FC;border-bottom:1px solid rgba(13,26,51,.08);display:flex;align-items:center;gap:8px;padding:0 16px}
.bar i{width:11px;height:11px;border-radius:50%%;background:#E3E8F1}
iframe{width:%dpx;height:%dpx;border:0;transform:scale(%s);transform-origin:0 0}
</style></head><body><div class="dev"><div class="bar"><i></i><i></i><i></i></div><iframe id="f" src="http://localhost:8765/app.html?demo=1&lang=%s"></iframe></div></body></html>"""


async def _app():
    from playwright.async_api import async_playwright
    out = os.path.join(B, 'app')
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, '*.png')):
        os.remove(f)
    # device sits right of the caption card area
    dx, dy, dw, dh, sc = 700, 140, 1140, 760, 0.80
    iw, ih = int(dw / sc), int((dh - 40) / sc)
    html = STAGE % (dx, dy, dw, dh, iw, ih, sc, LANG)
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'])
        pg = await br.new_page(viewport={'width': 1920, 'height': 1080})
        await pg.set_content(html, wait_until='load')
        await pg.wait_for_timeout(5000)
        fr = pg.frame_locator('#f')
        app = [f for f in pg.frames if 'app.html' in f.url][0]
        n = 0
        plan = [(0, None), (84, "APP.go('array')"), (108, "APP.plug()"), (190, "APP.go('forecast')"), (250, None)]
        for i in range(250):
            for at, js in plan:
                if at == i and js:
                    await app.evaluate(js)
            await pg.screenshot(path=os.path.join(out, f'a_{n:04d}.png'))
            n += 1
            await pg.wait_for_timeout(15)
        await br.close()
    print('app frames', n)


# ---------------------------------------------------------------- music
def music(dur=64.0, path=None):
    sr = 44100
    t = np.arange(int(sr * dur)) / sr
    out = np.zeros_like(t)
    # chord progression (Hz roots): Dmaj9 - Bm7 - Gmaj7 - A(sus)
    prog = [[146.83, 220.0, 293.66, 369.99, 440.0, 659.25], [123.47, 185.0, 246.94, 293.66, 440.0, 554.37],
            [98.0, 196.0, 246.94, 293.66, 369.99, 587.33], [110.0, 220.0, 277.18, 329.63, 440.0, 659.25]]
    bar = 4.0
    for k in range(int(dur / bar) + 1):
        ch = prog[k % 4]
        s0 = k * bar
        idx = (t >= s0) & (t < s0 + bar + 1.5)
        tt = t[idx] - s0
        env = np.minimum(1, tt / 1.2) * np.exp(-np.maximum(0, tt - bar) * 2.2)
        for j, f in enumerate(ch):
            for det in (-0.12, 0.12):
                out[idx] += 0.045 * env * np.sin(2 * np.pi * (f + det) * tt + j) * (0.6 if j > 3 else 1)
        # pluck arpeggio (eighths) after the intro
        if s0 >= 8:
            for e in range(8):
                st = s0 + e * bar / 8
                f = ch[[2, 3, 4, 5, 4, 3, 5, 4][e]] * 2
                j2 = (t >= st) & (t < st + 0.9)
                ts = t[j2] - st
                out[j2] += 0.05 * np.exp(-ts * 6) * np.sin(2 * np.pi * f * ts) * (1 + 0.3 * np.sin(2 * np.pi * 3 * ts))
        # soft sub pulse
        if s0 >= 16:
            for e in range(4):
                st = s0 + e
                j3 = (t >= st) & (t < st + 0.6)
                ts = t[j3] - st
                out[j3] += 0.12 * np.exp(-ts * 7) * np.sin(2 * np.pi * (ch[0] / 2) * ts * (1 + 0.5 * np.exp(-ts * 30)))
    # shimmer noise riser into final third
    rng = np.random.default_rng(3)
    nz = rng.standard_normal(len(t))
    k = np.ones(200) / 200
    nz = nz - np.convolve(nz, k, 'same')
    out += 0.01 * nz * np.clip((t - dur * 0.55) / (dur * 0.3), 0, 1)
    # simple stereo reverb-ish via delays
    L = out.copy(); Rr = out.copy()
    for d, g in ((0.031, .35), (0.047, .3), (0.083, .25), (0.127, .2), (0.211, .15)):
        n = int(d * sr)
        L[n:] += g * out[:-n]; Rr[int(n * 1.13):] += g * out[:-int(n * 1.13)]
    fade = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 3.0)
    st = np.stack([L * fade, Rr * fade], 1)
    st /= np.abs(st).max() + 1e-9
    st = (st * 0.85 * 32767).astype(np.int16)
    path = path or os.path.join(B, 'music_raw.wav')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())
    return path


# ---------------------------------------------------------------- film
SCENES = [  # (name, source, seconds) source: shot folder or 'full_intro'
    ('intro', 'full_intro', 4.2),
    ('macro', 'macro', None),
    ('reveal', 'reveal', None),
    ('focus', 'focus', None),
    ('explode', 'explode', None),
    ('plug', 'plug', None),
    ('app', 'app', None),
    ('array', 'array', None),
    ('finale', 'finale', None),
    ('outro', 'full_outro', 5.0),
]
XF = 0.7
GRADE = "eq=contrast=1.03:saturation=1.08:brightness=0.012"


def scene_clip(name, src, secs):
    out = os.path.join(B, f's_{name}.mp4')
    if src.startswith('full_'):
        img = os.path.join(B, f'{src}.png')
        # slow push-in on the title card
        n = int(secs * FPS)
        run(['-loop', '1', '-i', img, '-vf',
             f"scale=2304:-1,zoompan=z='1+0.035*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS},fade=in:st=0:d=0.8",
             '-frames:v', str(n), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out])
        return out, secs
    if src == 'app':
        frames = os.path.join(B, 'app', 'a_%04d.png')
        n = len(glob.glob(os.path.join(B, 'app', 'a_*.png')))
    else:
        frames = os.path.join(R, src, 'f_%04d.png')
        n = len(glob.glob(os.path.join(R, src, 'f_*.png')))
    secs = n / FPS
    card = os.path.join(B, f'card_{name}.png')
    A, Bt = 0.5, secs - 0.5
    vf = f"[0]scale=1920:1080:flags=lanczos,unsharp=5:5:0.4,{GRADE}[v]"
    if os.path.exists(card):
        vf += (f";[1]format=rgba,fade=in:st={A}:d=0.5:alpha=1,fade=out:st={Bt - 0.4}:d=0.4:alpha=1[c];"
               f"[v][c]overlay=x='-40*(1-min(max((t-{A})/0.6,0),1))':y=0:enable='between(t,{A},{Bt})'[o]")
        args = ['-framerate', str(FPS), '-i', frames, '-loop', '1', '-framerate', str(FPS), '-i', card,
                '-filter_complex', vf, '-map', '[o]']
    else:
        args = ['-framerate', str(FPS), '-i', frames, '-filter_complex', vf, '-map', '[v]']
    run(args + ['-frames:v', str(n), '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', out])
    return out, secs


def film():
    clips = []
    for name, src, secs in SCENES:
        if src not in ('full_intro', 'full_outro', 'app') and not glob.glob(os.path.join(R, src, 'f_*.png')):
            print('skip (not rendered):', name)
            continue
        clips.append(scene_clip(name, src, secs))
        print('scene', name, round(clips[-1][1], 2))
    args, fc = [], ''
    for p, _ in clips:
        args += ['-i', p]
    acc = clips[0][1]
    prev = '[0]'
    trans = ['fade', 'smoothleft', 'fade', 'circleopen', 'smoothleft', 'fade', 'smoothleft', 'fade', 'fadewhite']
    for i in range(1, len(clips)):
        off = acc - XF
        tr_ = trans[(i - 1) % len(trans)]
        fc += f"{prev}[{i}]xfade=transition={tr_}:duration={XF}:offset={off:.3f}[x{i}];"
        prev = f'[x{i}]'
        acc = off + clips[i][1]
    total = acc
    mpath = music(total + 1)
    fc = fc.rstrip(';')
    out = os.path.join(V, f'heliova_film_{LANG}.mp4')
    run(args + ['-i', mpath, '-filter_complex', fc + f";[{len(clips)}]atrim=0:{total:.3f},afade=out:st={total - 2.5:.3f}:d=2.5,loudnorm=I=-17:TP=-1.5[a]",
                '-map', prev, '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-r', str(FPS), out])
    print('film ->', out, round(total, 1), 's')


# ---------------------------------------------------------------- vertical reel 1080x1920
def reel():
    parts = []
    def still(img, secs, tag):
        o = os.path.join(B, f'r_{tag}.mp4'); n = int(secs * FPS)
        run(['-loop', '1', '-i', img, '-vf', f"scale=1296:-1,zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS}",
             '-frames:v', str(n), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', o])
        parts.append((o, secs))
    def seg(name, src, start, secs):
        o = os.path.join(B, f'r_{name}.mp4')
        frames = os.path.join(B, 'app', 'a_%04d.png') if src == 'app' else os.path.join(R, src, 'f_%04d.png')
        card = os.path.join(B, f'vcard_{name}.png')
        n = int(secs * FPS)
        crop = "crop=1140:760:700:140," if src == 'app' else "crop=900:900:350:0,"
        fc = (f"color=c=0xF3F7FD:s=1080x1920:r={FPS}[bg];[0]{crop}scale=1080:-2:flags=lanczos,unsharp=5:5:0.4,{GRADE}[v];"
              f"[1]format=rgba,fade=in:st=0.3:d=0.5:alpha=1[c];[bg][v]overlay=0:(H-h)/2+150[b];[b][c]overlay=0:'-30*(1-min(max((t-0.3)/0.6,0),1))'[o]")
        if src == 'app':
            fc = fc.replace('overlay=0:(H-h)/2+170', 'overlay=0:(H-h)/2+230')
        run(['-start_number', str(start), '-framerate', str(FPS), '-i', frames, '-loop', '1', '-framerate', str(FPS), '-i', card,
             '-filter_complex', fc, '-map', '[o]', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', o])
        parts.append((o, secs))
    still(os.path.join(B, 'v_hook.png'), 2.6, 'hook')
    seg('reveal', 'reveal', 30, 3.2)
    seg('focus', 'focus', 20, 3.2)
    seg('plug', 'plug', 20, 3.6)
    seg('app', 'app', 90, 3.4)
    seg('array', 'array', 40, 3.4)
    still(os.path.join(B, 'v_cta.png'), 3.4, 'cta')
    # loop: append the hook head again so tail cross-fades into the start
    args, fc = [], ''
    for p, _ in parts:
        args += ['-i', p]
    acc, prev = parts[0][1], '[0]'
    xf = 0.5
    for i in range(1, len(parts)):
        off = acc - xf
        fc += f"{prev}[{i}]xfade=transition={'fade' if i in (1, len(parts) - 1) else 'smoothup'}:duration={xf}:offset={off:.3f}[x{i}];"
        prev = f'[x{i}]'; acc = off + parts[i][1]
    mpath = music(acc + 1, os.path.join(B, 'music_reel.wav'))
    out = os.path.join(V, f'heliova_reel_{LANG}.mp4')
    run(args + ['-i', mpath, '-filter_complex', fc + f"[{len(parts)}]atrim=0:{acc:.3f},afade=out:st={acc - 1.2:.3f}:d=1.2,loudnorm=I=-16:TP=-1.5[a]",
                '-map', prev, '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                '-movflags', '+faststart', '-r', str(FPS), out])
    print('reel ->', out, round(acc, 1), 's')


if __name__ == '__main__':
    w = set(WHAT)
    if w & {'cards', 'all'}:
        asyncio.run(_cards())
    if w & {'app', 'all'}:
        asyncio.run(_app())
    if w & {'film', 'all'}:
        film()
    if w & {'reel', 'all'}:
        reel()
