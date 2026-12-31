"""Modelling kit for One Building. Metres, Z up, the open front of the building faces -Y."""
import bpy, bmesh, math, random, os
from mathutils import Matrix, Vector, noise

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')
WEB = 'WEB' in os.environ      # lighter meshes, and materials that take baked light
INFO = {}
_tag = dict(tin=0., tout=2., flag=0, gid=0)
_stack = [Matrix.Identity(4)]
PARTS = {}


class at:
    """with at(x, y, z, turn): everything inside is placed in that local frame."""
    def __init__(s, x=0, y=0, z=0, turn=0, tilt=0, roll=0, scale=1):
        s.m = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
               @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y')
               @ Matrix.Scale(scale, 4))
    def __enter__(s): _stack.append(_stack[-1] @ s.m)
    def __exit__(s, *a): _stack.pop()


def arr(tin, tout=2.): _tag.update(tin=tin, tout=tout)      # when this arrives, and leaves, from 0 (empty) to 1 (lived in)
def flag(f): _tag['flag'] = f                                # parts the page recolours or lights
def gid(g): _tag['gid'] = g                                  # parts the page can switch on and off
def tag(ob):
    for q, v in _tag.items(): ob[q] = v
    return ob


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


# ---------- materials ----------
MATS = {}

def lin(h):
    h = h.lstrip('#')
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i+2], 16) / 255) for i in (0, 2, 4)) + (1,)


