"""Parts of the building through a block of flats. """
import sys, math, random, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from kit import *
import kit
reset()
F = '/usr/share/fonts/truetype/google-fonts/ofl/'
import glob
ARCH = os.path.join(kit.TEX, '..', 'build', 'overpass-black.ttf')
H, SL, CEIL = 2.9, .3, 2.6
SX, SY, HW = .8, 1.6, 4.9       # half width of the shaft, its front, half width of the building
FX = 1.7                        # half width of the landing at the open front
LW = math.hypot(FX-SX, SY); ANG = math.degrees(math.atan2(SY, -(FX-SX)))
DX = HW-4.1                     # flats are laid out for a 4.1 m half width, then moved out
rnd = random.Random(3)

# ---------- surfaces ----------
M = lambda n, *a, **k: mat(n, *a, **k)
brick = M('brick', img='brick.png', size=.9, rough=.85, img_bump=.004)
conc = M('concrete', img='concrete.png', size=.8, rough=.55, bump=.0006, bscale=90)
terr = M('terrazzo', img='terrazzo.png', size=1.2, rough=.16, coat=.3)
tileg = M('tile_green', img='tile_green.png', size=.9, rough=.1, img_bump=.0022, coat=.5)
tilew = M('tile_white', img='tile_white.png', size=.9, rough=.12, img_bump=.002, coat=.4)
cream = M('cream', '#efe3c9', .6, vary=.05, bump=.0006, bscale=130)
ceil_m = M('ceiling', '#f1ece0', .8, vary=.04, bump=.0005, bscale=120)
gloss = M('gloss', '#f2ead8', .28, bump=.0003, bscale=40)
red = M('liftred', '#d2452a', .3, coat=.25, bump=.0002, bscale=70)
redd = M('liftred_dark', '#a8341f', .35)
brass = M('brass', '#c9973f', .24, 1, vary=.12); brassd = M('brass_worn', '#a87a34', .38, 1, vary=.2)
steel = M('steel', '#a9acad', .3, 1); iron = M('iron', '#2b2927', .5, .6); black = M('black', '#1c1a19', .4)
rubber = M('rubber', '#5b2a24', .6); walnut = M('walnut', img='walnut.png', size=.8, rough=.3, coat=.35)
oak = M('oak', img='oak.png', size=.7, rough=.45); ply = M('ply', img='ply.png', size=.8, rough=.6)
mirror = M('mirror', '#eef0ee', .015, 1); glass = M('glass', '#ffffff', .03, trans=1); wired = M('wired', '#c9d6cf', .25, trans=.75)
glow = M('glow', '#ffe0ab', emit=5.5); glow2 = M('glow_soft', '#ffd9a0', emit=3); num = M('num', '#ff9f2e', emit=1.6)
boards = M('boards', img='boards.png', size=1.6, rough=.38, img_bump=.001, coat=.1); old = M('boards_old', img='boards_old.png', size=1.6, rough=.65, img_bump=.0015)
lino = M('lino', img='lino.png', size=1.2, rough=.25, coat=.15)
WP = {k: M('wp_'+k, img='wp_%s.png' % k, size=.8, rough=.75, bump=.0003, bscale=200) for k in ('blue', 'green', 'brown', 'grey')}
WP['baker'] = M('wp_baker', img='wp_baker.png', size=.62, rough=.75); WP['plants'] = M('wp_plants', img='wp_plants.png', size=.52, rough=.75)
view = M('view', img='view.png', size=(4.2, 2.1), emit=.8); card = M('card', img='card.png', size=.6, rough=.85); tape = M('tape', '#cdb48a', .3)
coir = M('coir', img='coir.png', size=.5, rough=1, bump=.006, bscale=260)
white = M('enamel', '#f4f0e6', .18, coat=.4); china = M('china', '#f3ede0', .15, coat=.5); terra = M('terracotta', '#bd6a43', .8, vary=.14, bump=.0008, bscale=90)
soil = M('soil', '#3a2a20', 1, bump=.006, bscale=120); linen = M('linen', '#e9dfcb', .9, sheen=.3, bump=.0005, bscale=500)
paper = M('paper', '#f1ead9', .9)

def panel(n, x0, x1, z0, z1, y0, y1, m, hole=None, **k):
    """Wall panel in the local x/z plane, optionally with a rectangular opening."""
    if not hole: return box(n, x0, x1, y0, y1, z0, z1, m, 0, **k)
    a, b, c, d = hole
    for p in ((x0, a, z0, z1), (b, x1, z0, z1), (a, b, z0, c), (a, b, d, z1)):
        if p[1]-p[0] > .002 and p[3]-p[2] > .002: box(n, p[0], p[1], y0, y1, p[2], p[3], m, 0, **k)

def frame(n, x0, x1, z0, z1, w, y0, y1, m, bev=.004, bottom=True):
    """Four pieces that meet but never share a face."""
    box(n, x0, x1, y0, y1, z1-w, z1, m, bev)
    if bottom: box(n, x0, x1, y0, y1, z0, z0+w, m, bev)
    for a, b in ((x0, x0+w), (x1-w, x1)): box(n, a, b, y0+.001, y1-.001, z0+(w if bottom else 0), z1-w, m, bev)

def on_surface(txt, ob, y_from, lift=.0015):
    """Lay flat lettering onto a rounded object by firing rays at it along +Y."""
    dg = bpy.context.evaluated_depsgraph_get(); src = txt.evaluated_get(dg); me = bpy.data.meshes.new_from_object(src); ev = ob.evaluated_get(dg)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .01], cuts=3); bmesh.ops.triangulate(bm, faces=bm.faces)
    inv = ev.matrix_world.inverted(); W = txt.matrix_world
    for v in bm.verts:
        p = W @ v.co; o = inv @ Vector((p.x, y_from, p.z)); hit, loc, _, _ = ev.ray_cast(o, (inv.to_3x3() @ Vector((0, 1, 0))).normalized())
        if hit: q = ev.matrix_world @ loc; v.co = Vector((p.x, q.y-lift, p.z))
        else: v.co = p
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(txt.name+'_m', me); bpy.context.scene.collection.objects.link(o); bpy.data.objects.remove(txt); return o

def splay(side):
    """Local frame along the slanted landing wall; +y is the landing, returns distance of the door centre."""
    return at(FX, 0, 0, ANG) if side > 0 else at(-SX, SY, 0, -ANG)

