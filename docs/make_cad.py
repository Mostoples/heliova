"""Heliova trough — technical drawings (DXF via ezdxf, PDF via LibreCAD dxf2pdf, PNG via PyMuPDF).
python docs/make_cad.py
All geometry from blender/trough.py DIM (mm). Drawn in paper-mm on A3 landscape (420 x 297) at the stated scale.
"""
import os, math, subprocess
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'cad')
os.makedirs(OUT, exist_ok=True)
LIBRECAD = r'C:\Program Files\LibreCAD\LibreCAD.exe'

# dimensions (mm) — mirror blender/trough.py
L, W, F, HP = 2400, 1400, 350, 1250
PITCH, ROWSP = 2760, 3000
ABS_D, ENV_D = 42, 84
CORE = dict(x=620, y=860, z=920)
POST_X = L / 2 + 120          # pylon centre from module centre
CORE_CX = -(POST_X + 620)     # core centre x


class Sheet:
    def __init__(self, name, title, scale_txt, no):
        self.doc = ezdxf.new('R2010', setup=True)
        self.doc.units = ezdxf.units.MM
        for n, c in (('FRAME', 7), ('OUT', 7), ('THIN', 8), ('CENTER', 1), ('DIM', 5), ('TEXT', 7), ('RAY', 30), ('HATCH', 9)):
            self.doc.layers.add(n, color=c)
        self.doc.layers.get('CENTER').dxf.linetype = 'CENTER'
        self.msp = self.doc.modelspace()
        self.name = name
        self.frame(title, scale_txt, no)

    # ---------------------------------------------------------------- primitives (paper mm)
    def line(self, a, b, layer='OUT', lw=35):
        self.msp.add_line(a, b, dxfattribs={'layer': layer, 'lineweight': lw})

    def rect(self, x, y, w, h, layer='OUT', lw=35):
        self.msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True,
                                dxfattribs={'layer': layer, 'lineweight': lw})

    def circle(self, c, r, layer='OUT', lw=35):
        self.msp.add_circle(c, r, dxfattribs={'layer': layer, 'lineweight': lw})

    def poly(self, pts, layer='OUT', lw=35, close=False):
        self.msp.add_lwpolyline(pts, close=close, dxfattribs={'layer': layer, 'lineweight': lw})

    def text(self, s, p, h=2.5, layer='TEXT', align=TA.LEFT, rot=0):
        t = self.msp.add_text(s, height=h, rotation=rot, dxfattribs={'layer': layer, 'lineweight': 30})
        t.set_placement(p, align=align)

    def mtext(self, s, p, h=2.5, width=80):
        m = self.msp.add_mtext(s, dxfattribs={'layer': 'TEXT', 'char_height': h, 'width': width, 'lineweight': 30})
        m.set_location(p)

    def dim(self, a, b, off, angle=0, txt='<>'):
        """Drawn dimension: extension lines, dimension line with arrows, value text (model mm = paper * lfac)."""
        if angle == 0:
            y = off[1]
            p1, p2 = (a[0], y), (b[0], y)
            val = abs(b[0] - a[0]) * self.lfac
            for q in (a, b):
                self.line((q[0], q[1] + (1 if y > q[1] else -1)), (q[0], y + (1.5 if y > q[1] else -1.5)), 'DIM', 18)
            tp, rot = ((p1[0] + p2[0]) / 2, y + 1.2), 0
        else:
            x = off[0]
            p1, p2 = (x, a[1]), (x, b[1])
            val = abs(b[1] - a[1]) * self.lfac
            for q in (a, b):
                self.line((q[0] + (1 if x > q[0] else -1), q[1]), (x + (1.5 if x > q[0] else -1.5), q[1]), 'DIM', 18)
            tp, rot = (x - 1.2, (p1[1] + p2[1]) / 2), 90
        self.line(p1, p2, 'DIM', 25)
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        for (px, py), dirn in ((p1, 1), (p2, -1)):
            for d in (0.35, -0.35):
                self.line((px, py), (px + dirn * 2.6 * math.cos(ang + d), py + dirn * 2.6 * math.sin(ang + d)), 'DIM', 25)
        t = self.msp.add_text(txt.replace('<>', f'{val:.0f}'), height=2.5, rotation=rot, dxfattribs={'layer': 'DIM', 'lineweight': 30})
        t.set_placement(tp, align=TA.BOTTOM_CENTER)

    def balloon(self, n, at, to, r=3.2):
        self.circle(at, r, 'OUT', 25)
        self.text(str(n), at, 2.8, align=TA.MIDDLE_CENTER)
        dx, dy = to[0] - at[0], to[1] - at[1]
        dl = math.hypot(dx, dy) or 1
        self.line((at[0] + dx / dl * r, at[1] + dy / dl * r), to, 'THIN', 18)
        self.circle(to, 0.6, 'OUT', 18)

    def frame(self, title, scale_txt, no):
        self.lfac = 1.0
        self.rect(5, 5, 410, 287, 'FRAME', 50)
        self.rect(10, 10, 400, 277, 'FRAME', 25)
        # title block (bottom-right, 180 x 32)
        x0, y0 = 230, 10
        self.rect(x0, y0, 180, 32, 'FRAME', 35)
        for yy in (18, 26):
            self.line((x0, y0 + yy), (x0 + 180, y0 + yy), 'FRAME', 18)
        for xx in (60, 120):
            self.line((x0 + xx, y0), (x0 + xx, y0 + 18), 'FRAME', 18)
        self.text('HELIOVA — Plug-and-Play Parabolic-Trough CSP Module', (x0 + 3, y0 + 28.5), 3.0)
        self.text(title, (x0 + 3, y0 + 20.5), 3.0)
        self.text('Drawn: Team Heliova [names]', (x0 + 3, y0 + 12), 2.2)
        self.text('Checked: [advisor]', (x0 + 3, y0 + 6), 2.2)
        self.text(f'Scale {scale_txt}', (x0 + 63, y0 + 12), 2.2)
        self.text('Units: mm · A3', (x0 + 63, y0 + 6), 2.2)
        self.text(f'Sheet {no} / 4', (x0 + 123, y0 + 12), 2.2)
        self.text('Rev A · 2026 · concept', (x0 + 123, y0 + 6), 2.2)

    def save(self):
        p = os.path.join(OUT, self.name + '.dxf')
        self.doc.saveas(p)
        return p


