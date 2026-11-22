"""AISEEF paper (design study) -> docs/Heliova_Paper_AISEEF.docx (+ PDF via Word COM). python docs/make_paper.py"""
import os, math, subprocess
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'Heliova_Paper_AISEEF.docx')
I = lambda p: os.path.join(ROOT, p)

# ---------------------------------------------------------------- design numbers (single source)
L, W, f, d_abs = 2.40, 1.40, 0.35, 0.042
A = L * W
C_geo = W / d_abs
rho, tau, alpha, gamma = 0.93, 0.96, 0.95, 0.95
eta_opt = rho * tau * alpha * gamma
DNI = 1000
Q_abs = A * DNI * eta_opt
eta_pv, eta_th = 0.20, 0.48
P_e, P_th = Q_abs * eta_pv, Q_abs * eta_th
psi = 90.0
r_rim = 2 * f / (1 + math.cos(math.radians(psi)))
theta_acc = math.degrees(math.atan((d_abs / 2) / r_rim))
PSH = 4.8
E_e, E_th = 0.5 * PSH, 1.3 * PSH

doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
for side in ('left_margin', 'right_margin'):
    setattr(sec, side, Cm(2.2))
sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.2)
st = doc.styles['Normal']
st.font.name = 'Times New Roman'
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.15


