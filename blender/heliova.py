"""Heliova Pod — parametric model + cinematic shots (Blender 5.x CLI).

blender -b --factory-startup -P heliova.py -- <out_dir> concept
blender -b --factory-startup -P heliova.py -- <out_dir> still <name> [W H SPP]
blender -b --factory-startup -P heliova.py -- <out_dir> shot <name> [W H SPP]   (frames, auto-resume)
blender -b --factory-startup -P heliova.py -- <out_dir> glb
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGV[0]) if ARGV else os.getcwd()
CMD = ARGV[1] if len(ARGV) > 1 else 'concept'
REST = ARGV[2:]
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- dimensions (m)
DIM = dict(
    hex_r=0.80,          # plinth circumradius
    tray_h=0.12, cover_h=0.06,
    col_r=0.065, col_top=0.86,
    el_h=0.16,           # elevation axle above azimuth pivot
    dish_R=0.60, dish_f=0.45, hub=0.10,
    rings=[0.075, 0.23, 0.42, 0.60], segs=[8, 16, 24], gap=0.007,
)
FPS = 24


# ---------------------------------------------------------------- colour helpers
def lin(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)

BLUE, DEEP, SKY, SUNC = lin('2F7BFF'), lin('1646D6'), lin('8CC6FF'), lin('FFA62B')
BG = (0.97, 1.0, 1.06, 1)          # camera-visible background (linear) ~ #EEF2F8 after exposure


def setin(node, name, val):
    if name in node.inputs:
        node.inputs[name].default_value = val


def pmat(name, color, rough=0.35, metal=0.0, coat=0.0, emit=None, es=0.0, spec=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get('Principled BSDF')
    setin(b, 'Base Color', color)
    setin(b, 'Roughness', rough)
    setin(b, 'Metallic', metal)
    setin(b, 'Coat Weight', coat)
    setin(b, 'Coat Roughness', 0.08)
    setin(b, 'Specular IOR Level', spec)
    if emit:
        setin(b, 'Emission Color', emit)
        setin(b, 'Emission Strength', es)
    return m


def emat(name, color, strength):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = color
    e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def flow_mat():
    """Emission driven by object colour -> per-object animated glow."""
    m = bpy.data.materials.get('flow')
    if m:
        return m
    m = bpy.data.materials.new('flow')
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Strength'].default_value = 14
    tr = nt.nodes.new('ShaderNodeBsdfPrincipled')
    setin(tr, 'Base Color', (0.92, 0.95, 1, 1))
    setin(tr, 'Roughness', 0.2)
    add = nt.nodes.new('ShaderNodeAddShader')
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(oi.outputs['Color'], e.inputs['Color'])
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(e.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], o.inputs[0])
    return m


def beam_mat():
    m = bpy.data.materials.get('beam')
    if m:
        return m
    m = bpy.data.materials.new('beam')
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    oi = nt.nodes.new('ShaderNodeObjectInfo')          # alpha.x of obj.color = intensity
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    mul2 = nt.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1.0, 0.86, 0.62, 1)
    em.inputs['Strength'].default_value = 3.0
    tp = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(oi.outputs['Color'], sep.inputs[0])
    nt.links.new(lw.outputs['Facing'], mul.inputs[0])
    nt.links.new(sep.outputs[0], mul.inputs[1])
    mul.inputs[1].default_value = 0.2
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    mul2.inputs[1].default_value = 0.45
    nt.links.new(mul2.outputs[0], mix.inputs[0])
    nt.links.new(tp.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs[0])
    try:
        m.blend_method = 'BLEND'
    except Exception:
        pass
    return m


def ray_mat():
    m = bpy.data.materials.get('ray')
    if m:
        return m
    m = bpy.data.materials.new('ray')
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1.0, 0.42, 0.06, 1)
    em.inputs['Strength'].default_value = 1.35
    tp = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(oi.outputs['Color'], sep.inputs[0])
    nt.links.new(sep.outputs[0], mix.inputs[0])
    nt.links.new(tp.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs[0])
    return m


def materials():
    return dict(
        white=pmat('white', (0.78, 0.80, 0.84, 1), 0.3, coat=0.6),
        matte=pmat('matte', (0.80, 0.83, 0.88, 1), 0.55),
        mirror=pmat('mirror', (0.93, 0.95, 0.99, 1), 0.025, metal=1.0),
        chrome=pmat('chrome', (0.85, 0.87, 0.9, 1), 0.12, metal=1.0),
        graphite=pmat('graphite', (0.045, 0.055, 0.08, 1), 0.35, coat=0.4),
        navy=pmat('navy', lin('16233F'), 0.3, coat=0.5),
        lens=pmat('lens', (0.01, 0.012, 0.02, 1), 0.04, coat=1.0),
        blue=pmat('blue', BLUE, 0.3, emit=BLUE, es=0.6),
        led=emat('led', BLUE, 2.2),
        ledsky=emat('ledsky', SKY, 1.6),
        hot=emat('hot', (1.0, 0.82, 0.55, 1), 40.0),
        amber=pmat('amber', SUNC, 0.3, emit=SUNC, es=2.0),
        pcb=pmat('pcb', lin('0E2A5C'), 0.4, coat=0.3),
        flow=flow_mat(),
        beam=beam_mat(),
        ray=ray_mat(),
    )


# ---------------------------------------------------------------- mesh helpers
def finish_bm(bm, bevel=0.0, segs=4, sharp=35):
    if bevel > 0:
        edges = [e for e in bm.edges if e.calc_face_angle(0) > math.radians(30)]
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=segs, profile=0.5,
                            affect='EDGES', clamp_overlap=True)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(sharp)


def mk(name, bm, mat, coll, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    if parent:
        ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def bm_cyl(r, h, n=64, r2=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n,
                          radius1=r, radius2=r if r2 is None else r2, depth=h)
    finish_bm(bm, bevel)
    return bm


def bm_box(sx, sy, sz, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    finish_bm(bm, bevel)
    return bm


def bm_hex(r, h, bevel=0.0, open_top=False, wall=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6,
                          radius1=r, radius2=r, depth=h)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(0, 3, 'Z'))
    if open_top:
        top = [f for f in bm.faces if f.normal.z > 0.9]
        bmesh.ops.inset_region(bm, faces=top, thickness=wall, depth=0)
        top = [f for f in bm.faces if f.normal.z > 0.9 and f.calc_center_median().xy.length < 0.01]
        bmesh.ops.translate(bm, vec=(0, 0, -h + wall), verts=list({v for f in top for v in f.verts}))
    finish_bm(bm, bevel)
    return bm


def bm_hexring(ro, ri, h):
    bm = bmesh.new()
    vo, vi = [], []
    for k in range(6):
        a = math.radians(60 * k)
        for lst, r in ((vo, ro), (vi, ri)):
            lst.append((r * math.cos(a), r * math.sin(a)))
    tb = []
    for z in (-h / 2, h / 2):
        tb.append(([bm.verts.new((x, y, z)) for x, y in vo], [bm.verts.new((x, y, z)) for x, y in vi]))
    (ob, ib), (ot, it) = tb
    for k in range(6):
        n = (k + 1) % 6
        bm.faces.new((ot[k], ot[n], it[n], it[k]))
        bm.faces.new((ob[k], ib[k], ib[n], ob[n]))
        bm.faces.new((ob[k], ob[n], ot[n], ot[k]))
        bm.faces.new((ib[k], it[k], it[n], ib[n]))
    finish_bm(bm, 0)
    return bm


def bm_sphere(r, half=False, segs=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=r)
    if half:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
        bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary])
    for f in bm.faces:
        f.smooth = True
    return bm


def bm_torus(R, r, n=64, m=16):
    bm = bmesh.new()
    verts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        row = []
        for j in range(m):
            b = 2 * math.pi * j / m
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            row.append(bm.verts.new((x, y, r * math.sin(b))))
        verts.append(row)
    for i in range(n):
        for j in range(m):
            bm.faces.new((verts[i][j], verts[(i + 1) % n][j], verts[(i + 1) % n][(j + 1) % m], verts[i][(j + 1) % m]))
    for f in bm.faces:
        f.smooth = True
    return bm


def para_z(r):
    return DIM['hub'] + r * r / (4 * DIM['dish_f'])


def bm_petal(r0, r1, a0, a1, th=0.006, nr=4, na=5):
    bm = bmesh.new()
    g = DIM['gap'] / 2
    r0g, r1g = r0 + g, r1 - g
    grid = []
    for i in range(nr + 1):
        r = r0g + (r1g - r0g) * i / nr
        da = g / r
        row = []
        for j in range(na + 1):
            a = (a0 + da) + ((a1 - da) - (a0 + da)) * j / na
            row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), para_z(r))))
        grid.append(row)
    for i in range(nr):
        for j in range(na):
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    bm.normal_update()
    ret = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    vs = [e for e in ret['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, -th), verts=vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(40)
    return bm


def bm_shell(r0, r1, off, th, n=96, nr=14):
    bm = bmesh.new()
    rows = []
    for i in range(nr + 1):
        r = r0 + (r1 - r0) * i / nr
        rows.append([bm.verts.new((r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n),
                                   para_z(r) - off)) for j in range(n)])
    for i in range(nr):
        for j in range(n):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % n], rows[i + 1][(j + 1) % n], rows[i + 1][j]))
    bm.normal_update()
    ret = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    vs = [e for e in ret['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, -th), verts=vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(40)
    return bm


def rod(name, p0, p1, r, mat, coll, parent):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ob = mk(name, bm_cyl(r, d.length, 24), mat, coll, parent, (p0 + p1) / 2)
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return ob


def empty(name, coll, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.1
    coll.objects.link(e)
    e.parent = parent
    e.location = loc
    return e


def text_obj(name, body, size, mat, coll, parent, loc, rot, extrude=0.002):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.space_character = 1.25
    try:
        f = bpy.data.fonts.load('C:/Windows/Fonts/segoeuib.ttf')
        cu.font = f
    except Exception:
        pass
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob


# ---------------------------------------------------------------- the pod
def build_pod(M, coll_name='Pod'):
    coll = bpy.data.collections.new(coll_name)
    bpy.context.scene.collection.children.link(coll)
    P = {}
    R = DIM['hex_r']
    root = empty('PodRoot', coll)
    P['root'] = root
    EX = {}  # obj -> explode offset (local)

    def reg(ob, off):
        ob['base'] = list(ob.location)
        EX[ob.name] = off
        return ob

    # --- base tray (open top) + floor glow seam
    tray = mk('Tray', bm_hex(R, DIM['tray_h'], 0.018, open_top=True, wall=0.035), M['white'], coll, root,
              (0, 0, DIM['tray_h'] / 2))
    reg(tray, (0, 0, 0))
    seam = mk('Seam', bm_hexring(R * 1.002, R * 0.975, 0.006), M['led'], coll, root, (0, 0, DIM['tray_h'] + 0.012))
    reg(seam, (0, 0, 0))
    foot = mk('Foot', bm_hex(R * 0.9, 0.02, 0.006), M['graphite'], coll, root, (0, 0, 0.01))
    reg(foot, (0, 0, 0))
    tray.location.z += 0.012
    tray['base'] = list(tray.location)

    # connectors on six flat faces
    apo = R * math.cos(math.radians(30))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        c = Vector((math.cos(a), math.sin(a), 0))
        pad = mk(f'Conn{k}', bm_box(0.012, 0.20, 0.05, 0.004), M['chrome'], coll, root,
                 (c.x * (apo + 0.004), c.y * (apo + 0.004), 0.07), (0, 0, a))
        reg(pad, (0, 0, 0))
        led = mk(f'ConnLed{k}', bm_box(0.004, 0.12, 0.008, 0.0), M['led'], coll, root,
                 (c.x * (apo + 0.011), c.y * (apo + 0.011), 0.07), (0, 0, a))
        reg(led, (0, 0, 0))

    # internals
    tank = mk('PCMTank', bm_cyl(0.22, 0.09, 64, bevel=0.012), M['white'], coll, root, (0.12, 0.06, 0.08))
    reg(tank, (0, 0, 0.16))
    band = mk('PCMBand', bm_cyl(0.222, 0.018, 64), M['blue'], coll, root, (0.12, 0.06, 0.08))
    reg(band, (0, 0, 0.16))
    batt = mk('Battery', bm_box(0.30, 0.16, 0.07, 0.01), M['graphite'], coll, root, (-0.25, -0.18, 0.07))
    reg(batt, (0, 0, 0.16))
    for i in range(5):
        s = mk(f'Cell{i}', bm_cyl(0.022, 0.012, 32), M['ledsky'], coll, root,
               (-0.36 + i * 0.055, -0.18, 0.108))
        reg(s, (0, 0, 0.16))
    board = mk('EdgeAI', bm_box(0.22, 0.16, 0.012, 0.003), M['pcb'], coll, root, (-0.22, 0.24, 0.05))
    reg(board, (0, 0, 0.16))
    chip = mk('EdgeChip', bm_box(0.06, 0.06, 0.012, 0.003), M['graphite'], coll, root, (-0.22, 0.24, 0.062))
    reg(chip, (0, 0, 0.16))
    for i in range(3):
        c2 = mk(f'Chip{i}', bm_box(0.03, 0.02, 0.008, 0.002), M['chrome'], coll, root,
                (-0.30 + i * 0.05, 0.19, 0.06))
        reg(c2, (0, 0, 0.16))

    # cover
    cz = DIM['tray_h'] + 0.012 + DIM['cover_h'] / 2 + 0.004
    cover = mk('Cover', bm_hex(R * 0.995, DIM['cover_h'], 0.022), M['white'], coll, root, (0, 0, cz))
    reg(cover, (0, 0, 0.42))
    ctop = cz + DIM['cover_h'] / 2
    # inset ring decal on the cover
    ring = mk('CoverRing', bm_torus(0.34, 0.004), M['ledsky'], coll, root, (0, 0, ctop + 0.001))
    reg(ring, (0, 0, 0.42))
    logo = text_obj('Logo', 'HELIOVA', 0.032, M['navy'], coll, root,
                    (0, -apo * 0.995 - 0.0005, cz), (math.radians(90), 0, 0))
    reg(logo, (0, 0, 0.42))

    # AIoT node (sky camera + sensor dome)
    ax, ay = 0.48 * math.cos(math.radians(-55)), 0.48 * math.sin(math.radians(-55))
    nbase = mk('NodeBase', bm_cyl(0.065, 0.03, 48, bevel=0.008), M['white'], coll, root, (ax, ay, ctop + 0.015))
    reg(nbase, (0, 0, 0.50))
    dome = mk('NodeDome', bm_sphere(0.052, half=True), M['lens'], coll, root, (ax, ay, ctop + 0.03))
    reg(dome, (0, 0, 0.50))
    nled = mk('NodeLed', bm_torus(0.058, 0.0035), M['led'], coll, root, (ax, ay, ctop + 0.031))
    reg(nled, (0, 0, 0.50))
    ant = rod('Antenna', (ax + 0.04, ay + 0.04, ctop + 0.03), (ax + 0.04, ay + 0.04, ctop + 0.19), 0.006,
              M['white'], coll, root)
    reg(ant, (0, 0, 0.50))
    tip = mk('AntTip', bm_sphere(0.012), M['led'], coll, root, (ax + 0.04, ay + 0.04, ctop + 0.195))
    reg(tip, (0, 0, 0.50))

    # column
    ch = DIM['col_top'] - ctop
    col = mk('Column', bm_cyl(DIM['col_r'], ch, 64, bevel=0.01), M['white'], coll, root, (0, 0, ctop + ch / 2))
    reg(col, (0, 0, 0.55))
    colband = mk('ColBand', bm_cyl(DIM['col_r'] + 0.002, 0.012, 64), M['led'], coll, root,
                 (0, 0, ctop + ch * 0.25))
    reg(colband, (0, 0, 0.55))
    colfoot = mk('ColFoot', bm_cyl(0.12, 0.03, 64, r2=0.08, bevel=0.006), M['white'], coll, root,
                 (0, 0, ctop + 0.015))
    reg(colfoot, (0, 0, 0.55))

    # azimuth pivot
    az = empty('AzPivot', coll, root, (0, 0, DIM['col_top']))
    reg(az, (0, 0, 0.80))
    P['az'] = az
    tt = mk('Turntable', bm_cyl(0.13, 0.05, 64, bevel=0.012), M['white'], coll, az, (0, 0, 0.0))
    ttl = mk('TurnLed', bm_torus(0.131, 0.004), M['led'], coll, az, (0, 0, 0.0))
    for sx in (-1, 1):
        mk(f'Arm{sx}', bm_box(0.04, 0.10, DIM['el_h'] + 0.02, 0.012), M['white'], coll, az,
           (sx * 0.175, 0, (DIM['el_h']) / 2 + 0.01))
        mk(f'ArmCap{sx}', bm_cyl(0.05, 0.05, 48, bevel=0.01), M['chrome'], coll, az,
           (sx * 0.175, 0, DIM['el_h']), (0, math.radians(90), 0))
    mk('Yoke', bm_box(0.39, 0.10, 0.03, 0.01), M['white'], coll, az, (0, 0, 0.03))

    # elevation pivot + dish
    el = empty('ElPivot', coll, az, (0, 0, DIM['el_h']))
    P['el'] = el
    axle = mk('Axle', bm_cyl(0.022, 0.40, 32), M['chrome'], coll, el, (0, 0, 0), (0, math.radians(90), 0))
    reg(axle, (0, 0, -0.10))
    hub = mk('Hub', bm_cyl(0.11, DIM['hub'], 64, bevel=0.014), M['white'], coll, el, (0, 0, DIM['hub'] / 2))
    reg(hub, (0, 0, -0.10))
    shell = mk('Shell', bm_shell(0.06, DIM['dish_R'] + 0.012, 0.010, 0.014), M['white'], coll, el)
    reg(shell, (0, 0, 0.0))
    rim = mk('Rim', bm_torus(DIM['dish_R'] + 0.012, 0.009), M['white'], coll, el,
             (0, 0, para_z(DIM['dish_R'] + 0.012) - 0.012))
    reg(rim, (0, 0, 0.0))
    rimled = mk('RimLed', bm_torus(DIM['dish_R'] + 0.016, 0.003, 128, 8), M['led'], coll, el,
                (0, 0, para_z(DIM['dish_R']) - 0.026))
    reg(rimled, (0, 0, 0.0))
    rings, segs = DIM['rings'], DIM['segs']
    k = 0
    for i in range(3):
        for j in range(segs[i]):
            a0 = 2 * math.pi * j / segs[i] + (0.5 if i == 1 else 0) * 0
            a1 = 2 * math.pi * (j + 1) / segs[i]
            pt = mk(f'Petal{k:02d}', bm_petal(rings[i], rings[i + 1], a0, a1, nr=3 + i, na=4), M['mirror'], coll, el)
            am = (a0 + a1) / 2
            reg(pt, (math.cos(am) * 0.05 * (i + 1), math.sin(am) * 0.05 * (i + 1), 0.22 + 0.04 * i))
            k += 1
    # struts + receiver
    f = DIM['dish_f']
    rz = DIM['hub'] + f
    for s in range(3):
        a = math.radians(90 + 120 * s)
        p0 = (DIM['dish_R'] * math.cos(a), DIM['dish_R'] * math.sin(a), para_z(DIM['dish_R']) - 0.005)
        p1 = (0.05 * math.cos(a), 0.05 * math.sin(a), rz + 0.05)
        st = rod(f'Strut{s}', p0, p1, 0.007, M['white'], coll, el)
        reg(st, (0, 0, 0.42))
    rec = mk('Receiver', bm_cyl(0.075, 0.11, 64, bevel=0.014), M['white'], coll, el, (0, 0, rz + 0.055))
    reg(rec, (0, 0, 0.50))
    ap = mk('Aperture', bm_cyl(0.042, 0.004, 48), M['hot'], coll, el, (0, 0, rz - 0.0015))
    reg(ap, (0, 0, 0.50))
    apr = mk('ApRing', bm_torus(0.052, 0.006), M['chrome'], coll, el, (0, 0, rz + 0.002))
    reg(apr, (0, 0, 0.50))
    recl = mk('RecLed', bm_torus(0.0765, 0.0035), M['led'], coll, el, (0, 0, rz + 0.07))
    reg(recl, (0, 0, 0.50))
    for i in range(12):  # TEG heat-sink fins
        a = 2 * math.pi * i / 12
        fn = mk(f'Fin{i}', bm_box(0.06, 0.006, 0.07, 0.002), M['graphite'], coll, el,
                (0.045 * math.cos(a), 0.045 * math.sin(a), rz + 0.145), (0, 0, a))
        reg(fn, (0, 0, 0.50))
    cap = mk('RecCap', bm_cyl(0.06, 0.012, 48, bevel=0.005), M['white'], coll, el, (0, 0, rz + 0.186))
    reg(cap, (0, 0, 0.50))
    # concentration beam (cone from rim to focus), off by default
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=DIM['dish_R'] * 0.98, radius2=0.01,
                          depth=f - DIM['dish_R'] ** 2 / (4 * f))
    for fc in bm.faces:
        fc.smooth = True
    zc = (para_z(DIM['dish_R']) + rz) / 2
    beam = mk('Beam', bm, M['beam'], coll, el, (0, 0, zc))
    beam.color = (0, 0, 0, 1)
    beam.hide_render = True
    P['beam'] = beam
    # light rays: incoming (parallel to dish axis) + reflected to focus
    F = Vector((0, 0, rz))
    rin, rout = [], []
    for ri, (rr, na) in enumerate([(0.18, 4), (0.36, 6), (0.53, 8)]):
        for j in range(na):
            a = 2 * math.pi * (j + 0.5 * ri) / na
            pnt = Vector((rr * math.cos(a), rr * math.sin(a), para_z(rr) + 0.002))
            r1 = rod(f'RayIn{ri}_{j}', pnt + Vector((0, 0, 1.4)), pnt, 0.0026, M['ray'], coll, el)
            r2 = rod(f'RayOut{ri}_{j}', pnt, F, 0.0026, M['ray'], coll, el)
            for r_ in (r1, r2):
                r_.color = (0, 0, 0, 1)
                r_.hide_render = True
                r_.visible_shadow = False
                r_.visible_glossy = False
            rin.append(r1)
            rout.append(r2)
    glow = mk('FocusGlow', bm_sphere(0.028), M['hot'], coll, el, (0, 0, rz - 0.02))
    glow.hide_render = True
    glow.visible_shadow = False
    pl = bpy.data.lights.new('FocusLight', 'POINT')
    pl.color = (1.0, 0.72, 0.4)
    pl.energy = 0
    pl.shadow_soft_size = 0.03
    plo = bpy.data.objects.new('FocusLight', pl)
    coll.objects.link(plo)
    plo.parent = el
    plo.location = (0, 0, rz - 0.05)
    P['rin'], P['rout'], P['glow'], P['plight'] = rin, rout, glow, pl
    P['ex'] = EX
    P['coll'] = coll
    return P


def set_track(P, az_deg, tilt_deg):
    P['az'].rotation_euler = (0, 0, math.radians(az_deg))
    P['el'].rotation_euler = (math.radians(tilt_deg), 0, 0)


def set_explode(P, e):
    e = smooth(e)
    for n, off in P['ex'].items():
        ob = bpy.data.objects[n]
        b = ob['base']
        ob.location = (b[0] + off[0] * e, b[1] + off[1] * e, b[2] + off[2] * e)


def set_rays(P, vin, vout, glow=None):
    for r_ in P['rin']:
        r_.color = (vin, 0, 0, 1)
        r_.hide_render = vin <= 0.002
    for r_ in P['rout']:
        r_.color = (vout, 0, 0, 1)
        r_.hide_render = vout <= 0.002
    g = vout if glow is None else glow
    P['glow'].hide_render = g <= 0.002
    P['plight'].energy = 18 * g


def set_beam(P, v):
    P['beam'].color = (v, 0, 0, 1)
    P['beam'].hide_render = v <= 0.001


# ---------------------------------------------------------------- environment
def env(floor=True):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('W')
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    nt.nodes.clear()
    lp = nt.nodes.new('ShaderNodeLightPath')
    bgc = nt.nodes.new('ShaderNodeBackground')
    bgc.inputs['Color'].default_value = BG
    bgc.inputs['Strength'].default_value = 1.18
    bgl = nt.nodes.new('ShaderNodeBackground')
    bgl.inputs['Color'].default_value = (0.78, 0.84, 0.95, 1)
    bgl.inputs['Strength'].default_value = 0.42
    mix = nt.nodes.new('ShaderNodeMixShader')
    o = nt.nodes.new('ShaderNodeOutputWorld')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].position = 0.5
    cr.elements[0].color = (0.92, 0.95, 1.0, 1)
    cr.elements[1].position = 1.0
    cr.elements[1].color = (0.06, 0.22, 0.85, 1)
    e2 = cr.elements.new(0.62)
    e2.color = (0.55, 0.72, 1.0, 1)
    mapr = nt.nodes.new('ShaderNodeMapRange')
    mapr.inputs['From Min'].default_value = -1
    mapr.inputs['From Max'].default_value = 1
    sky = nt.nodes.new('ShaderNodeBackground')
    sky.inputs['Strength'].default_value = 1.15
    mix2 = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], mapr.inputs['Value'])
    nt.links.new(mapr.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], sky.inputs['Color'])
    nt.links.new(lp.outputs['Is Glossy Ray'], mix2.inputs[0])
    nt.links.new(bgl.outputs[0], mix2.inputs[1])
    nt.links.new(sky.outputs[0], mix2.inputs[2])
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(mix2.outputs[0], mix.inputs[1])
    nt.links.new(bgc.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs[0])

    if floor:
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=80)
        m = bpy.data.materials.new('floor')
        try:
            m.use_nodes = True
        except Exception:
            pass
        t = m.node_tree
        pb = t.nodes['Principled BSDF']
        setin(pb, 'Base Color', (0.58, 0.62, 0.68, 1))
        setin(pb, 'Roughness', 0.32)
        setin(pb, 'Specular IOR Level', 0.35)
        geo = t.nodes.new('ShaderNodeNewGeometry')
        vl = t.nodes.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'
        mr = t.nodes.new('ShaderNodeMapRange')
        mr.interpolation_type = 'SMOOTHERSTEP'
        mr.inputs['From Min'].default_value = 4.0
        mr.inputs['From Max'].default_value = 22.0
        em = t.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = BG
        em.inputs['Strength'].default_value = 1.18
        mx = t.nodes.new('ShaderNodeMixShader')
        out = t.nodes['Material Output']
        t.links.new(geo.outputs['Position'], vl.inputs[0])
        t.links.new(vl.outputs['Value'], mr.inputs['Value'])
        t.links.new(mr.outputs['Result'], mx.inputs[0])
        t.links.new(pb.outputs[0], mx.inputs[1])
        t.links.new(em.outputs[0], mx.inputs[2])
        t.links.new(mx.outputs[0], out.inputs[0])
        fl = mk('Floor', bm, m, sc.collection)
        fl['floor'] = 1

    def area(name, loc, power, size, color, target=(0, 0, 0.6)):
        L = bpy.data.lights.new(name, 'AREA')
        L.energy = power
        L.shape = 'DISK'
        L.size = size
        L.color = color[:3]
        ob = bpy.data.objects.new(name, L)
        sc.collection.objects.link(ob)
        ob.location = loc
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        if name == 'Key':
            ob.visible_glossy = False
        return ob

    area('Key', (-4.5, -5.0, 6.0), 1100, 6.0, (1, 0.98, 0.96))
    area('Fill', (6.0, -3.0, 2.5), 260, 5.0, (0.92, 0.95, 1.0))
    area('Rim', (2.5, 6.0, 3.5), 1400, 3.0, (0.45, 0.65, 1.0))
    S = bpy.data.lights.new('Sun', 'SUN')
    S.energy = 1.6
    S.angle = math.radians(1.5)
    S.color = (1.0, 0.95, 0.86)
    so = bpy.data.objects.new('Sun', S)
    sc.collection.objects.link(so)
    return so


def sun_from_track(sun, az_deg, tilt_deg):
    sun.rotation_euler = Euler((math.radians(tilt_deg), 0, math.radians(az_deg)), 'XYZ')


def camera(lens=50):
    sc = bpy.context.scene
    c = bpy.data.cameras.new('Cam')
    c.lens = lens
    c.sensor_width = 36
    c.clip_start = 0.02
    c.clip_end = 300
    ob = bpy.data.objects.new('Cam', c)
    sc.collection.objects.link(ob)
    sc.camera = ob
    return ob


def aim(cam, pos, target, lens=None, fstop=None, focus=None, roll=0.0):
    cam.location = Vector(pos)
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Euler((0, 0, math.radians(roll))).to_quaternion()
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = q
    if lens:
        cam.data.lens = lens
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_distance = focus if focus else d.length
    else:
        cam.data.dof.use_dof = False


def render_setup(w, h, spp, transparent=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        pr.compute_device_type = 'OPTIX'
        pr.get_devices()
        for d in pr.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except Exception as ex:
        print('GPU setup failed', ex)
    sc.cycles.samples = spp
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        sc.cycles.denoising_use_gpu = True
    except Exception:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.glossy_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.render.use_persistent_data = False
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = -0.35
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    sc.render.fps = FPS


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def ease(t):
    t = max(0.0, min(1.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return Vector(a).lerp(Vector(b), t)


def orbit(r, ang_deg, z, c=(0, 0, 0.7)):
    a = math.radians(ang_deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


# ---------------------------------------------------------------- array (instances)
def hex_positions(rings):
    s = 2 * DIM['hex_r'] * math.cos(math.radians(30)) + 0.03
    dirs = [(math.cos(math.radians(30 + 60 * k)), math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    pos = [(0.0, 0.0, 0)]
    for ring in range(1, rings + 1):
        x, y = dirs[4][0] * s * ring, dirs[4][1] * s * ring
        for side in range(6):
            dx, dy = dirs[(side) % 6]
            for _ in range(ring):
                pos.append((x, y, ring))
                x += dx * s
                y += dy * s
    return pos, s


def make_array(P, rings, M):
    pos, s = hex_positions(rings)
    sc = bpy.context.scene
    inst = []
    for i, (x, y, ring) in enumerate(pos):
        if i == 0:
            inst.append((P['root'], ring))
            continue
        e = bpy.data.objects.new(f'Inst{i}', None)
        e.instance_type = 'COLLECTION'
        e.instance_collection = P['coll']
        e.location = (x, y, 0)
        sc.collection.objects.link(e)
        inst.append((e, ring))
    # collection instances render collection offset; keep collection origin at 0
    for i, (x, y, ring) in enumerate(pos):
        if i == 0:
            continue
    # glowing seam links between neighbours
    links = []
    for i, (x, y, _) in enumerate(pos):
        for j, (x2, y2, _) in enumerate(pos):
            if j <= i:
                continue
            d = math.hypot(x2 - x, y2 - y)
            if abs(d - s) < 0.05:
                mx, my = (x + x2) / 2, (y + y2) / 2
                ang = math.atan2(y2 - y, x2 - x)
                ob = mk(f'Link{i}_{j}', bm_box(0.05, 0.36, 0.012, 0.004), M['flow'], sc.collection, None,
                        (mx, my, 0.07), (0, 0, ang))
                ob.color = (0, 0, 0, 1)
                ob['dist'] = math.hypot(mx, my)
                ob['ij'] = (i, j)
                links.append(ob)
    return inst, links, pos


# ---------------------------------------------------------------- shots
SHOTS = {}


def shot(name, frames, w=1920, h=1080):
    def deco(fn):
        SHOTS[name] = (fn, frames, w, h)
        return fn
    return deco


class Ctx:
    pass


def setup_scene(array_rings=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C = Ctx()
    C.M = materials()
    C.sun = env()
    C.P = build_pod(C.M)
    C.cam = camera()
    C.inst, C.links, C.pos = ([], [], [])
    if array_rings:
        C.inst, C.links, C.pos = make_array(C.P, array_rings, C.M)
    return C


def track(C, az, tilt):
    set_track(C.P, az, tilt)
    sun_from_track(C.sun, az, tilt)


@shot('hero', 1)
def s_hero(C, t):
    track(C, -20, 38)
    aim(C.cam, (3.0, -4.3, 1.15), (0, 0, 0.82), lens=42, fstop=4.0)


@shot('macro', 96)
def s_macro(C, t):
    track(C, -10, 40)
    u = ease(t)
    # dish centre in world approx; slide across mirror facets
    p = vlerp((0.55, -1.30, 1.25), (-0.35, -1.25, 1.45), u)
    tg = vlerp((0.15, -0.30, 1.05), (-0.15, -0.30, 1.20), u)
    aim(C.cam, p, tg, lens=85, fstop=1.8, focus=(Vector(tg) - Vector(p)).length)


@shot('reveal', 120)
def s_reveal(C, t):
    u = ease(t)
    track(C, lerp(-55, -20, smooth(t)), lerp(62, 38, smooth(t)))
    ang = lerp(-25, -62, u)
    pos = orbit(lerp(4.2, 3.6, u), ang, lerp(0.35, 0.9, u))
    aim(C.cam, pos, (0, 0, lerp(1.0, 0.85, u)), lens=40, fstop=5.6)


@shot('focus', 96)
def s_focus(C, t):
    track(C, -20, 38)
    set_rays(C.P, smooth(t / 0.35), smooth((t - 0.3) / 0.35), smooth((t - 0.55) / 0.3))
    bpy.context.view_layer.update()
    mw = C.P['el'].matrix_world
    u = ease(t)
    pos = mw @ Vector((lerp(1.45, 1.15, u), lerp(-1.05, -0.8, u), lerp(0.60, 0.66, u)))
    tg = mw @ Vector((0.0, 0.0, lerp(0.30, 0.38, u)))
    aim(C.cam, pos, tg, lens=32, fstop=3.5)


@shot('explode', 120)
def s_explode(C, t):
    track(C, -25, 22)
    set_explode(C.P, smooth(min(1, t * 1.15)))
    u = ease(t)
    pos = orbit(lerp(5.6, 6.6, u), lerp(-58, -78, u), lerp(1.8, 2.3, u), c=(0, 0, 0))
    aim(C.cam, pos, (0, 0, lerp(0.85, 1.45, u)), lens=lerp(40, 34, u), fstop=8)


@shot('plug', 120, 1920, 1080)
def s_plug(C, t):
    track(C, -20, 35)
    # instances 1..6 slide in from outside, one after another
    for i, (ob, ring) in enumerate(C.inst):
        if i == 0:
            continue
        x, y, _ = C.pos[i]
        k = (i - 1) / 6
        v = smooth((t - 0.08 - k * 0.11) / 0.22)
        dirv = Vector((x, y, 0)).normalized()
        off = dirv * (1.0 - v) * 2.2
        ob.location = (x + off.x, y + off.y, 0.0)
        ob.hide_render = v <= 0.0
    for L in C.links:
        i, j = L['ij']
        tj = 0.08 + (max(i, j) - 1) / 6 * 0.11 + 0.22
        f = max(0.0, 1 - abs(t - tj) / 0.06) * 2 + (1.0 if t > tj else 0.0) * 0.6
        L.color = (BLUE[0] * f, BLUE[1] * f, BLUE[2] * f, 1)
        L.hide_render = t < tj - 0.06
    u = ease(t)
    pos = orbit(lerp(6.2, 6.8, u), lerp(-70, -90, u), lerp(3.0, 3.4, u), c=(0, 0, 0))
    aim(C.cam, pos, (0, 0, 0.55), lens=38, fstop=11)


@shot('array', 144)
def s_array(C, t):
    track(C, lerp(-30, 5, smooth(t)), lerp(48, 30, smooth(t)))
    for L in C.links:
        d = L['dist']
        ph = (d - t * 9.0) % 3.0
        f = 0.35 + 2.4 * math.exp(-ph * ph * 3)
        L.color = (BLUE[0] * f, BLUE[1] * f, BLUE[2] * f, 1)
    u = ease(t)
    pos = vlerp((7.5, -10.5, 2.2), (4.5, -9.0, 8.5), u)
    aim(C.cam, pos, vlerp((0, 0, 0.8), (0, -0.4, 0.4), u), lens=lerp(35, 32, u), fstop=16)


@shot('loop', 120, 1600, 900)
def s_loop(C, t):
    a = 2 * math.pi * t
    track(C, -20 + 6 * math.sin(a), 38 + 3 * math.sin(a * 2))
    pos = orbit(4.4, -60 + 360 * t, 1.25)
    aim(C.cam, pos, (0, 0, 0.82), lens=45, fstop=5.6)


@shot('finale', 96)
def s_finale(C, t):
    track(C, -12, 36)
    set_rays(C.P, 0.0, 0.8)
    u = ease(t)
    pos = vlerp((0.0, -5.6, 0.55), (0.0, -4.4, 0.75), u)
    aim(C.cam, (pos.x + 1.4, pos.y, pos.z), (0.55, 0, 0.92), lens=40, fstop=4.0)


@shot('heroweb', 1)
def s_heroweb(C, t):
    track(C, -24, 40)
    set_rays(C.P, 0.0, 0.7, 0.8)
    aim(C.cam, (3.2, -4.6, 1.25), (-1.05, 0, 0.92), lens=38, fstop=5.6, focus=5.4)


@shot('portrait', 1)
def s_portrait(C, t):
    track(C, -24, 40)
    set_rays(C.P, 0.45, 0.8, 0.9)
    aim(C.cam, (3.4, -4.9, 0.9), (0, 0, 1.15), lens=42, fstop=5.6)


@shot('cutout', 1)
def s_cutout(C, t):
    track(C, -24, 40)
    aim(C.cam, (3.4, -4.9, 1.6), (0, 0, 0.85), lens=50)


@shot('cutex', 1)
def s_cutex(C, t):
    track(C, -25, 22)
    set_explode(C.P, 1.0)
    aim(C.cam, (4.2, -6.2, 2.6), (0, 0, 1.3), lens=40)


ARRAY_SHOTS = {'plug': 1, 'array': 2}


# ---------------------------------------------------------------- stills
def still_label_points(C):
    """Project labelled parts for annotation (exploded still)."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    pts = {}
    for key, name in [('receiver', 'Receiver'), ('mirror', 'Petal40'), ('shell', 'Shell'), ('azimuth', 'Turntable'),
                      ('column', 'Column'), ('aiot', 'NodeDome'), ('cover', 'Cover'), ('pcm', 'PCMTank'),
                      ('battery', 'Battery'), ('edge', 'EdgeAI'), ('tray', 'Tray'), ('conn', 'Conn5')]:
        ob = bpy.data.objects[name]
        p = ob.matrix_world.translation
        if name == 'Shell':
            p = ob.matrix_world @ Vector((0.45, 0, para_z(0.45) - 0.03))
        v = world_to_camera_view(sc, sc.camera, p)
        pts[key] = [v.x, 1 - v.y]
    return pts


