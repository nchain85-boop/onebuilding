"""WEB=1 python bake.py UNIT : light one part of the building and write it for the page.
Everything becomes one mesh whose corners carry colour, light and the moment they arrive."""
import sys, os, json, struct, time
os.environ['WEB'] = '1'
from flats import *
import numpy as np
U = sys.argv[1]; SPP = int(os.environ.get('SPP', 96)); OUT = os.path.join(kit.TEX, '..', 'data'); os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; t0 = time.time()
LAYERS = ['', 'terrazzo', 'concrete', 'brick', 'tile_green', 'tile_white', 'lino', 'boards', 'boards_old', 'walnut', 'oak', 'ply', 'coir', 'card', 'rug', 'rug_red', 'earth', 'view',
          'wp_baker', 'wp_plants', 'wp_blue', 'wp_green', 'wp_brown', 'wp_grey', 'wp_night', 'wp_kids', 'wp_plaster', 'wp_dusk']
for n in ('night', 'kids', 'plaster', 'dusk'): WP[n] = M('wp_'+n, img='wp_%s.png' % n, size=.8, rough=.75)
FLATS = {  # side, wallpaper, floor, window (u0, u1, z0, z1), contents, landing extras
    1: (-1, 'green', boards, (.05, .62, 1.15, 2.24), f1, None), 2: (1, 'kids', boards, (1.05, 1.75, .95, 2.24), f8, on8), 3: (-1, 'dusk', boards, (.02, .72, .95, 2.2), f3, on3),
    4: (1, 'grey', old, (.9, 1.7, .95, 2.2), lambda: fyours(4), None), 5: (-1, 'baker', lino, (.32, 1.08, 1.12, 2.24), None, landing5), 6: (1, 'plants', boards, (.95, 2.13, .82, 2.24), None, landing6),
    7: (-1, 'night', boards, (.28, .98, .95, 2.24), f7, None), 8: (1, 'blue', boards, (1.4, 2.2, .95, 2.2), f2, None), 9: (-1, 'grey', old, (1.3, 2.1, .95, 2.2), lambda: fyours(9), None), 10: (1, 'plaster', old, (.75, 1.65, .85, 2.3), f10, None)}
X0 = {-1: -HW, 1: HW-2.75}
A = 3.4                      # metres covered by each quarter of a light map