T = .15
def landing_wall(side, wp, door_m, number, web=False):
    dc = .84 if side > 0 else LW-.84; W2 = .43; DH = 2.06
    ext = T*(FX-SX)/SY       # the wall runs past the front line, then is trimmed by its own mitre
    with splay(side):
        # brick core, with a mitred end so the cut face is flush with the slab
        front = 0 if side > 0 else LW; s = 1 if side > 0 else -1
        ins = front - s*ext
        a, b = sorted((dc-W2, dc+W2))
        pier = [(front, 0), (ins, -T), (dc-s*W2, -T), (dc-s*W2, 0)]
        prism('wall_pier', pier, -.02, CEIL, brick, 0)
        far = LW if side > 0 else 0
        panel('wall_back', *sorted((dc+s*W2, far)), 0, CEIL, -T, 0, brick); panel('wall_over', a, b, DH, CEIL, -T, 0, brick)
        # finishes: tiles and paint on the landing, wallpaper in the flat
        lo, hi = 0.0, LW
        for (z0, z1, m, t) in ((0, 1.35, tileg, .014), (1.35, 1.385, redd, .022), (1.385, CEIL, cream, .01)):
            panel('landing_finish', lo, hi, z0, z1, 0, t, m, (a, b, z0, min(z1, DH)) if z0 < DH else None)
        if web: flag(0)
        l2, h2 = (ins, LW+.1) if side > 0 else (-.1, ins)
        if not web: panel('flat_finish', l2, h2, 0, CEIL, -T-.01, -T, wp, (a, b, 0, DH))
        for q in () if web else ((l2, a-.07), (b+.07, h2)): box('skirting', q[0], q[1], -T-.028, -T-.01, 0, .13, gloss, .006)
        # frame and door
        for y0, y1 in ((-.002, .04),) if web else ((-.002, .04), (-T-.036, -T)):
            frame('architrave', a-.07, b+.07, 0, DH+.075, .075, y0, y1, gloss, .006, False)
        for q in ((a, a+.005), (b-.005, b)): box('lining', q[0], q[1], -T, .0, 0, DH, gloss, 0)
        box('lining', a, b, -T, .0, DH-.004, DH, gloss, 0)
        if web: flag(1 if side < 0 else 2)
        box('door', a+.006, b-.006, -.06, -.014, .008, DH-.005, door_m, .004)
        for z0, z1 in ((.18, .82), (1.16, 1.9)):
            for x0, x1 in ((a+.1, dc-.035), (dc+.035, b-.1)):
                box('door_panel', x0, x1, -.018, -.006, z0, z1, door_m, .011, segs=3)
        if web: flag(0)
        kx = a+.09 if side > 0 else b-.09        # handle on the lift side or front side
        with at(kx, -.014, 1.0): 
            with at(tilt=-90): lathe('knob', [(0, 0), (.03, 0), (.03, .004), (.011, .008), (.011, .03), (.03, .042), (.031, .055), (.02, .066), (0, .068)], brass)
        box('letterplate', dc-.135, dc+.135, -.014, -.004, .97, 1.05, brass, .004); box('letterflap', dc-.112, dc+.112, -.006, .001, .985, 1.03, brassd, .004)
        with at(dc, -.013, 1.52):
            with at(tilt=-90): lathe('spyhole', [(0, 0), (.013, 0), (.013, .005), (.006, .007), (0, .005)], brass)
        if number: text('door_no', str(number), dc, -.0055, 1.7, .16, china, ARCH, .003, rot=(90, 0, 180))
        box('threshold', a, b, -T, .01, 0, .012, brassd, .003)
        box('bell', *( (b+.12, b+.17) if side > 0 else (a-.17, a-.12)), .01, .026, 1.42, 1.5, china, .006)
    return

def shell(k, wpL, wpR, floorL, floorR):
    z = k*H
    with at(0, 0, z):
        # slab: concrete cut edge, with the shaft left open
        box('slab_front', -HW-.28, HW+.28, 0, SY, -SL, -.02, conc, .004)
        for s in (-1, 1):
            x0, x1 = sorted((s*(SX+.12), s*(HW+.28))); box('slab_side', x0, x1, SY, 3.18, -SL, -.02, conc, 0)
            fl = floorL if s < 0 else floorR
            # floor finish of the flat follows the slanted wall
            e = FX+T*LW/SY; pts = [(s*HW, .002), (s*e, .002), (s*(SX+.16), SY+.05), (s*(SX+.12), 2.9), (s*HW, 2.9)]
            prism('flat_floor', pts, -.02, 0, fl, 0)
            prism('flat_ceiling', pts, CEIL-.012, CEIL, ceil_m, 0)
            box('outer_wall', *sorted((s*(HW+.012), s*(HW+.28))), 0, 3.18, -.02, CEIL, brick, 0)
            box('outer_finish', *sorted((s*HW, s*(HW+.012))), 0, 2.9, 0, CEIL, wpL if s < 0 else wpR, 0)
            box('skirting', *sorted((s*HW, s*(HW-.018))), 0, 2.9, 0, .13, gloss, .006)
            box('shaft_wall', *sorted((s*SX, s*(SX+.11))), SY, 3.18, 0, CEIL, brick, 0)
            box('shaft_finish', *sorted((s*(SX+.11), s*(SX+.12))), SY, 2.9, 0, CEIL, wpL if s < 0 else wpR, 0)
        prism('landing_floor', [(-FX, 0), (FX, 0), (SX, SY), (-SX, SY)], -.02, 0, terr, 0)
        box('nosing', -FX, FX, -.006, .03, -.022, .003, brass, .002)
        prism('landing_ceiling', [(-FX, 0), (FX, 0), (SX, SY), (-SX, SY)], CEIL-.012, CEIL, ceil_m, 0)
        box('shaft_back', -SX, SX, 3.0, 3.18, -SL, CEIL, M('shaft', '#6d655c', .9, vary=.2), 0)

def back_wall(k, side, wp, win, web=False):
    """Back wall of a flat with a window; win = (x0, x1, z0, z1)."""
    x0, x1 = (SX+.11, HW+.28) if side > 0 else (-HW-.28, -SX-.11)
    f0, f1 = (SX+.12, HW) if side > 0 else (-HW, -SX-.12)
    a, b, c, d = win
    with at(0, 0, k*H):
        if not web: panel('back_brick', x0, x1, 0, CEIL, 2.912, 3.18, brick, win); panel('back_finish', f0, f1, 0, CEIL, 2.9, 2.912, wp, win)
        for q in ((f0, f1),): box('skirting', q[0], q[1], 2.882, 2.9, 0, .13, gloss, .006)
        # frame, casements, sill
        frame('win_frame', a, b, c, d, .045, 2.95, 3.02, gloss, .005)
        mx = (a+b)/2
        for l, r in ((a+.045, mx), (mx, b-.045)):
            frame('casement', l+.001, r-.001, c+.046, d-.046, .04, 2.962, 3.005, gloss, .005); box('glazing', l+.041, r-.041, 2.968, 3.0, d-.42, d-.395, gloss, .004)
        box('sill', a-.06, b+.06, 2.78, 2.96, c-.035, c, gloss, .008)
        frame('win_arch', a-.055, b+.055, c, d+.055, .055, 2.885, 2.905, gloss, .005, False)
        for q in ((a-.002, a+.004, c, d), (b-.004, b+.002, c, d), (a, b, d-.004, d+.002), (a, b, c-.002, c+.004)): box('reveal', q[0], q[1], 2.9, 3.17, q[2], q[3], gloss, 0)
        with at((a+b)/2, 3.5, .35): box('view', -(b-a)/2-.22, (b-a)/2+.22, 0, .01, .01, 2.09, view, 0)

def radiator(x, y, w, m=None):
    m = m or gloss; n = int(w/.055)
    for i in range(n): cbox('rad_fin', x-w/2+(i+.5)*w/n, y, .12, w/n*.72, .09, .55, m, .012, segs=3)
    for z in (.17, .62): box('rad_rail', x-w/2, x+w/2, y-.02, y+.02, z-.02, z+.02, m, .01)
    tube('rad_pipe', [(x+w/2, y, .17), (x+w/2+.06, y, .17), (x+w/2+.06, y, 0)], .009, brassd, smooth_path=2)

# ---------- the lift ----------
def bars(x0, x1, y, z0, z1, gap=.042, m=red):
    n = max(1, round((x1-x0)/gap))
    for i in range(1, n): 
        x = x0+(x1-x0)*i/n; tube('cage_bar', [(x, y, z0), (x, y, z1)], .0045, m, 6)
    for z in [z0+(z1-z0)*f for f in (.18, .82)]: box('cage_rail', x0, x1, y-.006, y+.006, z-.009, z+.009, m, .002)
    # small collars where bars and rails meet
    for i in range(1, n, 2):
        x = x0+(x1-x0)*i/n
        for z in [z0+(z1-z0)*f for f in (.18, .82)]: cbox('cage_knot', x, y, z-.013, .016, .02, .026, m, .004)