def run_shot(name, w=None, h=None, spp=None):
    fn, frames, W, H = SHOTS[name]
    C = setup_scene(ARRAY_SHOTS.get(name, 0))
    w, h = w or W, h or H
    render_setup(w, h, spp or 48)
    sc = bpy.context.scene
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for fi in range(frames):
        path = os.path.join(d, f'f_{fi:04d}.png')
        if os.path.exists(path):
            continue
        t = fi / (frames - 1) if frames > 1 else 0
        if name == 'loop':
            t = fi / frames
        fn(C, t)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f'[{name}] {fi + 1}/{frames}', flush=True)


def run_still(name, w, h, spp, t=0.5, transparent=False, tag=None):
    fn = SHOTS[name][0]
    C = setup_scene(ARRAY_SHOTS.get(name, 0))
    render_setup(w, h, spp, transparent)
    if transparent:
        bpy.data.objects['Floor'].hide_render = True
    fn(C, t)
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, f'{tag or name}.png')
    bpy.ops.render.render(write_still=True)
    if name == 'explode':
        with open(os.path.join(OUT, f'{tag or name}_labels.json'), 'w') as f:
            json.dump(still_label_points(C), f, indent=1)


def export_glb():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = materials()
    P = build_pod(M)
    set_track(P, -20, 35)
    bpy.data.objects.remove(P['beam'])
    for ob in list(bpy.data.objects):
        if ob.type in ('FONT', 'LIGHT') or ob.name.startswith(('Ray', 'FocusGlow', 'Beam')):
            bpy.data.objects.remove(ob)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'heliova_pod.glb'), export_format='GLB',
                              export_apply=True, export_yup=True)


if __name__ == '__main__':
    if CMD == 'concept':
        for nm, t in [('hero', 0), ('explode', 1.0), ('array', 0.6), ('focus', 0.9)]:
            run_still(nm, 960, 540, 32, t=t, tag=f'concept_{nm}')
    elif CMD == 'still':
        nm = REST[0]
        w = int(REST[1]) if len(REST) > 1 else 2560
        h = int(REST[2]) if len(REST) > 2 else 1440
        spp = int(REST[3]) if len(REST) > 3 else 128
        t = float(REST[4]) if len(REST) > 4 else 0.5
        tr = len(REST) > 5 and REST[5] == 'alpha'
        tag = REST[6] if len(REST) > 6 else None
        run_still(nm, w, h, spp, t, tr, tag)
    elif CMD == 'shot':
        nm = REST[0]
        w = int(REST[1]) if len(REST) > 1 else None
        h = int(REST[2]) if len(REST) > 2 else None
        spp = int(REST[3]) if len(REST) > 3 else None
        run_shot(nm, w, h, spp)
    elif CMD == 'glb':
        export_glb()