# ---------------------------------------------------------------- sheet 1: general arrangement 1:20
def sheet1():
    S = Sheet('01_general_arrangement', 'General arrangement - 3 views', '1:20', 1)
    s = 1 / 20.0
    S.lfac = 20.0
    # FRONT VIEW (X-Z), origin = module centre on ground
    ox, oy = 150, 175
    P = lambda x, z: (ox + x * s, oy + z * s)
    S.text('FRONT VIEW', (ox - 20, oy - 24), 3.5)
    S.line(P(-2700, 0), P(1900, 0), 'THIN', 18)
    # mirror (stowed, aperture up): band from vertex z to rim z
    S.rect(*P(-L / 2, HP - F), L * s, F * s)
    seg = (L - 3 * 14) / 4
    for i in range(1, 4):
        x = -L / 2 + i * (seg + 14) - 7
        S.line(P(x, HP - F), P(x, HP), 'THIN', 18)
    # receiver line + couplers
    S.line(P(-L / 2 - 230, HP), P(L / 2 + 230, HP), 'OUT', 50)
    for sg in (-1, 1):
        S.rect(*P(sg * (L / 2 + 250) - 35, HP - 36), 70 * s, 72 * s)
        # pylon
        S.rect(*P(sg * POST_X - 60, 0), 120 * s, (HP - 60) * s)
        S.circle(P(sg * POST_X, HP), 82 * s)
        S.rect(*P(sg * POST_X - 130, 0), 260 * s, 30 * s)
    S.rect(*P(L / 2 + 190, HP - 320), 160 * s, 220 * s)   # drive
    S.rect(*P(-L / 2 - 210, 0), (L + 420) * s, 70 * s)    # rail
    # core
    S.rect(*P(CORE_CX - 310, 0), 620 * s, 920 * s)
    S.rect(*P(CORE_CX - 330, 920), 660 * s, 50 * s)
    S.circle(P(CORE_CX + 100, 990), 70 * s)
    S.line(P(CORE_CX - 160, 970), P(CORE_CX - 160, 1320), 'OUT', 25)
    S.line(P(-2400, HP), P(1800, HP), 'CENTER', 18)
    S.dim(P(-L / 2, HP), P(L / 2, HP), P(0, HP + 330))
    S.dim(P(-POST_X, 0), P(POST_X, 0), P(0, -260))
    S.dim(P(CORE_CX - 310, 0), P(CORE_CX + 310, 0), P(CORE_CX, -260))
    S.dim(P(1700, 0), P(1700, HP), P(1850, 600), angle=90)
    S.dim(P(CORE_CX - 310, 0), P(CORE_CX - 310, 920), P(CORE_CX - 520, 460), angle=90)
    S.text('receiver axis = rotation axis', P(-2300, HP + 60), 2.2)
    # SIDE VIEW (Y-Z) parabola profile
    sx, sy = 330, 175
    Q = lambda y, z: (sx + y * s, sy + z * s)
    S.text('SIDE VIEW (end)', (sx - 18, sy - 14), 3.5)
    S.line(Q(-1000, 0), Q(1000, 0), 'THIN', 18)
    pts = [Q(y, HP - F + y * y / (4 * F)) for y in range(-700, 701, 25)]
    S.poly(pts, 'OUT', 50)
    S.circle(Q(0, HP), ABS_D / 2 * s * 3)  # (enlarged for legibility)
    S.circle(Q(0, HP), 82 * s)
    S.rect(*Q(-95, 0), 190 * s, (HP - 60) * s)
    S.rect(*Q(-210, 0), 420 * s, 30 * s)
    S.rect(*Q(-55, HP - F - 170), 110 * s, 110 * s)
    for sg in (-1, 1):
        S.rect(*Q(sg * 300 - 50, 0), 100 * s, 70 * s)
    S.line(Q(0, HP - F - 300), Q(0, HP + 450), 'CENTER', 18)
    S.dim(Q(-700, HP), Q(700, HP), Q(0, HP + 300))
    S.dim(Q(780, HP - F), Q(780, HP), Q(880, HP - F / 2), angle=90, txt='f = <>')
    # TOP VIEW (X-Y)
    tx, ty = 150, 85
    T = lambda x, y: (tx + x * s, ty + y * s)
    S.text('TOP VIEW', (tx - 20, ty - 26), 3.5)
    S.rect(*T(-L / 2, -W / 2), L * s, W * s)
    S.line(T(-L / 2, 0), T(L / 2, 0), 'THIN', 18)
    for i in range(1, 4):
        x = -L / 2 + i * (seg + 14) - 7
        S.line(T(x, -W / 2), T(x, W / 2), 'THIN', 18)
    for sg in (-1, 1):
        S.rect(*T(-L / 2 - 210, sg * 300 - 50), (L + 420) * s, 100 * s, 'THIN', 18)
        S.rect(*T(sg * POST_X - 130, -210), 260 * s, 420 * s)
    S.rect(*T(CORE_CX - 310, -430), 620 * s, 860 * s)
    S.text('CORE', T(CORE_CX, 0), 2.5, align=TA.MIDDLE_CENTER)
    S.dim(T(-L / 2, -W / 2), T(-L / 2, W / 2), T(-L / 2 - 420, 0), angle=90)
    S.dim(T(CORE_CX - 310, -W / 2 - 150), T(L / 2 + 210, -W / 2 - 150), T(0, -W / 2 - 330), txt='<>  overall')
    S.mtext('NOTES\\P1. Aperture 2400 x 1400 = 3.36 m2.\\P2. Mirror rotates about the receiver axis (single-axis, N-S).'
            '\\P3. Max height 1950 at 90° tilt.\\P4. Receiver circle enlarged x3 in side view for clarity.\\P5. Concept dimensions, not for fabrication.',
            (250, 120), 2.4, 150)
    return S.save()


