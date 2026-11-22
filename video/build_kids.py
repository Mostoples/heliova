"""Heliova explainer for kids (Bahasa Indonesia, 16:9) — narrated by edge-tts, mascot 'Mentari'.
python video/build_kids.py
Needs renders/v2/<shot>/f_*.png and video/build/id/app/a_*.png.
"""
import os, glob, json, subprocess, asyncio, wave, base64
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, 'renders', 'v2')
APP = os.path.join(ROOT, 'video', 'build', 'id', 'app')
B = os.path.join(ROOT, 'video', 'build_kids')
os.makedirs(B, exist_ok=True)
FPS = 24
FF = (glob.glob(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg-*/bin/ffmpeg.exe')) or ['ffmpeg'])[0]
FP = FF.replace('ffmpeg.exe', 'ffprobe.exe')
VOICE = 'id-ID-GadisNeural'

# (shot, start_frame, emoji, narration)
LINES = [
    ('logo_in', 0, '☀️', 'Halo, teman-teman! Aku Mentari. Hari ini kita belajar bagaimana sinar matahari bisa menjadi listrik!'),
    ('dawn', 0, '🌅', 'Setiap pagi, matahari mengirim energi yang sangat banyak ke bumi. Sayang sekali kalau tidak dipakai, kan?'),
    ('glide', 0, '🥣', 'Ini Heliova! Cerminnya melengkung seperti mangkuk panjang yang menangkap sinar matahari.'),
    ('tube', 0, '🔍', 'Semua sinar dipantulkan ke satu pipa di tengah, seperti kaca pembesar. Pipanya jadi panas dan bisa membuat listrik!'),
    ('track', 0, '🌻', 'Heliova juga pintar. Seperti bunga matahari, cerminnya berputar mengikuti matahari dari pagi sampai sore.'),
    ('explode', 0, '🔋', 'Di dalam kotak pintarnya ada baterai untuk menyimpan listrik, dan tangki seperti termos untuk menyimpan panas.'),
    ('plug', 0, '🚃', 'Modulnya bisa disambung seperti gerbong kereta. Klik! Langsung bekerja.'),
    ('field', 0, '🏡', 'Semakin banyak modul, semakin banyak rumah yang mendapat listrik. Bahkan bisa untuk satu desa!'),
    ('app', 60, '📱', 'Listriknya bisa menyalakan lampu, mengisi HP, dan menjaga ikan nelayan tetap segar. Semua bisa dipantau lewat HP.'),
    ('hero', 0, '⚠️', 'Tapi ingat ya: jangan pernah menatap cahaya pantulan cermin, dan jangan menyentuh pipanya karena panas!'),
    ('logo_out', 0, '💙', 'Heliova, energi matahari yang pintar untuk semua. Sampai jumpa, teman-teman!'),
]


def run(args):
    r = subprocess.run([FF, '-y', '-hide_banner', '-loglevel', 'error'] + args)
    if r.returncode:
        raise SystemExit('ffmpeg failed')


def dur(path):
    out = subprocess.run([FP, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout
    return float(out.strip())


async def tts():
    import edge_tts
    for i, (_, _, _, txt) in enumerate(LINES):
        p = os.path.join(B, f'v{i:02d}.mp3')
        if os.path.exists(p) and os.path.getsize(p) > 1000:
            continue
        for attempt in range(6):
            try:
                await edge_tts.Communicate(txt, VOICE, rate='-4%', pitch='+12Hz').save(p)
                break
            except Exception as ex:
                print('tts retry', i, attempt, str(ex)[:60])
                if os.path.exists(p):
                    os.remove(p)
                await asyncio.sleep(6 * (attempt + 1))
        await asyncio.sleep(2.5)


MASCOT = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 200'>
<defs><radialGradient id='g' cx='.4' cy='.35'><stop offset='0' stop-color='#FFE7A3'/><stop offset='.6' stop-color='#FFB52E'/><stop offset='1' stop-color='#FF8A00'/></radialGradient></defs>
<g stroke='#FFB52E' stroke-width='9' stroke-linecap='round'>
<line x1='100' y1='8' x2='100' y2='30'/><line x1='100' y1='170' x2='100' y2='192'/><line x1='8' y1='100' x2='30' y2='100'/><line x1='170' y1='100' x2='192' y2='100'/>
<line x1='35' y1='35' x2='50' y2='50'/><line x1='150' y1='150' x2='165' y2='165'/><line x1='35' y1='165' x2='50' y2='150'/><line x1='150' y1='50' x2='165' y2='35'/></g>
<circle cx='100' cy='100' r='62' fill='url(#g)'/>
<circle cx='78' cy='92' r='9' fill='#3A2400'/><circle cx='122' cy='92' r='9' fill='#3A2400'/>
<circle cx='81' cy='89' r='3' fill='#fff'/><circle cx='125' cy='89' r='3' fill='#fff'/>
<circle cx='66' cy='112' r='9' fill='#FF7A59' opacity='.55'/><circle cx='134' cy='112' r='9' fill='#FF7A59' opacity='.55'/>
<path d='M80 116 Q100 136 120 116' fill='none' stroke='#3A2400' stroke-width='6' stroke-linecap='round'/></svg>"""
LOGO = 'data:image/svg+xml;base64,' + base64.b64encode(open(os.path.join(ROOT, 'web', 'assets', 'logo.svg'), 'rb').read()).decode()


def bubble_html(emoji, txt, title=None):
    tt = f"<div class='t'>{title}</div>" if title else ''
    return f"""<html><head><style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&display=swap');
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;background:transparent;font-family:'Baloo 2',sans-serif;overflow:hidden}}
.b{{position:absolute;left:300px;right:90px;bottom:60px;padding:26px 40px 28px 34px;border-radius:44px;background:rgba(255,255,255,.95);
 box-shadow:0 18px 50px rgba(30,80,200,.25),0 0 0 6px rgba(255,190,70,.55);display:flex;gap:26px;align-items:center}}
.b:before{{content:'';position:absolute;left:-26px;bottom:46px;border:22px solid transparent;border-right:30px solid rgba(255,255,255,.95)}}
.e{{font-size:76px;line-height:1}}
.x{{font-size:47px;line-height:1.18;font-weight:700;color:#14214A}}
.t{{position:absolute;left:90px;top:300px;padding:34px 48px;border-radius:44px;background:rgba(255,255,255,.94);box-shadow:0 18px 50px rgba(30,80,200,.25),0 0 0 6px rgba(255,190,70,.55);text-align:left;font-size:80px;font-weight:800;color:#14214A;line-height:1.05;text-shadow:0 6px 0 #fff,0 0 30px #fff}}
.t span{{color:#2F7BFF}}
.logo{{position:absolute;right:70px;top:50px;display:flex;gap:12px;align-items:center;font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:30px;color:#14214A}}
.logo img{{width:46px}}
</style></head><body>{tt}<div class='logo'><img src='{LOGO}'>Heliova</div><div class='b'><div class='e'>{emoji}</div><div class='x'>{txt}</div></div></body></html>"""


async def cards():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 1920, 'height': 1080})
        for i, (_, _, emo, txt) in enumerate(LINES):
            title = "Bagaimana <span>Matahari</span><br>Jadi Listrik?" if i == 0 else None
            await pg.set_content(bubble_html(emo, txt, title), wait_until='networkidle')
            await pg.wait_for_timeout(250)
            await pg.screenshot(path=os.path.join(B, f'c{i:02d}.png'), omit_background=True)
        pm = await br.new_page(viewport={'width': 300, 'height': 300})
        await pm.set_content(f"<html><body style='margin:0;background:transparent'>{MASCOT.replace('<svg ', '<svg width=300 height=300 ')}</body></html>")
        await pm.screenshot(path=os.path.join(B, 'mascot.png'), omit_background=True)
        await br.close()


def frames(shot):
    if shot == 'app':
        return os.path.join(APP, 'a_%04d.png'), len(glob.glob(os.path.join(APP, 'a_*.png')))
    return os.path.join(R, shot, 'f_%04d.png'), len(glob.glob(os.path.join(R, shot, 'f_*.png')))


def scene(i, shot, start, T):
    src, n = frames(shot)
    n -= start
    src_secs = n / FPS
    k = max(1.0, T / src_secs)  # slow down to fit narration, never speed up
    out = os.path.join(B, f's{i:02d}.mp4')
    crop = 'crop=1140:760:700:140,scale=-2:1000,pad=1920:1080:(ow-iw)/2:10:color=0xF3F7FD,' if shot == 'app' else ''
    fc = (f"[0]{crop}scale=1920:1080:flags=lanczos,setpts={k:.4f}*PTS,eq=saturation=1.12:brightness=0.02,"
          f"tpad=stop_mode=clone:stop_duration=5[v];"
          f"[1]format=rgba,fade=in:st=0.25:d=0.4:alpha=1[c];[v][c]overlay=0:'20*(1-min(t/0.45,1))'[a];"
          f"[2]format=rgba[m];[a][m]overlay=x=40:y='H-330+14*sin(2*PI*t*1.6)'[o]")
    run(['-start_number', str(start), '-framerate', str(FPS), '-i', src, '-loop', '1', '-framerate', str(FPS), '-i', os.path.join(B, f'c{i:02d}.png'),
         '-loop', '1', '-framerate', str(FPS), '-i', os.path.join(B, 'mascot.png'), '-filter_complex', fc, '-map', '[o]',
         '-t', f'{T:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', out])
    return out


def music(total, path):
    sr = 44100
    t = np.arange(int(sr * total)) / sr
    out = np.zeros_like(t)
    prog = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
    beat = 0.5
    for k in range(int(total / beat)):
        ch = prog[(k // 8) % 4]
        f = ch[[0, 1, 2, 1][k % 4]] * (2 if k % 8 >= 4 else 1)
        i0 = int(k * beat * sr); n = int(0.45 * sr)
        tt = np.arange(min(n, len(t) - i0)) / sr
        out[i0:i0 + len(tt)] += 0.12 * np.exp(-tt * 7) * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt))
        if k % 2 == 0:
            out[i0:i0 + len(tt)] += 0.05 * np.exp(-tt * 18) * np.sin(2 * np.pi * ch[0] / 2 * tt)
    out *= np.minimum(1, t / 1.0) * np.minimum(1, (total - t) / 2.0)
    out /= np.abs(out).max() + 1e-9
    pcm = (np.stack([out, out], 1) * 0.6 * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    return path


def build():
    XF = 0.5
    clips, offs, acc = [], [], 0.0
    for i, (shot, start, _, _) in enumerate(LINES):
        vd = dur(os.path.join(B, f'v{i:02d}.mp3'))
        T = vd + 1.1
        clips.append((scene(i, shot, start, T), T))
        offs.append(acc + (0.35 if i else 0.6))
        acc += T - XF
        print('scene', i, shot, round(T, 2))
    total = acc + XF
    args, fc, prev, a = [], '', '[0]', clips[0][1]
    for p_, _ in clips:
        args += ['-i', p_]
    for i in range(1, len(clips)):
        off = a - XF
        fc += f"{prev}[{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}];"
        prev = f'[x{i}]'; a = off + clips[i][1]
    nv = len(clips)
    for i in range(len(LINES)):
        args += ['-i', os.path.join(B, f'v{i:02d}.mp3')]
    args += ['-i', music(total + 1, os.path.join(B, 'music.wav'))]
    vo = ''.join(f"[{nv + i}]adelay={int(offs[i] * 1000)}|{int(offs[i] * 1000)},volume=1.6[a{i}];" for i in range(len(LINES)))
    mix = ''.join(f'[a{i}]' for i in range(len(LINES)))
    fc += vo + f"{mix}amix=inputs={len(LINES)}:normalize=0[vox];[{nv + len(LINES)}]volume=0.22[bg];[vox][bg]amix=inputs=2:normalize=0,atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5[aud]"
    out = os.path.join(ROOT, 'video', 'heliova_anak_id.mp4')
    run(args + ['-filter_complex', fc, '-map', prev, '-map', '[aud]', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow',
                '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
    # subtitles (SRT) for accessibility
    with open(out[:-4] + '.srt', 'w', encoding='utf8') as f:
        for i, (_, _, _, txt) in enumerate(LINES):
            s0, s1 = offs[i], offs[i] + dur(os.path.join(B, f'v{i:02d}.mp3'))
            ts = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x % 1 * 1000):03d}"
            f.write(f"{i + 1}\n{ts(s0)} --> {ts(s1)}\n{txt}\n\n")
    print('kids ->', out, round(total, 1), 's')


if __name__ == '__main__':
    asyncio.run(tts())
    asyncio.run(cards())
    build()
