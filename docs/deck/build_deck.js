// Heliova pitch deck (EN) — pptxgenjs, structured theme/layouts, Morph transitions.
// node docs/deck/build_deck.js
const path = require('path');
const fs = require('fs');
const pptxgen = require('pptxgenjs');
const sharp = require('sharp');
const JSZip = require('jszip');
const React = require('react');
const RDS = require('react-dom/server');
const FA = require('react-icons/fa6');
const { applyTheme } = require(path.join(process.env.USERPROFILE, '.claude/skills/synced/ab52b9ce-0dc2-425f-b781-f888b93250fa_dde82f0c-92d6-4e25-8f6f-7c805b14e3d5/pptx/scripts/apply_theme.js'));

const ROOT = path.resolve(__dirname, '..', '..');
const IMG = (p) => path.join(ROOT, p);
const OUT = path.join(ROOT, 'docs', 'Heliova_Deck_EN.pptx');

const THEME = {
  name: 'Heliova',
  headFontFace: 'Arial',
  bodyFontFace: 'Calibri',
  colors: {
    dk1: '0D1A33', lt1: 'FFFFFF', dk2: '1646D6', lt2: 'F3F7FD',
    accent1: '2F7BFF', accent2: 'FF9A1F', accent3: '16B67A', accent4: '8CC6FF', accent5: '44526E', accent6: 'C46A00',
    hlink: '2F7BFF', folHlink: '1646D6',
  },
};
const HEX = THEME.colors;

async function svgPng(svg, size) {
  return 'image/png;base64,' + (await sharp(Buffer.from(svg)).resize(size, size, { fit: 'contain', background: { r: 0, g: 0, b: 0, alpha: 0 } }).png().toBuffer()).toString('base64');
}
async function icon(Comp, color = '#FFFFFF') {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { color, size: 256 }));
  return svgPng(svg, 256);
}