# ---------------------------------------------------------------- sheet 2: optics 1:10
def sheet2():
    S = Sheet('02_parabola_optics', 'Parabola profile, focus & rays', '1:10', 2)
    s = 1 / 10.0
    S.lfac = 10.0
    ox, oy = 120, 90
    P = lambda y, z: (ox + y * s, oy + z * s)
    pts = [P(y, y * y / (4 * F)) for y in range(-700, 701, 10)]
    S.poly(pts, 'OUT', 50)
    S.line(P(-800, F), P(800, F), 'CENTER', 18)
    S.line(P(0, -60), P(0, 1100), 'CENTER', 18)
    S.circle(P(0, F), ENV_D / 2 * s)
    S.circle(P(0, F), ABS_D / 2 * s)
    for y in (-600, -420, -240, 240, 420, 600):
        z = y * y / (4 * F)
        S.line(P(y, 1050), P(y, z), 'RAY', 25)
        S.line(P(y, z), P(0, F), 'RAY', 25)
    S.text('F (focal line)', P(40, F + 40), 2.8)
    S.text('sunlight (parallel rays)', P(-780, 1080), 2.8)
    S.dim(P(-700, 350), P(700, 350), P(0, 500))
    S.dim(P(760, 0), P(760, F), P(860, F / 2), angle=90, txt='f = <>')
    S.text('rim angle psi = 90°', P(-690, 410), 2.6)
    S.text('z = y^2 / (4-f) = y^2 / 1400', P(-300, -140), 3.2)
    # coordinate table
    x0, y0 = 240, 268
    S.text('PROFILE COORDINATES (mm)', (x0, y0 + 4), 3.0)
    rows = [(y, y * y / 1400) for y in range(0, 701, 100)]
    S.rect(x0, y0 - 6 - len(rows) * 6, 80, 6 + len(rows) * 6, 'THIN', 18)
    S.text('y', (x0 + 10, y0 - 4), 2.5)
    S.text('z', (x0 + 50, y0 - 4), 2.5)
    for i, (y, z) in enumerate(rows):
        yy = y0 - 10 - i * 6
        S.text(f'±{y}' if y else '0', (x0 + 10, yy), 2.5)
        S.text(f'{z:.1f}', (x0 + 50, yy), 2.5)
    # receiver detail 2:1
    cx, cy = 360, 150
    S.text('DETAIL A - RECEIVER (1:1)', (cx - 20, cy + 46), 3.0)
    S.circle((cx, cy), ENV_D / 2)
    S.circle((cx, cy), ENV_D / 2 - 1.5)
    S.circle((cx, cy), ABS_D / 2)
    S.rect(cx - 8, cy - ABS_D / 2 - 0.5, 16, 3, 'OUT', 25)
    S.balloon(1, (cx + 45, cy + 40), (cx + 30, cy + 30))
    S.balloon(2, (cx + 45, cy - 30), (cx + 15, cy - 10))
    S.balloon(3, (cx - 45, cy - 40), (cx, cy - ABS_D / 2 + 1))
    S.mtext('1  Glass envelope Ø84, vacuum gap\\P2  Absorber / coolant channel Ø42\\P3  PV cell strip (CPV) on the sun-facing flat'
            '\\P\\PGeometric concentration ~ 1400 / 42 ~ 33×\\PAcceptance half-angle ~ atan(21 / 700) ~ 1.7°'
            '\\P-> tracking target ±0.1° leaves ample margin.', (250, 100), 2.4, 150)
    return S.save()


