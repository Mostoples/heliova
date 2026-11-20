"""Update landing + app copy (EN in HTML, ID in i18n.js) for the v2 parabolic-trough design."""
import re, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'web')

EN = {
 'hero.sub': 'Heliova is an AIoT-enabled, plug-and-play parabolic-trough solar power system. Couple modules end-to-end — from one rooftop to a whole village micro-grid — and let edge AI chase every photon.',
 'stat.1': 'line concentration', 'stat.2': 'single-axis AI tracking', 'stat.3': 'solar-to-useful energy*',
 's.tag': '1 module · 3.36 m² aperture',
 's.t2': 'that snaps into a row.',
 's.lead': 'Heliova shrinks a concentrated solar power plant into smart parabolic-trough modules. Each module tracks the sun, focuses light ~32× onto a receiver tube, turns it into electricity <em>and</em> usable heat — and couples to its neighbours in seconds.',
 's.f1': 'Curved mirror panels focus sunlight onto an evacuated receiver tube.',
 's.f2': 'CPV-T receiver delivers electricity plus 80–110 °C heat for drying, cooking and water.',
 's.f3': 'The Heliova Core stores power in LiFePO₄ and heat in a phase-change tank.',
 's.f4t': 'Couple &amp; scale',
 's.f4': 'Quick couplers join fluid, 48 V DC and CAN data module-to-module.',
 'h.s1': 'A sky camera and solar-position algorithm steer the single-axis drive. Edge AI corrects drift to within ±0.1°.',
 'h.s2': 'Eight curved mirror panels reflect parallel sunlight onto a 42 mm receiver line — about 32 suns.',
 'h.s3': 'The CPV-T receiver makes DC power while its coolant loop charges the Core’s phase-change heat tank.',
 'h.s4': 'Modules share energy over the row bus. AI forecasts clouds, balances loads and flags dirty mirrors.',
 'm.lead': 'Tap the empty slots to couple new modules. Each one is discovered automatically, joins the energy bus and starts tracking in sync.',
 'm.pods': 'Modules connected', 'm.homes': 'rural homes powered',
 'm.note': 'Estimates at 4.8 peak-sun-hours and design-target output (500 W<sub>e</sub> + 1.3 kW<sub>th</sub> per module). Simulated values.',
 'x.cap': '≈ 115 kWh/day · one island village',
 'x.r1': 'Scale',
 'q.1a': 'A trough focuses sunlight onto one line, so a narrow high-efficiency receiver does the work of a large panel and captures the heat panels waste. Heliova delivers electricity and stored heat from the same square metre.',
 'q.2a': 'Slide a new module onto the row rails. Quick couplers join the receiver line, the 48 V DC bus and the CAN data line; the module is discovered, assigned an ID and starts tracking in under three seconds.',
 'q.4a': 'Standard curved mirror panels, a single receiver tube, mass-producible frames and open-source firmware keep the bill of materials low, while modularity lets communities buy capacity one module at a time.',
 'q.5a': 'The focal line sits inside an evacuated glass tube. In high wind, maintenance mode or on app command, the drive rotates the trough face-down to a safe stow position within seconds.',
 'c.p': 'Explore the live digital twin of a 24-module Heliova array — running in demo mode right in your browser.',
 'sp.k1': 'Module aperture', 'sp.k2': 'Concentrator', 'sp.k9': 'Footprint',
 'a.c1t': 'CPV-T receiver tube', 'a.c1': 'Evacuated glass envelope around a PV strip and coolant channel.',
 'a.c2t': 'Curved mirror panels', 'a.c2': '8 parabolic glass panels, f = 0.35 m, swap individually.',
 'a.c3t': 'Ribs + torque tube', 'a.c3': 'Lightweight truss keeps the parabola true while it rotates.',
 'a.c4t': 'Single-axis drive', 'a.c4': 'Slew drive + encoder, ±0.1° closed-loop tracking.',
 'a.c5t': 'Quick couplers', 'a.c5': 'Fluid, 48 V DC and CAN join in one push — plug and play.',
 'a.c6t': 'Heliova Core · AIoT', 'a.c6': 'Sky camera, ESP32-S3 edge AI and LoRa/Wi-Fi gateway.',
 'a.c7t': 'Core storage', 'a.c7': '5 kWh LiFePO₄ battery + 10 kWh<sub>th</sub> PCM heat tank.',
 'a.c8t': 'Plug rails', 'a.c8': 'Skid rails align each new module and carry the row bus.',
 'app.e4': 'Trough angle',
}
ID = {
 'hero.sub': 'Heliova adalah sistem energi surya parabolic trough plug-and-play berbasis AIoT. Sambungkan modul ujung-ke-ujung — dari satu atap hingga micro-grid satu desa — dan biarkan edge AI mengejar setiap foton.',
 'stat.1': 'konsentrasi garis', 'stat.2': 'pelacakan AI satu sumbu', 'stat.3': 'surya-ke-energi berguna*',
 's.tag': '1 modul · aperture 3,36 m²',
 's.t2': 'yang tersambung dalam satu baris.',
 's.lead': 'Heliova mengecilkan pembangkit listrik tenaga surya terkonsentrasi menjadi modul parabolic trough yang cerdas. Setiap modul melacak matahari, memfokuskan cahaya ~32× ke pipa receiver, mengubahnya menjadi listrik <em>dan</em> panas siap pakai — lalu tersambung ke modul di sebelahnya dalam hitungan detik.',
 's.f1': 'Panel cermin melengkung memfokuskan sinar ke pipa receiver vakum.',
 's.f2': 'Receiver CPV-T menghasilkan listrik plus panas 80–110 °C untuk pengeringan, memasak, dan air.',
 's.f3': 'Heliova Core menyimpan listrik di LiFePO₄ dan panas di tangki phase-change.',
 's.f4t': 'Sambung &amp; perluas',
 's.f4': 'Quick coupler menyambungkan fluida, DC 48 V, dan data CAN antarmodul.',
 'h.s1': 'Kamera langit dan algoritma posisi matahari mengarahkan penggerak satu sumbu. Edge AI mengoreksi penyimpangan hingga ±0,1°.',
 'h.s2': 'Delapan panel cermin melengkung memantulkan sinar paralel ke garis receiver 42 mm — sekitar 32 matahari.',
 'h.s3': 'Receiver CPV-T menghasilkan listrik DC, sementara loop pendinginnya mengisi tangki panas phase-change di Core.',
 'h.s4': 'Modul berbagi energi lewat bus baris. AI memprakirakan awan, menyeimbangkan beban, dan menandai cermin kotor.',
 'm.lead': 'Ketuk slot kosong untuk menyambungkan modul baru. Setiap modul terdeteksi otomatis, bergabung ke bus energi, dan mulai melacak serempak.',
 'm.pods': 'Modul tersambung', 'm.homes': 'rumah desa teraliri',
 'm.note': 'Estimasi pada 4,8 jam puncak matahari dan output target desain (500 W<sub>e</sub> + 1,3 kW<sub>th</sub> per modul). Nilai simulasi.',
 'x.cap': '≈ 115 kWh/hari · satu desa pulau',
 'x.r1': 'Skala',
 'q.1a': 'Trough memfokuskan sinar ke satu garis, sehingga receiver sempit berefisiensi tinggi bekerja seperti panel besar sekaligus menangkap panas yang terbuang pada panel. Heliova menghasilkan listrik dan panas tersimpan dari meter persegi yang sama.',
 'q.2a': 'Geser modul baru ke rel baris. Quick coupler menyambungkan garis receiver, bus DC 48 V, dan jalur data CAN; modul terdeteksi, diberi ID, dan mulai melacak dalam kurang dari tiga detik.',
 'q.4a': 'Panel cermin lengkung standar, satu pipa receiver, rangka yang mudah diproduksi massal, dan firmware open-source menekan biaya komponen, sementara modularitas memungkinkan warga membeli kapasitas satu modul demi satu modul.',
 'q.5a': 'Garis fokus berada di dalam tabung kaca vakum. Saat angin kencang, mode perawatan, atau perintah dari aplikasi, penggerak memutar trough menghadap ke bawah ke posisi aman dalam hitungan detik.',
 'c.p': 'Jelajahi digital twin langsung dari array Heliova berisi 24 modul — berjalan dalam mode demo langsung di browser Anda.',
 'sp.k1': 'Aperture modul', 'sp.k2': 'Konsentrator', 'sp.k9': 'Dimensi',
 'a.c1t': 'Pipa receiver CPV-T', 'a.c1': 'Selubung kaca vakum berisi strip PV dan saluran pendingin.',
 'a.c2t': 'Panel cermin melengkung', 'a.c2': '8 panel kaca parabola, f = 0,35 m, bisa diganti satu per satu.',
 'a.c3t': 'Rusuk + torque tube', 'a.c3': 'Rangka ringan menjaga bentuk parabola saat berputar.',
 'a.c4t': 'Penggerak satu sumbu', 'a.c4': 'Slew drive + encoder, pelacakan closed-loop ±0,1°.',
 'a.c5t': 'Quick coupler', 'a.c5': 'Fluida, DC 48 V, dan CAN tersambung sekali dorong — plug and play.',
 'a.c6t': 'Heliova Core · AIoT', 'a.c6': 'Kamera langit, edge AI ESP32-S3, dan gateway LoRa/Wi-Fi.',
 'a.c7t': 'Penyimpanan Core', 'a.c7': 'Baterai LiFePO₄ 5 kWh + tangki panas PCM 10 kWh<sub>th</sub>.',
 'a.c8t': 'Rel sambung', 'a.c8': 'Rel skid menyelaraskan modul baru dan membawa bus baris.',
 'app.e4': 'Sudut trough',
 'app.site': 'Situs',
}

