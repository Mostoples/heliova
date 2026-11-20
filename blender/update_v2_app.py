"""Rework app.js simulation + maps and landing builder/HUD for the v2 trough modules."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, 'web')

# ------------------------------------------------------------------ app.js
p = os.path.join(W, 'js', 'app.js')
s = open(p, encoding='utf8').read()
a = s.index("  const N = 19;")
b = s.index("  const podW =")
s = s[:a] + """  const PODS = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 8; c++)
    PODS.push({ id: r * 8 + c, a: [c, r], name: 'MOD·' + 'ABC'[r] + (c + 1), soil: 0.9 + Math.random() * 0.08, health: 0.95 + Math.random() * 0.05 });
  [17, 20].forEach(i => PODS[i].soil = 0.84 + Math.random() * 0.03);
""" + s[b:]
R = [
    ("const podW = (p, h) => 250 * dni(h)", "const podW = (p, h) => 500 * dni(h)"),
    ("Y = kw => T + ph - kw / 9 * ph", "Y = kw => T + ph - kw / 36 * ph"),
    ("c.fillText((9 - k * 3) + '', 12, y + 3);", "c.fillText((36 - k * 12) + '', 12, y + 3);"),
    ("line(hh => Y(arr(hh) * 1.8), '#FF9A1F'", "line(hh => Y(arr(hh) * 2.6), '#FF9A1F'"),
    ("$('#trkSub').textContent = `AZ ${sp.az.toFixed(1)}° · EL ${sp.el.toFixed(1)}°`;",
     "$('#trkSub').textContent = `TROUGH ${((h - 12) * 15).toFixed(1)}° · SUN EL ${sp.el.toFixed(1)}°`;"),
    ("const colorFor = w => { const t = Math.max(0, Math.min(1, w / 260));", "const colorFor = w => { const t = Math.max(0, Math.min(1, w / 520));"),
    ("    const sp = sunPos(h), w = podW(p, h), rec = 160 + dni(h) * 0.27;", "    const sp = sunPos(h), w = podW(p, h), rec = 40 + dni(h) * 0.068;"),
    ("[tr('app.e1') || 'Electric output', `${w.toFixed(0)} W`, w / 260],", "[tr('app.e1') || 'Electric output', `${w.toFixed(0)} W`, w / 520],"),
    ("`${(w * 1.8).toFixed(0)} W`, w * 1.8 / 470, 's'],", "`${(w * 2.6).toFixed(0)} W`, w * 2.6 / 1350, 's'],"),
    ("`${rec.toFixed(0)} °C`, rec / 500, 's'],", "`${rec.toFixed(0)} °C`, rec / 130, 's'],"),
    ("[tr('app.e4') || 'Azimuth / elevation', `${sp.az.toFixed(1)}° / ${sp.el.toFixed(1)}°`],",
     "[tr('app.e4') || 'Trough angle', `${((h - 12) * 15).toFixed(1)}°`],"),
    ("${p.name.replace('POD·', '')}</span></div>`).join('');", "${p.name.replace('MOD·', '')}</span></div>`).join('');"),
    ("const SLOTS = [[3, -1], [3, -2], [-3, 1], [1, 2]];", "const SLOTS = [[8, 0], [8, 1], [8, 2], [9, 0]];"),
    ("const a = SLOTS[extraPods.length], id = 100 + extraPods.length, name = 'POD·D' + (extraPods.length + 1);",
     "const a = SLOTS[extraPods.length], id = 100 + extraPods.length, name = 'MOD·' + 'ABC'[a[1]] + (a[0] + 1);"),
    ("`magnet latch detected · side 2`, `pogo contact ok · 48.1 V`", "`rail latch detected · coupler sealed`, `DC bus contact ok · 48.1 V`"),
    ("`assign node id ${20 + extraPods.length} · fw 2.4.1 ✓`", "`assign node id ${25 + extraPods.length} · fw 3.0.2 ✓`"),
    ("toast((root.lang === 'id' ? 'Pod baru tersambung dalam 2,3 dtk · ' : 'New pod joined in 2.3 s · ') + name);",
     "toast((root.lang === 'id' ? 'Modul baru tersambung dalam 2,3 dtk · ' : 'New module joined in 2.3 s · ') + name);"),
    ("['Which pods need cleaning?', () => `<b>POD C2</b> and <b>POD C5</b> are below 88% reflectance. Cleaning them recovers about <b>+6%</b> output on those pods.`],",
     "['Which modules need cleaning?', () => `<b>MOD C2</b> and <b>MOD C5</b> are below 88% reflectance. Cleaning them recovers about <b>+6%</b> output on those modules.`],"),
    ("['Add a new pod?', () => `Just place it beside any pod — the magnetic connectors latch, the CAN bus discovers it and it starts tracking in under 3 s. Try <b>Array → + Plug in new pod</b>.`],",
     "['Add a new module?', () => `Slide it onto the end of any row — the quick couplers seal, the CAN bus discovers it and it starts tracking in under 3 s. Try <b>Array → + Couple new module</b>.`],"),
    ("['Pod mana yang perlu dibersihkan?', () => `<b>POD C2</b> dan <b>POD C5</b>", "['Modul mana yang perlu dibersihkan?', () => `<b>MOD C2</b> dan <b>MOD C5</b>"),
    ("['Menambah pod baru?', () => `Cukup letakkan di samping pod mana pun — konektor magnet mengunci, bus CAN mendeteksinya dan pod mulai melacak dalam &lt;3 dtk. Coba <b>Array → + Pasang pod baru</b>.`],",
     "['Menambah modul baru?', () => `Geser modul ke ujung baris mana pun — quick coupler mengunci, bus CAN mendeteksinya dan modul mulai melacak dalam &lt;3 dtk. Coba <b>Array → + Sambungkan modul baru</b>.`],"),
    ("penambahan pod. Coba", "penambahan modul. Coba"),
    ("and adding pods. Try", "and adding modules. Try"),
    ("$('#trkRec').textContent = (160 + d * .27).toFixed(0) + ' °C';", "$('#trkRec').textContent = (40 + d * .068).toFixed(0) + ' °C';"),
    ("$('#kH').textContent = (kE * 1.8).toFixed(1);", "$('#kH').textContent = (kE * 2.6).toFixed(1);"),
    ("<b>${(kE * 1.8).toFixed(1)} kWh</b> of heat", "<b>${(kE * 2.6).toFixed(1)} kWh</b> of heat"),
    ("<b>${(kE * 1.8).toFixed(1)} kWh</b> panas", "<b>${(kE * 2.6).toFixed(1)} kWh</b> panas"),
    ("hexMap($('#miniHex'), 44, 80, false);", "hexMap($('#miniHex'), 68, 36, false);"),
    ("hexMap($('#bigHex'), 62, 112, true, extraPods);", "hexMap($('#bigHex'), 74, 46, true, extraPods);"),
]
miss = []
for x, y in R:
    if x not in s:
        miss.append(x[:60])
    s = s.replace(x, y)
a = s.index("  function hexMap(svg, R, S, labels, extra = []) {")
b = s.index("  function colorMaps(h) {")
s = s[:a] + r"""  const rrect = (w, h, r) => `M${-w / 2 + r} ${-h / 2}H${w / 2 - r}Q${w / 2} ${-h / 2} ${w / 2} ${-h / 2 + r}V${h / 2 - r}Q${w / 2} ${h / 2} ${w / 2 - r} ${h / 2}H${-w / 2 + r}Q${-w / 2} ${h / 2} ${-w / 2} ${h / 2 - r}V${-h / 2 + r}Q${-w / 2} ${-h / 2} ${-w / 2 + r} ${-h / 2}Z`;
  function hexMap(svg, CW, CH, labels, extra = []) {
    const GX = CW + 10, GY = CH * 1.8;
    const pos = a => [a[0] * GX, a[1] * GY];
    let g = '';
    const all = PODS.concat(extra);
    for (let r = 0; r < 3; r++) g += `<g transform="translate(${-GX * 0.82} ${r * GY})"><path d="${rrect(CW * 0.5, CH * 1.1, 6)}" fill="#16233F"/><rect x="${-CW * 0.17}" y="${-CH * 0.3}" width="${CW * 0.34}" height="${CH * 0.16}" rx="2" fill="#8CC6FF"/>${labels ? `<text class="hxp-t" text-anchor="middle" y="${CH * 0.32}">CORE</text>` : ''}</g>`;
    all.forEach(p => all.forEach(q => { if (q.id > p.id && p.a[1] === q.a[1] && Math.abs(p.a[0] - q.a[0]) === 1) { const [x1, y1] = pos(p.a), [x2] = pos(q.a); g += `<line class="hlink" x1="${Math.min(x1, x2) + CW / 2 - 2}" y1="${y1}" x2="${Math.max(x1, x2) - CW / 2 + 2}" y2="${y1}"/>`; } }));
    all.forEach(p => {
      const [x, y] = pos(p.a);
      g += `<g data-id="${p.id}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)})" class="${p.isNew ? 'new' : ''}${p.id === selPod ? ' sel' : ''}" style="transform-origin:${x}px ${y}px;transform-box:view-box"><path class="hxp" d="${rrect(CW, CH, 8)}" fill="#DCE6F5" stroke="#fff" stroke-width="2"/><path d="M${-CW / 2 + 6} ${-CH * 0.12}Q0 ${CH * 0.42} ${CW / 2 - 6} ${-CH * 0.12}" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="2"/>${labels ? `<text class="hxp-t" text-anchor="middle" y="${-CH * 0.18}">${p.name.replace('MOD·', '')}</text>` : ''}</g>`;
    });
    svg.innerHTML = g;
    svg.querySelectorAll('.hlink').forEach(l => { l.setAttribute('stroke', 'rgba(47,123,255,.55)'); l.setAttribute('stroke-width', '4'); l.setAttribute('stroke-linecap', 'round'); });
    return svg;
  }