# ---------------------------------------------------------------- sheet 3: Heliova Core layout 1:10
def sheet3():
    S = Sheet('03_heliova_core', 'Heliova Core - internal layout', '1:10', 3)
    s = 1 / 10.0
    S.lfac = 10.0
    ox, oy = 60, 60
    P = lambda x, z: (ox + x * s, oy + z * s)
    S.text('FRONT SECTION', (ox, oy - 12), 3.5)
    S.rect(*P(0, 0), 620 * s, 920 * s, 'OUT', 50)
    S.rect(*P(-20, 920), 660 * s, 50 * s)
    S.poly([P(410, 970), P(410, 1000), P(480, 1030), P(550, 1000), P(550, 970)], 'OUT', 35)
    S.line(P(80, 970), P(80, 1320), 'OUT', 25)
    S.circle(P(80, 1330), 14 * s)
    parts = [  # (n, x, z, w, h, label)
        (1, 40, 40, 360, 240, 'LiFePO4 battery 48 V - ~5 kWh'),
        (2, 420, 40, 170, 420, 'PCM heat tank ~10 kWh(th)'),
        (3, 40, 300, 170, 120, 'BMS'),
        (4, 230, 300, 170, 120, 'MPPT / DC-DC'),
        (5, 40, 440, 170, 130, 'Inverter 48 VDC->230 VAC (opt.)'),
        (6, 230, 440, 170, 130, 'Pump + heat exchanger'),
        (7, 420, 480, 170, 110, 'Drive controller + CAN gateway'),
        (8, 40, 600, 360, 160, 'Edge AI board (ESP32-S3)'),
        (9, 420, 610, 170, 150, 'Fuses - DC breaker - SPD'),
        (10, 40, 790, 550, 100, 'Status display + LED'),
    ]
    for n, x, z, w, h, lab in parts:
        S.rect(*P(x, z), w * s, h * s, 'OUT', 25)
        S.text(str(n), P(x + w / 2, z + h / 2), 3.0, align=TA.MIDDLE_CENTER)
    S.balloon(11, P(560, 1120), P(480, 1010))
    S.balloon(12, P(-80, 1250), P(80, 1250))
    S.dim(P(0, 0), P(620, 0), P(310, -90))
    S.dim(P(0, 0), P(0, 920), P(-110, 460), angle=90)
    # parts list
    x0, y0 = 200, 250
    S.text('PARTS LIST', (x0, y0 + 4), 3.2)
    allp = parts + [(11, 0, 0, 0, 0, 'Sky camera dome (fisheye)'), (12, 0, 0, 0, 0, 'LoRa / Wi-Fi antenna')]
    for i, p in enumerate(allp):
        yy = y0 - 8 - i * 7
        S.rect(x0, yy - 2.5, 10, 7, 'THIN', 18)
        S.text(str(p[0]), (x0 + 5, yy + 1), 2.6, align=TA.MIDDLE_CENTER)
        S.text(p[5], (x0 + 14, yy), 2.6)
    S.mtext('FLOWS\\PElectric: receiver PV -> MPPT -> 48 V bus -> battery (BMS) -> loads / inverter.'
            '\\PThermal: coolant -> pump -> heat exchanger -> PCM tank -> dryer / hot water.'
            '\\PData: sensors + sky camera -> edge AI -> drive controller (CAN) & app (LoRa/Wi-Fi).'
            '\\P\\PCapacities are design targets; components to be sized after prototype tests.', (200, 140), 2.4, 190)
    return S.save()