def world():
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = lin('#c3d3e2'); bg.inputs[1].default_value = .62
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 2.6; s.angle = math.radians(1.6); s.color = lin('#ffe2bd')[:3]
    o = bpy.data.objects.new('sun', s); sc.collection.objects.link(o); o.rotation_euler = Vector((.52, .8, -.44)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = SPP; c.max_bounces = 6; c.diffuse_bounces = 5; c.sample_clamp_indirect = 5; c.use_adaptive_sampling = False
    b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 6

def structure(k0=0, landing=True, cut=False):
    """Slab, brick and cut ends of one floor."""
    box('slab_front', -HW-.28, HW+.28, 0, SY, -SL, -.02, conc, .004)
    for s in (-1, 1):
        box('slab_side', *sorted((s*(SX+.12), s*(HW+.28))), SY, 3.18, -SL, -.02, conc, 0)
        box('outer_wall', *sorted((s*(HW+.012), s*(HW+.28))), 0, 3.18, -.02, CEIL, brick, 0)
        box('shaft_wall', *sorted((s*SX, s*(SX+.11))), SY, 3.18, 0, CEIL, brick, 0)
        box('strip_f', *sorted((s*(FX+T*LW/SY), s*(HW+.012))), -.002, .012, -.02, .0, cream, 0); box('strip_c', *sorted((s*(FX+T*LW/SY), s*(HW+.012))), -.002, .012, CEIL-.012, CEIL, ceil_m, 0)
        box('strip_w', *sorted((s*(HW-.001), s*(HW+.012))), -.002, .012, 0, CEIL, cream, 0)
    box('shaft_back', -SX, SX, 3.0, 3.18, -SL, CEIL, M('shaft', '#6d655c', .9, vary=.2), 0)

def landing():
    o = sheet('landing_floor', lambda u, v: Vector(((u*2-1)*(FX+.1+(SX-FX)*v), SY*v, 0)), 180, 84, terr); o['two'] = 0
    for p in o.data.polygons:
        for li in p.loop_indices: o.data.uv_layers[0].data[li].uv = o.data.vertices[o.data.loops[li].vertex_index].co[:2]
    box('nosing', -FX, FX, -.006, .03, -.022, .003, brass, .002)
    prism('landing_ceiling', [(-FX, 0), (FX, 0), (SX, SY), (-SX, SY)], CEIL-.012, CEIL, ceil_m, 0)
    landing_wall(-1, cream, M('doorL', '#ffffff', .3), 0, True); landing_wall(1, cream, M('doorR', '#ffffff', .3), 0, True); globe(0, .72, CEIL-.012, .17, 24); lift_front()

def shell(n):
    """Floor, ceiling, back wall and outer wall as flat sheets that share one light map."""
    side, wp, fl, win, _, _ = FLATS[n]; x0 = X0[side]; wpm = WP[wp]; u0, u1, w0, w1 = win
    e = FX+T*LW/SY; quads = []
    def q(pts, uv, lm, m): quads.append((pts, uv, lm, m))
    def cell(cx, cy, a, b): return ((cx*A+a)/(2*A), (cy*A+b)/(2*A))
    lo, hi = (0, HW-SX-.12) if side < 0 else (-(HW-2.75-SX-.12), 2.75)
    off = .02 - lo           # shift so the light map never goes negative; clip what cannot be seen
    vis = (max(lo, -.6), min(hi, 3.3)); off = .03-vis[0]
    fe = [(x0+vis[0], .001), (x0+vis[1], .001)]
    def tile(r, conv, cx, cy, m, uvf):
        for (a0, a1, b0, b1) in r:
            p = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; q([conv(*z) for z in p], [uvf(*z) for z in p], [cell(cx, cy, (z[0]+off) if cx+cy != 3 else z[0]+.03, z[1]+.03) for z in p], m)
    # floor and ceiling stop at the slanted landing wall
    out_, inn = (vis[0], vis[1]) if side < 0 else (vis[1], vis[0]); lim_ = abs(x0+inn); ex = min(e, 9); yk = max(0, (ex-lim_)/((FX-SX)/SY)); fr = side*max(ex, lim_)-x0
    poly = [(out_, 0), (fr, 0), (inn, yk), (inn, 2.9), (out_, 2.9)]
    for zz, cx, m in ((0, 0, fl), (CEIL-.012, 1, ceil_m)): q([(x0+a, b, zz) for a, b in poly], [(a, b) for a, b in poly], [cell(cx, 0, a+off, b+.03) for a, b in poly], m)
    tile([r for r in ((vis[0], u0, 0, CEIL), (u1, vis[1], 0, CEIL), (u0, u1, 0, w0), (u0, u1, w1, CEIL)) if r[1]-r[0] > .01], lambda a, b: (x0+a, 2.9, b), 0, 1, wpm, lambda a, b: (a, b))
    sx = side*HW; tile([(0, 2.9, 0, CEIL)], lambda a, b: (sx, a, b), 1, 1, wpm, lambda a, b: (a, b))
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); lm = bm.loops.layers.uv.new('LM'); ms = []
    for p, t, l, m in quads:
        if m not in ms: ms.append(m)
        f = bm.faces.new([bm.verts.new(z) for z in p]); f.material_index = ms.index(m)
        for lp, a, b in zip(f.loops, t, l): lp[uv].uv = a; lp[lm].uv = b
        c = Vector((x0+1.4, 1.2, 1.3))
        if (c-f.calc_center_median()).dot(f.normal) == 0 or True:
            f.normal_update()
            if (c-f.calc_center_median()).dot(f.normal) < 0: f.normal_flip()
    me = bpy.data.meshes.new('shell'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('shell', me); sc.collection.objects.link(o)
    for m in ms: me.materials.append(m)
    return o

def around(n=None):
    """Everything that shapes the light but belongs to another file."""
    keep = set(sc.objects); structure(); landing()
    for s in (-1, 1): lift_leaf(s)
    with at(0, 0, H): box('above', -HW-.28, HW+.28, 0, 3.18, -SL, 0, conc, 0)
    box('inner_l', -FX-T*LW/SY-.02, -FX-T*LW/SY, 0, .01, 0, .01, conc, 0)
    for s in (-1, 1):
        if n and FLATS[n][0] == s: continue
        box('other_flat', *sorted((s*(SX+.4), s*HW)), 1.7, 2.9, 0, CEIL, cream, 0)
    return [o for o in sc.objects if o not in keep]

# ---------- collect and bake ----------
def collect(obs, cut=.13):
    """Join objects into arrays: position, normal, uv, material, tags. Long edges are cut so light has somewhere to land."""
    dg = bpy.context.evaluated_depsgraph_get(); P, N, V, T_, MI, TG, names = [], [], [], [], [], [], []; base = 0; vary = []
    for o in obs:
        if o.type not in ('MESH', 'FONT'): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); W = o.matrix_world
        mats = [m.name for m in o.data.materials] or ['cream']
        if mats[0] in ('glass',): continue
        bm = bmesh.new(); bm.from_mesh(me); smooth = any(f.smooth for f in bm.faces); uvl = bm.loops.layers.uv.active
        bm.transform(W)
        c = o.get('cut', cut)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        for _ in range(6):
            es = [e for e in bm.edges if e.calc_length() > c*1.5]
            if not es: break
            bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
        flipd = W.determinant() < 0
        verts = {}; pos = []; nor = []; uvs = []; tri = []; mi = []
        for f in bm.faces:
            t = []
            for l in f.loops:
                u = l[uvl].uv if uvl else (0, 0)
                if f.smooth:   # average only across soft edges
                    nn = Vector(); 
                    for g in l.vert.link_faces:
                        if g.normal.dot(f.normal) > .55: nn += g.normal*g.calc_area()
                    nn = nn.normalized() if nn.length > 0 else f.normal
                else: nn = f.normal
                key = (l.vert.index, round(nn.x, 2), round(nn.y, 2), round(nn.z, 2), round(u[0], 3), round(u[1], 3), f.material_index)
                if key not in verts: verts[key] = len(pos); pos.append(tuple(l.vert.co)); nor.append(tuple(nn)); uvs.append(tuple(u)); mi.append(mats[min(f.material_index, len(mats)-1)])
                t.append(verts[key])
            tri.append(t)
        P += pos; N += nor; V += uvs; MI += mi; T_ += [[base+i for i in t] for t in tri]; TG += [(o.get('tin', 0), o.get('tout', 2), o.get('flag', 0), o.get('gid', 0), o.get('two', 0))]*len(pos); base += len(pos); bm.free(); ev.to_mesh_clear()
    return dict(P=np.array(P, 'f4'), N=np.array(N, 'f4'), V=np.array(V, 'f4'), I=np.array(T_, 'u4'), M=MI, T=np.array(TG, 'f4'))