def mat(name, col='#888888', rough=.5, metal=0, emit=0, img=None, size=1, bump=0, bscale=60, vary=0,
        coat=0, trans=0, sss=0, alpha=1, sheen=0, nstretch=None, img_bump=0, emit_col=None, vscale=2.3, dust=0):
    """One recipe for every surface. img repeats every `size` metres. vary mottles the colour slowly."""
    if name in MATS: return MATS[name]
    INFO[name] = dict(col=col, rough=rough, metal=metal, emit=emit, img=img, size=size, vary=vary, vscale=vscale, dust=dust, coat=coat, trans=trans, bump=img_bump)
    if WEB: metal = trans = sss = coat = sheen = bump = img_bump = 0; rough = .8
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    I = b.inputs
    I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .06
    I['Transmission Weight'].default_value = trans; I['Alpha'].default_value = alpha
    if sss:
        I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (.02, .012, .006)
    if sheen: I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .5
    uv = N.new('ShaderNodeUVMap').outputs[0]
    src = None; ti = None
    if img:
        mp = N.new('ShaderNodeMapping')
        sz = size if isinstance(size, tuple) else (size, size)
        mp.inputs['Scale'].default_value = (1 / sz[0], 1 / sz[1], 1)
        L.new(uv, mp.inputs[0])
        ti = N.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(os.path.join(TEX, img), check_existing=True)
        L.new(mp.outputs[0], ti.inputs[0]); src = ti.outputs[0]
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = lin(col); src = rgb.outputs[0]
    geo = N.new('ShaderNodeNewGeometry').outputs['Position']
    if vary:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = vscale; n.inputs['Detail'].default_value = 7
        n.inputs['Roughness'].default_value = .65
        L.new(geo, n.inputs['Vector'])
        r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7
        r.inputs[3].default_value = 1 - vary; r.inputs[4].default_value = 1 + vary * .4
        L.new(n.outputs[0], r.inputs[0])
        h = N.new('ShaderNodeHueSaturation'); L.new(src, h.inputs['Color']); L.new(r.outputs[0], h.inputs['Value'])
        src = h.outputs[0]
        rr = N.new('ShaderNodeMapRange'); rr.inputs[1].default_value = .3; rr.inputs[2].default_value = .7
        rr.inputs[3].default_value = min(1, rough * 1.25); rr.inputs[4].default_value = rough * .8
        L.new(n.outputs[0], rr.inputs[0]); L.new(rr.outputs[0], I['Roughness'])
    if dust:  # flour that settles on whatever faces up
        gn = N.new('ShaderNodeNewGeometry'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(gn.outputs['Normal'], sx.inputs[0])
        dn = N.new('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 38; dn.inputs['Detail'].default_value = 6; L.new(geo, dn.inputs['Vector'])
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(sx.outputs[2], mu.inputs[0]); L.new(dn.outputs[0], mu.inputs[1])
        mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .4; mr.inputs[2].default_value = .62; mr.inputs[4].default_value = dust; L.new(mu.outputs[0], mr.inputs[0])
        mi = N.new('ShaderNodeMix'); mi.data_type = 'RGBA'; L.new(mr.outputs[0], mi.inputs[0]); L.new(src, mi.inputs[6]); mi.inputs[7].default_value = lin('#f3e6cb'); src = mi.outputs[2]
    L.new(src, I['Base Color'])
    if bump or img_bump:
        bp = N.new('ShaderNodeBump')
        if img_bump:
            bp.inputs['Distance'].default_value = img_bump; bp.inputs['Strength'].default_value = 1
            hi = N.new('ShaderNodeTexImage'); hp = os.path.join(TEX, img.replace('.png', '_h.png'))
            hi.image = bpy.data.images.load(hp if os.path.exists(hp) else os.path.join(TEX, img), check_existing=True)
            hi.image.colorspace_settings.name = 'Non-Color' if os.path.exists(hp) else 'sRGB'
            L.new(mp.outputs[0], hi.inputs[0]); L.new(hi.outputs[0], bp.inputs['Height'])
        else:
            n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale; n2.inputs['Detail'].default_value = 4
            v = geo
            if nstretch:
                mm = N.new('ShaderNodeMapping'); mm.inputs['Scale'].default_value = nstretch; L.new(geo, mm.inputs[0]); v = mm.outputs[0]
            L.new(v, n2.inputs['Vector'])
            bp.inputs['Distance'].default_value = bump; bp.inputs['Strength'].default_value = 1
            L.new(n2.outputs[0], bp.inputs['Height'])
        L.new(bp.outputs[0], I['Normal'])
    if emit:
        I['Emission Strength'].default_value = emit
        if img and not emit_col: L.new(ti.outputs[0], I['Emission Color'])
        else: I['Emission Color'].default_value = lin(emit_col or col)
    MATS[name] = m
    return m


# ---------- objects ----------
def finish(name, bm, m, bevel=0, smooth=False, segs=2, sub=0, box_uv=True, auto=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if box_uv:
        uv = bm.loops.layers.uv.verify()
        for f in bm.faces:
            n = f.normal; a = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co
                l[uv].uv = (c.y, c.z) if a == 0 else (c.x, c.z) if a == 1 else (c.x, c.y)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    tag(ob)
    for x in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(x)
    ob.matrix_world = _stack[-1]
    if WEB: segs = 1; sub = 0 if len(me.polygons) > 120 else min(sub, 1); bevel = bevel if bevel >= .0035 else 0
    if bevel:
        b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = segs; b.limit_method = 'ANGLE'; b.angle_limit = .6
        b.harden_normals = True; smooth = True
    if sub:
        s = ob.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub; smooth = True
    if smooth:
        me.shade_smooth()
        if auto:  # keep hard edges hard
            for e in me.edges: pass
            me.set_sharp_from_angle(angle=math.radians(auto))
    return ob


def box(name, x0, x1, y0, y1, z0, z1, m, bevel=.004, **k):
    bm = bmesh.new()
    v = [bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([v[i] for i in f])
    return finish(name, bm, m, bevel=min(bevel, abs(x1-x0)*.45, abs(y1-y0)*.45, abs(z1-z0)*.45), **k)


def cbox(name, x, y, z, w, d, h, m, bevel=.004, **k):
    """x, y centre and z bottom."""
    return box(name, x-w/2, x+w/2, y-d/2, y+d/2, z, z+h, m, bevel, **k)


def prism(name, pts, z0, z1, m, bevel=.003, **k):
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for x, y in pts]; b = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(a); bm.faces.new(b)
    for i in range(len(pts)): j = (i+1) % len(pts); bm.faces.new((a[i], a[j], b[j], b[i]))
    return finish(name, bm, m, bevel, **k)


def lathe(name, prof, m, x=0, y=0, z=0, n=40, auto=35, wob=0, seed=0):
    """prof: (radius, height) from bottom to top."""
    if WEB:
        rm = max(r for r, h in prof); n = max(6, min(n, int(9+rm*50)))
    bm = bmesh.new(); rings = []
    for r, h in prof:
        if r <= 1e-5: rings.append([bm.verts.new((x, y, z+h))]); continue
        rings.append([bm.verts.new((x + r*(1+wob*math.sin(3*t+seed))*math.cos(t), y + r*(1+wob*math.sin(2*t+seed))*math.sin(t), z+h))
                      for t in (2*math.pi*i/n for i in range(n))])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i+1) % n
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    return finish(name, bm, m, smooth=True, auto=auto)


def cyl(name, x, y, z, r, h, m, n=32, bevel=.002):
    b = min(bevel, r*.4, h*.4)
    return lathe(name, [(0, 0), (r-b, 0), (r, b), (r, h-b), (r-b, h), (0, h)], m, x, y, z, n)


def tube(name, pts, r, m, n=10, smooth_path=0, closed=False):
    """Round bar along points. r may be a list for tapering."""
    if WEB: rm = r if not isinstance(r, (list, tuple)) else max(r); n = 3 if rm < .0035 else 4 if rm < .007 else 5 if rm < .012 else 7 if rm < .03 else 14; smooth_path = min(smooth_path, 1)
    P = [Vector(p) for p in pts]
    for _ in range(smooth_path):
        Q = [P[0]]
        for a, b in zip(P, P[1:]): Q += [a.lerp(b, .25), a.lerp(b, .75)]
        P = Q + [P[-1]]
    bm = bmesh.new(); rings = []; up = None
    for i, p in enumerate(P):
        a = P[i-1] if (i or closed) else p; b = P[(i+1) % len(P)] if (i < len(P)-1 or closed) else p
        d = (b-a).normalized()
        if up is None: up = d.orthogonal().normalized()
        up = (up - d*up.dot(d)).normalized(); s = d.cross(up)
        rr = r if not isinstance(r, (list, tuple)) else r[0] + (r[-1]-r[0])*i/(len(P)-1)
        rings.append([bm.verts.new(p + (up*math.cos(t)+s*math.sin(t))*rr) for t in (2*math.pi*k/n for k in range(n))])
    pr = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pr:
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    if not closed: bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    return finish(name, bm, m, smooth=True, auto=50)


def soft(name, x, y, z, w, d, h, m, puff=.25, lump=.012, sub=2, seed=0, dent=None):
    """Cushion, loaf or sack: a rounded block with uneven sides. z is the bottom."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=3 if WEB else 5, use_grid_fill=True)
    for v in bm.verts:
        c = v.co.copy(); s = c.normalized() * max(abs(c.x), abs(c.y), abs(c.z)) * 1.18
        q = c.lerp(s, puff)
        nz = noise.noise(Vector((q.x*1.7+seed*3.1, q.y*1.7, q.z*1.7+seed)))
        v.co = Vector((q.x*w/2, q.y*d/2, q.z*h/2 + h/2)) + c.normalized()*nz*lump*2
        if dent: v.co.z -= dent * max(0, 1-(c.x**2+c.y**2)) * (c.z > 0)
        v.co += Vector((x, y, z))
    return finish(name, bm, m, sub=sub-1, smooth=True)


def sheet(name, f, nu, nv, m, thick=0, uvs=(1, 1), smooth=True, sub=0):
    """Surface from f(u, v) -> point, u and v from 0 to 1."""
    if WEB: nu = max(3, nu//3); nv = max(1, nv//3)
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    g = [[bm.verts.new(f(i/nu, j/nv)) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv):
            fc = bm.faces.new((g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1]))
            for l, (a, b) in zip(fc.loops, ((i, j), (i+1, j), (i+1, j+1), (i, j+1))): l[uv].uv = (a/nu*uvs[0], b/nv*uvs[1])
    ob = finish(name, bm, m, smooth=smooth, box_uv=False); ob['two'] = 1
    if thick and not WEB:
        s = ob.modifiers.new('t', 'SOLIDIFY'); s.thickness = thick; s.offset = 0
    if sub:
        s = ob.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return ob


def curtain(name, x0, x1, y, z0, z1, m, folds=6, depth=.035, seed=0):
    rnd = random.Random(seed); ph = [rnd.uniform(-.5, .5) for _ in range(4)]
    def f(u, v):
        a = u*folds*2*math.pi
        amp = depth*(.55+.45*(1-v))
        return Vector((x0+(x1-x0)*u + .012*math.sin(a*.5+ph[0])*(1-v), y + amp*math.sin(a+ph[1]+.5*math.sin(v*3+ph[2])), z0+(z1-z0)*v))
    return sheet(name, f, folds*14, 12, m, thick=.003, uvs=(abs(x1-x0)*1.6, z1-z0))


def text(name, s, x, y, z, size, m, font=None, depth=.004, rot=(90, 0, 0), align='CENTER'):
    c = bpy.data.curves.new(name, 'FONT'); c.body = s; c.size = size; c.resolution_u = 2 if WEB else 12; c.extrude = depth/2; c.align_x = align; c.align_y = 'CENTER'
    c.bevel_depth = 0 if WEB else min(.0006, depth*.2)
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    ob = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(ob); tag(ob); c.materials.append(m)
    ob.matrix_world = _stack[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X')
    return ob


def light(name, x, y, z, power, col='#ffd9a8', r=.06, kind='POINT', size=None, rot=None):
    d = bpy.data.lights.new(name, kind); d.energy = power; d.color = lin(col)[:3]
    if kind == 'AREA':
        d.shape = 'RECTANGLE'; d.size, d.size_y = size
    else: d.shadow_soft_size = r
    ob = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(ob)
    M = _stack[-1] @ Matrix.Translation((x, y, z))
    if rot: M = M @ (Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X'))
    ob.matrix_world = M
    ob.visible_camera = False; tag(ob)
    return ob


# ---------- leaves ----------
def leaf(name, base, dirn, length, width, m, droop=.4, cup=.25, kind='oval', roll=0):
    """One bent leaf, starting at base and heading in dirn, bending down as it goes."""
    d = Vector(dirn).normalized(); side = d.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > .05 else Vector((1, 0, 0))
    side = Matrix.Rotation(roll, 3, d) @ side
    B = Vector(base); spine = [B.copy()]; dd = d.copy(); K = 8
    for i in range(K):
        dd = (dd + Vector((0, 0, -droop/K*(1+i/K)))).normalized(); spine.append(spine[-1] + dd*length/K)
    def wid(t):
        if kind == 'sword': return max(0, min(1, t*8+.55)) * (1-t**5)
        if kind == 'heart': return max(0, math.sin(math.pi*min(1, t*.86+.14))**.8) * (1 if t < .99 else 0)
        if kind == 'round': return math.sqrt(max(0, 1-(2*t-1)**2))
        return math.sin(math.pi*t**.8)**.85 if 0 < t < 1 else 0
    def f(u, v):
        t = u*K; i = min(K-1, int(t)); p = spine[i].lerp(spine[i+1], t-i)
        w = wid(u)*width/2; s = 2*v-1
        nrm = side.cross((spine[i+1]-spine[i]).normalized())
        return p + side*w*s + nrm*(abs(s)**1.4*w*cup) + nrm*.03*width*math.sin(u*9+s*2)
    ob = sheet(name, f, 14, 6, m, uvs=(1, 1))
    return ob


def monstera(name, base, dirn, size, m, roll=0):
    """Split leaf: a heart outline with slots cut in from the edge."""
    d = Vector(dirn).normalized(); side = d.cross(Vector((0, 0, 1))).normalized(); nrm = side.cross(d).normalized()
    side = Matrix.Rotation(roll, 3, d) @ side; nrm = side.cross(d).normalized()
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify(); B = Vector(base)
    def P(a, r):  # a: angle from the tip, r 0..1
        R = size*(.5+.13*math.cos(a)-.06*math.cos(2*a)+.07*math.cos(3*a)) * (1-.32*max(0, -math.cos(a))**6)
        x = math.sin(a)*R*r*.92; y = math.cos(a)*R*r+size*.33
        t = max(0, y/size)
        return B + side*x + d*y - Vector((0, 0, 1))*(t**2*size*.34) + nrm*(abs(x)/size)**1.5*size*.32
    N = 36 if WEB else 72; rings = 3 if WEB else 6
    def slot(i):
        a = abs((i+.5)/N*2-1)*math.pi  # 0 at tip
        return .5 < a < 2.55 and (a*2.35 % 1) < .3
    vs = {}
    def V(i, j):
        i %= N; k = (i, j) if j else (0, 0)
        if k not in vs: vs[k] = bm.verts.new(P((i/N*2-1)*math.pi, j/rings))
        return vs[k]
    for i in range(N):
        for j in range(rings):
            if j >= rings//3+(0 if WEB else (i//9) % 2) and slot(i): continue
            q = [V(i, j), V(i, j+1), V(i+1, j+1), V(i+1, j)]; q = list(dict.fromkeys(q))
            if len(q) > 2:
                f = bm.faces.new(q)
                for l in f.loops: l[uv].uv = (.5, .5)
    ob = finish(name, bm, m, smooth=True, box_uv=False); ob['two'] = 1; return ob