""" + s[b:]
open(p, 'w', encoding='utf8').write(s)

p = os.path.join(W, 'app.html')
h = open(p, encoding='utf8').read()
h = h.replace('<svg id="bigHex" viewBox="-40 -60 760 300" class="bighex"></svg>', '<svg id="bigHex" viewBox="-110 -45 900 250" class="bighex"></svg>')
h = h.replace('<svg id="miniHex" viewBox="-20 -30 720 260" class="minihex"></svg>', '<svg id="miniHex" viewBox="-100 -30 790 200" class="minihex"></svg>')
open(p, 'w', encoding='utf8').write(h)

# ------------------------------------------------------------------ site.js: HUD + builder
p = os.path.join(W, 'js', 'site.js')
s = open(p, encoding='utf8').read()
R2 = [
    ("for (let i = 0; i < 40; i++) spark.push(240 + Math.sin(i / 4) * 8);", "for (let i = 0; i < 40; i++) spark.push(480 + Math.sin(i / 4) * 16);"),
    ("const w = 246 + Math.sin(now / 3) * 6 + (Math.random() - .5) * 4;", "const w = 492 + Math.sin(now / 3) * 12 + (Math.random() - .5) * 8;"),
    ("const r = 408 + Math.sin(now / 5) * 8;", "const r = 104 + Math.sin(now / 5) * 3;"),
    ("$('#hudRb').style.width = (r / 6) + '%';", "$('#hudRb').style.width = (r / 1.3) + '%';"),
]
for x, y in R2:
    if x not in s:
        miss.append('site:' + x[:50])
    s = s.replace(x, y)
a = s.index("  /* ---------- modular hex builder ---------- */")
b = s.index("  /* ---------- language init ---------- */")
s = s[:a] + r"""  /* ---------- modular row builder ---------- */
  const stage = $('#hexStage');
  const ROWS = 4, COLS = 8, CW = 70, CH = 40, GX = 80, GY = 104;
  const X0 = -((COLS - 1) * GX) / 2 + 30, Y0 = -((ROWS - 1) * GY) / 2;
  const rrect = (w, h, r) => `M${-w / 2 + r} ${-h / 2}H${w / 2 - r}Q${w / 2} ${-h / 2} ${w / 2} ${-h / 2 + r}V${h / 2 - r}Q${w / 2} ${h / 2} ${w / 2 - r} ${h / 2}H${-w / 2 + r}Q${-w / 2} ${h / 2} ${-w / 2} ${h / 2 - r}V${-h / 2 + r}Q${-w / 2} ${-h / 2} ${-w / 2 + r} ${-h / 2}Z`;
  const on = new Set();
  stage.innerHTML = `<defs><linearGradient id="podFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#E3ECFA"/></linearGradient><linearGradient id="dishFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9CC3FF"/><stop offset="1" stop-color="#2F6BFF"/></linearGradient></defs><g id="hxCores"></g><g id="hxLinks"></g><g id="hxCells"></g>`;
  const cells = {};
  const P = (c, r) => [X0 + c * GX, Y0 + r * GY];
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const [x, y] = P(c, r), key = c + ',' + r;
    const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    g.setAttribute('class', 'hx slot'); g.setAttribute('transform', `translate(${x} ${y})`);
    g.style.transformOrigin = `${x}px ${y}px`; g.style.transformBox = 'view-box';
    g.innerHTML = `<path d="${rrect(CW, CH, 9)}"/><path class="plus" d="M-7 0H7M0 -7V7" fill="none"/><path class="dish" d="M${-CW / 2 + 7} ${-CH * 0.18}Q0 ${CH * 0.62} ${CW / 2 - 7} ${-CH * 0.18}" fill="none" stroke-width="4" stroke-linecap="round" opacity="0"/><rect class="focus" x="${-CW / 2 + 4}" y="${-CH * 0.2 - 2}" width="${CW - 8}" height="3" rx="1.5" opacity="0"/>`;
    g.addEventListener('click', () => toggle(c, r));
    $('#hxCells', stage).appendChild(g);
    cells[key] = g;
  }
  const rowCount = r => [...on].filter(k => +k.split(',')[1] === r).length;
  function toggle(c, r, quiet) {
    const key = c + ',' + r;
    if (on.has(key)) {
      if (key === '0,0' || on.has((c + 1) + ',' + r)) return; // remove only from the row end
      on.delete(key);
    } else {
      const ok = c === 0 ? (r === 0 || rowCount(r - 1) > 0) : on.has((c - 1) + ',' + r);
      if (!ok) return;
      on.add(key);
      if (!quiet) { cells[key].classList.remove('pop'); void cells[key].offsetWidth; cells[key].classList.add('pop'); }
    }
    render(quiet ? null : key);
  }
  function render(newKey) {
    Object.entries(cells).forEach(([k, g]) => {
      const p = on.has(k), [c, r] = k.split(',').map(Number);
      const can = !p && (c === 0 ? (r === 0 || rowCount(r - 1) > 0) : on.has((c - 1) + ',' + r));
      g.setAttribute('class', 'hx ' + (p ? 'pod' : 'slot') + (g.classList.contains('pop') ? ' pop' : ''));
      g.querySelector('.dish').setAttribute('opacity', p ? 1 : 0);
      g.querySelector('.dish').setAttribute('stroke', 'url(#dishFill)');
      g.querySelector('.focus').setAttribute('opacity', p ? 1 : 0);
      g.querySelector('.plus').setAttribute('opacity', p ? 0 : (can ? .9 : .2));
    });
    let L = '', C = '';
    for (let r = 0; r < ROWS; r++) {
      if (!rowCount(r)) continue;
      const [x, y] = P(-1, r);
      C += `<g transform="translate(${x + 18} ${y})"><path d="${rrect(34, 48, 8)}" fill="#16233F"/><rect x="-10" y="-14" width="20" height="6" rx="2" fill="#8CC6FF"/></g>`;
      for (let c = 0; c < COLS; c++) {
        if (!on.has(c + ',' + r)) continue;
        const [x1] = P(c, r), x0 = c === 0 ? x + 36 : P(c - 1, r)[0] + CW / 2;
        const fl = newKey === c + ',' + r ? ' flash' : '';
        L += `<line class="link${fl}" x1="${x0}" y1="${y}" x2="${x1 - CW / 2}" y2="${y}"/>`;
      }
    }
    $('#hxLinks', stage).innerHTML = L;
    $('#hxCores', stage).innerHTML = C;
    const n = on.size;
    $('#bPods').textContent = n;
    $('#bKwh').textContent = (n * 0.5 * 4.8).toFixed(1);
    $('#bTh').textContent = (n * 1.3 * 4.8).toFixed(1);
    $('#bHomes').textContent = Math.floor(n * 0.5 * 4.8 / 1.2);
    $('#bCo2').textContent = (n * 1.2).toFixed(1);
    $('#bCost').textContent = (n * 9).toFixed(0);
    $$('.builder-tools .btn').forEach(b => b.classList.toggle('on', +b.dataset.preset === n));
  }
  function preset(n) {
    on.clear();
    for (let i = 0; i < n; i++) on.add((i % COLS) + ',' + Math.floor(i / COLS));
    Object.values(cells).forEach(g => g.classList.remove('pop'));
    render();
  }
  $$('.builder-tools .btn').forEach(b => b.addEventListener('click', () => preset(+b.dataset.preset)));
  preset(8);

""" + s[b:]
open(p, 'w', encoding='utf8').write(s)

p = os.path.join(W, 'css', 'site.css')
c = open(p, encoding='utf8').read()
c = c.replace('.builder-stage{position:relative;border-radius:var(--r-xl);background:radial-gradient(ellipse at 50% 40%,#fff,rgba(255,255,255,.4));border:1px solid #fff;box-shadow:var(--sh-2);aspect-ratio:9/8;overflow:hidden}',
              '.builder-stage{position:relative;border-radius:var(--r-xl);background:radial-gradient(ellipse at 50% 40%,#fff,rgba(255,255,255,.4));border:1px solid #fff;box-shadow:var(--sh-2);aspect-ratio:5/4;overflow:hidden}')
c += '\n.hx .dish{fill:none}.hx.pod .focus{fill:#16233F}\n'
open(p, 'w', encoding='utf8').write(c)
print('missing', miss)
