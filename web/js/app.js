/* Heliova dashboard — demo-mode simulation (no backend required) */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const qs = new URLSearchParams(location.search);
  if (qs.has('embed')) document.body.classList.add('embed');

  /* ---------- i18n ---------- */
  const EN = {};
  $$('[data-i18n]').forEach(el => { if (!(el.dataset.i18n in EN)) EN[el.dataset.i18n] = el.innerHTML; });
  const ID = window.I18N_ID || {};
  const tr = k => (root.lang === 'id' && ID[k]) || EN[k] || '';
  function setLang(l) {
    root.lang = l;
    $$('[data-i18n]').forEach(el => { const v = l === 'id' ? ID[el.dataset.i18n] : EN[el.dataset.i18n]; if (v) el.innerHTML = v; });
    $('#chatI').placeholder = l === 'id' ? 'Tanya tentang array Anda…' : 'Ask about your array…';
    try { localStorage.setItem('heliova-lang', l); } catch (e) {}
    renderChips(); renderInsights(); renderTele(); renderPodTele();
  }
  $('#lang').addEventListener('click', () => setLang(root.lang === 'en' ? 'id' : 'en'));

  /* ---------- simulated clock & physics ---------- */
  // demo clock: starts 10:24, runs 20x real time, loops through daylight
  const START = 10.4, SPEED = 20 / 3600;
  const t0 = performance.now();
  const hourNow = () => { const h = START + (performance.now() - t0) / 1000 * SPEED; return 6 + ((h - 6) % 12); };
  const cloud = h => 1 - 0.55 * Math.exp(-Math.pow((h - 13.75) / 0.18, 2)) - 0.25 * Math.exp(-Math.pow((h - 15.6) / 0.25, 2));
  const dni = h => h < 6 || h > 18 ? 0 : 960 * Math.pow(Math.sin(Math.PI * (h - 6) / 12), 1.15) * cloud(h);
  const PODS = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 8; c++)
    PODS.push({ id: r * 8 + c, a: [c, r], name: 'MOD·' + 'ABC'[r] + (c + 1), soil: 0.9 + Math.random() * 0.08, health: 0.95 + Math.random() * 0.05 });
  [17, 20].forEach(i => PODS[i].soil = 0.84 + Math.random() * 0.03);
  const podW = (p, h) => 500 * dni(h) / 1000 * (p.soil / 0.95) * p.health * (1 + Math.sin(h * 7 + p.id) * 0.015);
  const sunPos = h => { const az = 90 + (h - 6) / 12 * 180 - 90 * 0; return { az: 60 + (h - 6) * 20, el: Math.max(0, 75 * Math.sin(Math.PI * (h - 6) / 12)) }; };
  const fmtH = h => `${String(Math.floor(h)).padStart(2, '0')}:${String(Math.floor((h % 1) * 60)).padStart(2, '0')}`;

  /* ---------- canvas helpers ---------- */
  function setupCanvas(cv) {
    const d = Math.min(2, devicePixelRatio || 1), w = cv.clientWidth, h = cv.clientHeight;
    if (cv.width !== w * d || cv.height !== h * d) { cv.width = w * d; cv.height = h * d; }
    const c = cv.getContext('2d'); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h);
    return { c, w, h };
  }
  const css = v => getComputedStyle(root).getPropertyValue(v).trim();

  /* ---------- main chart ---------- */
  function drawMain(hNow) {
    const cv = $('#chMain'); if (!cv.offsetParent) return;
    const { c, w, h } = setupCanvas(cv);
    const L = 38, R = 38, T = 10, B = 26, pw = w - L - R, ph = h - T - B;
    const X = hh => L + (hh - 6) / 12 * pw, Y = kw => T + ph - kw / 36 * ph, Yd = d => T + ph - d / 1000 * ph;
    c.font = '600 10px JetBrains Mono'; c.fillStyle = '#8693AC'; c.strokeStyle = 'rgba(13,26,51,.06)';
    for (let k = 0; k <= 3; k++) { const y = T + ph * k / 3; c.beginPath(); c.moveTo(L, y); c.lineTo(w - R, y); c.stroke(); c.fillText((36 - k * 12) + '', 12, y + 3); c.fillText((1000 - k * 333).toFixed(0), w - R + 6, y + 3); }
    for (let hh = 6; hh <= 18; hh += 2) c.fillText(String(hh).padStart(2, '0') + ':00', X(hh) - 16, h - 6);
    const line = (fn, col, wdt, fill, until = hNow, dash) => {
      c.beginPath(); let first = true;
      for (let hh = 6; hh <= until; hh += 0.05) { const x = X(hh), y = fn(hh); first ? c.moveTo(x, y) : c.lineTo(x, y); first = false; }
      if (dash) c.setLineDash(dash); c.strokeStyle = col; c.lineWidth = wdt; c.stroke(); c.setLineDash([]);
      if (fill) { c.lineTo(X(Math.min(until, 18)), T + ph); c.lineTo(X(6), T + ph); c.closePath(); const g = c.createLinearGradient(0, T, 0, T + ph); g.addColorStop(0, fill); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fill(); }
    };
    const arr = hh => PODS.reduce((s, p) => s + podW(p, hh), 0) / 1000;
    line(hh => Yd(dni(hh)), '#C9D3E3', 1.5, null, 18, [4, 4]);
    line(hh => Y(arr(hh) * 2.6), '#FF9A1F', 2, 'rgba(255,154,31,.16)');
    line(hh => Y(arr(hh)), '#2F7BFF', 2.6, 'rgba(47,123,255,.22)');
    const x = X(hNow), y = Y(arr(hNow));
    c.strokeStyle = 'rgba(47,123,255,.3)'; c.setLineDash([3, 4]); c.beginPath(); c.moveTo(x, T); c.lineTo(x, T + ph); c.stroke(); c.setLineDash([]);
    c.fillStyle = '#fff'; c.strokeStyle = '#2F7BFF'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 5, 0, 7); c.fill(); c.stroke();
    c.fillStyle = '#0D1A33'; c.font = '700 11px JetBrains Mono'; c.fillText(arr(hNow).toFixed(2) + ' kW', Math.min(x + 10, w - R - 70), y - 10);
    // cloud annotation
    const xc = X(13.75); c.fillStyle = 'rgba(255,154,31,.10)'; c.fillRect(xc - 12, T, 24, ph);
    c.fillStyle = '#C46A00'; c.font = '700 9.5px JetBrains Mono'; c.fillText(root.lang === 'id' ? 'AWAN' : 'CLOUD', xc - 14, T + 12);
  }

  function spark(cv, data, col) {
    const { c, w, h } = setupCanvas(cv);
    const mn = Math.min(...data), mx = Math.max(...data) + 1e-6;
    c.beginPath(); data.forEach((v, i) => { const x = i / (data.length - 1) * w, y = h - 6 - (v - mn) / (mx - mn) * (h - 14); i ? c.lineTo(x, y) : c.moveTo(x, y); });
    c.strokeStyle = col; c.lineWidth = 2; c.stroke();
    c.lineTo(w, h); c.lineTo(0, h); c.closePath(); c.fillStyle = 'rgba(255,255,255,.12)'; c.fill();
  }

  /* ---------- polar tracker ---------- */
  function drawPolar(h) {
    const s = $('#polar');
    const P = (az, el) => { const r = (90 - el) / 90 * 95, a = (az - 90) * Math.PI / 180; return [r * Math.cos(a), r * Math.sin(a)]; };
    let path = '';
    for (let hh = 6; hh <= 18; hh += 0.25) { const sp = sunPos(hh), [x, y] = P(sp.az, sp.el); path += (path ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1); }
    const sp = sunPos(h), [sx, sy] = P(sp.az, sp.el);
    const e = (Math.random() - .5) * 2.4, [dx, dy] = P(sp.az + e, sp.el + e * .6);
    s.innerHTML = `<circle class="ring" r="95"/><circle class="ring" r="63"/><circle class="ring" r="32"/><path class="ring" d="M-95 0H95M0 -95V95"/>
      <text x="-4" y="-99">N</text><text x="99" y="3">E</text><text x="-4" y="107">S</text><text x="-108" y="3">W</text>
      <path class="path" d="${path}"/><circle class="sun" cx="${sx}" cy="${sy}" r="8"/>
      <circle class="dish" cx="${dx}" cy="${dy}" r="13"/><path d="M${dx - 18} ${dy}h8M${dx + 10} ${dy}h8M${dx} ${dy - 18}v8M${dx} ${dy + 10}v8" stroke="#2F7BFF" stroke-width="1.6"/>`;
    $('#trkSub').textContent = `TROUGH ${((h - 12) * 15).toFixed(1)}° · SUN EL ${sp.el.toFixed(1)}°`;
    $('#trkErr').textContent = (0.04 + Math.random() * .05).toFixed(2) + '°';
  }

  /* ---------- hex maps ---------- */
  const hexPath = R => { let d = ''; for (let k = 0; k < 6; k++) { const a = Math.PI / 180 * (60 * k + 30); d += (k ? 'L' : 'M') + (R * Math.cos(a)).toFixed(1) + ' ' + (R * Math.sin(a)).toFixed(1); } return d + 'Z'; };
  const colorFor = w => { const t = Math.max(0, Math.min(1, w / 520)); const st = [[220, 230, 245], [140, 198, 255], [47, 123, 255], [22, 70, 214]]; const f = t * 3, i = Math.min(2, Math.floor(f)), u = f - i; const c = st[i].map((v, k) => Math.round(v + (st[i + 1][k] - v) * u)); return `rgb(${c})`; };
  const rrect = (w, h, r) => `M${-w / 2 + r} ${-h / 2}H${w / 2 - r}Q${w / 2} ${-h / 2} ${w / 2} ${-h / 2 + r}V${h / 2 - r}Q${w / 2} ${h / 2} ${w / 2 - r} ${h / 2}H${-w / 2 + r}Q${-w / 2} ${h / 2} ${-w / 2} ${h / 2 - r}V${-h / 2 + r}Q${-w / 2} ${-h / 2} ${-w / 2 + r} ${-h / 2}Z`;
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
  function colorMaps(h) {
    [$('#miniHex'), $('#bigHex')].forEach(svg => svg.querySelectorAll('g[data-id]').forEach(g => {
      const p = PODS.find(p => p.id === +g.dataset.id) || extraPods.find(p => p.id === +g.dataset.id);
      if (p) g.querySelector('path').setAttribute('fill', colorFor(podW(p, h)));
    }));
  }
  let selPod = 0;
  const extraPods = [];
  hexMap($('#miniHex'), 68, 36, false);
  function bindBig() {
    hexMap($('#bigHex'), 82, 54, true, extraPods);
    $('#bigHex').querySelectorAll('g[data-id]').forEach(g => g.addEventListener('click', () => { selPod = +g.dataset.id; bindBig(); colorMaps(hourNow()); renderPodTele(); }));
  }
  bindBig();

  /* ---------- telemetry ---------- */
  function teleRows(p, h) {
    const sp = sunPos(h), w = podW(p, h), rec = 40 + dni(h) * 0.068;
    return [
      [tr('app.e1') || 'Electric output', `${w.toFixed(0)} W`, w / 520],
      [tr('app.e2') || 'Thermal output', `${(w * 2.6).toFixed(0)} W`, w * 2.6 / 1350, 's'],
      [tr('app.e3') || 'Receiver temp', `${rec.toFixed(0)} °C`, rec / 130, 's'],
      [tr('app.e4') || 'Trough angle', `${((h - 12) * 15).toFixed(1)}°`],
      [tr('app.e5') || 'Mirror cleanliness', `${(p.soil * 100).toFixed(1)} %`, p.soil],
      [tr('app.e6') || 'Coolant flow', `${(1.2 + Math.sin(h) * .1).toFixed(2)} L/min`],
      [tr('app.e7') || 'Bus voltage', `${(48.1 + Math.random() * .3).toFixed(1)} V`],
    ];
  }
  const rowHtml = r => `<div class="tl-row"><span>${r[0]}</span><b class="mono">${r[1]}</b>${r[2] !== undefined ? `<div class="mb ${r[3] || ''}"><i style="width:${Math.min(100, r[2] * 100).toFixed(0)}%"></i></div>` : ''}</div>`;
  function renderTele() { $('#tele').innerHTML = teleRows(PODS[0], hourNow()).map(rowHtml).join(''); }
  function renderPodTele() {
    const p = PODS.concat(extraPods).find(p => p.id === selPod);
    $('#podTitle').textContent = p.name;
    $('#podTele').innerHTML = teleRows(p, hourNow()).slice(0, 5).map(rowHtml).join('');
  }

  /* ---------- insights ---------- */
  const INS = () => root.lang === 'id' ? [
    ['☁', 's', 'Awan mendekat 13:40', 'Baterai diisi awal hingga 92% untuk menahan penurunan ±12 menit.'],
    ['◎', '', 'Pelacakan terkunci', 'Galat rata-rata armada 0,07° — kamera langit + SPA sinkron.'],
    ['✦', 's', 'Cermin C2 & C5 kotor', 'Reflektansi turun ke 86%. Jadwalkan pembersihan → +6% output.'],
  ] : [
    ['☁', 's', 'Cloud pass at 13:40', 'Pre-charging battery to 92% to ride through a ~12 min dip.'],
    ['◎', '', 'Tracking locked', 'Fleet mean error 0.07° — sky camera + SPA in sync.'],
    ['✦', 's', 'Mirrors C2 & C5 soiled', 'Reflectance down to 86%. Schedule cleaning → +6% output.'],
  ];
  function renderInsights() { $('#insights').innerHTML = INS().map(i => `<li><span class="ic ${i[1]}">${i[0]}</span><div><b>${i[2]}</b>${i[3]}</div></li>`).join(''); }

  /* ---------- forecast ---------- */
  function drawForecast() {
    const cv = $('#chFc'); if (!cv.offsetParent) return;
    const { c, w, h } = setupCanvas(cv);
    const L = 34, R = 12, T = 12, B = 26, pw = w - L - R, ph = h - T - B;
    const X = t => L + t / 48 * pw, Y = v => T + ph - v / 6 * ph;
    const f = t => { const hh = t % 24; const day = t < 24 ? 1 : 0.82; return hh < 6 || hh > 18 ? 0 : 4.9 * day * Math.pow(Math.sin(Math.PI * (hh - 6) / 12), 1.15) * (t < 24 ? cloud(hh) : 1 - 0.3 * Math.exp(-Math.pow((hh - 12) / 1.2, 2))); };
    c.font = '600 10px JetBrains Mono'; c.fillStyle = '#8693AC'; c.strokeStyle = 'rgba(13,26,51,.06)';
    for (let k = 0; k <= 3; k++) { const y = T + ph * k / 3; c.beginPath(); c.moveTo(L, y); c.lineTo(w - R, y); c.stroke(); c.fillText((6 - k * 2) + '', 12, y + 3); }
    for (let t = 0; t <= 48; t += 6) c.fillText(String(t % 24).padStart(2, '0') + 'h', X(t) - 10, h - 6);
    c.fillStyle = 'rgba(13,26,51,.03)'; c.fillRect(X(18), T, X(30) - X(18), ph); c.fillRect(X(42), T, X(48) - X(42), ph);
    c.beginPath(); for (let t = 0; t <= 48; t += .2) c.lineTo(X(t), Y(f(t) * (1.08 + t / 48 * .12))); for (let t = 48; t >= 0; t -= .2) c.lineTo(X(t), Y(f(t) * (0.92 - t / 48 * .12))); c.closePath();
    c.fillStyle = 'rgba(47,123,255,.12)'; c.fill();
    c.beginPath(); for (let t = 0; t <= 48; t += .2) c.lineTo(X(t), Y(f(t))); c.strokeStyle = '#2F7BFF'; c.lineWidth = 2.4; c.setLineDash([6, 4]); c.stroke(); c.setLineDash([]);
    const hn = hourNow();
    c.beginPath(); for (let t = 6; t <= hn; t += .1) c.lineTo(X(t), Y(f(t) * (1 + Math.sin(t * 9) * .03))); c.strokeStyle = '#0D1A33'; c.lineWidth = 2.4; c.stroke();
    c.fillStyle = '#0D1A33'; c.beginPath(); c.arc(X(hn), Y(f(hn)), 4, 0, 7); c.fill();
  }

  /* ---------- sky camera ---------- */
  const clouds = Array.from({ length: 7 }, (_, i) => ({ x: -0.6 + i * 0.25, y: 0.2 + Math.random() * .6, r: .12 + Math.random() * .12 }));
  function drawSky() {
    const cv = $('#sky'); if (!cv.offsetParent) return;
    const { c, w, h } = setupCanvas(cv);
    const R = Math.min(w, h) / 2, cx = w / 2, cy = h / 2;
    c.save(); c.beginPath(); c.arc(cx, cy, R, 0, 7); c.clip();
    const g = c.createRadialGradient(cx, cy, 0, cx, cy, R); g.addColorStop(0, '#5DA2FF'); g.addColorStop(.75, '#2F6BE8'); g.addColorStop(1, '#BFD8FF'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    const sx = cx + R * .18, sy = cy - R * .22;
    const sg = c.createRadialGradient(sx, sy, 0, sx, sy, R * .35); sg.addColorStop(0, 'rgba(255,255,255,1)'); sg.addColorStop(.2, 'rgba(255,236,190,.9)'); sg.addColorStop(1, 'rgba(255,200,120,0)'); c.fillStyle = sg; c.fillRect(0, 0, w, h);
    clouds.forEach(cl => {
      cl.x += 0.0012; if (cl.x > 1.4) cl.x = -0.5;
      const x = cx + (cl.x - .5) * 2 * R, y = cy + (cl.y - .5) * 2 * R;
      for (let k = 0; k < 4; k++) { c.beginPath(); c.fillStyle = 'rgba(255,255,255,.55)'; c.arc(x + k * R * .07, y + Math.sin(k) * R * .04, cl.r * R * (0.7 + k * .1), 0, 7); c.fill(); }
    });
    c.restore();
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 1; [0.33, 0.66].forEach(f => { c.beginPath(); c.arc(cx, cy, R * f, 0, 7); c.stroke(); });
    c.strokeStyle = '#FF9A1F'; c.setLineDash([4, 4]); c.lineWidth = 1.6; c.beginPath(); c.arc(sx, sy, R * .16, 0, 7); c.stroke(); c.setLineDash([]);
    c.fillStyle = '#fff'; c.font = '700 10px JetBrains Mono'; c.fillText('SUN ROI', sx + R * .18, sy - 4);
    c.strokeStyle = '#fff'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(cx - R * .7, cy + R * .3); c.lineTo(sx - R * .2, sy + R * .15); c.stroke();
    c.fillText('→ 14 km/h', cx - R * .7, cy + R * .3 + 14);
  }

  /* ---------- maintenance ---------- */
  function renderSoil() {
    $('#soil').innerHTML = PODS.map(p => `<div><i class="${p.soil < 0.88 ? 'low' : ''}" style="height:${((p.soil - 0.75) / 0.25 * 100).toFixed(0)}%" title="${(p.soil * 100).toFixed(1)}%"></i><span>${p.name.replace('MOD·', '')}</span></div>`).join('');
  }
  renderSoil();

  /* ---------- views ---------- */
  const TITLES = { overview: 'app.n1', twin: 'app.n2', array: 'app.n3', forecast: 'app.n4', care: 'app.n5' };
  function go(v) {
    $$('.menu button').forEach(b => b.classList.toggle('on', b.dataset.view === v));
    $$('.view').forEach(s => s.classList.toggle('on', s.id === 'v-' + v));
    const t = $('#viewTitle'); t.dataset.i18n = TITLES[v]; t.innerHTML = tr(TITLES[v]);
    $('#crumb').textContent = 'HUB 01 / ' + v.toUpperCase();
    requestAnimationFrame(frame);
  }
  $$('.menu button').forEach(b => b.addEventListener('click', () => go(b.dataset.view)));
  $$('[data-goto]').forEach(b => b.addEventListener('click', () => go(b.dataset.goto)));

  /* ---------- toast + actions ---------- */
  function toast(m) { const t = $('#toast'); t.textContent = m; t.classList.add('on'); clearTimeout(toast.h); toast.h = setTimeout(() => t.classList.remove('on'), 2600); }
  const ACT = { cal: ['Calibration started · sun-sensor sweep 30 s', 'Kalibrasi dimulai · sapuan sensor matahari 30 dtk'], defocus: ['Dish defocused 4° · receiver cooling', 'Dish di-defokus 4° · receiver mendingin'], stow: ['Stowing face-down · wind-safe in 18 s', 'Menyimpan menghadap bawah · aman angin dalam 18 dtk'] };
  $$('[data-act]').forEach(b => b.addEventListener('click', () => {
    toast(ACT[b.dataset.act][root.lang === 'id' ? 1 : 0]);
    const mv = $('#mv'); if (b.dataset.act === 'stow' && mv) { mv.cameraOrbit = '35deg 80deg 5.6m'; }
  }));
  $$('.mini').forEach(b => b.addEventListener('click', () => { b.classList.add('done'); b.textContent = '✓'; toast(root.lang === 'id' ? 'Rekomendasi diterapkan ke armada' : 'Recommendation applied to fleet'); }));

  /* ---------- plug-and-play simulation ---------- */
  const SLOTS = [[8, 0], [8, 1], [8, 2], [9, 0]];
  $('#plugBtn').addEventListener('click', async () => {
    if (extraPods.length >= SLOTS.length) { toast(root.lang === 'id' ? 'Semua slot demo terisi' : 'All demo slots filled'); return; }
    const a = SLOTS[extraPods.length], id = 100 + extraPods.length, name = 'MOD·' + 'ABC'[a[1]] + (a[0] + 1);
    const log = $('#plugLog');
    const now = () => fmtH(hourNow()) + ':' + String(Math.floor(Math.random() * 60)).padStart(2, '0');
    const steps = [
      `rail latch detected · coupler sealed`, `DC bus contact ok · 48.1 V`, `CAN hello → ${name} (uid 7F:3A:91)`,
      `assign node id ${25 + extraPods.length} · fw 3.0.2 ✓`, `tracker clock sync ±2 ms`, `${name} online · tracking`];
    PODS.forEach(p => p.isNew = false);
    const p = { id, a, name, soil: 0.97, health: 1, isNew: true };
    for (const [i, s] of steps.entries()) {
      log.textContent += `\n[${now()}] ${s}`; log.scrollTop = 1e9;
      await new Promise(r => setTimeout(r, 380));
      if (i === 2) { extraPods.push(p); selPod = id; bindBig(); colorMaps(hourNow()); }
    }
    p.isNew = false;
    renderPodTele();
    toast((root.lang === 'id' ? 'Modul baru tersambung dalam 2,3 dtk · ' : 'New module joined in 2.3 s · ') + name);
  });

  /* ---------- assistant ---------- */
  const QA = {
    en: [
      ['How much energy today?', () => `So far today the array produced <b>${kE.toFixed(1)} kWh</b> of electricity and stored <b>${(kE * 2.6).toFixed(1)} kWh</b> of heat. That covers ~${Math.floor(kE / 1.2)} rural homes.`],
      ['Will clouds affect output?', () => `Yes — the sky camera sees a cloud cell moving NE at 14 km/h. Expect a ~45% dip from <b>13:40 to 13:52</b>. I've scheduled a battery pre-charge to 92%.`],
      ['Which modules need cleaning?', () => `<b>MOD C2</b> and <b>MOD C5</b> are below 88% reflectance. Cleaning them recovers about <b>+6%</b> output on those modules.`],
      ['Add a new module?', () => `Slide it onto the end of any row — the quick couplers seal, the CAN bus discovers it and it starts tracking in under 3 s. Try <b>Array → + Couple new module</b>.`],
    ],
    id: [
      ['Berapa energi hari ini?', () => `Sejauh ini array menghasilkan <b>${kE.toFixed(1)} kWh</b> listrik dan menyimpan <b>${(kE * 2.6).toFixed(1)} kWh</b> panas — cukup untuk ~${Math.floor(kE / 1.2)} rumah desa.`],
      ['Apakah awan akan berpengaruh?', () => `Ya — kamera langit melihat awan bergerak ke timur laut 14 km/jam. Perkirakan penurunan ~45% pukul <b>13:40–13:52</b>. Saya sudah menjadwalkan pengisian awal baterai ke 92%.`],
      ['Modul mana yang perlu dibersihkan?', () => `<b>MOD C2</b> dan <b>MOD C5</b> reflektansinya di bawah 88%. Membersihkannya memulihkan sekitar <b>+6%</b> output.`],
      ['Menambah modul baru?', () => `Geser modul ke ujung baris mana pun — quick coupler mengunci, bus CAN mendeteksinya dan modul mulai melacak dalam &lt;3 dtk. Coba <b>Array → + Sambungkan modul baru</b>.`],
    ]
  };
  const chatB = $('#chatB');
  function say(html, who = 'bot') { const d = document.createElement('div'); d.className = 'msg ' + who; d.innerHTML = html; chatB.appendChild(d); chatB.scrollTop = 1e9; return d; }
  function answer(q) {
    say(q, 'me');
    const t = say('…', 'bot typing');
    const set = QA[root.lang === 'id' ? 'id' : 'en'];
    const ql = q.toLowerCase();
    const hit = set.find(([k]) => k.toLowerCase().split(/\W+/).filter(w => w.length > 3).some(w => ql.includes(w)));
    setTimeout(() => { t.classList.remove('typing'); t.innerHTML = hit ? hit[1]() : (root.lang === 'id' ? 'Dalam mode demo saya menjawab seputar energi, awan, perawatan, dan penambahan modul. Coba salah satu saran di bawah.' : 'In demo mode I can answer about energy, clouds, maintenance and adding modules. Try one of the suggestions below.'); chatB.scrollTop = 1e9; }, 700);
  }
  function renderChips() { $('#chips').innerHTML = QA[root.lang === 'id' ? 'id' : 'en'].map(([q]) => `<button type="button">${q}</button>`).join(''); $$('#chips button').forEach(b => b.addEventListener('click', () => answer(b.textContent))); }
  $('#askBtn').addEventListener('click', () => { $('#chat').classList.toggle('open'); if (!chatB.children.length) say(root.lang === 'id' ? 'Halo! Saya <b>Helio</b>, asisten AI armada Heliova Anda. Ada yang ingin diketahui?' : 'Hi! I\'m <b>Helio</b>, your Heliova fleet assistant. What would you like to know?'); });
  $('#chatX').addEventListener('click', () => $('#chat').classList.remove('open'));
  $('#chatF').addEventListener('submit', e => { e.preventDefault(); const v = $('#chatI').value.trim(); if (v) { answer(v); $('#chatI').value = ''; } });

  /* ---------- main loop ---------- */
  let kE = 0, last = 0;
  const sp1 = [];
  function integrateE(h) { let e = 0; for (let t = 6; t <= h; t += 0.05) e += PODS.reduce((s, p) => s + podW(p, t), 0) / 1000 * 0.05; return e; }
  function frame(now = performance.now()) {
    const h = hourNow();
    $('#clock').textContent = fmtH(h);
    const d = dni(h);
    $('#wxDni').textContent = d.toFixed(0);
    $('#wxWind').textContent = (3 + Math.sin(h * 3) * .6).toFixed(1);
    const pw = PODS.concat(extraPods).reduce((s, p) => s + podW(p, h), 0) / 1000;
    kE = integrateE(h);
    $('#kPow').textContent = pw.toFixed(2);
    $('#kE').textContent = kE.toFixed(1);
    $('#kH').textContent = (kE * 2.6).toFixed(1);
    const soc = Math.min(98, 52 + kE * 2.1);
    $('#kSoc').textContent = soc.toFixed(0); $('#kSocB').style.width = soc + '%';
    $('#kCo2').textContent = (kE * 0.8).toFixed(1);
    $('#fSrc').textContent = pw.toFixed(2) + ' kW';
    $('#fLoad').textContent = (pw * .64).toFixed(2) + ' kW';
    $('#fBat').textContent = (pw * .26).toFixed(2) + ' kW';
    $('#fCold').textContent = (pw * .10).toFixed(2) + ' kW';
    $('#trkRec').textContent = (40 + d * .068).toFixed(0) + ' °C';
    sp1.push(pw); if (sp1.length > 40) sp1.shift();
    if (sp1.length > 2) spark($('#sp1'), sp1, 'rgba(255,255,255,.9)');
    drawMain(h); drawPolar(h); drawForecast(); colorMaps(h);
    if ($('#v-twin').classList.contains('on')) renderTele();
    if ($('#v-array').classList.contains('on')) renderPodTele();
  }
  frame();
  setInterval(frame, 1500);
  (function skyLoop() { drawSky(); requestAnimationFrame(skyLoop); })();
  addEventListener('resize', () => frame());

  /* ---------- init ---------- */
  renderChips(); renderInsights(); renderTele(); renderPodTele();
  let saved = 'en';
  try { saved = localStorage.getItem('heliova-lang') || 'en'; } catch (e) {}
  if (qs.get('lang')) saved = qs.get('lang');
  if (saved === 'id') setLang('id');
  if (qs.get('view')) go(qs.get('view'));
  window.APP = { go, setLang, plug: () => $('#plugBtn').click(), ask: q => { $('#chat').classList.add('open'); answer(q); } };
  if ('serviceWorker' in navigator && location.protocol.startsWith('http')) navigator.serviceWorker.register('sw.js').catch(() => {});
})();