DW, TOP = .4, 2.12
def lift_front():
    y = SY; dw = DW; top = TOP
    for x in (-SX+.03, SX-.03, -dw-.03, dw+.03): box('cage_post', x-.03, x+.03, y-.035, y+.035, 0, CEIL, red, .006)
    for z in (.0, 1.0, top, CEIL-.06):
        for s in (-1, 1): box('cage_cross', *sorted((s*(dw+.06), s*(SX-.06))), y-.028, y+.028, z, z+.06, red, .005)
    for s in (-1, 1):
        q = sorted((s*(dw+.06), s*(SX-.06))); bars(q[0], q[1], y, 1.06, top); bars(q[0], q[1], y, top+.06, CEIL-.06)
        box('cage_kick', q[0], q[1], y-.008, y+.008, .06, 1.0, red, .002); box('cage_kick_panel', q[0]+.03, q[1]-.03, y-.018, y-.006, .13, .93, red, .009, segs=3)
    box('header', -dw-.03, dw+.03, y-.075, y+.05, top, top+.3, red, .012, segs=3); box('header_trim', -dw+.03, dw-.03, y-.082, y-.07, top+.045, top+.255, black, .006)
    for s, d in ((-1, 1), (1, -1)):
        flag(4 if d > 0 else 5)
        with at(s*.24, y-.084, top+.15):
            with at(tilt=90): prism('arrow', [(-.045, -.03*d), (.045, -.03*d), (0, .045*d)], -.003, .003, china, .001)
    flag(0)
    box('header_top', -dw-.03, dw+.03, y-.03, y+.03, CEIL-.06, CEIL, red, .005); bars(-dw, dw, y, top+.3, CEIL-.06, .042)
    box('sill_plate', -SX, SX, y-.03, y+.09, -.02, .006, steel, .002)
    box('call_plate', SX-.245, SX-.155, y-.05, y-.034, 1.02, 1.2, brass, .004)
    flag(6)
    with at(SX-.2, y-.05, 1.11):
        with at(tilt=90): lathe('call_btn', [(0, 0), (.02, 0), (.02, .006), (.016, .01), (0, .011)], china)
    flag(0)
def lift_leaf(s):
    y = SY+.05; x0, x1 = sorted((s*.002, s*(DW+.02))); m = (x0+x1)/2
    panel('leaf', x0, x1, .012, TOP+.02, y-.012, y+.012, red, (m-.075, m+.075, .95, 1.85)); box('leaf_glass', m-.08, m+.08, y, y+.004, .945, 1.855, M('wiredw', '#8fa09a', .2), 0)
    frame('glass_trim', m-.095, m+.095, .93, 1.87, .025, y-.02, y-.01, brass, .003); box('kickplate', x0+.02, x1-.02, y-.017, y-.011, .03, .24, brassd, .002)
    tube('pull', [(s*.05, y-.012, 1.0), (s*.05, y-.05, 1.0), (s*.05, y-.05, 1.25), (s*.05, y-.012, 1.25)], .008, brass, 8, 1)

