"""Heliova Trough — parabolic-trough plug-and-play CSP module + cinematic shots (Blender 5.x).

blender -b --factory-startup -P trough.py -- <out_dir> concept
blender -b --factory-startup -P trough.py -- <out_dir> still <shot> W H SPP t [alpha] [tag]
blender -b --factory-startup -P trough.py -- <out_dir> shot <shot> [W H SPP]
blender -b --factory-startup -P trough.py -- <out_dir> glb
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heliova as H  # shared helpers (materials, bmesh primitives, camera, easing)
from heliova import (lin, setin, pmat, emat, mk, bm_cyl, bm_box, bm_sphere, bm_torus, rod, empty, finish_bm,
                     aim, smooth, ease, lerp, vlerp, BLUE, SKY, SUNC)

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGV[0]) if ARGV else os.getcwd()
CMD = ARGV[1] if len(ARGV) > 1 else 'concept'
REST = ARGV[2:]
os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'PlusJakartaSans-ExtraBold.ttf')

# ---------------------------------------------------------------- dimensions (m)
D = dict(L=2.4, W=1.4, f=0.35, Hp=1.25, segs=4, gap=0.014, cgap=0.022,
         pitch=2.4 + 0.36, row=3.0)


def pz(y):  # parabola relative to focal line (pivot)
    return -D['f'] + y * y / (4 * D['f'])


def pn(y):  # outward (towards focus) normal of the mirror surface
    return Vector((0, -y / (2 * D['f']), 1)).normalized()


# ---------------------------------------------------------------- materials
def materials():
    M = H.materials()
    M['mirror'] = pmat('tmirror', (0.94, 0.96, 0.99, 1), 0.018, metal=1.0)
    M['back'] = pmat('tback', (0.80, 0.82, 0.85, 1), 0.38, coat=0.3)
    M['steel'] = pmat('tsteel', (0.58, 0.60, 0.63, 1), 0.32, metal=1.0)
    M['absorber'] = pmat('tabs', (0.015, 0.02, 0.035, 1), 0.22, metal=0.7, coat=0.6)
    g = pmat('tglass', (1, 1, 1, 1), 0.0)
    b = g.node_tree.nodes.get('Principled BSDF')
    setin(b, 'Transmission Weight', 1.0)
    setin(b, 'IOR', 1.47)
    M['glass'] = g
    M['heat'] = emat('theat', (1.0, 0.32, 0.05, 1), 0.0)
    return M


# ---------------------------------------------------------------- mesh builders
def bm_panel(x0, x1, y0, y1, th=0.007, nx=3, ny=10):
    bm = bmesh.new()
    top = [[bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, pz(y0 + (y1 - y0) * j / ny)))
            for j in range(ny + 1)] for i in range(nx + 1)]
    bot = [[bm.verts.new(v.co - pn(v.co.y) * th) for v in row] for row in top]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))
    for i in range(nx):
        for j in (0, ny):
            bm.faces.new((top[i][j], bot[i][j], bot[i + 1][j], top[i + 1][j]))
    for j in range(ny):
        for i in (0, nx):
            bm.faces.new((top[i][j], top[i][j + 1], bot[i][j + 1], bot[i][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for fc in bm.faces:
        fc.smooth = True
    for e in bm.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(40)
    return bm


def bm_rib(xs, off=0.012, depth=0.05, w=0.026, n=24):
    bm = bmesh.new()
    rings = []
    W2 = D['W'] / 2
    for k in range(n + 1):
        y = -W2 + 2 * W2 * k / n
        p = Vector((xs, y, pz(y)))
        nn = pn(y)
        a = p - nn * off
        b = p - nn * (off + depth * (1.0 - 0.45 * abs(y) / W2))
        rings.append([bm.verts.new(a + Vector((-w / 2, 0, 0))), bm.verts.new(a + Vector((w / 2, 0, 0))),
                      bm.verts.new(b + Vector((w / 2, 0, 0))), bm.verts.new(b + Vector((-w / 2, 0, 0)))])
    for k in range(n):
        r0, r1 = rings[k], rings[k + 1]
        for q in range(4):
            bm.faces.new((r0[q], r0[(q + 1) % 4], r1[(q + 1) % 4], r1[q]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    finish_bm(bm, 0)
    return bm


def cyl_x(name, r, length, mat, coll, parent, loc, n=48, bevel=0.0):
    ob = mk(name, bm_cyl(r, length, n, bevel=bevel), mat, coll, parent, loc, (0, math.radians(90), 0))
    return ob


def torus_x(name, R, r, mat, coll, parent, loc):
    return mk(name, bm_torus(R, r, 64, 12), mat, coll, parent, loc, (0, math.radians(90), 0))


def text3d(name, body, size, mat, coll, parent, loc, rot, extrude=0.003):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.space_character = 1.15
    try:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob


# ---------------------------------------------------------------- module
def build_module(M, coll, with_core=True):
    L, W, f, Hp = D['L'], D['W'], D['f'], D['Hp']
    P = {'ex': {}, 'coll': coll}
    root = empty('ModRoot', coll)
    P['root'] = root

    def reg(ob, off):
        ob['base'] = list(ob.location)
        P['ex'][ob.name] = off
        return ob

    rot = empty('Rot', coll, root, (0, 0, Hp))
    reg(rot, (0, 0, 0))
    P['rot'] = rot
    # mirror panels (4 along length x 2 across)
    seg = (L - (D['segs'] - 1) * D['gap']) / D['segs']
    k = 0
    for i in range(D['segs']):
        x0 = -L / 2 + i * (seg + D['gap'])
        for side in (-1, 1):
            y0, y1 = (D['cgap'] / 2, W / 2) if side > 0 else (-W / 2, -D['cgap'] / 2)
            pnl = mk(f'Panel{k}', bm_panel(x0, x0 + seg, y0, y1), M['mirror'], coll, rot)
            reg(pnl, (0, side * 0.08, 0.55))
            k += 1
    # ribs, torque tube, struts, arms, end plates
    xs_list = [-L / 2 + i * (seg + D['gap']) - D['gap'] / 2 for i in range(1, D['segs'])]
    for i, xs in enumerate([-L / 2 + 0.03] + xs_list + [L / 2 - 0.03]):
        rb = mk(f'Rib{i}', bm_rib(xs), M['back'], coll, rot)
        reg(rb, (0, 0, 0.22))
        for sgn in (-1, 1):
            st = rod(f'Brace{i}{sgn}', (xs, 0, -f - 0.10), (xs, sgn * 0.42, pz(0.42) - 0.05), 0.011, M['steel'], coll, rot)
            reg(st, (0, 0, 0.1))
    tt = mk('Torque', bm_box(L + 0.08, 0.11, 0.11, 0.012), M['steel'], coll, rot, (0, 0, -f - 0.115))
    reg(tt, (0, 0, 0.0))
    for i, xs in enumerate(xs_list):
        a = rod(f'Arm{i}', (xs, 0, -f - 0.06), (xs, 0, -0.05), 0.009, M['steel'], coll, rot)
        reg(a, (0, 0, 0.75))
        cl = torus_x(f'Clamp{i}', 0.047, 0.006, M['chrome'], coll, rot, (xs, 0, 0))
        reg(cl, (0, 0, 0.75))
    for sgn in (-1, 1):
        ep = mk(f'EndPlate{sgn}', bm_box(0.03, 0.15, f + 0.24, 0.01), M['white'], coll, rot,
                (sgn * (L / 2 + 0.045), 0, (-f - 0.17 + 0.07) / 2))
        reg(ep, (sgn * 0.18, 0, 0))
    # receiver (static: rotation axis = focal line)
    absb = cyl_x('Absorber', 0.021, L + 0.46, M['absorber'], coll, root, (0, 0, Hp))
    reg(absb, (0, 0, 0.95))
    glass = cyl_x('Envelope', 0.042, L + 0.06, M['glass'], coll, root, (0, 0, Hp))
    reg(glass, (0, 0, 1.12))
    heat = cyl_x('HeatCore', 0.0218, L - 0.05, M['heat'], coll, root, (0, 0, Hp))
    heat.hide_render = True
    reg(heat, (0, 0, 0.95))
    P['heat'] = heat
    for sgn in (-1, 1):
        bl = cyl_x(f'Bellow{sgn}', 0.046, 0.05, M['chrome'], coll, root, (sgn * (L / 2 + 0.045), 0, Hp), bevel=0.006)
        reg(bl, (sgn * 0.18, 0, 1.12))
        cp = cyl_x(f'Coupler{sgn}', 0.036, 0.07, M['chrome'], coll, root, (sgn * (L / 2 + 0.25), 0, Hp), bevel=0.008)
        reg(cp, (sgn * 0.42, 0, 0.95))
        cl = torus_x(f'CouplerLed{sgn}', 0.037, 0.0045, M['led'], coll, root, (sgn * (L / 2 + 0.23), 0, Hp))
        reg(cl, (sgn * 0.42, 0, 0.95))
    # pylons + bearings + drive
    for sgn in (-1, 1):
        x = sgn * (L / 2 + 0.12)
        post = mk(f'Post{sgn}', bm_box(0.12, 0.19, Hp - 0.06, 0.02), M['white'], coll, root, (x, 0, (Hp - 0.06) / 2))
        reg(post, (sgn * 0.32, 0, 0))
        foot = mk(f'Foot{sgn}', bm_box(0.26, 0.42, 0.03, 0.008), M['steel'], coll, root, (x, 0, 0.015))
        reg(foot, (sgn * 0.32, 0, 0))
        brg = cyl_x(f'Bearing{sgn}', 0.082, 0.10, M['white'], coll, root, (x, 0, Hp), bevel=0.012)
        reg(brg, (sgn * 0.32, 0, 0))
        bl = torus_x(f'BearLed{sgn}', 0.083, 0.004, M['led'], coll, root, (x + sgn * 0.051, 0, Hp))
        reg(bl, (sgn * 0.32, 0, 0))
    drv = mk('Drive', bm_box(0.16, 0.24, 0.22, 0.02), M['graphite'], coll, root, (L / 2 + 0.27, 0, Hp - 0.21))
    reg(drv, (0.6, 0, 0))
    dl = mk('DriveLed', bm_box(0.004, 0.16, 0.012, 0), M['led'], coll, root, (L / 2 + 0.352, 0, Hp - 0.16))
    reg(dl, (0.6, 0, 0))
    # skid rails with plug connectors
    for sgn in (-1, 1):
        rl = mk(f'Rail{sgn}', bm_box(L + 0.42, 0.10, 0.07, 0.012), M['white'], coll, root, (0, sgn * 0.30, 0.035))
        reg(rl, (0, 0, 0))
        gl = mk(f'RailLed{sgn}', bm_box(L + 0.3, 0.006, 0.008, 0), M['ledsky'], coll, root, (0, sgn * 0.353, 0.045))
        reg(gl, (0, 0, 0))
        for e in (-1, 1):
            pl = mk(f'Plug{sgn}{e}', bm_box(0.05, 0.08, 0.05, 0.008), M['chrome'], coll, root,
                    (e * (L / 2 + 0.235), sgn * 0.30, 0.04))
            reg(pl, (e * 0.62, 0, 0))
    for e in (-1, 1):
        cm = mk(f'Cross{e}', bm_box(0.08, 0.62, 0.05, 0.01), M['white'], coll, root, (e * (L / 2 + 0.12), 0, 0.025))
        reg(cm, (e * 0.32, 0, 0))
    if with_core:
        build_core(M, coll, root, P, reg)
    return P


def build_core(M, coll, root, P, reg):
    """Heliova Core: AIoT + storage hub docked at the row end."""
    L, Hp = D['L'], D['Hp']
    cx = -(L / 2 + 0.12) - 0.62
    body = mk('CoreBody', bm_box(0.62, 0.86, 0.92, 0.07), M['white'], coll, root, (cx, 0, 0.46))
    reg(body, (-0.55, 0, 0.0))
    face = mk('CoreFace', bm_box(0.5, 0.012, 0.62, 0.02), M['navy'], coll, root, (cx, -0.436, 0.5))
    reg(face, (-0.55, -0.35, 0.0))
    strip = mk('CoreStrip', bm_box(0.5, 0.006, 0.012, 0), M['led'], coll, root, (cx, -0.444, 0.84))
    reg(strip, (-0.55, -0.35, 0.0))
    disp = mk('CoreDisp', bm_box(0.3, 0.004, 0.14, 0.01), M['ledsky'], coll, root, (cx, -0.444, 0.62))
    reg(disp, (-0.55, -0.35, 0.0))
    lg = text3d('CoreLogo', 'HELIOVA', 0.05, M['white'], coll, root, (cx, -0.444, 0.36), (math.radians(90), 0, 0))
    reg(lg, (-0.55, -0.35, 0.0))
    lid = mk('CoreLid', bm_box(0.66, 0.9, 0.05, 0.02), M['white'], coll, root, (cx, 0, 0.945))
    reg(lid, (-0.55, 0, 0.55))
    dome = mk('CoreDome', bm_sphere(0.07, half=True), M['lens'], coll, root, (cx + 0.1, 0.18, 0.97))
    reg(dome, (-0.55, 0, 0.75))
    ring = mk('CoreDomeLed', bm_torus(0.076, 0.004), M['led'], coll, root, (cx + 0.1, 0.18, 0.972))
    reg(ring, (-0.55, 0, 0.75))
    ant = rod('CoreAnt', (cx - 0.16, -0.25, 0.97), (cx - 0.16, -0.25, 1.32), 0.007, M['white'], coll, root)
    reg(ant, (-0.55, 0, 0.75))
    tip = mk('CoreAntTip', bm_sphere(0.014), M['led'], coll, root, (cx - 0.16, -0.25, 1.33))
    reg(tip, (-0.55, 0, 0.75))
    # internals (revealed in exploded view)
    tank = mk('CorePCM', bm_cyl(0.17, 0.42, 48, bevel=0.03), M['white'], coll, root, (cx, 0.17, 0.52))
    reg(tank, (-0.55, 0.35, 0.55 * 0.0 + 0.30))
    band = mk('CorePCMBand', bm_cyl(0.172, 0.03, 48), M['blue'], coll, root, (cx, 0.17, 0.52))
    reg(band, (-0.55, 0.35, 0.30))
    bat = mk('CoreBattery', bm_box(0.36, 0.26, 0.24, 0.02), M['graphite'], coll, root, (cx, -0.16, 0.25))
    reg(bat, (-0.55, -0.15, 0.22))
    for i in range(4):
        c = mk(f'CoreCell{i}', bm_cyl(0.022, 0.012, 32), M['ledsky'], coll, root, (cx - 0.12 + i * 0.08, -0.16, 0.375))
        reg(c, (-0.55, -0.15, 0.22))
    brd = mk('CoreBoard', bm_box(0.3, 0.012, 0.22, 0.004), M['pcb'], coll, root, (cx, -0.33, 0.62))
    reg(brd, (-0.55, -0.6, 0.35))
    chip = mk('CoreChip', bm_box(0.07, 0.012, 0.07, 0.003), M['graphite'], coll, root, (cx, -0.342, 0.62))
    reg(chip, (-0.55, -0.6, 0.35))


def set_track(P, deg):
    P['rot'].rotation_euler = (math.radians(deg), 0, 0)


def set_explode(P, e):
    e = smooth(e)
    for n, off in P['ex'].items():
        ob = bpy.data.objects[n]
        b = ob['base']
        ob.location = (b[0] + off[0] * e, b[1] + off[1] * e, b[2] + off[2] * e)


# ---------------------------------------------------------------- rays to the focal line
def build_rays(M, coll, P):
    rays = []
    rng = random.Random(4)
    for i in range(26):
        x = -D['L'] / 2 + 0.15 + (D['L'] - 0.3) * rng.random()
        y = (rng.random() * 2 - 1) * (D['W'] / 2 - 0.05)
        if abs(y) < 0.05:
            y = 0.2
        p = Vector((x, y, pz(y) + 0.003))
        a = rod(f'RayIn{i}', p + Vector((0, 0, 2.2)), p, 0.0026, M['ray'], coll, P['rot'])
        b = rod(f'RayOut{i}', p, Vector((x + (rng.random() - .5) * 0.1, 0, 0)), 0.0026, M['ray'], coll, P['rot'])
        for r_ in (a, b):
            r_.visible_shadow = False
            r_.visible_glossy = False
            r_.hide_render = True
            r_.color = (0, 0, 0, 1)
        rays.append((a, b))
    P['rays'] = rays


def set_rays(P, vin, vout):
    for a, b in P.get('rays', []):
        a.color = (vin, 0, 0, 1); a.hide_render = vin < 0.003
        b.color = (vout, 0, 0, 1); b.hide_render = vout < 0.003


def set_heat(P, v):
    P['heat'].hide_render = v < 0.01
    bpy.data.materials['theat'].node_tree.nodes['Emission'].inputs['Strength'].default_value = 0.3 * v


# ---------------------------------------------------------------- environment
def sky_env(sun_el=38.0, sun_az=200.0, strength=0.16, ground=True, haze=1.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('Sky')
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mp = nt.nodes.new('ShaderNodeMapRange')
    mp.inputs['From Min'].default_value = -0.05
    mp.inputs['From Max'].default_value = 0.85
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    warm = sun_el < 12
    cr.elements[0].position = 0.0
    cr.elements[0].color = (1.0, 0.80, 0.60, 1) if warm else (0.80, 0.87, 0.96, 1)
    cr.elements[1].position = 1.0
    cr.elements[1].color = (0.10, 0.24, 0.62, 1) if warm else (0.07, 0.25, 0.80, 1)
    e2 = cr.elements.new(0.22)
    e2.color = (0.62, 0.70, 0.86, 1) if warm else (0.42, 0.62, 0.95, 1)
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength * 10.0
    o = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], mp.inputs['Value'])
    nt.links.new(mp.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
    amb = nt.nodes.new('ShaderNodeBackground')
    amb.inputs['Color'].default_value = (0.86, 0.88, 0.92, 1)
    amb.inputs['Strength'].default_value = strength * 4.2
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(lp.outputs['Is Glossy Ray'], mx.inputs[1])
    nt.links.new(mx.outputs[0], mix.inputs[0])
    nt.links.new(amb.outputs[0], mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs[0])
    sk = None
    # sun lamp aligned with the sky sun
    S = bpy.data.lights.new('Sun', 'SUN')
    S.energy = 4.6
    S.angle = math.radians(0.6)
    S.color = (1.0, 0.95, 0.88) if sun_el > 20 else (1.0, 0.78, 0.55)
    so = bpy.data.objects.new('Sun', S)
    sc.collection.objects.link(so)
    dsun = set_sun(so, sk, sun_el, sun_az)
    disc = mk('SunDisc', bm_sphere(2.6, segs=24), emat('sundisc', (1.0, 0.86, 0.62, 1), 60.0), sc.collection, None, tuple(dsun * 250))
    disc.visible_shadow = False
    disc.visible_diffuse = False
    if ground:
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=400)
        m = bpy.data.materials.new('ground')
        try:
            m.use_nodes = True
        except Exception:
            pass
        t = m.node_tree
        pb = t.nodes['Principled BSDF']
        setin(pb, 'Base Color', (0.56, 0.57, 0.58, 1))
        setin(pb, 'Roughness', 0.8)
        nz = t.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 3.0
        nz.inputs['Detail'].default_value = 8.0
        bp = t.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.08
        ramp = t.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (0.66, 0.63, 0.59, 1)
        ramp.color_ramp.elements[1].color = (0.76, 0.73, 0.69, 1)
        t.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        t.links.new(bp.outputs['Normal'], pb.inputs['Normal'])
        t.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
        t.links.new(ramp.outputs['Color'], pb.inputs['Base Color'])
        geo = t.nodes.new('ShaderNodeNewGeometry')
        vl = t.nodes.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'
        mr = t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'
        mr.inputs['From Min'].default_value = 45.0
        mr.inputs['From Max'].default_value = 190.0
        em = t.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = cr.elements[0].color
        em.inputs['Strength'].default_value = strength * 10.0
        mx2 = t.nodes.new('ShaderNodeMixShader')
        out = t.nodes['Material Output']
        t.links.new(geo.outputs['Position'], vl.inputs[0])
        t.links.new(vl.outputs['Value'], mr.inputs['Value'])
        t.links.new(mr.outputs['Result'], mx2.inputs[0])
        t.links.new(pb.outputs[0], mx2.inputs[1])
        t.links.new(em.outputs[0], mx2.inputs[2])
        t.links.new(mx2.outputs[0], out.inputs[0])
        gr = mk('Ground', bm, m, sc.collection)
    return so, sk


def set_sun(so, sk, el, az):
    a, e = math.radians(az), math.radians(el)
    if bpy.data.objects.get('SunDisc'):
        dd = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
        bpy.data.objects['SunDisc'].location = dd * 250
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))  # direction TO the sun
    so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if sk is not None:
        try:
            sk.sun_elevation = e
            sk.sun_rotation = math.radians(az)
        except Exception:
            pass
    return d


def track_to_sun(d):
    """Trough angle (deg) about X so the aperture faces the sun direction d (projected on YZ)."""
    return math.degrees(math.atan2(-d.y, d.z))


def render_setup(w, h, spp, transparent=False, look='AgX - Medium High Contrast'):
    H.render_setup(w, h, spp, transparent)
    sc = bpy.context.scene
    sc.cycles.max_bounces = 10
    sc.cycles.transmission_bounces = 8
    sc.cycles.glossy_bounces = 6
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = look
    except Exception:
        try:
            sc.view_settings.look = 'Medium High Contrast'
        except Exception:
            pass
    sc.view_settings.exposure = -0.7


# ---------------------------------------------------------------- scene assembly
class Ctx:
    pass


def make_row(C, n, y=0.0, core=True, start=0):
    """n modules end-to-end along +X starting at x0; first has a Core unit."""
    objs = []
    for i in range(n):
        x = start + i * D['pitch']
        if i == 0 and y == 0.0 and start == 0 and C.P is not None:
            continue
        e = bpy.data.objects.new(f'I_{y:.1f}_{i}', None)
        e.instance_type = 'COLLECTION'
        e.instance_collection = C.Pcoll_nocore if (i > 0 or not core) else C.Pcoll
        e.location = (x, y, 0)
        bpy.context.scene.collection.objects.link(e)
        objs.append(e)
    return objs


def setup(kind='single', sun=(38, 200), haze=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C = Ctx()
    C.M = materials()
    C.sun, C.sky = sky_env(sun[0], sun[1], haze=haze)
    C.sun_dir = set_sun(C.sun, C.sky, sun[0], sun[1])
    coll = bpy.data.collections.new('Module')
    bpy.context.scene.collection.children.link(coll)
    C.P = build_module(C.M, coll, with_core=True)
    build_rays(C.M, coll, C.P)
    C.Pcoll = coll
    C.Pcoll_nocore = None
    C.inst = []
    if kind in ('row', 'rownc', 'field', 'plug'):
        # second (hidden) module without core for instancing
        c2 = bpy.data.collections.new('ModuleNC')
        bpy.context.scene.collection.children.link(c2)
        C.P2 = build_module(C.M, c2, with_core=False)
        C.P2['root'].location = (0, 0, -500)  # source copy out of view
        c2.instance_offset = (0, 0, -500)
        C.Pcoll_nocore = c2
    C.cam = H.camera(40)
    return C


def track_all(C, deg):
    set_track(C.P, deg)
    if getattr(C, 'P2', None):
        set_track(C.P2, deg)


def village(C, seed=7):
    """Minimal white village blocks behind the field for scale."""
    rng = random.Random(seed)
    wm = pmat('house', (0.82, 0.83, 0.85, 1), 0.6)
    rm = pmat('roof', lin('5C7FB8'), 0.5)
    for i in range(14):
        x = rng.uniform(-10, 34)
        y = rng.uniform(34, 62)
        sx, sy, sz = rng.uniform(2.6, 4), rng.uniform(3.2, 5), rng.uniform(2.2, 2.8)
        b = mk(f'House{i}', bm_box(sx, sy, sz, 0.05), wm, bpy.context.scene.collection, None, (x, y, sz / 2),
               (0, 0, rng.uniform(-0.2, 0.2)))
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in ((-sx / 2 - .2, -sy / 2 - .2, 0), (sx / 2 + .2, -sy / 2 - .2, 0), (sx / 2 + .2, sy / 2 + .2, 0),
                                        (-sx / 2 - .2, sy / 2 + .2, 0), (0, -sy / 2 - .2, sz * 0.45), (0, sy / 2 + .2, sz * 0.45))]
        for fc in ((v[0], v[1], v[4]), (v[3], v[5], v[2]), (v[0], v[4], v[5], v[3]), (v[1], v[2], v[5], v[4])):
            bm.faces.new(fc)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mk(f'Roof{i}', bm, rm, bpy.context.scene.collection, b, (0, 0, sz / 2))


# ---------------------------------------------------------------- logo (intro / outro)
def logo_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C = Ctx()
    C.M = materials()
    H.env(floor=True)  # white studio from v1
    bpy.data.objects['Floor'].hide_render = True
    coll = bpy.context.scene.collection
    root = empty('LogoRoot', coll, None, (0, 0, 0))
    # blue gradient glossy hex
    m = bpy.data.materials.new('logoBlue')
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    pb = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('0E35B0')
    ramp.color_ramp.elements[1].color = lin('2F7BFF')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], pb.inputs['Base Color'])
    setin(pb, 'Roughness', 0.38)
    setin(pb, 'Coat Weight', 0.35)
    setin(pb, 'Specular IOR Level', 0.35)
    setin(pb, 'Coat Roughness', 0.03)
    hexo = mk('LogoHex', H.bm_hex(0.62, 0.20, 0.07), m, coll, root, (0, 0, 0), (math.radians(90), math.radians(30), 0))
    hexo.rotation_mode = 'XYZ'
    # white parabola (raised tube) on the front face (y = -0.10)
    pm = pmat('logoWhite', (0.9, 0.92, 0.95, 1), 0.2, coat=0.5)
    pts = []
    for i in range(41):
        u = -1 + 2 * i / 40
        pts.append(Vector((u * 0.334, -0.115, 0.016 - 0.262 * (1 - u * u))))
    # quadratic-like arc: build tube along pts
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(pts):
        tdir = (pts[min(i + 1, 40)] - pts[max(i - 1, 0)]).normalized()
        n1 = tdir.cross(Vector((0, 1, 0))).normalized()
        n2 = tdir.cross(n1).normalized()
        rings.append([bm.verts.new(p + (n1 * math.cos(a) + n2 * math.sin(a)) * 0.026) for a in
                      [2 * math.pi * k / 16 for k in range(16)]])
    for i in range(40):
        for k in range(16):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % 16], rings[i + 1][(k + 1) % 16], rings[i + 1][k]))
    for fc in bm.faces:
        fc.smooth = True
    arc = mk('LogoArc', bm, pm, coll, root)
    for sgn in (-1, 1):
        caps = mk(f'LogoCap{sgn}', bm_sphere(0.026), pm, coll, root, (sgn * 0.334, -0.115, 0.016))
    focus = mk('LogoFocus', bm_sphere(0.10), emat('logoSun', lin('FF9A1F'), 1.0), coll, root, (0, -0.13, 0.19))
    pl = bpy.data.lights.new('LogoGlow', 'POINT')
    pl.color = (1.0, 0.62, 0.25)
    pl.shadow_soft_size = 0.05
    plo = bpy.data.objects.new('LogoGlow', pl)
    coll.objects.link(plo)
    plo.location = (0, -0.3, 0.19)
    rays = []
    for i, sx in enumerate((-0.25, -0.12, 0.12, 0.25)):
        hit = Vector((sx, -0.115, 0.016 - 0.262 * (1 - (sx / 0.334) ** 2)))
        a = rod(f'LRayIn{i}', hit + Vector((0, 0, 0.75)), hit, 0.006, C.M['ray'], coll, root)
        b = rod(f'LRayOut{i}', hit, Vector((0, -0.13, 0.19)), 0.006, C.M['ray'], coll, root)
        for r_ in (a, b):
            r_.visible_shadow = False
            r_.color = (0, 0, 0, 1)
        rays.append((a, b, hit))
    # moving specular sweep light
    sw = bpy.data.lights.new('Sweep', 'AREA')
    sw.energy = 140
    sw.size = 0.6
    swo = bpy.data.objects.new('Sweep', sw)
    coll.objects.link(swo)
    C.sweep = swo
    C.focus, C.glow, C.rays, C.root, C.hex = focus, pl, rays, root, hexo
    C.cam = H.camera(60)
    return C


def logo_anim(C, t, outro=False):
    hot = bpy.data.materials['logoSun'].node_tree.nodes['Emission'].inputs['Strength']
    if not outro:
        spin = 1 - smooth(t / 0.55)
        C.root.rotation_euler = (0, 0, math.radians(-38 * spin))
        C.root.location = (0, 0, -0.12 * spin)
        r = smooth((t - 0.25) / 0.25)
        o = smooth((t - 0.42) / 0.22)
        ig = smooth((t - 0.58) / 0.18)
        aim(C.cam, vlerp((0.35, -2.2, 0.2), (0.0, -4.6, -0.05), ease(t)), vlerp((0, 0, 0.05), (0, 0, -0.38), ease(t)), lens=45, fstop=2.8,
            focus=lerp(2.2, 4.6, ease(t)))
    else:
        C.root.rotation_euler = (0, 0, math.radians(lerp(10, -6, ease(t))))
        r, o, ig = 1.0, 1.0, 1.0
        aim(C.cam, vlerp((0.0, -5.2, -0.05), (0.0, -4.6, -0.05), ease(t)), (0, 0, -0.38), lens=45, fstop=4.0)
    for a, b, hit in C.rays:
        a.color = (0.9 * r * (1 - 0.6 * ig), 0, 0, 1); a.hide_render = r < 0.01
        b.color = (0.9 * o * (1 - 0.5 * ig), 0, 0, 1); b.hide_render = o < 0.01
    hot.default_value = lerp(1.0, 1.6, ig)
    C.glow.energy = 25 * ig
    C.sweep.location = (lerp(-1.6, 1.6, smooth(t / 0.7)), -1.4, 0.9)
    C.sweep.rotation_euler = (Vector((0, 0, 0)) - C.sweep.location).to_track_quat('-Z', 'Y').to_euler()


# ---------------------------------------------------------------- shots
SHOTS = {}


def shot(name, frames, kind='single', sun=(38, 200), haze=1.0):
    def deco(fn):
        SHOTS[name] = dict(fn=fn, frames=frames, kind=kind, sun=sun, haze=haze)
        return fn
    return deco


@shot('concept_hero', 1, 'single', sun=(58, 195))
def s_concept(C, t):
    track_all(C, track_to_sun(C.sun_dir))
    aim(C.cam, (2.9, -4.8, 1.25), (0.0, 0, 0.95), lens=40, fstop=5.6)


@shot('hero', 96, 'single', sun=(14, 235), haze=1.4)
def s_hero(C, t):
    track_all(C, track_to_sun(C.sun_dir))
    u = ease(t)
    aim(C.cam, vlerp((3.6, -5.6, 0.75), (2.7, -4.6, 0.95), u), (0.1, 0, 1.0), lens=42, fstop=4.0)


@shot('dawn', 108, 'row', sun=(5, 58), haze=2.0)
def s_dawn(C, t):
    # troughs wake from stow (face up) and turn to the rising sun
    target = track_to_sun(C.sun_dir)
    track_all(C, lerp(0, target, smooth((t - 0.15) / 0.7)))
    u = ease(t)
    aim(C.cam, vlerp((-5.0, -8.0, 2.7), (-3.4, -7.0, 2.25), u), (8.0, 3.0, 1.45), lens=35, fstop=8)


@shot('glide', 108, 'row', sun=(40, 200))
def s_glide(C, t):
    track_all(C, track_to_sun(C.sun_dir))
    bpy.context.view_layer.update()
    mw = C.P['rot'].matrix_world
    u = ease(t)
    p = mw @ Vector((lerp(-1.0, 1.3, u), -0.95, 0.12))
    tg = mw @ Vector((lerp(-0.2, 2.2, u), -0.05, -0.12))
    aim(C.cam, p, tg, lens=32, fstop=2.2, focus=(tg - p).length * 0.9)


@shot('tube', 96, 'single', sun=(40, 200))
def s_tube(C, t):
    track_all(C, track_to_sun(C.sun_dir))
    set_rays(C.P, 0.9 * smooth(t / 0.35), 0.9 * smooth((t - 0.25) / 0.35))
    set_heat(C.P, smooth((t - 0.55) / 0.4))
    bpy.context.view_layer.update()
    mw = C.P['rot'].matrix_world
    u = ease(t)
    p = mw @ Vector((lerp(0.85, 0.45, u), -0.62, lerp(0.22, 0.12, u)))
    tg = Vector((0.0, 0, D['Hp']))
    aim(C.cam, p, tg, lens=50, fstop=2.0)


@shot('track', 96, 'rownc', sun=(38, 200))
def s_track(C, t):
    # end-on view along the row: parabola profile, synchronized tracking
    track_all(C, lerp(-55, 35, smooth(t)))
    set_sun(C.sun, C.sky, 38, 200)
    u = ease(t)
    aim(C.cam, vlerp((-9.5, -0.45, 1.02), (-8.8, -0.3, 1.08), u), (6.0, 0.0, 1.18), lens=lerp(85, 80, u), fstop=11)


@shot('explode', 120, 'single', sun=(42, 210))
def s_explode(C, t):
    track_all(C, -20)
    set_explode(C.P, smooth(min(1, t * 1.15)))
    u = ease(t)
    ang = math.radians(lerp(-58, -72, u))
    r = lerp(6.2, 6.9, u)
    aim(C.cam, (-0.45 + r * math.cos(ang), r * math.sin(ang), lerp(2.2, 2.6, u)), (-0.45, 0, lerp(0.95, 1.25, u)),
        lens=lerp(40, 37, u), fstop=11)


@shot('plug', 120, 'plug', sun=(36, 215))
def s_plug(C, t):
    track_all(C, track_to_sun(C.sun_dir))
    for i, e in enumerate(C.inst):
        x0 = (i + 1) * D['pitch']
        v = smooth((t - 0.1 - i * 0.22) / 0.26)
        e.location = (x0 + (1 - v) * 3.2, 0, 0)
        e.hide_render = v <= 0
    flash = sum(math.exp(-((t - (0.36 + i * 0.22)) / 0.035) ** 2) for i in range(len(C.inst)))
    bpy.data.materials['led'].node_tree.nodes['Emission'].inputs['Strength'].default_value = 2.2 + 14 * flash
    # follow each coupler joint as it locks: low 3/4 view, shallow focus on the joint
    jx = D['L'] / 2 + 0.25
    joints = [jx + i * D['pitch'] for i in range(len(C.inst))]
    k = smooth((t - 0.30) / 0.55)
    tx = lerp(joints[0], joints[-1], k)
    tg = Vector((tx, 0.0, 1.15))
    pos = tg + Vector((lerp(-1.9, -1.5, ease(t)), -3.3, 0.45))
    aim(C.cam, pos, tg, lens=35, fstop=4.0, focus=(tg - pos).length)


@shot('field', 144, 'field', sun=(30, 225), haze=1.3)
def s_field(C, t):
    track_all(C, track_to_sun(C.sun_dir))
    u = ease(t)
    aim(C.cam, vlerp((-7, -9, 2.0), (-10, -16, 13.0), u), vlerp((6, 3, 1.0), (9, 7, 0.0), u), lens=lerp(32, 30, u), fstop=16)


@shot('loop', 120, 'single', sun=(38, 205))
def s_loop(C, t):
    a = 2 * math.pi * t
    track_all(C, track_to_sun(C.sun_dir) + 4 * math.sin(a))
    ang = math.radians(-70 + 360 * t)
    aim(C.cam, (-0.35 + 6.0 * math.cos(ang), 6.0 * math.sin(ang), 1.55), (-0.35, 0, 0.85), lens=40, fstop=8)


@shot('portrait', 1, 'single', sun=(30, 205))
def s_portrait(C, t):
    track_all(C, track_to_sun(C.sun_dir))
    set_rays(C.P, 0.6, 0.8)
    aim(C.cam, (2.6, -4.4, 0.55), (-0.2, 0, 1.05), lens=38, fstop=5.6)


@shot('cutout', 1, 'single', sun=(38, 205))
def s_cutout(C, t):
    track_all(C, 24)
    aim(C.cam, (3.4, -5.8, 2.1), (-0.35, 0, 0.75), lens=45)


@shot('cutex', 1, 'single', sun=(38, 205))
def s_cutex(C, t):
    track_all(C, 22)
    set_explode(C.P, 1.0)
    aim(C.cam, (3.6, -7.0, 3.0), (-0.4, 0, 1.4), lens=40)


LOGO_SHOTS = {'logo_in': 120, 'logo_out': 132}


def build_kind(C, kind):
    if kind == 'rownc':
        for k in range(0, 3):
            C.inst += make_row(C, 7, y=k * D['row'], core=False)
        for ob in C.P['coll'].objects:
            if ob.name.startswith('Core'):
                ob.hide_render = True
    elif kind == 'row':
        C.inst = make_row(C, 6)
        for k in (1, 2):
            C.inst += make_row(C, 6, y=k * D['row'], core=True)
    elif kind == 'plug':
        C.inst = make_row(C, 4)
    elif kind == 'field':
        for k in range(-1, 5):
            C.inst += make_row(C, 8, y=k * D['row'], core=True)
        village(C)


def label_points(C):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    pts = {}
    for key, name, off in [('receiver', 'Envelope', (0.5, 0, 0)), ('mirror', 'Panel5', None), ('rib', 'Rib2', None),
                           ('drive', 'Drive', None), ('post', 'Post1', None), ('coupler', 'Coupler1', None),
                           ('core', 'CoreLid', None), ('dome', 'CoreDome', None), ('pcm', 'CorePCM', None),
                           ('battery', 'CoreBattery', None), ('board', 'CoreBoard', None), ('rail', 'Rail-1', None)]:
        ob = bpy.data.objects[name]
        if ob.type == 'MESH':
            vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
            p = sum(vs, Vector()) / len(vs)
        else:
            p = ob.matrix_world.translation
        v = world_to_camera_view(sc, sc.camera, p)
        pts[key] = [round(v.x, 4), round(1 - v.y, 4)]
    return pts


def run(name, w, h, spp, t=None, transparent=False, tag=None):
    if name in LOGO_SHOTS:
        C = logo_scene()
        frames = LOGO_SHOTS[name]
        H.render_setup(w, h, spp, transparent)
        fn = lambda C, t: logo_anim(C, t, outro=(name == 'logo_out'))
    else:
        S = SHOTS[name]
        C = setup(S['kind'], S['sun'], S['haze'])
        build_kind(C, S['kind'])
        frames = S['frames']
        fn = S['fn']
        render_setup(w, h, spp, transparent)
        if transparent:
            bpy.data.objects['Ground'].hide_render = True
    sc = bpy.context.scene
    if t is not None:  # single still
        fn(C, t)
        sc.render.filepath = os.path.join(OUT, f'{tag or name}.png')
        bpy.ops.render.render(write_still=True)
        if name in ('explode', 'cutex'):
            with open(os.path.join(OUT, f'{tag or name}_labels.json'), 'w') as fh:
                json.dump(label_points(C), fh, indent=1)
        return
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for fi in range(frames):
        path = os.path.join(d, f'f_{fi:04d}.png')
        if os.path.exists(path) and os.path.getsize(path) > 1000:
            continue
        tt = fi / frames if name == 'loop' else fi / max(1, frames - 1)
        fn(C, tt)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f'[{name}] {fi + 1}/{frames}', flush=True)


def export_glb():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = materials()
    coll = bpy.data.collections.new('Module')
    bpy.context.scene.collection.children.link(coll)
    P = build_module(M, coll)
    set_track(P, -25)
    for ob in list(bpy.data.objects):
        if ob.type in ('FONT', 'LIGHT') or ob.name.startswith(('HeatCore',)):
            bpy.data.objects.remove(ob)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'heliova_trough.glb'), export_format='GLB',
                              export_apply=True, export_yup=True)


if __name__ == '__main__':
    if CMD == 'concept':
        for nm, t in [('concept_hero', 0), ('track', 0.5), ('explode', 1.0), ('field', 0.0), ('tube', 0.95), ('logo_in', 0.9)]:
            run(nm, 960, 540, 32, t=t, tag=f'c_{nm}')
    elif CMD == 'still':
        nm = REST[0]
        w, h, spp = int(REST[1]), int(REST[2]), int(REST[3])
        t = float(REST[4]) if len(REST) > 4 else 0.5
        tr = len(REST) > 5 and REST[5] == 'alpha'
        tag = REST[6] if len(REST) > 6 else None
        run(nm, w, h, spp, t, tr, tag)
    elif CMD == 'shot':
        nm = REST[0]
        w = int(REST[1]) if len(REST) > 1 else 1600
        h = int(REST[2]) if len(REST) > 2 else 900
        spp = int(REST[3]) if len(REST) > 3 else 40
        run(nm, w, h, spp)
    elif CMD == 'glb':
        export_glb()