def para(text='', bold=False, italic=False, size=None, align=None, after=None, color=None):
    p = doc.add_paragraph()
    if align:
        p.alignment = align
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def rich(parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    for t, b, i in parts:
        r = p.add_run(t)
        r.bold, r.italic = b, i
    return p


def h(text, lvl=1):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12.5 if lvl == 1 else 11.5)
    if lvl == 2:
        r.italic = True
    p.paragraph_format.space_before = Pt(10 if lvl == 1 else 6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True


def eq(text, n):
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = t.rows[0].cells
    c0.width, c1.width = Cm(14.5), Cm(2)
    p = c0.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.italic = True
    p2 = c1.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.add_run(f'({n})')


def fig(path, caption, width=15.5):
    doc.add_picture(path, width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(caption, italic=True, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)


def table(rows, caption, widths=None, bold_first=True):
    p = para(caption, bold=True, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            c.text = ''
            r = c.paragraphs[0].add_run(str(v))
            r.font.size = Pt(9.5)
            r.bold = bold_first and i == 0
            if i == 0:
                sh = OxmlElement('w:shd'); sh.set(qn('w:fill'), 'E3EEFF'); c._tc.get_or_add_tcPr().append(sh)
            if widths:
                c.width = Cm(widths[j])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ---------------------------------------------------------------- title block
para('Heliova: An AIoT-Enabled Plug-and-Play Concentrated Solar Power System with Modular Scalability for Smart and Affordable Renewable Energy',
     bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
para('[Author 1]¹, [Author 2]¹, [Author 3]¹, [Supervisor]²', size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
para('¹[Institution, city, country]   ²[Institution, city, country]', italic=True, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
para('Corresponding author: [email]', italic=True, size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)

rich([('Abstract — ', True, False), (
    'Concentrated solar power (CSP) offers high conversion efficiency and low-cost thermal storage, yet it is deployed almost exclusively as large, capital-intensive plants, '
    'while remote communities in archipelagic countries such as Indonesia still rely on diesel generators. This paper presents the conceptual design of Heliova, a small, '
    'plug-and-play parabolic-trough module that co-generates electricity and usable heat and scales linearly by coupling modules end-to-end. Each 2.40 m × 1.40 m module '
    f'(aperture {A:.2f} m²) focuses direct sunlight onto a {d_abs * 1000:.0f} mm evacuated CPV-T receiver, giving a geometric concentration of about {C_geo:.0f}×. '
    'A row-level "Heliova Core" integrates LiFePO₄ battery storage, a phase-change-material (PCM) heat store and an ESP32-S3 edge-AI controller that performs closed-loop '
    'single-axis tracking, sky-camera cloud nowcasting and fleet energy sharing over a CAN bus. Quick couplers join the coolant line, a 48 V DC bus and data in a single '
    f'motion. First-order optical and energy analysis yields design targets of ≈500 W electrical (≈{P_e:.0f} W before rounding) and ≈{P_th / 1000:.1f} kW thermal per module at 1000 W/m² DNI '
    f'(optical efficiency ≈{eta_opt:.2f}), i.e. ≈{E_e:.1f} kWh electricity and ≈{E_th:.1f} kWh heat on a clear day. A parametric CAD/digital twin, technical drawings and '
    'a web-based AIoT dashboard were developed. The results are theoretical targets; prototype fabrication and field validation are the next steps.', False, False)])
rich([('Keywords — ', True, False), ('parabolic trough; CPV-T; modular CSP; plug-and-play; AIoT; edge AI; solar tracking; thermal storage', False, True)])

# ---------------------------------------------------------------- 1 introduction
h('1. Introduction')
para('Indonesia receives an average solar irradiation of roughly 4.8 kWh/m² per day, yet a large share of this resource remains unused outside urban areas, and many of its '
     'more than 17,000 islands depend on diesel generators whose fuel must be shipped across the sea. Flat photovoltaic (PV) panels are the dominant small-scale solar '
     'technology, but they convert only electricity and reject most absorbed energy as low-grade heat. Concentrated solar power, in contrast, can deliver both electricity '
     'and high-grade heat and can store heat far more cheaply than electricity [1], [2]. Its deployment, however, is concentrated in utility-scale plants above about 50 MW that '
     'require years of construction and large capital investment [3].')
para('Hybrid photovoltaic-thermal (PV/T) collectors and concentrating PV/T (CPV-T) receivers have been shown to raise the total useful yield per unit aperture by recovering '
     'the heat that PV cells must reject [4], [5]. At the same time, low-cost microcontrollers and on-device machine learning (TinyML) now make it practical to embed '
     'intelligence into every generator [6]. This work combines these trends in a modular, plug-and-play parabolic-trough system designed for villages, small industries '
     'and island micro-grids. The objectives are: (i) to define a compact trough module and coupling concept that non-specialists can install; (ii) to size its optics, '
     'receiver and storage; (iii) to design the AIoT control and monitoring architecture; and (iv) to estimate performance and identify the validation required.')

# ---------------------------------------------------------------- 2 system design
h('2. System Design')
h('2.1 Overall concept', 2)
para('Heliova consists of identical trough modules mounted on plug rails, with one Heliova Core at the end of each row (Fig. 1). Each module carries eight curved mirror '
     'panels on rigid ribs and a torque tube, an evacuated receiver tube at the focal line, two pylons with bearings, and a slew drive. The trough rotates about the '
     'receiver axis, so the receiver and its couplers remain stationary while the mirror tracks the sun about a single north–south axis.')
fig(I('web/assets/img/hero.jpg'), 'Fig. 1. Rendered digital twin of one Heliova trough module with its Heliova Core (left).')
h('2.2 Optical design', 2)
para('The mirror cross-section is the parabola given in Eq. (1), with focal length f = 0.35 m and aperture width W = 1.40 m. This gives a rim angle ψ = 90°, which minimises '
     'the receiver size needed for a given slope error, a common choice for trough collectors [2].')
eq('z = y² / (4f),    −W/2 ≤ y ≤ W/2', 1)
para('The geometric concentration ratio and the rim radius follow from Eqs. (2)–(3); the acceptance half-angle in Eq. (4) indicates the tracking tolerance before the focal '
     'line leaves the receiver.')
eq(f'C = W / d_abs = 1.40 / 0.042 ≈ {C_geo:.0f}', 2)
eq(f'r_rim = 2f / (1 + cos ψ) = {r_rim:.2f} m', 3)
eq(f'θ_acc ≈ arctan( (d_abs/2) / r_rim ) ≈ {theta_acc:.1f}°', 4)
para(f'Because θ_acc ≈ {theta_acc:.1f}° is an order of magnitude larger than the ±0.1° tracking target, the design leaves a comfortable margin for mirror slope errors, '
     'structural deflection and sun-shape spread. The full profile coordinates and detailed drawings were produced with LibreCAD (Fig. 2).')
fig(I('docs/cad/02_parabola_optics.png'), 'Fig. 2. LibreCAD drawing of the parabola profile, focal line and receiver detail (sheet 2 of 4).')
h('2.3 Receiver and storage', 2)
para('The receiver is a CPV-T tube: a strip of concentrator PV cells bonded to a coolant channel (Ø42 mm) inside an evacuated glass envelope (Ø84 mm). The PV strip produces '
     'DC power, while the coolant removes heat at 80–110 °C, keeping the cells within a workable temperature range and delivering useful heat [4]. Electrical energy passes '
     'through an MPPT/DC-DC stage to a 48 V row bus and a LiFePO₄ battery (≈5 kWh per row) managed by a BMS; an optional inverter supplies 230 V AC loads. Thermal energy is '
     'carried by a pump and heat exchanger to a PCM tank (≈10 kWh_th per row) for crop drying, hot water and cooking. Storing heat in PCM is substantially cheaper per kWh '
     'than electrochemical storage, which motivates the dual-storage Core.')
h('2.4 Plug-and-play coupling and modularity', 2)
para('Modules slide onto skid rails and lock against the previous module. At each end, a quick coupler simultaneously seals the coolant line and connects the 48 V DC bus '
     'and a CAN data line. When a module is connected, the Core detects it on the CAN bus, assigns a node ID, synchronises its tracker clock and starts tracking; the target '
     'discovery time is under three seconds. Rows of up to eight modules share one Core, and multiple rows can be networked into a village-scale array (Fig. 3).')
fig(I('web/assets/img/array.jpg'), 'Fig. 3. Rendered village-scale array: rows of coupled trough modules, each row served by one Heliova Core.')
h('2.5 AIoT architecture', 2)
para('Each Core runs an ESP32-S3 edge controller. Tracking combines the NREL Solar Position Algorithm [7] with closed-loop correction from a sun sensor and a fisheye sky '
     'camera. A TinyML model classifies sky-camera frames to nowcast cloud passages about ten minutes ahead, allowing the controller to pre-charge storage and schedule loads. '
     'Telemetry (power, temperatures, trough angle, mirror cleanliness) is sent via LoRa/Wi-Fi to a web dashboard that provides a live digital twin, a 48-hour forecast, '
     'predictive-maintenance alerts and a conversational assistant. For safety, the drive stows the trough face-down in high wind, maintenance mode, or on app command.')
fig(I('print/app_overview_en.png'), 'Fig. 4. Heliova AIoT dashboard (demo mode): live power, energy, storage state, tracking and array health.', 15.0)

# ---------------------------------------------------------------- 3 method
h('3. Methodology')
para('The design was developed as a parametric model in Blender (Python API), from which renders, an exploded digital twin and a glTF model for the web dashboard were '
     'generated; engineering drawings were produced in LibreCAD from the same dimensions. Performance was estimated with a first-order steady-state energy balance at '
     'a design-point direct normal irradiance (DNI) of 1000 W/m² and normal incidence (incidence-angle modifier = 1). The optical efficiency is the product of mirror '
     'reflectance ρ, envelope transmittance τ, receiver absorptance α and intercept factor γ (Eq. 5); assumed values are typical of commercial trough components [2], [3].')
eq(f'η_opt = ρ·τ·α·γ = {rho}·{tau}·{alpha}·{gamma} ≈ {eta_opt:.2f}', 5)
eq(f'Q_abs = A·DNI·η_opt = {A:.2f}·{DNI}·{eta_opt:.2f} ≈ {Q_abs / 1000:.2f} kW', 6)
para(f'The absorbed power is split into electricity, using an assumed CPV conversion efficiency η_PV = {eta_pv:.2f} at ~{C_geo:.0f} suns, and recovered heat with an assumed '
     f'thermal recovery fraction η_th = {eta_th:.2f} (Eqs. 7–8). Daily energy uses an equivalent {PSH} peak-sun-hours.')
eq(f'P_e = η_PV·Q_abs ≈ {P_e:.0f} W', 7)
eq(f'P_th = η_th·Q_abs ≈ {P_th:.0f} W', 8)

# ---------------------------------------------------------------- 4 results
h('4. Results')
table([['Parameter', 'Value', 'Basis'],
       ['Module aperture', f'{L:.2f} × {W:.2f} m = {A:.2f} m²', 'CAD'],
       ['Focal length / rim angle', f'{f:.2f} m / {psi:.0f}°', 'Eq. (1)'],
       ['Geometric concentration', f'≈ {C_geo:.0f}×', 'Eq. (2)'],
       ['Acceptance half-angle', f'≈ {theta_acc:.1f}°', 'Eq. (4)'],
       ['Optical efficiency', f'≈ {eta_opt:.2f}', 'Eq. (5)'],
       ['Absorbed power @1000 W/m²', f'≈ {Q_abs / 1000:.2f} kW', 'Eq. (6)'],
       ['Electrical output (target)', f'≈ {P_e:.0f} W (rounded to 500 W)', 'Eq. (7)'],
       ['Thermal output (target)', f'≈ {P_th / 1000:.2f} kW (rounded to 1.3 kW), 80–110 °C', 'Eq. (8)'],
       ['Solar-to-useful efficiency', f'≈ {(P_e + P_th) / (A * DNI) * 100:.0f} %', '(P_e + P_th)/(A·DNI)'],
       ['Tracking target', 'single-axis, ±0.1°', 'SPA + closed loop'],
       ['Core storage (per row)', '≈ 5 kWh LiFePO₄ + 10 kWh_th PCM', 'design sizing'],
       ['Target cost', '≈ Rp 9 million per module', 'BoM estimate']],
      'Table 1. Design-point parameters and theoretical targets of one module.', [5.2, 6.2, 4.6])
table([['Modules', 'Electricity (kWh/day)', 'Heat (kWh_th/day)', 'Indicative use'],
       ['1', f'{E_e:.1f}', f'{E_th:.1f}', '≈ 2 low-consumption rural homes'],
       ['8 (one row)', f'{8 * E_e:.1f}', f'{8 * E_th:.1f}', 'small clinic or ≈ 16 homes'],
       ['16', f'{16 * E_e:.1f}', f'{16 * E_th:.1f}', '≈ 32 homes'],
       ['48', f'{48 * E_e:.1f}', f'{48 * E_th:.1f}', 'small island village']],
      f'Table 2. Linear scaling of estimated daily energy ({PSH} peak-sun-hours; 1.2 kWh/day per rural home assumed).', [3.0, 4.0, 4.0, 5.0])
para(f'Table 1 summarises the module-level targets. The combined solar-to-useful efficiency of ≈{(P_e + P_th) / (A * DNI) * 100:.0f} % exceeds that of a flat PV panel '
     'producing electricity alone, because recovered heat is counted as a useful output. In everyday terms, one module on a clear day could run a 10 W LED lamp for about 240 h, '
     'charge roughly 160 phones (15 Wh each), or power a 100 W fish freezer for 24 h, while its heat could raise about 100 L of water from 30 °C to 80 °C (≈5.8 kWh). Table 2 shows '
     'that capacity grows linearly with the number of coupled modules, which allows communities to invest incrementally.')
fig(I('web/assets/img/explode.jpg'), 'Fig. 5. Exploded digital twin: receiver tube, curved mirrors, ribs and torque tube, drive, couplers, Heliova Core and storage, plug rails.')

# ---------------------------------------------------------------- 5 discussion
h('5. Discussion and Limitations')
para('Several limitations must be stated clearly. First, all performance figures are theoretical targets derived from first-order calculations; no prototype has yet been '
     'built or tested, so no measured data are reported. Second, concentrating collectors use only direct (beam) irradiance. The 4.8 kWh/m²·day figure used for daily '
     'estimates refers to global irradiation; direct normal irradiation in humid equatorial regions is typically lower, so real daily yields are expected to be below the '
     'values in Table 2, and diffuse-dominated days will produce little output. Third, the electrical efficiency of concentrator cells at ~33 suns, the heat-recovery '
     'fraction, cosine and end losses of a single-axis trough, and soiling all require experimental characterisation. Fourth, the cost target is a preliminary '
     'bill-of-materials estimate. These uncertainties define the validation plan below rather than invalidate the concept: modularity lets each assumption be tested on '
     'a single module before scaling.')
h('6. Conclusion and Future Work')
para('This paper presented Heliova, a plug-and-play parabolic-trough CSP concept that brings the co-generation and storage advantages of CSP to the scale of a single module, '
     f'with linear scalability and embedded AIoT control. The design achieves a geometric concentration of ≈{C_geo:.0f}× with a generous ≈{theta_acc:.1f}° acceptance angle, '
     f'and first-order analysis indicates targets of ≈500 W electricity and ≈1.3 kW heat per module. Future work will proceed in four phases: (1) a bench prototype of one '
     'module to measure optical efficiency, receiver temperatures and electrical output; (2) validation of the Heliova Core electronics and edge-AI tracking and nowcasting; '
     '(3) a pilot row of eight modules at a partner village; and (4) long-term field data, cost reduction and certification.')
h('Acknowledgements')
para('[Acknowledgements to be added.]', italic=True)

# ---------------------------------------------------------------- references (APA)
h('References')
refs = [
    'Duffie, J. A., & Beckman, W. A. (2013). Solar engineering of thermal processes (4th ed.). John Wiley & Sons.',
    'Kalogirou, S. A. (2004). Solar thermal collectors and applications. Progress in Energy and Combustion Science, 30(3), 231–295.',
    'Fernández-García, A., Zarza, E., Valenzuela, L., & Pérez, M. (2010). Parabolic-trough solar collectors and their applications. Renewable and Sustainable Energy Reviews, 14(7), 1695–1721.',
    'Coventry, J. S. (2005). Performance of a concentrating photovoltaic/thermal solar collector. Solar Energy, 78(2), 211–222.',
    'Chow, T. T. (2010). A review on photovoltaic/thermal hybrid solar technology. Applied Energy, 87(2), 365–379.',
    'Warden, P., & Situnayake, D. (2019). TinyML: Machine learning with TensorFlow Lite on Arduino and ultra-low-power microcontrollers. O’Reilly Media.',
    'Reda, I., & Andreas, A. (2004). Solar position algorithm for solar radiation applications. Solar Energy, 76(5), 577–589.',
]
for i, r_ in enumerate(refs, 1):
    p = para(f'[{i}] {r_}', size=10, align=WD_ALIGN_PARAGRAPH.LEFT, after=2)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)

doc.save(OUT)
print('docx ->', OUT)
# PDF via Word COM
pdf = OUT[:-5] + '.pdf'
ps = f"$w=New-Object -ComObject Word.Application; $d=$w.Documents.Open('{OUT}'); $d.SaveAs([ref]'{pdf}',[ref]17); $d.Close(); $w.Quit()"
r = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True)
print('pdf ->', pdf if os.path.exists(pdf) else 'FAILED ' + r.stderr[:200])