def car(z):
    w, y0, y1, h = .64, SY+.1, 2.86, 2.2
    with at(0, 0, z):
        box('car_floor', -w, w, y0, y1, -.06, 0, rubber, 0); box('car_sill', -w, w, y0-.02, y0+.03, -.02, .004, steel, .002)
        for i in range(24): box('floor_rib', -w+.02+i*.0525, -w+.04+i*.0525, y0+.04, y1, 0, .003, rubber, .001)
        box('car_back', -w, w, y1, y1+.03, 0, h, walnut, 0)
        for s in (-1, 1): box('car_side', *sorted((s*w, s*(w+.03))), y0, y1, 0, h, walnut, 0)
        box('car_top', -w, w, y0, y1, h, h+.05, gloss, 0); box('car_front', -w, w, y0, y0+.03, h-.09, h, walnut, .003)
        # brass strips between the panels
        for x in (-w/3*1.0, w/3): box('strip', x-.006, x+.006, y1-.006, y1, .1, h, brass, .002)
        for s in (-1, 1):
            for yy in (y0+.36, y0+.74): box('strip', *sorted((s*w, s*(w-.006))), yy-.006, yy+.006, .1, h, brass, .002)
            box('car_skirt', *sorted((s*w, s*(w-.012))), y0, y1, 0, .1, steel, .002)
        box('car_skirt', -w, w, y1-.012, y1, 0, .1, steel, .002)
        # mirror
        box('mirror_frame', -.47, .47, y1-.024, y1-.004, .98, 1.98, brass, .01, segs=3); box('mirror', -.45, .45, y1-.027, y1-.02, 1.0, 1.96, mirror, 0)
        # handrail
        yy = y1-.075; tube('rail', [(-w+.06, y0+.15, .9), (-w+.06, yy, .9), (w-.06, yy, .9), (w-.06, y0+.15, .9)], .016, brass, 14)
        for p in ((-.4, yy, 0), (.4, yy, 0)): tube('rail_leg', [(p[0], yy, .9), (p[0], y1, .9)], .009, brass)
        # ceiling light: a round frosted dish
        lathe('car_lamp_rim', [(.27, 0), (.285, -.012), (.27, -.03), (.25, -.03), (.25, 0)], brass, 0, (y0+y1)/2, h)
        lathe('car_lamp', [(0, -.05), (.12, -.046), (.2, -.034), (.25, -.012), (.25, 0)], glow, 0, (y0+y1)/2, h)
        light('car_light', 0, (y0+y1)/2, h-.12, 21, '#ffd49a', .2)
        # buttons on the right wall, seen at an angle
        with at(w, y0+.2, 0, 90):
            box('btn_plate', -.075, .075, .0, .008, .95, 1.6, brass, .004)
            for i in range(8):
                with at((-.03, .03)[i % 2], .008, 1.12+(i//2)*.1):
                    with at(tilt=-90): lathe('btn', [(0, 0), (.019, 0), (.019, .006), (.015, .009), (0, .01)], num if i == 6 else china)

def moving_in():
    """What the next neighbour has in the lift."""
    y = 2.42
    with at(.23, y, 0, 6): crate(0, 0, 0, .56, .42, .4)
    with at(.17, y+.02, .402, -9): crate(0, 0, 0, .4, .32, .28, label=False)
    with at(.2, y, .685): lamp_table(0, 0, 0, .8)
    with at(-.2, y+.2, 0, 0, -4, 0):
        cyl('rolled_rug', 0, 0, .004, .085, 1.35, M('rugroll', '#2c6a65', .95, sheen=.4, vary=.1, bump=.002, bscale=200), 36, .01)
        for z in (.35, 1.0): lathe('rug_string', [(.087, 0), (.09, .004), (.087, .008)], linen, 0, 0, z)
        for i in range(1, 5): lathe('rug_end', [(.085-i*.017, 0), (.082-i*.017, .003), (.079-i*.017, 0)], linen, 0, 0, 1.354)

def crate(x, y, z, w, d, h, label=True, m=None):
    m = m or card
    cbox('box', x, y, z, w, d, h, m, .006); box('tape', x-.028, x+.028, y-d/2-.0012, y+d/2+.0012, z+h-.09, z+h+.0012, tape, .0005)
    if label:
        box('label', x-w*.36, x-w*.05, y-d/2-.0016, y-d/2, z+h*.32, z+h*.62, paper, 0)
        for i in range(3): box('scribble', x-w*.33, x-w*(.1+.05*i), y-d/2-.0022, y-d/2-.0014, z+h*(.38+.07*i), z+h*(.395+.07*i), black, 0)
        for s in (-1, 1): box('hand_hole', *sorted((x+w*.15, x+w*.36)), y-d/2-.001, y-d/2+.002, z+h*.68, z+h*.76, black, .01)

def lamp_table(x, y, z, s=1, on=False):
    with at(x, y, z, scale=s):
        lathe('lamp_base', [(0, 0), (.07, 0), (.075, .01), (.045, .03), (.075, .08), (.08, .12), (.05, .18), (.014, .21), (.012, .28), (0, .28)], M('lampblue', '#d79a2b', .2, coat=.5))
        lathe('lamp_shade', [(.14, .24), (.085, .43), (.083, .43), (.138, .24)], M('shade', '#f0dfba', .9, trans=.25))

# ---------- shared small things ----------
def globe(x, y, z, r=.17, power=26):
    lathe('dish_rim', [(r*1.0, 0), (r*1.06, -.012), (r*1.04, -.03), (r*.95, -.034), (r*.95, 0)], brass, x, y, z)
    lathe('dish', [(0, -.075), (r*.45, -.07), (r*.8, -.05), (r*.95, -.028), (r*.95, 0)], glow, x, y, z)
    light('dish_light', x, y, z-.13, power, '#ffd9a0', .13)

def mat_door(side, m=None):
    dc = .84 if side > 0 else LW-.84
    with splay(side): 
        with at(dc, .33, 0, rnd.uniform(-3, 3)): cbox('doormat', 0, 0, 0, .62, .38, .018, coir, .006); cbox('mat_band', 0, 0, .0175, .54, .3, .0015, m or redd, 0); cbox('mat_mid', 0, 0, .0185, .5, .26, .0015, coir, 0)

def pot(x, y, z, r, h, m=terra, saucer=True):
    if saucer: lathe('saucer', [(0, 0), (r*.85, 0), (r*1.05, .02), (r*1.0, .02), (r*.8, .006), (0, .006)], m, x, y, z)
    lathe('pot', [(0, .006), (r*.72, .006), (r*.95, h*.8), (r*1.06, h*.8), (r*1.08, h), (r*.96, h), (r*.92, h*.88), (0, h*.88)], m, x, y, z)
    lathe('soil', [(0, h*.92), (r*.5, h*.905), (r*.93, h*.885)], soil, x, y, z, 24)
    return z+h*.9

LEAF = [M('leaf%d' % i, c, .38, sss=.12, vary=.12, coat=.12) for i, c in enumerate(('#2f6b35', '#3d7d3a', '#5b9440', '#24573a', '#7aa84b'))]
stem_m = M('stem', '#5b7a3a', .6); bark = M('bark', '#7a5b3f', .9)

def P_monstera(x, y, z, r=.17, h=.26, n=9, size=.4, m=terra, seed=1, tall=.75):
    top = pot(x, y, z, r, h, m); g = random.Random(seed)
    for i in range(n):
        a = i*2.4+g.uniform(-.3, .3); t = (i+.5)/n; L = tall*(1.05-.55*t)*g.uniform(.85, 1.1); lean = .18+.62*t
        d = Vector((math.cos(a)*lean, math.sin(a)*lean, 1)).normalized(); b = Vector((x, y, top)); e = b+d*L+Vector((math.cos(a), math.sin(a), 0))*.08
        tube('stalk', [b, b+d*L*.6, e], [.008, .005], stem_m, 7, 2)
        out = Vector((math.cos(a), math.sin(a)-.35, -.22+.5*(1-t)*0))
        monstera('monstera', e, out, size*(1-.35*t)*g.uniform(.85, 1.1), g.choice(LEAF[:4]), g.uniform(-.3, .3))
def P_snake(x, y, z, r=.1, h=.16, n=11, L=.55, m=china, seed=2):
    top = pot(x, y, z, r, h, m); g = random.Random(seed)
    for i in range(n):
        a = g.uniform(0, 6.3); q = r*.6*math.sqrt(g.random()); d = (math.cos(a)*.16, math.sin(a)*.16, 1)
        leaf('sword', (x+math.cos(a)*q, y+math.sin(a)*q, top-.02), d, L*g.uniform(.6, 1.1), .06, g.choice((LEAF[3], LEAF[0], LEAF[4])), 0, .35, 'sword', g.uniform(-1.5, 1.5))
def P_rubber(x, y, z, r=.16, h=.24, tall=1.2, m=terra, seed=3, n=17):
    top = pot(x, y, z, r, h, m); g = random.Random(seed)
    tube('trunk', [(x, y, top), (x+.02, y, top+tall*.5), (x-.01, y+.02, top+tall)], [.014, .007], bark, 8, 2)
    for i in range(n):
        t = .22+.78*i/n; a = i*2.4; b = (x+.02*math.sin(t*3), y, top+tall*t); up = .35+.7*t
        leaf('rubber', b, (math.cos(a), math.sin(a), up), .3*(1.15-.4*t), .15, g.choice((LEAF[3], LEAF[0], LEAF[1])), 1.5, .25, 'oval', g.uniform(-.7, .7))
    leaf('rubber', (x-.01, y+.02, top+tall), (.1, 0, 1), .16, .04, LEAF[2], 0)
def P_trail(x, y, z, r=.1, h=.13, n=11, drop=.7, m=china, seed=4, hang=0, fan=None):
    top = pot(x, y, z, r, h, m, saucer=not hang); g = random.Random(seed)
    if hang:
        for i in range(3):
            a = i*2.094; tube('hanger', [(x+math.cos(a)*r*1.05, y+math.sin(a)*r*1.05, z+h*.9), (x, y, z+h+hang*.45), (x, y, z+h+hang)], .0025, linen, 5)
        lathe('hook', [(0, 0), (.012, 0), (.012, .015), (0, .015)], brass, x, y, z+h+hang-.012)
    for i in range(n):
        a = g.uniform(*fan) if fan else i*6.28/n+g.uniform(-.2, .2); L = drop*g.uniform(.35, 1); R = r*g.uniform(1.15, 1.6)
        p = [Vector((x+math.cos(a)*r*.5, y+math.sin(a)*r*.5, top)), Vector((x+math.cos(a)*r, y+math.sin(a)*r, top+.035)), Vector((x+math.cos(a)*R, y+math.sin(a)*R, top-.04))]
        K = max(2, int(L/.055))
        for q in range(K): p.append(p[-1]+Vector((g.uniform(-.014, .014), g.uniform(-.014, .014), -.055)))
        tube('vine', p, .0022, stem_m, 5, 1)
        for q in range(1, len(p)):
            b = a+(1 if q % 2 else -1)*g.uniform(.5, 1.2); s = g.uniform(.055, .085)*(1.1-.35*q/len(p))
            leaf('pothos', p[q], (math.cos(b), math.sin(b), -.15), s, s*.8, g.choice((LEAF[2], LEAF[4], LEAF[1])), 1.0, .2, 'heart', g.uniform(-.4, .4))
def P_fern(x, y, z, r=.12, h=.15, n=20, L=.42, m=china, seed=5):
    top = pot(x, y, z, r, h, m); g = random.Random(seed)
    for i in range(n):
        a = i*2.4; up = g.uniform(.5, 1.8); ln = L*g.uniform(.7, 1.05); d = Vector((math.cos(a), math.sin(a), up)).normalized(); p = [Vector((x, y, top))]; K = 11
        for q in range(K): d = (d+Vector((0, 0, -.13-.02*q))).normalized(); p.append(p[-1]+d*ln/K)
        tube('frond', p, [.003, .001], stem_m, 5)
        for q in range(2, K+1):
            t = (p[q]-p[q-1]).normalized(); s = t.cross(Vector((0, 0, 1))).normalized(); w = .085*math.sin(math.pi*(q/K)**.7*.93)+.012
            for e in (-1, 1): leaf('pinna', p[q], s*e+t*.45, w, .021, LEAF[1+(i+q) % 2 if i % 3 else 4], .5, .1)
def P_cactus(x, y, z, r=.06, h=.08, tall=.22, m=terra):
    top = pot(x, y, z, r, h, m); cm = M('cactus', '#4f8052', .6, sss=.1)
    lathe('cactus', [(0, 0), (.032, .01), (.04, tall*.4), (.036, tall*.8), (.02, tall*.97), (0, tall)], cm, x, y, top-.01, 24)
    lathe('cactus', [(0, 0), (.014, .01), (.017, .05), (0, .075)], cm, x+.043, y, top+tall*.45, 16)

# ---------- flat 5: the baker ----------
crust = M('crust', '#c98a48', .78, vary=.55, vscale=13, sss=.03, bump=.006, bscale=48, dust=.5); crustd = M('crust_dark', '#a4622a', .74, vary=.55, vscale=15, bump=.006, bscale=52, dust=.35)
crumb = M('flourmark', '#f0dfbd', .95, bump=.002, bscale=120); dough = M('dough', '#f1e2c2', .6, sss=.4); flour = M('flour', '#fbf6ea', 1, bump=.003, bscale=150)
def loaf(x, y, z, kind='bloomer', turn=0, s=1, seed=0):
    with at(x, y, z, turn, scale=s):
        g = seed*1.7
        if kind == 'round':
            soft('boule', 0, 0, 0, .23, .23, .12, crust, .95, .012, 3, g)
            for a in (0, 90):
                with at(0, 0, .0, a+20): tube('score', [(-.07, 0, .108), (0, 0, .1235), (.07, 0, .108)], [.006, .006], crumb, 8, 2)
        elif kind == 'tin':
            soft('tin_loaf', 0, 0, 0, .23, .11, .1, crust, .3, .006, 3, g); soft('tin_top', 0, 0, .055, .245, .13, .08, crustd, .75, .008, 3, g+2)
        elif kind == 'baguette':
            soft('baguette', 0, 0, 0, .56, .075, .06, crust, .75, .006, 3, g)
            for i in range(5): tube('score', [(-.2+i*.09, -.018, .058), (-.17+i*.09, .018, .058)], [.006, .003], crumb, 8)
        else:
            soft('bloomer', 0, 0, 0, .3, .14, .1, crust if seed % 2 else crustd, .85, .009, 3, g)
            for i in range(4): tube('score', [(-.1+i*.065, -.035, .093), (-.075+i*.065, .03, .096)], [.007, .004], crumb, 8)

def jar(x, y, z, r, h, fill, lid=red):
    cyl('jar_fill', x, y, z+.004, r*.92, h*.72, fill, 28, .004); lathe('jar', [(r, 0), (r, h*.82), (r*.8, h*.9)], glass, x, y, z); cyl('jar_lid', x, y, z+h*.88, r*.86, h*.13, lid, 28)
def tin(x, y, z, r, h, m): cyl('tin', x, y, z, r, h*.88, m, 32); cyl('tin_lid', x, y, z+h*.88, r*1.03, h*.12, m, 32, .004); lathe('tin_knob', [(0, 0), (.01, 0), (.013, .012), (0, .018)], brass, x, y, z+h)

def baker():
    blue = M('cab', '#8fb9b6', .35, bump=.0003, bscale=50, coat=.15); top = M('worktop', img='ply.png', size=.9, rough=.35, coat=.2)
    wall = 2.9; y0 = 2.32
    # units along the back wall, with the oven between
    def unit(x0, x1, drawers=False):
        box('unit', x0, x1, y0+.03, wall, .09, .87, blue, .003); box('plinth', x0, x1, y0+.09, wall, 0, .09, black, 0)
        n = max(1, round((x1-x0)/.45)); w = (x1-x0)/n
        for i in range(n):
            a = x0+i*w
            if drawers and i == n-1:
                for z0, z1 in ((.1, .36), (.37, .63), (.64, .86)): box('drawer', a+.005, a+w-.005, y0+.01, y0+.032, z0, z1, blue, .005); tube('cup', [(a+w/2-.05, y0+.008, (z0+z1)/2), (a+w/2-.05, y0-.018, (z0+z1)/2), (a+w/2+.05, y0-.018, (z0+z1)/2), (a+w/2+.05, y0+.008, (z0+z1)/2)], .006, brass, 8, 1)
            else:
                box('cab_door', a+.005, a+w-.005, y0+.01, y0+.032, .1, .86, blue, .005); box('cab_field', a+.06, a+w-.06, y0+.003, y0+.012, .17, .79, blue, .008)
                lathe('cab_knob', [(0, 0), (.012, 0), (.016, .016), (0, .02)], brass, a+(w-.05 if i % 2 == 0 else .05), y0, .72)
    arr(.30); unit(-4.08, -2.86); unit(-2.1, -1.2, True)
    box('worktop', -4.095, -2.86, y0-.01, wall, .87, .91, top, .006); box('worktop', -2.1, -1.16, y0-.01, wall, .87, .91, top, .006)
    panel('splash', -4.095, -.93, .91, 1.3, 2.886, 2.9, tilew)
    # oven, glowing, with loaves on both racks
    ox = -2.48; arr(.34)
    with at(ox, 0, 0):
        w = .37
        panel('oven_body', -w, w, .06, .9, y0-.02, y0+.02, white, (-.29, .29, .2, .68)); box('oven_shell', -w, w, y0+.45, wall, .06, .9, white, 0)
        for s in (-1, 1): box('oven_side', *sorted((s*w, s*(w-.07))), y0, wall, .06, .9, white, 0)
        box('oven_in', -.3, .3, y0+.42, y0+.44, .15, .72, M('ovenback', '#6b4024', .6), 0); box('oven_base', -.3, .3, y0, y0+.44, .15, .2, iron, 0); box('oven_roof', -.3, .3, y0, y0+.44, .68, .72, iron, 0)
        box('hob', -w, w, y0-.02, wall, .9, .93, white, .008); box('hob_back', -w, w, 2.85, 2.886, .93, 1.16, white, .01)
        for z in (.27, .47):
            for i in range(12): tube('rack', [(-.28+i*.051, y0+.03, z), (-.28+i*.051, y0+.4, z)], .003, steel, 6)
            tube('rack', [(-.29, y0+.05, z), (.29, y0+.05, z)], .004, steel, 6)
            for i in range(2): loaf(-.135+i*.27, y0+.2, z+.004, 'round' if z < .4 else 'tin', 10*i+(90 if z > .4 and i else 0)*0, 1, i+int(z*10))
        light('oven_light', 0, y0+.12, .655, 7, '#ff9a42', .05); light('oven_light2', 0, y0+.1, .44, 3, '#ff8a35', .04)
        frame('oven_door', -.33, .33, .16, .72, .055, y0-.05, y0-.02, white, .006)
        box('oven_glass', -.275, .275, y0-.04, y0-.034, .21, .67, glass, 0)
        tube('oven_handle', [(-.26, y0-.05, .755), (-.26, y0-.09, .755), (.26, y0-.09, .755), (.26, y0-.05, .755)], .011, brass, 12, 1)
        for i in range(5):
            with at(-.26+i*.13, y0-.02, .83): 
                with at(tilt=90): lathe('dial', [(0, 0), (.026, 0), (.026, .008), (.02, .012), (.018, .028), (0, .028)], red if i == 2 else black)
        for x, y in ((-.17, 2.48), (.17, 2.48), (-.17, 2.72), (.17, 2.72)): lathe('ring', [(.075, 0), (.08, .006), (.075, .012), (.05, .012), (.045, 0)], iron, x, y, .93)
        # kettle
        lathe('kettle', [(0, 0), (.09, 0), (.1, .02), (.095, .08), (.06, .135), (.03, .145), (0, .147)], red, .17, 2.6, .945); lathe('kettle_knob', [(0, 0), (.012, 0), (.014, .015), (0, .02)], black, .17, 2.6, 1.09)
        tube('kettle_handle', [(.09, 2.6, 1.05), (.1, 2.6, 1.17), (.24, 2.6, 1.17), (.25, 2.6, 1.05)], .008, black, 10, 2); tube('spout', [(.24, 2.55, 1.0), (.3, 2.52, 1.06), (.31, 2.51, 1.08)], [.018, .01], red, 10, 1)
    arr(.38)
    # sink and tap under the window
    box('sink', -3.72, -3.2, y0+.06, y0+.46, .905, .918, white, .012); box('sink_in', -3.68, -3.24, y0+.1, y0+.42, .915, .9195, M('sinkin', '#cfcabd', .2), .01)
    tube('tap', [(-3.46, 2.82, .91), (-3.46, 2.82, 1.16), (-3.46, 2.7, 1.2), (-3.46, 2.6, 1.16), (-3.46, 2.59, 1.1)], .011, brass, 12, 2)
    for s in (-1, 1): lathe('tap_head', [(0, 0), (.014, 0), (.014, .05), (.025, .06), (.02, .075), (0, .075)], brass, -3.46+s*.1, 2.82, .91)
    arr(.62)
    # mixer
    mm = M('mixer', '#d9a031', .22, coat=.5)
    with at(-1.62, 2.6, .91, -14):
        soft('mixer_foot', 0, 0, 0, .2, .32, .05, mm, .3, 0, 3); box('mixer_neck', -.045, .045, .06, .14, .03, .26, mm, .03, segs=4); soft('mixer_head', 0, -.02, .24, .125, .36, .12, mm, .6, 0, 3)
        lathe('bowl', [(0, .02), (.05, .02), (.09, .06), (.108, .14), (.111, .14), (.092, .055), (.05, .015), (0, .015)], steel, 0, -.08, .035); tube('whisk', [(0, -.1, .25), (0, -.1, .14)], .012, steel)
        cyl('mixer_band', 0, -.202, .3, .001, .001, brass)
    arr(.48)
    # shelves
    for z in (1.5, 1.88):
        box('shelf', -2.82, -1.12, 2.68, 2.9, z, z+.028, oak, .005)
        for x in (-2.68, -1.95, -1.26): tube('bracket', [(x, 2.89, z-.15), (x, 2.89, z-.004), (x, 2.72, z-.004)], .007, brass, 8); tube('bracket', [(x, 2.89, z-.13), (x, 2.75, z-.006)], .005, brass, 8)
    cols = [M('tin%d' % i, c, .3, coat=.2) for i, c in enumerate(('#b8402b', '#2b7a74', '#e9e0cc', '#d79a2b', '#4d6d92'))]
    x = -2.72; arr(.66)
    for r, h, c in ((.075, .2, 0), (.065, .17, 1), (.055, .14, 3)): tin(x, 2.79, 1.528, r, h, cols[c]); x += .165
    for i, f in enumerate(('#f3ead4', '#b57a3c', '#6b3f22', '#e6c169')): jar(-2.2+i*.13, 2.79, 1.528, .05, .16+.02*(i % 2), M('fill%d' % i, f, 1, bump=.004, bscale=300), brass)
    loaf(-1.55, 2.79, 1.528, 'tin', 4, 1, 3); loaf(-1.3, 2.79, 1.528, 'round', 0, .85, 4)
    loaf(-2.62, 2.79, 1.91, 'round', 0, .85, 8); loaf(-2.34, 2.79, 1.91, 'bloomer', 5, .8, 9)
    for i in range(3): lathe('bowl_stack', [(0, 0), (.05, 0), (.1, .06), (.103, .06), (.055, -.004), (0, -.004)], (china, cols[4], china)[i], -2.0, 2.79, 1.913+i*.022)
    tin(-1.78, 2.79, 1.908, .07, .16, cols[4]); 
    for i, (w, h, c) in enumerate(((.035, .24, '#7c2f24'), (.028, .22, '#e6d9b8'), (.04, .25, '#2f6b66'), (.03, .21, '#d08b2a'), (.033, .235, '#a7a08e'))):
        cbox('cookbook', -1.6+i*.038, 2.79, 1.908, w, .16, h, M('bk'+c, c, .7), .003)
    arr(.86)
    # clock at ten past four
    with at(-1.62, 2.9, 2.32):
        with at(tilt=90): lathe('clock', [(0, 0), (.15, 0), (.15, .03), (.135, .036), (.13, .024), (0, .024)], red); cyl('clock_face', 0, 0, .0235, .13, .003, paper, 48, .0005)
        for i in range(12): 
            a = i*math.pi/6; box('tick', *sorted((math.sin(a)*.108-.004, math.sin(a)*.108+.004)), -.031, -.0265, math.cos(a)*.108-.004, math.cos(a)*.108+.004, black, 0)
        for a, L, r in ((math.radians(125), .06, .005), (math.radians(60), .092, .0035)): tube('hand', [(0, -.031, 0), (math.sin(a)*L, -.031, math.cos(a)*L)], r, black, 6)
    arr(.8)
    # window ledge: a loaf cooling and herbs
    P_cactus(-3.72, 2.86, 1.12, .05, .07, .1); loaf(-3.35, 2.85, 1.12, 'round', 0, .75, 6)
    arr(.54)
    for a, b in ((-3.98, -3.8), (-3.02, -2.84)): curtain('cafe_curtain', a, b, 2.84, 1.1, 2.3, M('gingham', '#c4472f', .9, sheen=.3), 3, .025, int(a*10))
    tube('curtain_rod', [(-4.02, 2.84, 2.31), (-2.8, 2.84, 2.31)], .009, brass)
    # table with dough
    tx, ty, tz = -2.95, .98, .8; arr(.42)
    with at(tx, ty, 0, 0):
        box('table', -.68, .68, -.36, .36, tz-.045, tz, oak, .01, segs=3)
        box('apron', -.6, .6, -.29, .29, tz-.13, tz-.045, M('tablepaint', '#e9dfc6', .5), .004)
        for sx in (-1, 1):
            for sy in (-1, 1): lathe('leg', [(0, 0), (.02, 0), (.027, .1), (.022, .14), (.033, .3), (.026, .55), (.035, .62), (.035, tz-.05), (0, tz-.05)], M('tablepaint', '#e9dfc6', .5), sx*.6, sy*.28, 0, 24)
        g = random.Random(5); arr(.74)
        for i in range(26): 
            a = g.uniform(0, 6.3); q = .2*math.sqrt(g.random()); lathe('flour_dust', [(0, .0022), (g.uniform(.02, .055), .0008), (.06, 0)], flour, -.12+math.cos(a)*q*1.5, math.sin(a)*q-.05, tz, 16, None, .25, i)
        soft('dough', -.18, -.05, tz+.002, .27, .23, .105, dough, .95, .012, 3, 2); soft('dough', .06, -.16, tz+.002, .11, .11, .055, dough, .95, .004, 3, 3); soft('dough', .11, .0, tz+.002, .11, .1, .055, dough, .95, .004, 3, 4); soft('dough', .02, .14, tz+.002, .11, .11, .055, dough, .95, .004, 3, 5)
        with at(-.46, -.17, tz+.026, 74): 
            with at(roll=90): lathe('pin', [(0, -.21), (.01, -.21), (.013, -.17), (.008, -.15), (.025, -.145), (.025, .145), (.008, .15), (.013, .17), (.01, .21), (0, .21)], oak)
        arr(.9)
        # tray of finished loaves
        box('tray', .24, .66, -.28, .22, tz, tz+.008, steel, .003)
        for q in ((.24, .247, -.28, .22), (.653, .66, -.28, .22), (.24, .66, -.28, -.273), (.24, .66, .213, .22)): box('tray_lip', *q, tz, tz+.025, steel, .002)
        loaf(.45, -.17, tz+.01, 'bloomer', 3, 1, 1); loaf(.45, -.01, tz+.01, 'bloomer', -4, 1, 2); loaf(.45, .13, tz+.01, 'bloomer', 2, .95, 3)
        lathe('flour_bowl', [(0, 0), (.05, 0), (.11, .07), (.115, .07), (.055, -.003), (0, -.003)], cols[4], -.5, .18, tz+.004); lathe('flour_heap', [(0, .085), (.05, .07), (.098, .052)], flour, -.5, .18, tz+.004, 24, None, .05)
    arr(.58)
    # pendant over the table
    tube('flex', [(-2.95, 1.0, CEIL-.01), (-2.95, 1.0, 2.08)], .004, black, 6); lathe('rose', [(0, 0), (.045, 0), (.04, -.025), (0, -.03)], china, -2.95, 1.0, CEIL-.012)
    lathe('pendant', [(.03, .2), (.05, .17), (.1, .14), (.2, .03), (.205, 0), (.2, 0), (.195, .028), (.095, .133), (.03, .16)], red, -2.95, 1.0, 1.9); lathe('bulb', [(0, 0), (.028, .015), (.035, .04), (.02, .075), (0, .09)], glow, -2.95, 1.0, 1.93)
    light('pendant_light', -2.95, 1.0, 1.9, 24, '#ffce8c', .05)
    arr(.46)
    # rack of bread on the left wall
    with at(-3.87, 1.9, 0):
        for sx in (-1, 1):
            for sy in (-1, 1): tube('rack_post', [(sx*.19, sy*.32, 0), (sx*.19, sy*.32, 1.72)], .012, steel, 10)
        for j, z in enumerate((.16, .46, .76, 1.06, 1.36, 1.66)):
            box('rack_tray', -.2, .2, -.33, .33, z, z+.012, steel, .004)
            arr(.82+.02*j)
            if j < 5:
                for i in range(3): loaf(0, -.22+i*.22, z+.013, ('round', 'bloomer', 'tin')[(j+1) % 3], 90 if (j+1) % 3 else 0, .92, i+j)
    arr(.7)
    # flour sacks at the front, one open
    sack = M('sack', '#d9c7a0', .95, sheen=.2, vary=.08, bump=.0012, bscale=420)
    soft('sack', -3.82, 1.0, 0, .44, .3, .62, sack, .3, .02, 3, 1); tube('sack_tie', [(-3.82+.085*math.cos(q*.5236), 1.0+.07*math.sin(q*.5236), .655) for q in range(12)], .008, linen, 8, 0, True)
    lathe('sack_neck', [(.12, .6), (.075, .65), (.1, .7), (.13, .73), (.12, .735), (.07, .67), (0, .66)], sack, -3.82, 1.0, 0, 32, None, .12)
    sk = soft('sack', -3.76, .55, 0, .46, .34, .42, sack, .3, .018, 3, 5)
    lathe('sack_open', [(.13, -.03), (.185, .02), (.2, .06), (.19, .085), (.165, .075), (.16, .02), (.12, -.01)], sack, -3.76, .55, .37, 40, None, .05); lathe('sack_flour', [(0, .06), (.08, .045), (.165, .01)], flour, -3.76, .55, .385, 32, None, .04)
    bpy.context.view_layer.update(); on_surface(text('sack_text', 'FLOUR', -3.76, .2, .2, .088, red, ARCH, .001), sk, .1)
    lathe('scoop', [(0, 0), (.03, 0), (.032, .08), (.028, .08), (.026, .006), (0, .006)], steel, -3.74, .5, .42)

# ---------- flat 6: far too many plants ----------
def plants():
    wall = 2.9; pk = M('potpink', '#e9b7ae', .4); bl = M('potblue', '#33668b', .2, coat=.5); ye = M('potyellow', '#e0a52f', .25, coat=.5); wh = china; tg = M('potgreen', '#1f6f69', .25, coat=.4)
    arr(.32)
    # rug
    lathe('rug', [(0, 0), (.78, 0), (.785, .006), (.78, .012), (0, .012)], M('rug', img='rug.png', size=1.66, rough=1, bump=.004, bscale=300), 2.95, 1.2, .0, 72)
    for p in bpy.context.scene.objects:
        if p.name.startswith('rug') and p.type == 'MESH' and len(p.data.materials) and p.data.materials[0].name == 'rug':
            for l in p.data.uv_layers[0].data: l.uv = (l.uv[0]-2.95+.83, l.uv[1]-1.2+.83)
    arr(.38)
    # armchair, taken by a plant
    vel = M('velvet', '#d9952b', .8, sheen=.8, vary=.1, bump=.0006, bscale=600)
    with at(2.92, 1.45, 0, 14):
        for sx in (-1, 1):
            for sy in (-1, 1): tube('chair_leg', [(sx*.3, sy*.27, .2), (sx*.35, sy*.32, 0)], [.02, .012], walnut, 12)
        soft('chair_base', 0, 0, .17, .76, .7, .16, vel, .15, .002, 3); soft('chair_seat', 0, -.05, .3, .58, .6, .15, vel, .35, .006, 3, 1)
        with at(0, .3, .3, 0, -13): soft('chair_back', 0, 0, 0, .7, .17, .62, vel, .3, .006, 3, 2)
        for s in (-1, 1): soft('chair_arm', s*.36, -.02, .2, .13, .66, .38, vel, .35, .003, 3, 3)
        for x in (-.15, .15): lathe('button', [(0, .006), (.012, 0)], vel, x, .2, .7)
        arr(.94); P_fern(0, -.03, .445, .13, .17, 24, .44, tg, 5)
        with at(.02, .1, 0): pass
    arr(.5)
    # the person's own seat: a stool, a mug and a book
    with at(2.0, .62, 0):
        cyl('stool', 0, 0, .43, .17, .035, oak, 40, .008)
        for i in range(3): a = i*2.094+.4; tube('stool_leg', [(math.cos(a)*.11, math.sin(a)*.11, .43), (math.cos(a)*.17, math.sin(a)*.17, 0)], [.015, .011], oak, 10)
        cbox('book', .02, .02, .465, .13, .18, .022, M('bk_g', '#b8493a', .7), .003); cbox('book_pages', .023, .02, .468, .128, .174, .016, paper, 0)
        lathe('mug', [(0, .005), (.034, .005), (.037, 0), (.04, .08), (.037, .08), (.034, .012), (0, .012)], ye, .02, .02, .487); lathe('tea', [(0, .068), (.037, .068)], M('tea', '#7a3f1c', .1), .02, .02, .487); tube('mug_h', [(.058, .02, .55), (.085, .02, .545), (.082, .02, .515), (.056, .02, .507)], .005, ye, 8, 2)
    arr(.6)
    # floor plants
    P_monstera(1.62, 2.25, 0, .19, .3, 10, .46, terra, 1, .95)
    arr(.64); P_rubber(3.78, 2.55, 0, .17, .27, 1.5, wh, 3, 20); P_snake(3.82, 1.05, 0, .13, .2, 13, .72, bl, 2); P_trail(3.85, 1.72, .5, .11, .14, 9, .35, ye, 9); 
    with at(3.85, 1.72, 0):
        cyl('stand_top', 0, 0, .47, .15, .02, walnut, 32)
        for i in range(3): a = i*2.094; tube('stand_leg', [(math.cos(a)*.1, math.sin(a)*.1, .47), (math.cos(a)*.15, math.sin(a)*.15, 0)], .01, walnut, 8)
    arr(.7); P_monstera(3.62, .5, 0, .13, .19, 7, .27, pk, 8, .42); P_cactus(3.33, .42, 0, .07, .1, .3); P_trail(2.45, 2.35, 0, .12, .16, 10, .12, wh, 12); P_snake(2.12, 2.5, 0, .1, .17, 9, .42, ye, 7)
    arr(.78)
    # window sill, full
    s0 = .82
    for i, x in enumerate((2.42, 2.66, 2.9, 3.14, 3.36)):
        (lambda: P_cactus(x, 2.86, s0, .055, .08, .2), lambda: P_snake(x, 2.86, s0, .06, .09, 7, .26, wh, 20), lambda: P_trail(x, 2.85, s0, .07, .1, 7, .3, terra, 21, 0, (3.6, 5.8)), lambda: P_cactus(x, 2.86, s0, .05, .07, .13, pk), lambda: P_snake(x, 2.86, s0, .055, .09, 7, .22, bl, 23))[i]()
    arr(.44); lin_ = M('voile', '#f6eee0', .9, trans=.45, sheen=.2)
    curtain('curtain', 2.02, 2.3, 2.83, .06, 2.36, M('curt', '#2f7f78', .9, sheen=.5, bump=.0005, bscale=500), 4, .03, 1); curtain('curtain', 3.5, 3.72, 2.83, .06, 2.36, M('curt', '#2f7f78'), 3, .03, 2); tube('curtain_rod', [(1.95, 2.83, 2.38), (3.8, 2.83, 2.38)], .011, brass)
    for x in (1.95, 3.8): lathe('finial', [(0, -.02), (.02, 0), (0, .02)], brass, x, 2.83, 2.38)
    arr(.48)
    # shelf between lift and window
    for z in (1.45, 1.85):
        box('shelf', 1.02, 1.9, 2.7, 2.9, z, z+.026, walnut, .005)
        for x in (1.14, 1.78): tube('bracket', [(x, 2.89, z-.14), (x, 2.89, z-.004), (x, 2.73, z-.004)], .007, brass, 8)
    arr(.82); P_trail(1.2, 2.8, 1.876, .075, .1, 9, .55, wh, 31, 0, (3.4, 6)); P_cactus(1.42, 2.8, 1.876, .055, .08, .2, ye); P_fern(1.7, 2.8, 1.876, .07, .1, 13, .22, pk, 33)
    for i, (w, h, c) in enumerate(((.03, .2, '#d9952b'), (.036, .22, '#23645f'), (.025, .19, '#e9e0cc'), (.03, .21, '#b8493a'))): cbox('book', 1.12+i*.036, 2.8, 1.476, w, .14, h, M('bk'+c, c, .7), .003)
    P_snake(1.42, 2.8, 1.476, .055, .08, 7, .22, terra, 34); P_trail(1.68, 2.79, 1.476, .07, .1, 8, .4, bl, 35, 0, (3.4, 6))
    arr(.87)
    # hanging from the ceiling
    P_trail(2.15, 1.55, 1.82, .12, .14, 13, .75, wh, 41, .62); P_trail(3.7, 1.35, 1.95, .12, .14, 13, .6, terra, 42, .49); P_fern(2.95, 2.2, 2.02, .1, .13, 18, .3, pk, 43)
    for i in range(3): a = i*2.094; tube('hanger', [(2.95+math.cos(a)*.1, 2.2+math.sin(a)*.1, 2.14), (2.95, 2.2, 2.4), (2.95, 2.2, CEIL)], .0025, linen, 5)
    arr(.92)
    # watering can and mister
    with at(2.52, .52, 0, 28):
        lathe('can', [(0, 0), (.1, 0), (.105, .01), (.09, .19), (.086, .19), (.1, .012), (0, .012)], red); tube('can_spout', [(.09, 0, .06), (.2, 0, .17), (.27, 0, .27)], [.018, .01], red, 12, 1)
        with at(.272, 0, .275, 0, 0, 50): lathe('rose_', [(0, -.01), (.012, -.01), (.032, .02), (0, .024)], brass)
        tube('can_handle', [(-.09, 0, .06), (-.18, 0, .12), (-.15, 0, .25), (0, 0, .3), (.06, 0, .19)], .008, red, 10, 2)
    arr(.42)
    # floor lamp
    with at(3.36, 2.3, 0):
        lathe('lamp_foot', [(0, 0), (.13, 0), (.13, .012), (.02, .025), (0, .025)], brass); tube('lamp_pole', [(0, 0, .02), (0, 0, 1.45)], .009, brass, 10); lathe('lamp_shade', [(.19, 1.36), (.12, 1.62), (.118, 1.62), (.188, 1.36)], M('lampshade', '#ffe3b5', .9, emit=1.3)); light('lamp', 0, 0, 1.48, 15, '#ffcf92', .06)

def landing5():
    arr(.76); mat_door(-1); arr(.96)
    # flat 5: milk bottles and a bread crate
    with splay(-1):
        dc = LW-.84
        for i, x in enumerate((dc-.56, dc-.65)):
            lathe('milk', [(0, .003), (.03, .003), (.034, .01), (.034, .1), (.018, .15), (.017, .19), (.019, .195)], M('milk', '#fbf8f0', .08, coat=.8), x, .1+.03*i, 0, 28); lathe('milk_cap', [(.02, 0), (.02, .008), (0, .01)], red if i else steel, x, .1+.03*i, .193, 24)
def landing6():
    arr(.76); mat_door(1, M('matgreen', '#2b5b45', .9)); arr(.97)
    # flat 6: the plants have got out, and the baker has left a loaf on the handle
    with splay(1):
        P_snake(.84+.62, .2, 0, .1, .17, 10, .5, M('potyellow', '#e0a52f'), 51); P_trail(.84+.86, .17, 0, .075, .11, 8, .1, china, 52); P_monstera(.3, .3, 0, .1, .15, 6, .2, terra, 53, .32)
        kx = .84-.43+.09
        bagm = M('bag', '#d9b98a', .9, bump=.001, bscale=40)
        soft('bread_bag', kx+.02, .075, .68, .15, .1, .22, bagm, .2, .012, 2, 7); tube('bag_string', [(kx-.035, .07, .89), (kx, .035, 1.02), (kx+.06, .07, .89)], .003, linen, 6, 1)
        with at(kx+.03, .075, .84, 0, 0, 74): loaf(-.09, 0, 0, 'baguette', 0, .62, 4)

# ---------- floors waiting for someone ----------
def bulb(x, y): 
    tube('flex', [(x, y, CEIL-.01), (x, y, 2.18)], .003, black, 6); lathe('bulb', [(0, 0), (.028, .015), (.035, .04), (.018, .08), (.018, .11), (0, .11)], M('bulb_off', '#e9e4d6', .1, trans=.5), x, y, 2.09)
def ghosts(side, col, items):
    for x, z, w, h in items:
        x += side*DX; box('ghost', x-w/2, x+w/2, 2.8985, 2.9, z, z+h, M('ghost'+col, col, .8, vary=.05), 0); tube('nail', [(x, 2.9, z+h+.05), (x, 2.88, z+h+.055)], .002, iron, 6)
def ladder(x, y, turn):
    m = M('ladder', '#c9a26c', .6)
    with at(x, y, 0, turn):
        for s, t in ((-1, -13.5), (1, 13.5)):
            with at(0, s*.38, 0, 0, t):
                for q in (-.2, .2): box('ladder_side', q-.02, q+.02, -.012, .012, 0, 1.6, m, .003)
                for i in range(5): box('ladder_step', -.2, .2, -.05 if s < 0 else -.012, .05 if s < 0 else .012, .27*(i+1), .27*(i+1)+.024, m, .003)
        box('ladder_top', -.24, .24, -.09, .09, 1.545, 1.57, m, .004)
        lathe('paint_tin', [(0, 0), (.08, 0), (.08, .17), (.077, .17), (.077, .14), (0, .14)], steel, 0, 0, 1.57)

def empty_floor(k, wl, wr, label, kind):
    shell(k, wl, wr, old, old)
    wl_ = (-3.4-DX, -2.4-DX, .95, 2.2); wr_ = (2.4+DX, 3.4+DX, .95, 2.2)
    back_wall(k, -1, wl, wl_); back_wall(k, 1, wr, wr_)
    d = (M('door_drab', '#8a7f6c', .4), M('door_drab2', '#7b8583', .4))
    n = (int(label)-1)*2+1
    with at(0, 0, k*H): landing_wall(-1, wl, d[0], n); landing_wall(1, wr, d[1], n+1); globe(0, .72, CEIL-.012, .17, 13); bulb(-2.95-DX, 1.4); bulb(2.95+DX, 1.4); radiator(-2.9-DX, 2.8, .8); radiator(2.9+DX, 2.8, .8)
    lift_front(k, label, False)
    with at(0, 0, k*H):
        if kind == 'boxes':
            q = DX
            with at(2.6+q, 1.7, 0, 7): crate(0, 0, 0, .6, .45, .45); crate(.02, .02, .452, .5, .4, .36)
            with at(3.35+DX, 1.95, 0, -12): crate(0, 0, 0, .52, .42, .5)
            with at(3.2+DX, 1.05, 0, 18): crate(0, 0, 0, .5, .36, .3)
            with at(3.38+DX, 1.92, .502): lamp_table(0, 0, 0, 1.05)
            with at(2.0+DX, 1.2, 0): chair_wood(0, 0, 25)
            P_snake(2.62+DX, 1.68, .815, .09, .14, 9, .36, M('potyellow', '#e0a52f'), 61)
            ghosts(-1, '#dfe4e0', ((-1.9, 1.35, .5, .62), (-3.8, 1.3, .32, .42)))
        elif kind == 'paint':
            ladder(-2.15-DX, 1.65, 28); sheet_ = M('dust', '#e6e0d2', .9)
            sheet('dustsheet', lambda u, v: Vector((-3.7-DX+2.3*u, .6+1.7*v, .006+.02*max(0, noise.noise(Vector((u*7, v*7, 3)))+.1))), 60, 50, sheet_, .002, sub=1)
            for i, c in enumerate(('#d2452a', '#e0a52f')): lathe('paint_tin', [(0, 0), (.085, 0), (.085, .19), (.08, .19), (.08, .16), (0, .16)], steel, -3.3-DX+.25*i, 1.05, .02); lathe('paint', [(0, .162), (.08, .162)], M('wet'+c, c, .1), -3.3-DX+.25*i, 1.05, .02)
            box('fresh_paint', -4.9, -4.26, 2.897, 2.9, .13, CEIL-.02, M('fresh', '#e8a99b', .5), 0)
            ghosts(1, '#e8d8c8', ((1.65, 1.3, .55, .7), (3.78, 1.45, .3, .36)))
        else: ghosts(-1, '#d9d8b8', ((-1.8, 1.3, .6, .5),)); ghosts(1, '#dfdad4', ((1.7, 1.35, .45, .6),))
def chair_wood(x, y, t):
    with at(x, y, 0, t):
        soft('seat', 0, 0, .43, .4, .39, .03, oak, .1, 0, 2)
        for sx in (-1, 1):
            tube('cleg', [(sx*.16, -.15, .44), (sx*.18, -.18, 0)], [.016, .012], oak, 10); tube('cleg', [(sx*.17, .2, 0), (sx*.15, .16, .44), (sx*.16, .2, .86)], .014, oak, 10, 1)
        for z in (.62, .72, .82): box('crail', -.15, .15, .175, .19, z, z+.05, oak, .004)