# ---------------------------------------------------------------- sheet 4: array + block diagram
def sheet4():
    S = Sheet('04_array_system', 'Array layout & energy-flow diagram', '1:200 (plan) / NTS', 4)
    s = 1 / 200.0
    S.lfac = 200.0
    ox, oy = 40, 190
    P = lambda x, y: (ox + x * s, oy + y * s)
    S.text('ARRAY PLAN - 3 rows x 8 modules (24)', (ox, oy + 70), 3.4)
    for r in range(3):
        y = r * ROWSP
        S.rect(*P(CORE_CX - 310 + 1900, y - 430), 620 * s, 860 * s)
        for c in range(8):
            x = 1900 + c * PITCH
            S.rect(*P(x - L / 2, y - W / 2), L * s, W * s, 'OUT', 25)
            S.line(P(x - L / 2, y), P(x + L / 2, y), 'THIN', 13)
    S.dim(P(1900, -W / 2 - 300), P(1900 + PITCH, -W / 2 - 300), P(1900 + PITCH / 2, -W / 2 - 900), txt='pitch <>')
    S.dim(P(1900 + 8 * PITCH, 0), P(1900 + 8 * PITCH, ROWSP), P(1900 + 8 * PITCH + 800, ROWSP / 2), angle=90, txt='row <>')
    S.text('N ^ (troughs track E -> W)', P(1900 + 8 * PITCH - 2000, 2 * ROWSP + 1500), 2.6)
    # block diagram (not to scale)
    bx, by = 30, 120
    boxes = {
        'SUN': (bx, by, 30, 14), 'MIRROR': (bx + 45, by, 34, 14), 'RECEIVER\n(CPV-T)': (bx + 95, by, 36, 14),
        'MPPT': (bx + 150, by + 18, 28, 12), '48 V BUS': (bx + 195, by + 18, 32, 12), 'BATTERY\n+ BMS': (bx + 245, by + 30, 32, 14),
        'LOADS /\nINVERTER': (bx + 245, by + 8, 32, 14), 'PUMP + HX': (bx + 150, by - 18, 32, 12), 'PCM TANK': (bx + 200, by - 18, 32, 12),
        'HEAT USE': (bx + 250, by - 18, 30, 12), 'EDGE AI': (bx + 95, by - 45, 36, 12), 'DRIVE': (bx + 45, by - 45, 34, 12),
        'APP': (bx + 150, by - 45, 30, 12), 'NEXT\nMODULE': (bx + 195, by + 45, 32, 12),
    }
    for k, (x, y, w, h) in boxes.items():
        S.rect(x, y, w, h, 'OUT', 35)
        lines = k.split('\n')
        for i, ln in enumerate(lines):
            S.text(ln, (x + w / 2, y + h / 2 + (len(lines) - 1) * 1.8 - i * 3.6), 2.4, align=TA.MIDDLE_CENTER)

    def arrow(a, b, layer='OUT'):
        S.line(a, b, layer, 25)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        for d in (2.6, -2.6):
            S.line(b, (b[0] - 3 * math.cos(ang + d / 6), b[1] - 3 * math.sin(ang + d / 6)), layer, 25)
    B = boxes
    c = lambda k, side: {'r': (B[k][0] + B[k][2], B[k][1] + B[k][3] / 2), 'l': (B[k][0], B[k][1] + B[k][3] / 2),
                         't': (B[k][0] + B[k][2] / 2, B[k][1] + B[k][3]), 'b': (B[k][0] + B[k][2] / 2, B[k][1])}[side]
    arrow(c('SUN', 'r'), c('MIRROR', 'l'), 'RAY')
    arrow(c('MIRROR', 'r'), c('RECEIVER\n(CPV-T)', 'l'), 'RAY')
    arrow(c('RECEIVER\n(CPV-T)', 'r'), c('MPPT', 'l'))
    arrow(c('MPPT', 'r'), c('48 V BUS', 'l'))
    arrow(c('48 V BUS', 'r'), c('BATTERY\n+ BMS', 'l'))
    arrow(c('48 V BUS', 'r'), c('LOADS /\nINVERTER', 'l'))
    arrow(c('48 V BUS', 't'), c('NEXT\nMODULE', 'b'))
    arrow(c('RECEIVER\n(CPV-T)', 'r'), c('PUMP + HX', 'l'), 'RAY')
    arrow(c('PUMP + HX', 'r'), c('PCM TANK', 'l'), 'RAY')
    arrow(c('PCM TANK', 'r'), c('HEAT USE', 'l'), 'RAY')
    arrow(c('EDGE AI', 'l'), c('DRIVE', 'r'))
    arrow(c('DRIVE', 't'), c('MIRROR', 'b'))
    arrow(c('EDGE AI', 'r'), c('APP', 'l'))
    S.text('ENERGY & DATA FLOW (not to scale)  -  orange: light/heat - white: electricity/data', (bx, by - 62), 2.6)
    return S.save()


def to_pdf_png(dxf):
    pdf = dxf[:-4] + '.pdf'
    subprocess.run([LIBRECAD, 'dxf2pdf', '-a', '-c', '-p', 'A3', '-o', pdf, dxf], capture_output=True)
    import fitz
    d = fitz.open(pdf)
    pg = d[0]
    pix = pg.get_pixmap(dpi=170)
    png = dxf[:-4] + '.png'
    pix.save(png)
    return pdf, png


if __name__ == '__main__':
    import fitz
    files = [sheet1(), sheet2(), sheet3(), sheet4()]
    pdfs = []
    for f in files:
        pdf, png = to_pdf_png(f)
        pdfs.append(pdf)
        print(os.path.basename(pdf), os.path.getsize(pdf))
    m = fitz.open()
    for p in pdfs:
        m.insert_pdf(fitz.open(p))
    m.save(os.path.join(OUT, 'Heliova_technical_drawings.pdf'))
    print('merged')
