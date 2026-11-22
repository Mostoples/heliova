/* Heliova landing interactions */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  root.classList.add('js');
  document.body.classList.add('loading');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hasGsap = typeof gsap !== 'undefined';

  /* ---------- i18n ---------- */
  const EN = {};
  $$('[data-i18n]').forEach(el => EN[el.dataset.i18n] = el.innerHTML);
  function setLang(l) {
    const dict = l === 'id' && window.I18N_ID ? window.I18N_ID : EN;
    $$('[data-i18n]').forEach(el => { const v = dict[el.dataset.i18n]; if (v) el.innerHTML = v; });
    root.lang = l;
    $$('[data-lang-src]').forEach(v => { const src = v.dataset.langSrc.replace('{l}', l); if (!v.src.endsWith(src)) { v.src = src; } });
    try { localStorage.setItem('heliova-lang', l); } catch (e) {}
    splitAll();
    if (hasGsap) ScrollTrigger.refresh();
  }
  $('#lang').addEventListener('click', () => setLang(root.lang === 'en' ? 'id' : 'en'));

  /* ---------- split headings into words ---------- */
  function dots() { $$('.hero-title [data-i18n], .cta h2 [data-i18n]').forEach(el => { if (!el.querySelector('.dot')) el.innerHTML = el.innerHTML.replace(/\.$/, '<i class="dot">.</i>'); }); }
  function splitAll() {
    dots();
    $$('.split').forEach(h => {
      h.querySelectorAll('[data-i18n]').forEach(sp => {
        if (sp.querySelector('.w')) return;
        const words = sp.textContent.trim().split(/\s+/);
        sp.innerHTML = words.map((w, i) => `<span class="w" style="--i:${i}"><span>${w.replace(/\.$/, '<i class="dot">.</i>')}</span></span>`).join(' ');
      });
    });
  }

  /* ---------- loader ---------- */
  const bar = $('.loader-bar i');
  let prog = 0;
  const tick = setInterval(() => { prog = Math.min(90, prog + Math.random() * 18); bar.style.width = prog + '%'; }, 120);
  function done() {
    clearInterval(tick); bar.style.width = '100%';
    setTimeout(() => { $('#loader').classList.add('done'); document.body.classList.remove('loading'); intro(); }, 350);
  }
  window.addEventListener('load', done);
  setTimeout(() => { if (document.body.classList.contains('loading')) done(); }, 4500);

  /* ---------- lenis smooth scroll ---------- */
  let lenis = null;
  if (!reduce && window.Lenis) {
    lenis = new Lenis({ lerp: 0.09, smoothWheel: true });
    if (hasGsap) {
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(t => lenis.raf(t * 1000));
      gsap.ticker.lagSmoothing(0);
    } else {
      const raf = t => { lenis.raf(t); requestAnimationFrame(raf); };
      requestAnimationFrame(raf);
    }
  }
  $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
    const t = $(a.getAttribute('href'));
    if (!t) return;
    e.preventDefault();
    $('#nav').classList.remove('open');
    lenis ? lenis.scrollTo(t, { offset: -10, duration: 1.6 }) : t.scrollIntoView({ behavior: 'smooth' });
  }));

  /* ---------- nav ---------- */
  const nav = $('#nav');
  let lastY = 0;
  addEventListener('scroll', () => {
    const y = scrollY;
    nav.classList.toggle('scrolled', y > 30);
    nav.classList.toggle('hide', y > 600 && y > lastY + 4);
    if (y < lastY - 4) nav.classList.remove('hide');
    lastY = y;
  }, { passive: true });
  $('#burger').addEventListener('click', () => nav.classList.toggle('open'));
  const secs = $$('main section[id]');
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) $$('.links a').forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
  }), { rootMargin: '-45% 0px -50% 0px' });
  secs.forEach(s => io.observe(s));

  /* ---------- cursor glow ---------- */
  const glow = $('#glow');
  let gx = innerWidth / 2, gy = innerHeight / 3, tx = gx, ty = gy;
  addEventListener('pointermove', e => { tx = e.clientX; ty = e.clientY; }, { passive: true });
  (function g() { gx += (tx - gx) * .08; gy += (ty - gy) * .08; glow.style.transform = `translate(${gx}px,${gy}px)`; requestAnimationFrame(g); })();

  /* ---------- hero canvas: perspective grid + converging light rays ---------- */
  const cv = $('#heroGrid'), cx = cv.getContext('2d');
  let W, H, DPR;
  function size() { DPR = Math.min(2, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * DPR; cv.height = H * DPR; cx.setTransform(DPR, 0, 0, DPR, 0, 0); }
  size(); addEventListener('resize', size);
  const motes = Array.from({ length: 70 }, () => ({ x: Math.random(), y: Math.random(), z: Math.random(), s: Math.random() }));
  let t0 = performance.now(), heroVisible = true;
  new IntersectionObserver(e => heroVisible = e[0].isIntersecting).observe($('#hero'));
  function drawGrid(now) {
    requestAnimationFrame(drawGrid);
    if (!heroVisible) return;
    const t = (now - t0) / 1000;
    cx.clearRect(0, 0, W, H);
    const hz = H * 0.58, vx = W * 0.62;
    // floor grid
    cx.lineWidth = 1;
    for (let i = -22; i <= 22; i++) {
      const x = vx + i * 140;
      const g = cx.createLinearGradient(0, hz, 0, H);
      g.addColorStop(0, 'rgba(47,123,255,0)'); g.addColorStop(1, 'rgba(47,123,255,.14)');
      cx.strokeStyle = g;
      cx.beginPath(); cx.moveTo(vx + i * 6, hz); cx.lineTo(x, H); cx.stroke();
    }
    for (let k = 0; k < 14; k++) {
      const p = ((k + (t * 0.25) % 1) / 14);
      const y = hz + (H - hz) * p * p;
      cx.strokeStyle = `rgba(47,123,255,${0.12 * p})`;
      cx.beginPath(); cx.moveTo(0, y); cx.lineTo(W, y); cx.stroke();
    }
    // sun rays converging to the pod focus
    const fx = W * (W > 1100 ? 0.665 : 0.5), fy = H * (W > 1100 ? 0.26 : 0.2);
    for (let i = 0; i < 9; i++) {
      const ph = (t * 0.35 + i / 9) % 1;
      const sx = fx - 520 + i * 70, sy = -40;
      const ex = sx + (fx - sx) * ph, ey = sy + (fy - sy) * ph;
      const g = cx.createLinearGradient(sx, sy, ex, ey);
      g.addColorStop(0, 'rgba(255,154,31,0)'); g.addColorStop(1, `rgba(255,154,31,${0.28 * Math.sin(ph * Math.PI)})`);
      cx.strokeStyle = g; cx.lineWidth = 1.4;
      cx.beginPath(); cx.moveTo(sx, sy); cx.lineTo(ex, ey); cx.stroke();
    }
    // floating motes
    motes.forEach(m => {
      const y = ((m.y - t * 0.01 * (0.3 + m.z)) % 1 + 1) % 1;
      const x = m.x + Math.sin(t * 0.4 + m.s * 9) * 0.01;
      cx.fillStyle = m.s > .8 ? `rgba(255,154,31,${.5 * m.z})` : `rgba(47,123,255,${.35 * m.z})`;
      cx.beginPath(); cx.arc(x * W, y * H, 1 + m.z * 1.8, 0, 7); cx.fill();
    });
  }
  if (!reduce) requestAnimationFrame(drawGrid);

  /* ---------- HUD live numbers ---------- */
  const spark = [];
  for (let i = 0; i < 40; i++) spark.push(480 + Math.sin(i / 4) * 16);
  function hud() {
    const now = Date.now() / 1000;
    const w = 492 + Math.sin(now / 3) * 12 + (Math.random() - .5) * 8;
    spark.push(w); spark.shift();
    const mn = Math.min(...spark) - 2, mx = Math.max(...spark) + 2;
    $('#spark').setAttribute('d', spark.map((v, i) => `${i ? 'L' : 'M'}${(i / 39 * 120).toFixed(1)} ${(28 - (v - mn) / (mx - mn) * 26).toFixed(1)}`).join(''));
    $('#hudW').textContent = w.toFixed(0);
    $('#hudT').textContent = (0.05 + Math.random() * 0.04).toFixed(2);
    const r = 104 + Math.sin(now / 5) * 3;
    $('#hudR').textContent = r.toFixed(0);
    $('#hudRb').style.width = (r / 1.3) + '%';
  }
  hud(); setInterval(hud, 1200);

  /* ---------- counters ---------- */
  function countUp(el) {
    const to = parseFloat(el.dataset.to), dec = +(el.dataset.dec || 0);
    const st = performance.now(), d = 1800;
    (function f(n) { const p = Math.min(1, (n - st) / d), e = 1 - Math.pow(1 - p, 4); el.textContent = (to * e).toFixed(dec); if (p < 1) requestAnimationFrame(f); })(st);
  }

  /* ---------- intro + scroll reveals ---------- */
  function intro() {
    splitAll();
    if (!hasGsap || reduce) {
      $$('.reveal,.reveal-img').forEach(e => e.style.cssText = 'opacity:1;transform:none;clip-path:none');
      $$('.count').forEach(countUp);
      return;
    }
    gsap.registerPlugin(ScrollTrigger);
    const tl = gsap.timeline({ defaults: { ease: 'expo.out' } });
    tl.from('.hero-title .line>span', { yPercent: 110, duration: 1.4, stagger: .12 })
      .to('.hero .reveal', { opacity: 1, y: 0, duration: 1.1, stagger: .1 }, '-=1.0')
      .from('.hero-media', { opacity: 0, scale: 1.08, duration: 2.0 }, 0.1)
      .from('.hud', { opacity: 0, y: 26, scale: .92, duration: 1.0, stagger: .12 }, 0.6)
      .add(() => $$('.hero .count').forEach(countUp), 0.7);
    // floating HUD
    $$('[data-float]').forEach((el, i) => gsap.to(el, { y: i % 2 ? 10 : -10, duration: 3 + i * .4, repeat: -1, yoyo: true, ease: 'sine.inOut' }));
    // hero parallax on scroll
    gsap.to('.hero-media', { yPercent: 14, scale: .96, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    gsap.to('.hero-copy', { yPercent: -10, opacity: .2, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });

    const sio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); e.target.dataset.shown = 1; sio.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
    $$('.split').forEach(h => { if (!h.closest('.hero')) sio.observe(h); });
    ScrollTrigger.batch('.reveal:not(.hero .reveal)', {
      start: 'top 88%', onEnter: b => gsap.to(b, { opacity: 1, y: 0, duration: 1, ease: 'expo.out', stagger: .08 })
    });
    $$('.reveal-img').forEach(el => gsap.to(el, {
      clipPath: 'inset(0% 0% 0% 0% round 36px)', opacity: 1, duration: 1.6, ease: 'expo.out',
      scrollTrigger: { trigger: el, start: 'top 85%' }
    }));
    $$('.reveal-img img').forEach(img => gsap.fromTo(img, { yPercent: -4 }, { yPercent: 4, ease: 'none', scrollTrigger: { trigger: img, scrub: true } }));
    // steps highlight
    $$('.step').forEach(s => ScrollTrigger.create({ trigger: s, start: 'top 65%', end: 'bottom 35%', toggleClass: 'on' }));
    initAnatomy();
  }

  /* ---------- tilt cards + magnetic buttons ---------- */
  $$('.tilt').forEach(c => {
    c.addEventListener('pointermove', e => {
      const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      c.style.setProperty('--mx', x * 100 + '%'); c.style.setProperty('--my', y * 100 + '%');
      c.style.transform = `perspective(900px) rotateY(${(x - .5) * 8}deg) rotateX(${(.5 - y) * 8}deg) translateY(-4px)`;
    });
    c.addEventListener('pointerleave', () => c.style.transform = '');
    c.style.transition = 'transform .5s cubic-bezier(.22,1,.36,1)';
  });
  $$('.magnetic').forEach(b => {
    b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .18}px,${(e.clientY - r.top - r.height / 2) * .25}px)`; });
    b.addEventListener('pointerleave', () => b.style.transform = '');
  });

  /* ---------- anatomy: scroll-scrubbed exploded view ---------- */
  const N = 120, frames = [];
  const seq = $('#seq'), sx = seq.getContext('2d');
  const CALL = [
    { k: 'receiver', p: [0.566, 0.207], side: 'R', n: '01', t: 'a.c1t', d: 'a.c1' },
    { k: 'mirror', p: [0.624, 0.450], side: 'L', n: '02', t: 'a.c2t', d: 'a.c2' },
    { k: 'rib', p: [0.563, 0.515], side: 'L', n: '03', t: 'a.c3t', d: 'a.c3' },
    { k: 'drive', p: [0.891, 0.603], side: 'R', n: '04', t: 'a.c4t', d: 'a.c4' },
    { k: 'coupler', p: [0.869, 0.264], side: 'R', n: '05', t: 'a.c5t', d: 'a.c5' },
    { k: 'dome', p: [0.261, 0.345], side: 'L', n: '06', t: 'a.c6t', d: 'a.c6' },
    { k: 'pcm', p: [0.277, 0.546], side: 'L', n: '07', t: 'a.c7t', d: 'a.c7' },
    { k: 'rail', p: [0.550, 0.840], side: 'R', n: '08', t: 'a.c8t', d: 'a.c8' },
  ];
  const CTEXT = {
    'a.c1t': 'CPV-T receiver tube', 'a.c1': 'Evacuated glass envelope around a PV strip and coolant channel.',
    'a.c2t': 'Curved mirror panels', 'a.c2': '8 parabolic glass panels, f = 0.35 m, swap individually.',
    'a.c3t': 'Ribs + torque tube', 'a.c3': 'Lightweight truss keeps the parabola true while it rotates.',
    'a.c4t': 'Single-axis drive', 'a.c4': 'Slew drive + encoder, ±0.1° closed-loop tracking.',
    'a.c5t': 'Quick couplers', 'a.c5': 'Fluid, 48 V DC and CAN join in one push — plug and play.',
    'a.c6t': 'Heliova Core · AIoT', 'a.c6': 'Sky camera, ESP32-S3 edge AI and LoRa/Wi-Fi gateway.',
    'a.c7t': 'Core storage', 'a.c7': '5 kWh LiFePO₄ battery + 10 kWh<sub>th</sub> PCM heat tank.',
    'a.c8t': 'Plug rails', 'a.c8': 'Skid rails align each new module and carry the row bus.'
  };
  Object.assign(EN, CTEXT);
  const box = $('#callouts');
  CALL.forEach(c => {
    const d = document.createElement('div');
    d.className = 'callout'; d.dataset.k = c.k;
    d.innerHTML = `<b><i>${c.n}</i><span data-i18n="${c.t}">${CTEXT[c.t]}</span></b><span data-i18n="${c.d}">${CTEXT[c.d]}</span>`;
    box.appendChild(d); c.el = d;
  });
  let cur = -1, loaded = 0, iw = 1600, ih = 900;
  for (let i = 0; i < N; i++) {
    const im = new Image();
    im.decoding = 'async';
    im.onload = () => { loaded++; if (i === 0) { iw = im.naturalWidth; ih = im.naturalHeight; draw(0, true); } };
    im.src = `assets/seq/e_${String(i).padStart(3, '0')}.webp`;
    frames.push(im);
  }
  function sizeSeq() { const d = Math.min(2, devicePixelRatio || 1); seq.width = seq.clientWidth * d; seq.height = seq.clientHeight * d; draw(Math.max(cur, 0), true); layoutCallouts(); }
  function fit() {
    const cw = seq.width, ch = seq.height, s = Math.max(cw / iw, ch / ih) * (innerWidth < 700 ? 1.25 : 0.98);
    return { s, ox: (cw - iw * s) / 2, oy: (ch - ih * s) / 2 + (innerWidth < 700 ? ch * 0.04 : ch * 0.03) };
  }
  function draw(i, force) {
    if (i === cur && !force) return;
    let im = frames[i];
    if (!im || !im.complete || !im.naturalWidth) { for (let j = i; j >= 0; j--) if (frames[j].complete && frames[j].naturalWidth) { im = frames[j]; break; } }
    if (!im || !im.naturalWidth) return;
    cur = i;
    const f = fit();
    sx.fillStyle = '#F3F7FD'; sx.fillRect(0, 0, seq.width, seq.height);
    sx.drawImage(im, f.ox, f.oy, iw * f.s, ih * f.s);
  }
  function layoutCallouts(prog = 0) {
    const f = fit(), d = seq.width / seq.clientWidth;
    const svg = $('#calloutLines');
    const vw = seq.clientWidth, vh = seq.clientHeight;
    svg.setAttribute('viewBox', `0 0 ${vw} ${vh}`);
    let html = '';
    const mobile = vw < 700;
    const L = CALL.filter(c => c.side === 'L'), R = CALL.filter(c => c.side === 'R');
    CALL.forEach(c => {
      const px = (f.ox + c.p[0] * iw * f.s) / d, py = (f.oy + c.p[1] * ih * f.s) / d;
      const list = c.side === 'L' ? L : R, idx = list.indexOf(c);
      const top0 = mobile ? vh * 0.30 : (c.side === 'L' ? vh * 0.42 : vh * 0.22), step = mobile ? (vh * 0.62) / list.length : (c.side === 'L' ? (vh * 0.5) : (vh * 0.7)) / list.length;
      const cy = top0 + idx * step;
      const cw = mobile ? 180 : 250;
      const cxp = c.side === 'L' ? (mobile ? 8 : Math.max(20, px - (mobile ? 0 : vw * 0.17) - cw - 120)) : (mobile ? vw - cw - 8 : Math.min(vw - cw - 20, px + vw * 0.17 + 120));
      c.el.style.left = cxp + 'px'; c.el.style.top = cy + 'px';
      const ax = c.side === 'L' ? cxp + cw : cxp, ay = cy + 22;
      const on = c.el.classList.contains('on');
      if (on) {
        const mx = c.side === 'L' ? ax + 30 : ax - 30;
        html += `<path d="M${ax} ${ay} L${mx} ${ay} L${px} ${py}"/><circle cx="${px}" cy="${py}" r="4.5"/>`;
      }
    });
    svg.innerHTML = html;
  }
  function initAnatomy() {
    sizeSeq(); addEventListener('resize', sizeSeq);
    ScrollTrigger.create({
      trigger: '#anatomy', start: 'top top', end: 'bottom bottom', scrub: true,
      onUpdate: st => {
        const p = st.progress;
        const fi = Math.min(N - 1, Math.round(Math.min(1, p / 0.78) * (N - 1)));
        draw(fi);
        $('#anaBar').style.width = (p * 100) + '%';
        CALL.forEach((c, i) => c.el.classList.toggle('on', p > 0.66 + i * 0.03));
        layoutCallouts(p);
      }
    });
  }

  /* ---------- modular row builder ---------- */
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

  /* ---------- language init ---------- */
  let saved = 'en';
  try { saved = localStorage.getItem('heliova-lang') || (navigator.language || '').startsWith('id') && 'id' || 'en'; } catch (e) {}
  const ql = new URLSearchParams(location.search).get('lang');
  if (ql) saved = ql;
  if (saved === 'id') setLang('id'); else root.lang = 'en';
})();