def bake_vertices(d, hide=()):
    """Light that reaches each corner, as seen by a plain white surface."""
    me = bpy.data.meshes.new('t'); me.from_pydata(d['P'].tolist(), [], d['I'].tolist()); o = bpy.data.objects.new('t', me); sc.collection.objects.link(o)
    two = d['T'][:, 4] > .5; names = sorted(set(d['M'])); idx = {n: i for i, n in enumerate(names)}
    for n in names: me.materials.append(bpy.data.materials[n])
    me.polygons.foreach_set('material_index', [idx[d['M'][t[0]]] for t in d['I'].tolist()])
    me.uv_layers.new(name='UVMap'); me.uv_layers[0].data.foreach_set('uv', d['V'][d['I'].ravel()].ravel())
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set(d['N'][d['I'].ravel()].tolist())
    a = me.color_attributes.new('L', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a
    was = [(x, x.hide_render) for x in hide]
    for x in hide: x.hide_render = True
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    def go():
        bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS', use_clear=True); L = np.zeros(len(me.vertices)*4, 'f4'); me.color_attributes['L'].data.foreach_get('color', L); return L.reshape(-1, 4)[:, :3].copy()
    L = go()
    if two.any():      # cloth and leaves are seen from both sides: keep whichever is brighter
        me.flip_normals(); me.normals_split_custom_set_from_vertices((-d['N']).tolist()); L2 = go(); L = np.where((two & (L2.mean(1) > L.mean(1)))[:, None], L2, L)
    for x, h in was: x.hide_render = h
    bpy.data.objects.remove(o)
    return smooth_light(d, L)

def smooth_light(d, L):
    """Two passes of averaging with neighbours that face the same way, which takes the grain out."""
    from scipy.spatial import cKDTree
    K = cKDTree(np.c_[d['P'], d['N']*.06]); dist, ix = K.query(np.c_[d['P'], d['N']*.06], k=9, distance_upper_bound=.09)
    ix[ix == len(L)] = 0; w = np.where(np.isfinite(dist), np.exp(-(np.where(np.isfinite(dist), dist, 9)/.045)**2), 0)
    lum = L.mean(1); bad = lum < 1e-4
    for _ in range(2): 
        ww = w*np.where(bad[ix], .02, 1); L = (L[ix]*ww[..., None]).sum(1)/np.maximum(ww.sum(1), 1e-6)[:, None]
    return L

def bake_map(o, name, hide):
    S = 640; im = bpy.data.images.new(name, S, S, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
    for m in o.data.materials:
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
    o.data.uv_layers['LM'].active = True
    was = [(x, x.hide_render) for x in hide]
    for x in hide: x.hide_render = True
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    sc.cycles.samples = 64; bpy.ops.object.bake(type='DIFFUSE', use_clear=True); sc.cycles.samples = SPP
    for x, h in was: x.hide_render = h
    a = np.zeros(S*S*4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(S, S, 4)[:, :, :3]
    for m in o.data.materials: m.node_tree.nodes.remove(m.node_tree.nodes.active)
    a = denoise(a); return a

def denoise(a):
    """Blender's own denoiser, run on the light map."""
    from scipy.ndimage import gaussian_filter
    m = (a.sum(2) > 1e-6).astype('f4'); out = a.copy()
    # edge-preserving average: neighbours count only when they are similarly bright
    for r in (1, 2, 3):
        g = gaussian_filter(out.mean(2), 1.2); num = np.zeros_like(out); den = np.zeros(out.shape[:2]+(1,), 'f4')
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                s = np.roll(out, (dy*r, dx*r), (0, 1)); gs = np.roll(g, (dy*r, dx*r), (0, 1)); ms = np.roll(m, (dy*r, dx*r), (0, 1))
                w = np.exp(-(dx*dx+dy*dy)/3)*np.exp(-((gs-g)/(.10*g+.015))**2)*ms; num += s*w[..., None]; den += w[..., None]
        out = np.where(den > 1e-4, num/np.maximum(den, 1e-4), out)
    return out

def save_map(a, name):
    from PIL import Image
    v = np.sqrt(np.clip(a/4, 0, 1)); Image.fromarray((v[::-1]*255+.5).astype('u1')).save(os.path.join(OUT, name), quality=88, method=6); print(name, a.max(), a.mean())

def fbm(p, scale, seed=0): return np.array([sum(noise.noise(Vector(q)*scale*2**o+Vector((seed, 0, 0)))*.55**o for o in range(4)) for q in p.tolist()], 'f4')
lim = lambda c: np.array(lin(c)[:3])
def enc(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x*12.92, 1.055*x**(1/2.4)-.055)

def write(name, d, L, lm=None):
    """Header (JSON) then packed corners, then triangles."""
    n = len(d['P']); M_ = d['M']; tint = np.ones((n, 3), 'f4'); layer = np.zeros(n, 'u1'); mt = np.zeros((n, 4), 'u1'); uv = np.zeros((n, 2), 'f4'); marr = np.array(M_)
    for q in set(M_):
        i = INFO.get(q) or INFO['cream']; s = marr == q; c = np.ones((s.sum(), 3), 'f4')
        if i['img']:
            layer[s] = LAYERS.index(i['img'][:-4]); sz = i['size'] if isinstance(i['size'], tuple) else (i['size'],)*2; uv[s] = d['V'][s]/np.array(sz)
        else: c = c*lim(i['col'])
        if i['vary']: f = np.clip(fbm(d['P'][s], i['vscale']*1.0)*1.6+.5, 0, 1); c = c*(1-i['vary']+1.4*i['vary']*f)[:, None]
        if i['dust']: f = np.clip((d['N'][s][:, 2]*(fbm(d['P'][s], 38, 5)+.5)-.42)/.2, 0, 1)*i['dust']; c = c*(1-f[:, None])+lim('#f3e6cb')*f[:, None]
        tint[s] = c; mt[s] = (int(i['rough']*255), int(i['metal']*255), min(255, int(i['emit']*40)), int(min(1, i['coat']+(.5 if i['rough'] < .3 else 0))*255))
    uv -= np.round(uv.mean(0)) if 0 else 0
    lo, hi = d['P'].min(0), d['P'].max(0); sp = np.maximum(hi-lo, 1e-4)
    B = np.zeros(n, dtype=[('p', '<u2', 3), ('t', 'u1', 2), ('n', 'i1', 3), ('g', 'u1'), ('uv', '<i2', 2), ('c', 'u1', 3), ('y', 'u1'), ('l', 'u1', 3), ('f', 'u1'), ('m', 'u1', 4)])
    B['p'] = np.round((d['P']-lo)/sp*65535); B['n'] = np.round(d['N']*127); B['uv'] = np.clip(np.round(uv*2048), -32767, 32767); B['c'] = np.round(enc(tint)*255); B['y'] = layer; B['m'] = mt
    B['l'] = np.round(np.sqrt(np.clip(L/4, 0, 1))*255); B['t'] = np.round(np.clip(np.nan_to_num(d['T'][:, :2]), 0, 2)*127); B['f'] = d['T'][:, 2]; B['g'] = d['T'][:, 3]
    h = dict(n=n, i=int(d['I'].size), lo=lo.tolist(), sp=sp.tolist(), wide=bool(n > 65535)); extra = b''
    if lm is not None: q = np.round(np.clip(lm, 0, 1)*65535).astype('<u2'); extra = q.tobytes(); h['lm'] = 1
    ix = d['I'].ravel().astype('<u4' if h['wide'] else '<u2').tobytes(); hj = json.dumps(h).encode(); hj += b' '*((4-len(hj) % 4) % 4)
    raw = struct.pack('<I', len(hj))+hj+B.tobytes()+extra+ix+b'\0'*((4-len(ix) % 4) % 4)
    import gzip; open(os.path.join(OUT, name+'.bin.gz'), 'wb').write(gzip.compress(raw, 9)); print(name, 'verts', n, 'tris', d['I'].size//3, 'KB', len(gzip.compress(raw, 9))//1024, 'light', L.max(), L.mean(), '%.0fs' % (time.time()-t0), flush=True)

world()
def new_since(b): return [o for o in sc.objects if o not in b]
if U == 'landing':
    structure(); landing(); mine = [o for o in sc.objects if o.type in ('MESH', 'FONT')]
    for o in mine:
        if o.name.split('.')[0] in ('landing_floor', 'landing_finish', 'landing_ceiling', 'door', 'door_panel'): o['cut'] = .055
    b = set(sc.objects)
    with at(0, 0, H): box('above', -HW-.28, HW+.28, 0, 3.18, -SL, 0, conc, 0)
    for s in (-1, 1): box('other_flat', *sorted((s*(SX+.4), s*HW)), 1.7, 2.9, 0, CEIL, WP['grey'], 0)
    leaves = []
    for s in (-1, 1): bb = set(sc.objects); lift_leaf(s); leaves.append(new_since(bb))
    d = collect(mine); write('landing', d, bake_vertices(d, mine))
    for s, l in zip('LR', leaves): d = collect(l); write('leaf'+s, d, bake_vertices(d, l))
    # lettering, once per floor
    for k in range(1, 6):
        b = set(sc.objects)
        for side, n in ((-1, 2*k-1), (1, 2*k)):
            with splay(side): text('no', str(n), .84 if side > 0 else LW-.84, -.0055, 1.7, .17, china, ARCH, .003, rot=(90, 0, 180))
        flag(3); text('floor_no', str(k), 0, SY-.084, TOP+.15, .19, china, ARCH, .004); flag(0)
        l = new_since(b); d = collect(l); write('no%d' % k, d, bake_vertices(d, l)); [bpy.data.objects.remove(o) for o in l]
elif U == 'car':
    structure(); landing()
    with at(0, 0, H): box('above', -HW, HW, 0, 3.18, -SL, 0, conc, 0)
    b = set(sc.objects); car(0); c = new_since(b); b = set(sc.objects); gid(1); moving_in(); gid(0); m = new_since(b)
    b = set(sc.objects)
    for i in range(9):       # folding gate: x slides by index on the page (tag tin = index/9)
        arr(i/9); x = -DW+.012+i*.017; box('gate_slat', x-.003, x+.003, SY+.1, SY+.13, .02, TOP-.02, brassd, 0)
        for z in (.45, 1.05, 1.65):
            if i < 8:
                for s in (-1, 1): o = tube('gate_link', [(x, SY+.115, z-s*.1), (x+.0001, SY+.115, z+s*.1)], .004, brass, 4); o['link'] = 1
    arr(0); gt = new_since(b)
    mir = [o for o in c if o.name.split('.')[0] == 'mirror']
    for o in mir: o['flag'] = 7
    d = collect(c); d2 = collect(m); L = bake_vertices(d, c); L2 = bake_vertices(d2, m); write('car', d, L); write('load', d2, L2)
    d = collect(gt); 
    write('gate', d, bake_vertices(d, gt))
elif U in ('roof', 'ground'):
    (roof if U == 'roof' else ground)()
    mine = [o for o in sc.objects if o.type in ('MESH', 'FONT')]; b = set(sc.objects)
    if U == 'roof': sheave(); sh = new_since(b)
    else: box('block', -HW, HW, 0, 3.18, 0, 9, conc, 0)
    d = collect(mine, .12 if U == 'roof' else .3); write(U, d, bake_vertices(d, mine))
    if U == 'roof': d = collect(sh); write('sheave', d, bake_vertices(d, sh))
elif U.startswith('things'):
    s = -1 if U[-1] == 'L' else 1; around(); b = set(sc.objects)
    # each choice is lit on its own
    door_things(s); allo = new_since(b); parts = []
    for g in range(1, 6):
        l = [o for o in allo if o.get('gid') == g]; d = collect(l); parts.append((d, bake_vertices(d, allo)))
    off = 0; J = dict(P=[], N=[], V=[], I=[], M=[], T=[]); LL = []
    for d, L in parts:
        for q in 'PNVT': J[q].append(d[q])
        J['I'].append(d['I']+off); J['M'] += d['M']; off += len(d['P']); LL.append(L)
    write(U, {q: (v if q == 'M' else np.concatenate(v)) for q, v in J.items()}, np.concatenate(LL))
else:
    n = int(U); side, wp, fl, win, fn, ext = FLATS[n]; around(n); b = set(sc.objects); sh = shell(n)
    with at(X0[side]): pass
    back_wall(0, side, WP[wp], (X0[side]+win[0], X0[side]+win[1], win[2], win[3]), True)
    if side > 0: box('sk', X0[side]-.6, HW, 2.882, 2.9, 0, .13, gloss, .005) if 0 else None
    box('skirt', *sorted((side*HW, side*(HW-.018))), 0, 2.9, 0, .13, gloss, .005)
    tout = 2
    if n not in (5, 6): 
        with at(X0[side]): 
            rx = {1: 2.3, 2: 1.4, 3: .4, 4: 1.3, 7: .63, 8: 1.8, 9: 1.7, 10: 1.2}[n]
            if n not in (1, 3): radiator(rx, 2.8, .7)
    arr(0, .55)
    with at(X0[side]): bulb(1.35, 1.35)
    with at(X0[side]):
        for (x, z, w, h) in {1: ((1.5, 1.3, .5, .6),), 2: ((.5, 1.4, .36, .46),), 3: ((1.8, 1.3, .6, .45),), 7: ((1.9, 1.5, .5, .6),), 8: ((.6, 1.4, .4, .5),), 10: ()}.get(n, ()): 
            arr(0, .5); box('ghost', x-w/2, x+w/2, 2.897, 2.899, z, z+h, M('ghostp', '#e4e0d4', .8, vary=.05), 0)
    arr(0); perm = [o for o in new_since(b) if o is not sh]; b = set(sc.objects)
    with at(X0[side]): packing(BOX) if n not in (4, 9) else None
    boxes = new_since(b); b = set(sc.objects)
    if n == 5:
        with at(-DX): baker()
    elif n == 6:
        with at(DX): plants()
    else:
        with at(X0[side]): fn()
    if ext: ext()
    if n in (4, 9): arr(.3); mat_door(side)
    elif n not in (5, 6): arr(.76); mat_door(side, C({1: '#7c3a34', 2: '#d2553a', 3: '#6d5a86', 7: '#24375c', 8: '#33668b', 10: '#2f7f9a'}[n], .95))
    arr(0); full = new_since(b); bpy.context.view_layer.update(); bare = [o for o in perm if o.get('tout', 2) < 1]
    print('objects', len(full), '%.0fs' % (time.time()-t0), flush=True)
    # pictures lie against the wall, so their shadow would be a black patch before they are hung: leave them out of the wall's light
    hung = [o for o in full if o.name.split('.')[0] in ('pic', 'pic_frame', 'dot', 'bar', 'canvas', 'sky', 'sun_')]
    if 'FULLMAP' in os.environ: save_map(bake_map(sh, 'f', boxes+bare+hung), 'light%d-full.webp' % n); sys.exit()
    if 'SHELLONLY' in os.environ: pass
    elif 'KEEPMAPS' not in os.environ: save_map(bake_map(sh, 'e', boxes+full), 'light%d-empty.webp' % n); save_map(bake_map(sh, 'f', boxes+bare+hung), 'light%d-full.webp' % n)
    parts = []
    if 'SHELLONLY' not in os.environ: d = collect(perm); parts.append((d, bake_vertices(d, perm+boxes+full)))
    if boxes and parts: d2 = collect(boxes); parts.append((d2, bake_vertices(d2, boxes+full)))
    if parts: d3 = collect(full); parts.append((d3, bake_vertices(d3, full+boxes+bare)))
    off = 0; J = dict(P=[], N=[], V=[], I=[], M=[], T=[]); LL = []
    for d, L in parts:
        for q in 'PNVT': J[q].append(d[q])
        J['I'].append(d['I']+off); J['M'] += d['M']; off += len(d['P']); LL.append(L)
    if parts: write('flat%d' % n, {q: (v if q == 'M' else np.concatenate(v)) for q, v in J.items()}, np.concatenate(LL))
    # shell: its light comes from the maps
    me = sh.data; me.calc_loop_triangles(); nl = len(me.loops); P = np.array([me.vertices[l.vertex_index].co for l in me.loops], 'f4'); N = np.zeros((nl, 3), 'f4'); mi = ['']*nl
    for p in me.polygons:
        for li in p.loop_indices: N[li] = p.normal; mi[li] = me.materials[p.material_index].name
    uv = np.zeros(nl*2, 'f4'); me.uv_layers['UVMap'].data.foreach_get('uv', uv); lm = np.zeros(nl*2, 'f4'); me.uv_layers['LM'].data.foreach_get('uv', lm)
    I = np.array([list(t.loops) for t in me.loop_triangles], 'u4')
    write('shell%d' % n, dict(P=P, N=N, V=uv.reshape(-1, 2), I=I, M=mi, T=np.array([[0, 2, 8 if 'wp_' in m else 0, 0, 0] for m in mi], 'f4')), np.ones((nl, 3), 'f4'), lm.reshape(-1, 2))