(async () => {
  const pres = new pptxgen();
  pres.layout = 'LAYOUT_WIDE'; // 13.333 x 7.5
  pres.title = 'Heliova — AIoT plug-and-play parabolic-trough CSP';
  pres.author = 'Team Heliova';
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  const logo = await svgPng(fs.readFileSync(IMG('web/assets/logo.svg'), 'utf8'), 256);
  const qr = await svgPng(fs.readFileSync(IMG('print/qr.svg'), 'utf8').replace('<svg ', '<svg style="background:#fff" '), 512);
  const fade = 'image/png;base64,' + (await sharp(Buffer.from(
    `<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900"><defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#F3F7FD" stop-opacity="1"/><stop offset=".42" stop-color="#F3F7FD" stop-opacity=".92"/><stop offset=".7" stop-color="#F3F7FD" stop-opacity="0"/></linearGradient></defs><rect width="1600" height="900" fill="url(#g)"/></svg>`)).png().toBuffer()).toString('base64');
  const ic = {
    sun: await icon(FA.FaSun), track: await icon(FA.FaArrowsRotate), bolt: await icon(FA.FaBolt), plug: await icon(FA.FaPlug),
    brain: await icon(FA.FaMicrochip), cloud: await icon(FA.FaCloudSun), wrench: await icon(FA.FaScrewdriverWrench), share: await icon(FA.FaShareNodes),
    bulb: await icon(FA.FaLightbulb), phone: await icon(FA.FaMobileScreen), fish: await icon(FA.FaFish), water: await icon(FA.FaShower),
  };

  // ---------------------------------------------------------------- layouts
  const footer = (name) => ({
    title: name, background: { color: C.background2 },
    objects: [
      { image: { x: 12.25, y: 0.38, w: 0.42, h: 0.42, data: logo } },
      { text: { text: 'Heliova · AIoT plug-and-play CSP', options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: 'right' },
  });
  pres.defineSlideMaster({
    ...footer('CONTENT'),
    objects: [...footer('CONTENT').objects,
      { placeholder: { options: { name: 'kicker', type: 'body', x: 0.6, y: 0.42, w: 9, h: 0.35, fontSize: 12, bold: true, color: C.accent1, charSpacing: 3, margin: 0 }, text: '' } },
      { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.78, w: 11.4, h: 0.85, fontSize: 34, bold: true, color: C.text1, fontFace: 'Arial', margin: 0, valign: 'top', align: 'left' }, text: '' } },
    ],
  });
  pres.defineSlideMaster({ title: 'COVER', background: { color: C.background2 }, objects: [] });

  const slides = [];
  const add = (section, master = 'CONTENT') => { const s = pres.addSlide({ masterName: master, sectionTitle: section }); slides.push(s); return s; };
  const head = (s, kicker, title) => { s.addText(kicker.toUpperCase(), { placeholder: 'kicker' }); s.addText(title, { placeholder: 'title' }); };
  const card = (s, x, y, w, h, name, fill = C.background1) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.18, fill: { color: fill }, line: { color: 'FFFFFF', width: 0.75 }, objectName: name,
    shadow: { type: 'outer', color: '1E50C8', opacity: 0.12, blur: 18, offset: 4, angle: 90 } });
  const iconDot = (s, x, y, d, data, color = C.accent1, name = 'icon') => {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { type: 'none' }, objectName: name + '_bg' });
    s.addImage({ data, x: x + d * 0.24, y: y + d * 0.24, w: d * 0.52, h: d * 0.52, objectName: name });
  };
  const T = (s, text, o) => s.addText(text, { isTextBox: true, margin: 0, fontFace: 'Calibri', color: C.text1, ...o });

  // ---------------------------------------------------------------- 1 cover
  pres.addSection({ title: 'Opening' });
  let s = add('Opening', 'COVER');
  s.addImage({ path: IMG('web/assets/img/hero.jpg'), x: 0, y: 0, w: 13.333, h: 7.5, objectName: 'hero' });
  s.addImage({ data: fade, x: 0, y: 0, w: 13.333, h: 7.5, objectName: 'fade' });
  s.addImage({ data: logo, x: 0.7, y: 0.7, w: 0.75, h: 0.75, objectName: 'logo' });
  T(s, 'Heliova', { x: 1.6, y: 0.75, w: 4, h: 0.65, fontSize: 30, bold: true, fontFace: 'Arial' });
  T(s, [{ text: 'Bend sunlight.', options: { color: C.text1, breakLine: true } }, { text: 'Plug in the future.', options: { color: C.accent1 } }],
    { x: 0.7, y: 2.3, w: 7.2, h: 2.0, fontSize: 48, bold: true, fontFace: 'Arial', objectName: 'tagline' });
  T(s, 'An AIoT-enabled plug-and-play concentrated solar power system with modular scalability for smart and affordable renewable energy',
    { x: 0.7, y: 4.4, w: 6.4, h: 1.0, fontSize: 16, color: C.accent5 });
  T(s, 'Team Heliova · [members] · [institution]', { x: 0.7, y: 6.3, w: 6.5, h: 0.4, fontSize: 13, color: C.accent5 });
  s.addNotes('Open with the tagline. Heliova turns concentrated solar power — normally a giant power plant — into small, smart modules that anyone can plug together.');

  // ---------------------------------------------------------------- 2 problem
  pres.addSection({ title: 'Problem & solution' });
  s = add('Problem & solution');
  head(s, '01 · The problem', 'The sun is abundant. Harvesting it is not');
  const stats = [['4.8', 'kWh/m² per day', 'Average solar irradiation across Indonesia — mostly untapped outside cities'],
    ['17,000+', 'islands', 'Many remote communities still depend on costly, polluting diesel generators'],
    ['>50 MW', 'typical CSP plant', 'Concentrated solar is efficient and stores heat, but is only built at giant scale']];
  stats.forEach(([n, u, d], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 2.1, 3.8, 3.9, 'stat' + i);
    T(s, n, { x: x + 0.35, y: 2.45, w: 3.2, h: 1.0, fontSize: 48, bold: true, color: C.accent1, fontFace: 'Arial' });
    T(s, u, { x: x + 0.35, y: 3.45, w: 3.2, h: 0.4, fontSize: 15, bold: true, color: C.accent5 });
    T(s, d, { x: x + 0.35, y: 4.0, w: 3.15, h: 1.7, fontSize: 15, color: C.text1, valign: 'top' });
  });
  T(s, 'Flat PV panels make electricity only and waste most sunlight as heat; storage is an add-on.', { x: 0.6, y: 6.3, w: 12, h: 0.4, fontSize: 14, italic: true, color: C.accent5 });
  s.addNotes('Three facts frame the gap: plenty of sunlight, communities beyond the grid, and CSP that only exists at mega-scale.');

  // ---------------------------------------------------------------- 3 solution
  s = add('Problem & solution');
  head(s, '02 · The solution', 'A power plant that snaps into a row');
  s.addImage({ path: IMG('web/assets/img/portrait.jpg'), x: 0.6, y: 1.9, w: 4.1, h: 5.0, sizing: { type: 'cover', w: 4.1, h: 5.0 }, objectName: 'hero' });
  const feats = [[ic.sun, 'Concentrate', 'Curved mirrors focus sunlight ~32× onto an evacuated receiver tube'],
    [ic.bolt, 'Co-generate', 'CPV-T receiver delivers electricity plus 80–110 °C usable heat'],
    [ic.brain, 'Store & think', 'Heliova Core: LiFePO₄ battery, PCM heat tank and edge AI'],
    [ic.plug, 'Couple & scale', 'Quick couplers join fluid, 48 V DC and CAN data module-to-module']];
  feats.forEach(([im, t, d], i) => {
    const y = 1.95 + i * 1.22;
    card(s, 5.1, y, 7.6, 1.05, 'feat' + i);
    iconDot(s, 5.3, y + 0.18, 0.7, im, C.accent1, 'fi' + i);
    T(s, t, { x: 6.2, y: y + 0.12, w: 6.3, h: 0.4, fontSize: 18, bold: true });
    T(s, d, { x: 6.2, y: y + 0.52, w: 6.3, h: 0.45, fontSize: 14, color: C.accent5 });
  });
  s.addNotes('Heliova shrinks CSP into smart parabolic-trough modules. Each module tracks the sun, focuses light on a receiver line, co-generates power and heat, and couples to its neighbours.');

  // ---------------------------------------------------------------- 4 how it works
  pres.addSection({ title: 'Technology' });
  s = add('Technology');
  head(s, '03 · How it works', 'From photon to power in four steps');
  s.addImage({ path: IMG('web/assets/img/focus.jpg'), x: 0.6, y: 1.9, w: 6.2, h: 3.5, objectName: 'hero' });
  T(s, 'Parallel sunlight (orange) reflects onto the receiver line, which heats up as it converts light.', { x: 0.6, y: 5.55, w: 6.2, h: 0.6, fontSize: 12, color: C.accent5 });
  [['1', 'Track', 'Sky camera + solar-position model steer the single-axis drive to ±0.1°'],
   ['2', 'Concentrate', 'Eight curved mirror panels focus light on a 42 mm receiver line (~32×)'],
   ['3', 'Convert & store', 'PV strip makes DC power; the coolant loop charges a phase-change heat tank'],
   ['4', 'Optimise', 'Edge AI forecasts clouds, shares energy between modules and flags dirty mirrors']].forEach(([n, t, d], i) => {
    const y = 1.95 + i * 1.2;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.2, y, w: 0.65, h: 0.65, rectRadius: 0.15, fill: { color: i === 1 || i === 2 ? C.accent2 : C.accent1 }, line: { type: 'none' }, objectName: 'n' + i });
    T(s, n, { x: 7.2, y, w: 0.65, h: 0.65, fontSize: 20, bold: true, color: C.background1, align: 'center', valign: 'middle', fontFace: 'Arial' });
    T(s, t, { x: 8.05, y: y - 0.02, w: 4.6, h: 0.38, fontSize: 18, bold: true });
    T(s, d, { x: 8.05, y: y + 0.36, w: 4.6, h: 0.7, fontSize: 14, color: C.accent5, valign: 'top' });
  });
  s.addNotes('Walk through the four steps. The geometric concentration is aperture width over receiver diameter: 1400 / 42 ≈ 33.');

  // ---------------------------------------------------------------- 5 anatomy
  s = add('Technology');
  head(s, '04 · Anatomy', 'Every part, engineered to couple');
  s.addImage({ path: IMG('web/assets/img/explode.jpg'), x: 0.6, y: 1.85, w: 7.6, h: 4.28, objectName: 'hero' });
  const parts = ['CPV-T receiver tube — evacuated glass', 'Curved mirrors — 8 panels, f 0.35 m', 'Ribs + torque tube — rigid truss',
    'Single-axis drive — ±0.1° closed loop', 'Quick couplers — fluid · DC · CAN', 'Heliova Core — sky camera + edge AI',
    'Core storage — 5 kWh + 10 kWh(th)', 'Plug rails — carry the row bus'];
  card(s, 8.5, 1.85, 4.25, 4.85, 'partsCard');
  parts.forEach((p, i) => {
    const y = 2.05 + i * 0.57;
    s.addShape(pres.shapes.OVAL, { x: 8.7, y: y + 0.04, w: 0.36, h: 0.36, fill: { color: C.accent1 }, line: { type: 'none' } });
    T(s, String(i + 1), { x: 8.7, y: y + 0.04, w: 0.36, h: 0.36, fontSize: 11, bold: true, color: C.background1, align: 'center', valign: 'middle' });
    T(s, p, { x: 9.2, y, w: 3.45, h: 0.45, fontSize: 13, valign: 'middle' });
  });
  T(s, 'Exploded digital twin rendered from the parametric CAD model.', { x: 0.6, y: 6.25, w: 7.6, h: 0.4, fontSize: 12, color: C.accent5 });
  s.addNotes('Point out the receiver, mirrors, drive and the Heliova Core. All parts are designed to be swapped individually.');

  // ---------------------------------------------------------------- 6 core
  s = add('Technology');
  head(s, '05 · Heliova Core', 'The brain and battery of every row');
  card(s, 0.6, 1.85, 3.9, 4.85, 'coreCard');
  s.addImage({ path: IMG('docs/cad/03_core_crop.png'), x: 0.85, y: 2.0, w: 3.4, h: 4.55, sizing: { type: 'contain', w: 3.4, h: 4.55 }, objectName: 'cad' });
  const core = [['Electric', 'MPPT / DC-DC · 48 V bus · LiFePO₄ ~5 kWh + BMS · optional inverter 230 VAC'],
    ['Thermal', 'Pump + heat exchanger · phase-change (PCM) tank ~10 kWh(th) for drying and hot water'],
    ['Intelligence', 'ESP32-S3 edge AI · fisheye sky camera · drive controller + CAN gateway · LoRa / Wi-Fi'],
    ['Protection', 'Fuses · DC breaker · surge protection · wind auto-stow']];
  core.forEach(([t, d], i) => {
    const y = 1.9 + i * 1.2;
    card(s, 4.85, y, 7.85, 1.05, 'core' + i);
    T(s, t, { x: 5.1, y: y + 0.12, w: 2.2, h: 0.4, fontSize: 18, bold: true, color: i === 1 ? C.accent6 : C.accent1 });
    T(s, d, { x: 5.1, y: y + 0.5, w: 7.4, h: 0.5, fontSize: 14, color: C.text1 });
  });
  T(s, 'Capacities are design targets; components will be sized after prototype tests.', { x: 4.85, y: 6.75, w: 7.8, h: 0.3, fontSize: 11, italic: true, color: C.accent5 });
  s.addNotes('The Core stores two kinds of energy: electricity for lights, phones and cold storage; heat for drying and hot water — storing heat is far cheaper than storing electricity.');

  // ---------------------------------------------------------------- 7 plug & play
  pres.addSection({ title: 'Scale & AIoT' });
  s = add('Scale & AIoT');
  head(s, '06 · Plug and play', 'Couple. Discover. Generate in 3 seconds');
  s.addImage({ path: IMG('web/assets/img/plug.jpg'), x: 0.6, y: 1.85, w: 7.4, h: 4.16, objectName: 'hero' });
  ['Lay plug rails on level ground or a flat roof', 'Dock the Heliova Core at the row end', 'Slide a module on until the couplers seal',
    'Scan the QR with the Heliova app', 'Auto-discovered over CAN; tracking starts'].forEach((t, i) => {
    const y = 1.95 + i * 0.85;
    s.addShape(pres.shapes.OVAL, { x: 8.4, y, w: 0.55, h: 0.55, fill: { color: C.accent1 }, line: { type: 'none' } });
    T(s, String(i + 1), { x: 8.4, y, w: 0.55, h: 0.55, fontSize: 16, bold: true, color: C.background1, align: 'center', valign: 'middle' });
    T(s, t, { x: 9.15, y: y - 0.02, w: 3.6, h: 0.6, fontSize: 15, valign: 'middle' });
  });
  s.addNotes('Installation is mechanical alignment plus one push. The CAN bus assigns an ID and synchronises the tracker clock automatically.');

  // ---------------------------------------------------------------- 8 scalability chart
  s = add('Scale & AIoT');
  head(s, '07 · Modular scalability', 'Start with one module. Grow to a village');
  s.addChart(pres.charts.BAR, [{ name: 'Electricity (kWh/day)', labels: ['1 module', '8 (1 row)', '16', '48'], values: [2.4, 19.2, 38.4, 115.2] }], {
    x: 0.6, y: 1.85, w: 6.4, h: 4.6, barDir: 'col', chartColors: [HEX.accent1], showValue: true, dataLabelPosition: 'outEnd',
    dataLabelColor: HEX.dk1, dataLabelFontSize: 12, dataLabelFontFace: '+mn-lt', catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt',
    catAxisLabelColor: HEX.accent5, valAxisLabelColor: HEX.accent5, catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
    valGridLine: { color: 'DCE3EE', size: 0.75 }, catGridLine: { style: 'none' }, showLegend: false,
    showTitle: true, title: 'Estimated electricity per day (design target)', titleFontSize: 14, titleColor: HEX.dk1, titleFontFace: '+mn-lt',
    objectName: 'chart' });
  s.addImage({ path: IMG('web/assets/img/array.jpg'), x: 7.3, y: 1.85, w: 5.45, h: 3.07, objectName: 'hero' });
  T(s, [{ text: '48 modules ≈ 115 kWh/day', options: { bold: true, fontSize: 18, breakLine: true } },
    { text: 'plus ≈ 300 kWh of stored heat — enough for a small island village. Assumes 4.8 peak-sun-hours and 500 W(e) + 1.3 kW(th) per module.', options: { fontSize: 13, color: C.accent5 } }],
    { x: 7.3, y: 5.1, w: 5.45, h: 1.4, valign: 'top' });
  s.addNotes('Capacity scales linearly. These are design-target estimates, not measurements; DNI-limited sites will produce less.');

  // ---------------------------------------------------------------- 9 AIoT
  s = add('Scale & AIoT');
  head(s, '08 · AIoT platform', 'A brain in every row, a fleet in your pocket');
  s.addImage({ path: IMG('print/app_overview_en.png'), x: 0.6, y: 1.85, w: 7.6, h: 4.75, objectName: 'hero' });
  [[ic.cloud, 'Cloud nowcasting', 'Sky-camera vision predicts shading 10 min ahead'],
   [ic.track, 'Closed-loop tracking', 'Sun sensor fused with SPA ephemeris'],
   [ic.wrench, 'Predictive care', 'Detects mirror soiling and drive wear'],
   [ic.share, 'Energy sharing', 'Modules balance loads over the row bus']].forEach(([im, t, d], i) => {
    const y = 1.85 + i * 1.2;
    card(s, 8.5, y, 4.25, 1.05, 'ai' + i);
    iconDot(s, 8.65, y + 0.2, 0.62, im, i % 2 ? C.accent2 : C.accent1, 'ai_ic' + i);
    T(s, t, { x: 9.45, y: y + 0.12, w: 3.2, h: 0.38, fontSize: 16, bold: true });
    T(s, d, { x: 9.45, y: y + 0.5, w: 3.2, h: 0.5, fontSize: 13, color: C.accent5 });
  });
  s.addNotes('Show the live demo at heliova-apps.web.app/app?demo=1 if time allows.');

  // ---------------------------------------------------------------- 10 specs table
  pres.addSection({ title: 'Performance & impact' });
  s = add('Performance & impact');
  head(s, '09 · Design targets', 'Module at a glance');
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.accent1 }, fontSize: 14 } });
  const rows = [[hdr('Parameter'), hdr('Value'), hdr('Basis')],
    ['Aperture', '2.40 × 1.40 m = 3.36 m²', 'CAD'],
    ['Concentration', '~33× (line focus)', '1400 mm / 42 mm receiver'],
    ['Optical efficiency', '≈ 0.81', 'ρ 0.93 · τ 0.96 · α 0.95 · γ 0.95'],
    ['Electrical output', '≈ 500 W(e) @ 1000 W/m²', '≈ 20 % of absorbed light'],
    ['Thermal output', '≈ 1.3 kW(th) · 80–110 °C', '≈ 48 % heat recovery'],
    ['Tracking', 'single-axis, ±0.1°', 'acceptance ±1.7°'],
    ['Core storage', '5 kWh LiFePO₄ + 10 kWh(th) PCM', 'per row'],
    ['Target cost', '≈ Rp 9 million / module', 'bill-of-materials estimate']];
  s.addTable(rows, { x: 0.6, y: 1.85, w: 12.1, colW: [3.0, 4.6, 4.5], fontSize: 14, color: C.text1, fontFace: 'Calibri',
    border: { type: 'solid', pt: 0.75, color: 'DCE3EE' }, fill: { color: C.background1 }, rowH: 0.48, valign: 'middle' });
  T(s, 'All values are theoretical design targets from optical/thermal calculations — field validation pending.', { x: 0.6, y: 6.45, w: 12, h: 0.35, fontSize: 12, italic: true, color: C.accent5 });
  s.addNotes('Be explicit that these are calculated targets. The prototype test plan will replace them with measured values.');

  // ---------------------------------------------------------------- 11 everyday energy
  s = add('Performance & impact');
  head(s, '10 · In everyday terms', 'One module, one sunny day');
  [[ic.bulb, '240 h', 'of a 10 W LED lamp'], [ic.phone, '~160', 'phone charges (15 Wh each)'],
   [ic.fish, '24 h', 'of a 100 W fish freezer'], [ic.water, '~100 L', 'water heated 30 → 80 °C']].forEach(([im, n, d], i) => {
    const x = 0.6 + i * 3.08;
    card(s, x, 1.95, 2.85, 3.5, 'eq' + i);
    iconDot(s, x + 0.3, 2.25, 0.85, im, i === 3 ? C.accent2 : C.accent1, 'eq_ic' + i);
    T(s, n, { x: x + 0.3, y: 3.3, w: 2.35, h: 0.9, fontSize: 40, bold: true, color: i === 3 ? C.accent6 : C.accent1, fontFace: 'Arial' });
    T(s, d, { x: x + 0.3, y: 4.2, w: 2.35, h: 0.9, fontSize: 15, valign: 'top' });
  });
  T(s, 'Basis: ≈ 2.4 kWh electricity + ≈ 6.2 kWh heat per module per day (500 W × 4.8 h; 1.3 kW × 4.8 h). Heating 100 L by 50 °C needs ≈ 5.8 kWh.',
    { x: 0.6, y: 5.75, w: 12.1, h: 0.7, fontSize: 13, color: C.accent5 });
  s.addNotes('Translate kWh into things people recognise. Heat for water and drying is as valuable as electricity in rural use.');

  // ---------------------------------------------------------------- 12 comparison
  s = add('Performance & impact');
  head(s, '11 · Comparison', 'Why Heliova');
  const H2 = (t, hl) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: hl ? C.accent1 : C.accent5 }, fontSize: 14 } });
  const hl = (t) => ({ text: t, options: { bold: true, color: C.text2, fill: { color: 'E3EEFF' } } });
  s.addTable([[H2(''), H2('Flat PV panel'), H2('Utility CSP plant'), H2('Heliova', true)],
    ['Scale', 'W – MW', '> 50 MW', hl('500 W → MW, modular')],
    ['Output', 'Electricity only', 'Electricity (turbine)', hl('Electricity + usable heat')],
    ['Storage', 'Add-on battery', 'Molten salt', hl('Built-in battery + PCM')],
    ['Installation', 'Electrician + wiring', 'Years of construction', hl('Couple-in, auto-configures')],
    ['Intelligence', 'Inverter logs', 'Central SCADA', hl('Edge AI in every row')]],
    { x: 0.6, y: 1.9, w: 12.1, colW: [2.4, 3.1, 3.1, 3.5], fontSize: 15, color: C.text1, rowH: 0.62, valign: 'middle',
      border: { type: 'solid', pt: 0.75, color: 'DCE3EE' }, fill: { color: C.background1 } });
  s.addNotes('Heliova sits between panels and power plants: modular like PV, co-generating and storing like CSP.');

  // ---------------------------------------------------------------- 13 impact & roadmap
  s = add('Performance & impact');
  head(s, '12 · Impact and next steps', 'Built for the places the grid forgot');
  card(s, 0.6, 1.85, 5.9, 4.8, 'impact');
  T(s, 'Use cases', { x: 0.9, y: 2.05, w: 5.3, h: 0.4, fontSize: 18, bold: true });
  T(s, [{ text: 'Village micro-grids without diesel', options: { bullet: true, breakLine: true } },
    { text: 'Cold-chain for fishers', options: { bullet: true, breakLine: true } },
    { text: 'Coffee and crop drying with stored heat', options: { bullet: true, breakLine: true } },
    { text: 'Clinics and schools', options: { bullet: true } }], { x: 0.9, y: 2.55, w: 5.3, h: 2.0, fontSize: 15, paraSpaceAfter: 6, valign: 'top' });
  [['7', 'FCC30B'], ['9', 'FD6925'], ['11', 'FD9D24'], ['13', '3F7E44']].forEach(([n, c], i) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.9 + i * 0.95, y: 4.85, w: 0.8, h: 0.8, rectRadius: 0.12, fill: { color: c }, line: { type: 'none' } });
    T(s, n, { x: 0.9 + i * 0.95, y: 4.85, w: 0.8, h: 0.8, fontSize: 22, bold: true, color: C.background1, align: 'center', valign: 'middle', fontFace: 'Arial' });
  });
  T(s, 'UN SDGs', { x: 4.75, y: 5.05, w: 1.5, h: 0.4, fontSize: 14, bold: true, color: C.accent5 });
  card(s, 6.8, 1.85, 5.9, 4.8, 'roadmap');
  T(s, 'Next steps', { x: 7.1, y: 2.05, w: 5.3, h: 0.4, fontSize: 18, bold: true });
  [['Phase 1', 'Bench prototype of one module: optics + receiver test'], ['Phase 2', 'Heliova Core electronics, edge-AI tracking validation'],
   ['Phase 3', 'Pilot row (8 modules) at a partner village'], ['Phase 4', 'Field data, cost-down and certification']].forEach(([p, d], i) => {
    const y = 2.6 + i * 0.95;
    s.addShape(pres.shapes.OVAL, { x: 7.1, y: y + 0.05, w: 0.32, h: 0.32, fill: { color: i === 0 ? C.accent2 : C.accent1 }, line: { type: 'none' } });
    T(s, p, { x: 7.6, y, w: 4.9, h: 0.35, fontSize: 15, bold: true });
    T(s, d, { x: 7.6, y: y + 0.36, w: 4.9, h: 0.45, fontSize: 13, color: C.accent5 });
  });
  s.addNotes('Close the argument with impact and an honest roadmap: current stage is design and simulation.');

  // ---------------------------------------------------------------- 14 closing
  pres.addSection({ title: 'Closing' });
  s = add('Closing', 'COVER');
  s.addImage({ path: IMG('web/assets/img/array.jpg'), x: 0, y: 0, w: 13.333, h: 7.5, objectName: 'hero' });
  s.addImage({ data: fade, x: 0, y: 0, w: 13.333, h: 7.5, objectName: 'fade' });
  s.addImage({ data: logo, x: 0.7, y: 1.4, w: 1.0, h: 1.0, objectName: 'logo' });
  T(s, [{ text: 'Every rooftop a power plant.', options: { breakLine: true } }, { text: 'Every village a grid.', options: { color: C.accent1 } }],
    { x: 0.7, y: 2.7, w: 9.5, h: 1.8, fontSize: 40, bold: true, fontFace: 'Arial', objectName: 'tagline' });
  T(s, 'Live demo, film and digital twin', { x: 0.7, y: 4.7, w: 5, h: 0.4, fontSize: 16, color: C.accent5 });
  T(s, 'heliova-apps.web.app', { x: 0.7, y: 5.1, w: 5, h: 0.5, fontSize: 22, bold: true, color: C.accent1 });
  s.addImage({ data: qr, x: 0.7, y: 5.75, w: 1.3, h: 1.3, objectName: 'qr' });
  T(s, 'Thank you', { x: 2.2, y: 6.2, w: 4, h: 0.5, fontSize: 18, bold: true });
  s.addNotes('Invite judges to scan the QR and try the live digital twin.');

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);

  // Morph transitions (fade fallback) on every slide
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  const TR = '<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159"><p:transition spd="slow" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" p14:dur="1200"><p159:morph option="byObject"/></p:transition></mc:Choice><mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>';
  for (const f of Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    let x = await zip.file(f).async('string');
    if (x.includes('<p:transition')) continue;
    x = x.includes('</p:clrMapOvr>') ? x.replace('</p:clrMapOvr>', '</p:clrMapOvr>' + TR) : x.replace('<p:timing', TR + '<p:timing');
    zip.file(f, x);
  }
  fs.writeFileSync(OUT, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
  console.log('deck ->', OUT, slides.length, 'slides');
})();