# literal (non-i18n) replacements in index.html
LIT = [
 ('data-to="200">0</span>×', 'data-to="32">0</span>×'),
 ('data-to="72">0</span>%', 'data-to="55">0</span>%'),
 ('<b>Heliova Pod</b>', '<b>Heliova Trough</b>'),
 ('alt="Heliova pod concentrating sunlight"', 'alt="Heliova parabolic trough concentrating sunlight"'),
 ('<span class="mono">POD·A3 — <span data-i18n="hud.online">online</span></span>', '<span class="mono">MOD·A1 — <span data-i18n="hud.online">online</span></span>'),
 ('<b class="mono"><span id="hudR">412</span><small> °C</small></b>', '<b class="mono"><span id="hudR">104</span><small> °C</small></b>'),
 ('<b class="mono"><span id="hudW">248</span><small> W</small></b>', '<b class="mono"><span id="hudW">492</span><small> W</small></b>'),
 ('<span class="mono sunc">→ 200× · 412 °C</span>', '<span class="mono sunc">→ 32× · 104 °C</span>'),
 ('alt="Sunlight rays converging on the Heliova receiver"', 'alt="Sunlight rays converging on the Heliova receiver tube"'),
 ('alt="Seven Heliova pods snapped together"', 'alt="Heliova trough modules coupling end-to-end"'),
 ('alt="Array of 19 Heliova pods tracking the sun in sync"', 'alt="Rows of Heliova trough modules powering a village"'),
 ('<b class="mono">19 pods</b>', '<b class="mono">48 modules</b>'),
 ('<td class="hl">250 W → MW, modular</td>', '<td class="hl">500 W → MW, modular</td>'),
 ('<dd class="mono">Ø 1.20 m · 1.13 m²</dd>', '<dd class="mono">2.40 × 1.40 m · 3.36 m²</dd>'),
 ('<dd class="mono">48 facets · f/D 0.375</dd>', '<dd class="mono">Parabolic trough · f 0.35 m</dd>'),
 ('<dd class="mono">~200 suns</dd>', '<dd class="mono">~32× line focus</dd>'),
 ('<dd class="mono">250 W<sub>e</sub> @ 1000 W/m²</dd>', '<dd class="mono">500 W<sub>e</sub> @ 1000 W/m²</dd>'),
 ('<dd class="mono">450 W<sub>th</sub> · 80–95 °C</dd>', '<dd class="mono">1.3 kW<sub>th</sub> · 80–110 °C</dd>'),
 ('<dd class="mono">Dual-axis · ±0.1°</dd>', '<dd class="mono">Single-axis · ±0.1°</dd>'),
 ('<dd class="mono">2.4 kWh LiFePO₄ + 3 kWh<sub>th</sub> PCM</dd>', '<dd class="mono">Core: 5 kWh LiFePO₄ + 10 kWh<sub>th</sub></dd>'),
 ('<dd class="mono">Hex 1.39 m · H 1.6 m</dd>', '<dd class="mono">2.9 × 1.4 m · H 1.95 m</dd>'),
 ('<dd class="mono">≈ Rp 6.5 jt / pod</dd>', '<dd class="mono">≈ Rp 9 jt / module</dd>'),
 ('alt="Heliova pod" loading="lazy"', 'alt="Heliova trough module" loading="lazy"'),
 ('<b class="mono" id="bPods">7</b>', '<b class="mono" id="bPods">8</b>'),
 ('<button class="btn btn-ghost btn-sm" data-preset="1">1</button>\n        <button class="btn btn-ghost btn-sm" data-preset="7">7</button>\n        <button class="btn btn-ghost btn-sm" data-preset="19">19</button>\n        <button class="btn btn-ghost btn-sm" data-preset="37">37</button>',
  '<button class="btn btn-ghost btn-sm" data-preset="1">1</button>\n        <button class="btn btn-ghost btn-sm" data-preset="4">4</button>\n        <button class="btn btn-ghost btn-sm" data-preset="8">8</button>\n        <button class="btn btn-ghost btn-sm" data-preset="16">16</button>\n        <button class="btn btn-ghost btn-sm" data-preset="32">32</button>'),
 ('<svg id="hexStage" viewBox="-360 -320 720 640"></svg>', '<svg id="hexStage" viewBox="-380 -300 760 600"></svg>'),
 ('<meta name="description" content="Heliova is an AIoT-enabled, plug-and-play concentrated solar power pod with modular hexagonal scalability', '<meta name="description" content="Heliova is an AIoT-enabled, plug-and-play parabolic-trough concentrated solar power system with modular scalability'),
]


