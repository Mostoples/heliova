"""Heliova v2 cinematic film (16:9) + reel (9:16), EN/ID.
python video/build_film2.py en|id [cards|film|reel|all]
Needs renders/v2/<shot>/f_*.png and video/build/<lang>/app/a_*.png (python video/build_film.py <lang> app).
"""
import os, sys, glob, subprocess, asyncio, wave, base64
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ROOT, 'video')
R = os.path.join(ROOT, 'renders', 'v2')
LANG = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('en', 'id') else 'en'
WHAT = set(sys.argv[2:] or ['all'])
B = os.path.join(V, 'build2', LANG)
APP = os.path.join(V, 'build', LANG, 'app')
os.makedirs(B, exist_ok=True)
FPS = 24
FF = (glob.glob(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg-*/bin/ffmpeg.exe')) or ['ffmpeg'])[0]


def run(args):
    r = subprocess.run([FF, '-y', '-hide_banner', '-loglevel', 'error'] + args)
    if r.returncode:
        raise SystemExit('ffmpeg failed')


T = {
 'en': {
  'word_s': 'AIoT plug-and-play concentrated solar power', 'word_k': 'I2ASPO 2026',
  'dawn': ('01 · The opportunity', 'Every sunrise brings', '~5 kWh to every m².', 'Indonesia receives ≈ 4.8 kWh/m² of sunlight a day.'),
  'glide': ('02 · Meet Heliova', 'A parabolic trough', 'that plugs in like a module.', 'Curved mirrors · evacuated receiver · edge AI.'),
  'tube': ('03 · Concentrate', '~32 suns,', 'focused on one line.', 'CPV-T receiver: electricity + usable heat.'),
  'track': ('04 · Track', 'Single-axis AI tracking', 'to within ±0.1°.', 'Sky camera + solar-position model, all day.'),
  'explode': ('05 · Anatomy', 'Every part,', 'engineered to couple.', 'Mirrors · receiver · drive · Heliova Core.'),
  'plug': ('06 · Plug & play', 'Couple. Discover.', 'Generate in 3 seconds.', 'Fluid, 48 V DC and CAN data in one push.'),
  'app': ('07 · AIoT', 'A brain in every module.', 'A fleet in your pocket.', 'Digital twin · cloud nowcasting · predictive care.'),
  'field': ('08 · Modular scale', 'From one rooftop', 'to a village grid.', '1 → 8 → 48 modules, tracking in sync.'),
  'out1': 'Bend sunlight.', 'out2': 'Plug in the future.', 'out_s': 'Smart · Affordable · Renewable', 'url': 'heliova-apps.web.app',
  'hook': ('Diesel still lights', 'thousands of islands.'), 'cta': 'Try the live demo',
 },
 'id': {
  'word_s': 'Energi surya terkonsentrasi plug-and-play berbasis AIoT', 'word_k': 'I2ASPO 2026',
  'dawn': ('01 · Peluang', 'Setiap matahari terbit', 'membawa ~5 kWh per m².', 'Indonesia menerima ≈ 4,8 kWh/m² sinar matahari per hari.'),
  'glide': ('02 · Kenalkan Heliova', 'Parabolic trough', 'yang tersambung seperti modul.', 'Cermin lengkung · receiver vakum · edge AI.'),
  'tube': ('03 · Konsentrasi', '~32 matahari,', 'difokuskan ke satu garis.', 'Receiver CPV-T: listrik + panas siap pakai.'),
  'track': ('04 · Pelacakan', 'Pelacakan AI satu sumbu', 'hingga ±0,1°.', 'Kamera langit + model posisi matahari, sepanjang hari.'),
  'explode': ('05 · Anatomi', 'Setiap bagian,', 'dirancang untuk tersambung.', 'Cermin · receiver · penggerak · Heliova Core.'),
  'plug': ('06 · Plug & play', 'Sambung. Terdeteksi.', 'Menghasilkan dalam 3 detik.', 'Fluida, DC 48 V, dan data CAN sekali dorong.'),
  'app': ('07 · AIoT', 'Otak di setiap modul.', 'Armada di saku Anda.', 'Digital twin · prakiraan awan · perawatan prediktif.'),
  'field': ('08 · Skala modular', 'Dari satu atap', 'hingga jaringan desa.', '1 → 8 → 48 modul, melacak serempak.'),
  'out1': 'Pusatkan sinar surya.', 'out2': 'Sambungkan masa depan.', 'out_s': 'Cerdas · Terjangkau · Terbarukan', 'url': 'heliova-apps.web.app',
  'hook': ('Diesel masih menerangi', 'ribuan pulau.'), 'cta': 'Coba demo langsung',
 }}[LANG]

LOGO = 'data:image/svg+xml;base64,' + base64.b64encode(open(os.path.join(ROOT, 'web', 'assets', 'logo.svg'), 'rb').read()).decode()
CSS = """@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:__W__px;height:__H__px;background:transparent;font-family:'Plus Jakarta Sans',sans-serif;color:#0D1A33;overflow:hidden}
.scrim{position:absolute;left:0;bottom:0;width:70%;height:70%;background:radial-gradient(ellipse 88% 88% at 0% 100%,rgba(246,249,255,.95),rgba(246,249,255,.82) 42%,rgba(246,249,255,.4) 62%,rgba(246,249,255,0) 80%)}
.cap{position:absolute;left:110px;bottom:118px;max-width:1100px}
.ln{width:96px;height:3px;border-radius:3px;background:linear-gradient(90deg,#2F7BFF,#FF9A1F);margin-bottom:22px}
.k{font:700 23px 'JetBrains Mono';text-shadow:0 0 14px #fff,0 0 4px #fff;letter-spacing:.18em;text-transform:uppercase;color:#0E35B0;margin-bottom:14px}
h1{font-size:80px;line-height:1.0;letter-spacing:-.045em;font-weight:800;text-shadow:0 2px 30px rgba(255,255,255,.6)}
.g{background:linear-gradient(100deg,#0F3BC0,#2463E8 62%,#C96400);-webkit-background-clip:text;color:transparent;text-shadow:none}
.s{font-size:26px;font-weight:600;color:#26324D;margin-top:18px;text-shadow:0 0 10px rgba(255,255,255,.9)}
.d{margin-left:-.12em}
.logo{position:absolute;right:76px;top:60px;display:flex;align-items:center;gap:12px;font-weight:800;font-size:28px;letter-spacing:-.02em;opacity:.92}
.logo img{width:42px}
.word{position:absolute;left:0;right:0;top:66%;text-align:center}
.word h2{font-size:132px;font-weight:800;letter-spacing:-.05em;line-height:1}
.word p{font-size:30px;font-weight:600;color:#44526E;margin-top:16px}
.word .m{font:600 20px 'JetBrains Mono';letter-spacing:.3em;color:#8693AC;margin-top:22px}
.out{position:absolute;left:0;right:0;top:63%;text-align:center}
.out h2{font-size:84px;font-weight:800;letter-spacing:-.045em;line-height:1.02}
.out p{font-size:28px;font-weight:600;color:#44526E;margin-top:18px;letter-spacing:.04em}
.out .m{font:600 22px 'JetBrains Mono';color:#1646D6;margin-top:16px;letter-spacing:.08em}
"""


def page(body, w=1920, h=1080, extra=''):
    return f"<html><head><style>{CSS.replace('__W__', str(w)).replace('__H__', str(h))}{extra}</style></head><body>{body}</body></html>"


def dot(x):
    return x[:-1] + '<span class="d">.</span>' if x.endswith('.') else x


def cap_html(key, vertical=False):
    k, t1, t2, s = T[key]
    body = f"""<div class="scrim"></div><div class="cap"><div class="ln"></div><div class="k">{k}</div><h1>{dot(t1)}<br><span class="g">{dot(t2)}</span></h1><div class="s">{s}</div></div><div class="logo"><img src="{LOGO}">Heliova</div>"""
    if vertical:
        ex = ('.scrim{top:0;bottom:auto;width:100%;height:40%;background:linear-gradient(180deg,rgba(246,249,255,.95),rgba(246,249,255,0))}'
              '.cap{left:70px;right:70px;top:230px;bottom:auto}h1{font-size:84px}.s{font-size:30px}.k{font-size:24px}.logo{right:auto;left:70px;top:90px}')
        return page(body, 1080, 1920, ex)
    return page(body)


async def _cards():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 1920, 'height': 1080})
        for k in ('dawn', 'glide', 'tube', 'track', 'explode', 'plug', 'app', 'field'):
            await pg.set_content(cap_html(k), wait_until='networkidle'); await pg.wait_for_timeout(250)
            await pg.screenshot(path=os.path.join(B, f'cap_{k}.png'), omit_background=True)
        await pg.set_content(page(f"<div class='word'><h2>Heliova</h2><p>{T['word_s']}</p><div class='m'>{T['word_k']}</div></div>"), wait_until='networkidle')
        await pg.wait_for_timeout(250)
        await pg.screenshot(path=os.path.join(B, 'word.png'), omit_background=True)
        await pg.set_content(page(f"<div class='out'><h2>{dot(T['out1'])}<br><span class='g'>{dot(T['out2'])}</span></h2><p>{T['out_s']}</p><div class='m'>{T['url']}</div></div>"), wait_until='networkidle')
        await pg.wait_for_timeout(250)
        await pg.screenshot(path=os.path.join(B, 'out.png'), omit_background=True)
        pv = await br.new_page(viewport={'width': 1080, 'height': 1920})
        for k in ('glide', 'tube', 'track', 'plug', 'app', 'field'):
            await pv.set_content(cap_html(k, True), wait_until='networkidle'); await pv.wait_for_timeout(250)
            await pv.screenshot(path=os.path.join(B, f'vcap_{k}.png'), omit_background=True)
        ex = '.word{top:60%}.word h2{font-size:96px}.word p{font-size:30px;padding:0 60px}.out{top:58%}.out h2{font-size:76px}'
        await pv.set_content(page(f"<div class='word'><h2>{dot(T['hook'][0])}<br><span class='g'>{dot(T['hook'][1])}</span></h2></div>", 1080, 1920, ex + '.word h2{font-size:78px;line-height:1.05}'), wait_until='networkidle')
        await pv.wait_for_timeout(250)
        await pv.screenshot(path=os.path.join(B, 'vhook.png'), omit_background=True)
        await pv.set_content(page(f"<div class='out'><h2>{dot(T['out1'])}<br><span class='g'>{dot(T['out2'])}</span></h2><p>{T['cta']}</p><div class='m'>{T['url']}</div></div>", 1080, 1920, ex), wait_until='networkidle')
        await pv.wait_for_timeout(250)
        await pv.screenshot(path=os.path.join(B, 'vout.png'), omit_background=True)
        await br.close()
    print('cards ok')


# ---------------------------------------------------------------- audio
SR = 44100


def env_adsr(n, a, r):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-3)) * np.exp(-t / max(r, 1e-3))


def music(dur, hits, whooshes, path):
    t = np.arange(int(SR * dur)) / SR
    out = np.zeros((len(t), 2))
    prog = [[73.42, 146.83, 220.0, 293.66, 369.99, 440.0], [61.74, 123.47, 185.0, 246.94, 293.66, 369.99],
            [49.0, 98.0, 196.0, 246.94, 293.66, 392.0], [55.0, 110.0, 220.0, 277.18, 329.63, 440.0]]
    bar = 4.0
    rng = np.random.default_rng(7)
    for k in range(int(dur / bar) + 1):
        ch = prog[k % 4]
        s0 = k * bar
        i0, i1 = int(s0 * SR), min(len(t), int((s0 + bar + 2.0) * SR))
        tt = t[i0:i1] - s0
        env = np.minimum(1, tt / 1.6) * np.exp(-np.maximum(0, tt - bar) * 1.6)
        for j, f in enumerate(ch):
            for det, pan in ((-0.15, 0.3), (0.15, 0.7)):
                w = np.sin(2 * np.pi * (f + det) * tt + j) + 0.25 * np.sin(4 * np.pi * (f + det) * tt)
                g = (0.05 if j else 0.07) * env * w
                out[i0:i1, 0] += g * (1 - pan)
                out[i0:i1, 1] += g * pan
        # rising arpeggio after the intro
        if s0 >= 4.5:
            for e in range(8):
                st = s0 + e * bar / 8
                f = ch[[2, 3, 4, 5, 4, 3, 5, 4][e]] * 2
                j0, j1 = int(st * SR), min(len(t), int((st + 1.2) * SR))
                ts = t[j0:j1] - st
                v = 0.045 * np.exp(-ts * 5) * np.sin(2 * np.pi * f * ts) * min(1, (s0 - 4) / 16 + 0.4)
                out[j0:j1, 0] += v * (0.35 + 0.3 * (e % 2)); out[j0:j1, 1] += v * (0.65 - 0.3 * (e % 2))
        # heartbeat sub pulse in the middle section
        if 9 <= s0 < dur - 9:
            for e in (0, 0.42, 2, 2.42):
                st = s0 + e
                j0, j1 = int(st * SR), min(len(t), int((st + 0.5) * SR))
                ts = t[j0:j1] - st
                v = 0.16 * np.exp(-ts * 9) * np.sin(2 * np.pi * 52 * ts * (1 + 0.6 * np.exp(-ts * 40)))
                out[j0:j1] += v[:, None]
    # impacts (logo ignition / outro)
    for ht in hits:
        j0 = int(ht * SR); n = min(len(t) - j0, int(3.5 * SR))
        if n <= 0:
            continue
        ts = np.arange(n) / SR
        boom = 0.55 * np.exp(-ts * 2.2) * np.sin(2 * np.pi * 42 * ts * (1 + 1.4 * np.exp(-ts * 12)))
        nz = rng.standard_normal(n) * np.exp(-ts * 6) * 0.08
        shim = 0.05 * np.exp(-ts * 1.2) * (np.sin(2 * np.pi * 1760 * ts) + np.sin(2 * np.pi * 2637 * ts)) * np.minimum(1, ts * 8)
        out[j0:j0 + n] += (boom + nz + shim)[:, None]
    # whooshes (filtered noise sweep, centred on each transition)
    for wt in whooshes:
        d = 1.2
        j0 = int((wt - d * 0.6) * SR); n = int(d * SR)
        if j0 < 0 or j0 + n > len(t):
            continue
        ts = np.arange(n) / SR
        nz = rng.standard_normal(n)
        k = np.ones(18) / 18
        nz = np.convolve(nz, k, 'same') - np.convolve(nz, np.ones(160) / 160, 'same')
        e = np.sin(np.pi * ts / d) ** 2
        pan = ts / d
        out[j0:j0 + n, 0] += 0.18 * e * nz * (1 - pan)
        out[j0:j0 + n, 1] += 0.18 * e * nz * pan
    # long riser into the finale
    j0 = int(max(0, dur - 14) * SR); j1 = int(max(0, dur - 6) * SR)
    ts = (np.arange(j1 - j0)) / SR
    out[j0:j1] += (0.03 * (ts / max(ts[-1], 1)) ** 2 * rng.standard_normal(j1 - j0))[:, None]
    # reverb-ish
    dry = out.copy()
    for d, g in ((0.029, .32), (0.041, .28), (0.067, .24), (0.113, .2), (0.173, .16), (0.257, .12)):
        n = int(d * SR)
        out[n:, 0] += g * dry[:-n, 1]; out[n:, 1] += g * dry[:-n, 0]
    fade = np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 2.5)
    out *= fade[:, None]
    out /= np.abs(out).max() + 1e-9
    pcm = (out * 0.9 * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return path


# ---------------------------------------------------------------- film
GRADE = ("split[a][b];[b]curves=all='0/0 0.9/0 1/1',gblur=sigma=24[g];[a][g]blend=all_mode=screen:all_opacity=0.32,"
         "eq=contrast=1.04:saturation=1.07,unsharp=5:5:0.35,noise=alls=3:allf=t+u")
SCENES = [('logo_in', None), ('dawn', 'dawn'), ('glide', 'glide'), ('tube', 'tube'), ('track', 'track'), ('explode', 'explode'),
          ('plug', 'plug'), ('app', 'app'), ('field', 'field'), ('hero', None), ('logo_out', None)]
XF = 0.8


def frames_of(name):
    if name == 'app':
        return os.path.join(APP, 'a_%04d.png'), len(glob.glob(os.path.join(APP, 'a_*.png')))
    return os.path.join(R, name, 'f_%04d.png'), len(glob.glob(os.path.join(R, name, 'f_*.png')))


def sun_glow():
    """Warm radial glow PNG used to bloom the sun in the dawn shot."""
    from PIL import Image
    import numpy as np
    g = os.path.join(B, 'sunglow.png')
    if not os.path.exists(g):
        n = 1000
        y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
        r = np.sqrt(x * x + y * y)
        a = np.clip(np.exp(-r * 5.5) * 0.95 + np.exp(-r * 1.6) * 0.35 - 0.01, 0, 1)
        img = np.zeros((n, n, 4), np.uint8)
        img[..., 0], img[..., 1], img[..., 2] = 255, 214, 150
        img[..., 3] = (a * 255).astype(np.uint8)
        Image.fromarray(img, 'RGBA').save(g)
    return g


def sun_pos(path):
    from PIL import Image
    import numpy as np
    a = np.asarray(Image.open(path).convert('L').resize((800, 450))).astype(float)
    a[300:] = 0
    y, x = np.unravel_index(np.argmax(a), a.shape)
    return x * 1920 / 800, y * 1080 / 450


def scene(name, cap):
    out = os.path.join(B, f's_{name}.mp4')
    src, n = frames_of(name)
    secs = n / FPS
    inputs = ['-framerate', str(FPS), '-i', src]
    fc = f"[0]scale=1920:1080:flags=lanczos,{GRADE}[v]"
    last = '[v]'
    ov = None
    if name == 'dawn':
        x0, y0 = sun_pos(os.path.join(R, name, 'f_0000.png'))
        x1, y1 = sun_pos(os.path.join(R, name, f'f_{n - 1:04d}.png'))
        inputs += ['-loop', '1', '-framerate', str(FPS), '-i', sun_glow()]
        fc += (f";[1]format=rgba[sg];{last}[sg]overlay=x='{x0:.0f}+({x1 - x0:.0f})*t/{secs:.2f}-500':y='{y0:.0f}+({y1 - y0:.0f})*t/{secs:.2f}-500'[vg]")
        last = '[vg]'
    if cap:
        ov, a, b = os.path.join(B, f'cap_{cap}.png'), 0.7, secs - 0.6
    elif name == 'logo_in':
        ov, a, b = os.path.join(B, 'word.png'), 2.9, secs + 5
    elif name == 'logo_out':
        ov, a, b = os.path.join(B, 'out.png'), 0.9, secs + 5
    if ov:
        inputs += ['-loop', '1', '-framerate', str(FPS), '-i', ov]
        idx = 2 if name == 'dawn' else 1
        fc += (f";[{idx}]format=rgba,fade=in:st={a}:d=0.7:alpha=1" + (f",fade=out:st={b - 0.5}:d=0.5:alpha=1" if b < secs else '') +
               f"[c];{last}[c]overlay=x='-36*(1-min(max((t-{a})/0.9,0),1))*{0 if not cap else 1}':y='24*(1-min(max((t-{a})/0.9,0),1))*{1 if not cap else 0}':enable='gte(t,{a})'[o]")
        last = '[o]'
    if name == 'logo_in':
        fc += f";{last}fade=in:st=0:d=0.9:color=white[o2]"
        last = '[o2]'
    if name == 'logo_out':
        fc += f";{last}fade=out:st={secs - 1.0}:d=1.0:color=white[o2]"
        last = '[o2]'
    run(inputs + ['-filter_complex', fc, '-map', last, '-frames:v', str(n), '-c:v', 'libx264', '-crf', '15', '-preset', 'medium',
                  '-pix_fmt', 'yuv420p', out])
    return out, secs


def film():
    clips = []
    for name, cap in SCENES:
        src, n = frames_of(name)
        if n == 0:
            print('skip', name); continue
        clips.append((name,) + scene(name, cap))
        print('scene', name, round(clips[-1][2], 2))
    args, fc, acc, prev, tpoints = [], '', clips[0][2], '[0]', []
    for c in clips:
        args += ['-i', c[1]]
    for i in range(1, len(clips)):
        off = acc - XF
        tr = 'fadewhite' if clips[i][0] in ('logo_out',) or clips[i - 1][0] == 'logo_in' else 'fade'
        fc += f"{prev}[{i}]xfade=transition={tr}:duration={XF}:offset={off:.3f}[x{i}];"
        prev = f'[x{i}]'
        tpoints.append(off + XF / 2)
        acc = off + clips[i][2]
    total = acc
    hit_in = 0.6 * clips[0][2]
    hit_out = tpoints[-1] + 0.9 if tpoints else total - 4
    mp = music(total + 0.5, [hit_in, hit_out], tpoints[1:-1], os.path.join(B, 'music.wav'))
    out = os.path.join(V, f'heliova_film_v2_{LANG}.mp4')
    run(args + ['-i', mp, '-filter_complex', fc + f"[{len(clips)}]atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5[a]",
                '-map', prev, '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-r', str(FPS), out])
    print('film ->', out, round(total, 1), 's')


def reel():
    parts = []
    def seg(name, cap, start, secs, crop=None):
        src, n = frames_of(name)
        o = os.path.join(B, f'r_{name}.mp4'); nn = int(secs * FPS)
        crop = crop or 'crop=900:900:350:0'
        if name == 'app':
            crop = 'crop=1140:760:700:140'
        ov = os.path.join(B, f'vcap_{cap}.png') if cap else None
        fc = f"color=c=0xF3F7FD:s=1080x1920:r={FPS}[bg];[0]{crop},scale=1080:-2:flags=lanczos,{GRADE}[v];[bg][v]overlay=0:(H-h)/2+{230 if name == 'app' else 170}[b]"
        ins = ['-start_number', str(start), '-framerate', str(FPS), '-i', src]
        last = '[b]'
        if ov:
            ins += ['-loop', '1', '-framerate', str(FPS), '-i', ov]
            fc += f";[1]format=rgba,fade=in:st=0.25:d=0.5:alpha=1[c];[b][c]overlay=0:'-30*(1-min(max((t-0.25)/0.6,0),1))'[o]"
            last = '[o]'
        run(ins + ['-filter_complex', fc, '-map', last, '-frames:v', str(nn), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', o])
        parts.append((o, secs))
    def logo(name, ov, secs, start=0):
        src, n = frames_of(name)
        o = os.path.join(B, f'r_{name}.mp4'); nn = int(secs * FPS)
        fc = (f"[0]crop=900:900:350:0,scale=1080:-2:flags=lanczos[v];color=c=0xF3F7FD:s=1080x1920:r={FPS}[bg];[bg][v]overlay=0:220[b];"
              f"[1]format=rgba,fade=in:st={0.9 if name == 'logo_out' else 1.4}:d=0.6:alpha=1[c];[b][c]overlay=0:0[o]")
        run(['-start_number', str(start), '-framerate', str(FPS), '-i', src, '-loop', '1', '-framerate', str(FPS), '-i', ov,
             '-filter_complex', fc, '-map', '[o]', '-frames:v', str(nn), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', o])
        parts.append((o, secs))
    logo('logo_in', os.path.join(B, 'vhook.png'), 3.0, 40)
    seg('glide', 'glide', 10, 3.0)
    seg('tube', 'tube', 25, 3.0)
    seg('track', 'track', 20, 2.8)
    seg('plug', 'plug', 30, 3.2)
    seg('app', 'app', 90, 3.0)
    seg('field', 'field', 50, 3.2)
    logo('logo_out', os.path.join(B, 'vout.png'), 3.6, 10)
    args, fc, acc, prev, tps = [], '', parts[0][1], '[0]', []
    for p_ in parts:
        args += ['-i', p_[0]]
    for i in range(1, len(parts)):
        off = acc - 0.5
        fc += f"{prev}[{i}]xfade=transition=fade:duration=0.5:offset={off:.3f}[x{i}];"
        prev = f'[x{i}]'; tps.append(off + 0.25); acc = off + parts[i][1]
    mp = music(acc + 0.5, [1.6, tps[-1] + 0.6], tps[:-1], os.path.join(B, 'music_reel.wav'))
    out = os.path.join(V, f'heliova_reel_v2_{LANG}.mp4')
    run(args + ['-i', mp, '-filter_complex', fc + f"[{len(parts)}]atrim=0:{acc:.3f},loudnorm=I=-15:TP=-1.5[a]", '-map', prev, '-map', '[a]',
                '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
    print('reel ->', out, round(acc, 1), 's')


if __name__ == '__main__':
    if WHAT & {'cards', 'all'}:
        asyncio.run(_cards())
    if WHAT & {'film', 'all'}:
        film()
    if WHAT & {'reel', 'all'}:
        reel()