def set_key(html, key, val):
    # replace innerHTML of the first element carrying data-i18n="key" (handles nested inline tags)
    m = re.search(r'(<(\w+)[^>]*data-i18n="%s"[^>]*>)' % re.escape(key), html)
    if not m:
        return html, False
    tag = m.group(2)
    start = m.end()
    depth, i = 1, start
    pat = re.compile(r'<(/?)%s\b[^>]*>' % tag)
    while depth:
        n = pat.search(html, i)
        depth += -1 if n.group(1) else 1
        i = n.end()
    end = n.start()
    return html[:start] + val + html[end:], True


p = os.path.join(W, 'index.html')
s = open(p, encoding='utf8').read()
miss = []
for k, v in EN.items():
    if k.startswith(('a.c', 'app.')):
        continue
    s, ok = set_key(s, k, v)
    if not ok:
        miss.append(k)
for a, b in LIT:
    if a not in s:
        miss.append('LIT:' + a[:40])
    s = s.replace(a, b)
open(p, 'w', encoding='utf8').write(s)

# callout texts in site.js
p = os.path.join(W, 'js', 'site.js')
js = open(p, encoding='utf8').read()
for k in [k for k in EN if k.startswith('a.c')]:
    js, n = re.subn(r"'%s': '[^']*'" % re.escape(k), "'%s': '%s'" % (k, EN[k].replace("'", "\\'")), js)
    if not n:
        miss.append('JS:' + k)
open(p, 'w', encoding='utf8').write(js)

# Indonesian dictionary
p = os.path.join(W, 'js', 'i18n.js')
src = open(p, encoding='utf8').read()
d = json.loads(src[src.index('{'):src.rindex('}') + 1])
d.update(ID)
open(p, 'w', encoding='utf8').write('/* generated from i18n_id.json */\nwindow.I18N_ID=' + json.dumps(d, ensure_ascii=False, indent=0) + ';\n')
json.dump(d, open(os.path.join(W, 'i18n_id.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('missing:', miss)
