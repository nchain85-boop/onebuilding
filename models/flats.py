"""The other homes. Each is laid out from u = 0 on the left of what you can see to about 2.75 on the right, back wall at y = 2.9."""
from parts import *
D = 2.88
C = lambda c, r=.5, **k: M('c'+c+str(r), c, r, **k)

def bed(x, y, w, l, blanket, turn=0, messy=False):
    with at(x, y, 0, turn):
        for sx in (-1, 1):
            for sy in (-1, 1): cbox('bed_leg', sx*(w/2-.05), sy*(l/2-.05), 0, .05, .05, .24, walnut)
        cbox('bed_base', 0, 0, .22, w, l, .1, walnut, .01); cbox('headboard', 0, l/2+.02, .2, w+.04, .05, .72, walnut, .02)
        soft('mattress', 0, 0, .32, w*.97, l*.97, .18, linen, .1, .002, 2)
        for s in (-1, 1) if w > 1 else (0,): soft('pillow', s*w*.24, l/2-.24, .49, min(.6, w*.45), .34, .13, white if not messy else linen, .6, .012, 2, s+4)
        def q(u, v):
            a = (u-.5)*2; e = max(0, abs(a)-.88)/.12; wob = .03*noise.noise(Vector((u*5, v*6, 2 if messy else 9)))*(2.4 if messy else 1)
            return Vector((a*(w/2+.02), -l/2-.01+(l*.7)*v+(.06*math.sin(u*5) if messy else 0)*v, .525+wob-.22*e+(.03 if v > .93 else 0)))
        sheet('blanket', q, 48, 36, blanket)
def table(x, y, w, d, h, m=oak, leg=None, turn=0):
    with at(x, y, 0, turn):
        cbox('top', 0, 0, h-.035, w, d, .035, m, .008); cbox('apron', 0, 0, h-.1, w-.1, d-.1, .066, m, .003)
        for sx in (-1, 1):
            for sy in (-1, 1): tube('leg', [(sx*(w/2-.06), sy*(d/2-.06), h-.05), (sx*(w/2-.04), sy*(d/2-.04), 0)], [.022, .013], leg or m, 12)
def rugq(x, y, w, d, m='rug_red.png', turn=0):
    r = M('rugq'+m, img=m, size=1.0, rough=1)
    with at(x, y, 0, turn):
        o = cbox('rugq', 0, 0, .001, w, d, .01, r, 0)
        for l in o.data.uv_layers[0].data: l.uv = (l.uv[0]/w+.5, l.uv[1]/d+.5)
def pic(x, z, w, h, bg, shapes=(), fr=walnut, y=D):
    """A framed picture of simple cut shapes: (kind, x, z, size, colour) with x and z from -1 to 1."""
    cbox('pic_frame', x, y, z-h/2, w, .024, h, fr, .004); cbox('pic', x, y-.0125, z-h/2+.02, w-.04, .002, h-.04, C(bg, .7), 0)
    for i, (k, a, b, s, c) in enumerate(shapes):
        X, Z = x+a*(w/2-.02), z+b*(h/2-.02)
        with at(X, y-.0145-.0008*i, Z):
            with at(tilt=90): 
                if k == 'o': lathe('dot', [(0, .0006), (s, 0)], C(c, .7), n=24)
                else: box('bar', -s, s, -s*(3 if k == '|' else .3 if k == '-' else 1), s*(3 if k == '|' else .3 if k == '-' else 1), 0, .0006, C(c, .7), 0)
def books(x, y, z, n, seed=0, lean=True, d=.16):
    g = random.Random(seed); X = x
    for i in range(n):
        w = g.uniform(.02, .042); h = g.uniform(.17, .25); cbox('book', X+w/2, y, z, w, d, h, C(g.choice(('#7c2f24', '#23645f', '#e6d9b8', '#d08b2a', '#33506e', '#a7a08e', '#b8493a', '#4b3a4f')), .7), 0); X += w+.002
    return X
def shelf(x0, x1, z, m=walnut, d=.2):
    box('shelf', x0, x1, 2.9-d, 2.9, z, z+.026, m, .004)
    for x in (x0+.12, x1-.12): tube('bracket', [(x, 2.89, z-.13), (x, 2.89, z-.004), (x, 2.92-d, z-.004)], .007, brass, 8)
def curtains(x0, x1, z1, m, w=.24, z0=.06):
    curtain('curtain', x0-w+.04, x0+.05, 2.82, z0, z1, m, 4, .03, 1); curtain('curtain', x1-.05, x1+w-.04, 2.82, z0, z1, m, 4, .03, 2)
    tube('rod', [(x0-w-.05, 2.82, z1+.02), (x1+w+.05, 2.82, z1+.02)], .011, brass)
def floorlamp(x, y, h=1.5, col='#ffe3b5', p=15):
    with at(x, y, 0):
        lathe('lamp_foot', [(0, 0), (.13, 0), (.13, .012), (.02, .025), (0, .025)], brass); tube('lamp_pole', [(0, 0, .02), (0, 0, h)], .009, brass, 10); lathe('lamp_shade', [(.19, h-.08), (.12, h+.18), (.118, h+.18), (.188, h-.08)], M('lampshade', '#ffe3b5', .9, emit=1.3)); light('lamp', 0, 0, h+.03, p, '#ffcf92', .06)
def pendant(x, y, z, m, p=22):
    tube('flex', [(x, y, CEIL-.01), (x, y, z+.18)], .004, black, 6); lathe('pendant', [(.03, .2), (.05, .17), (.1, .14), (.2, .03), (.205, 0), (.2, 0), (.195, .028), (.095, .133), (.03, .16)], m, x, y, z); lathe('bulb', [(0, 0), (.028, .015), (.035, .04), (.02, .075), (0, .09)], glow, x, y, z+.03); light('pendant_light', x, y, z, p, '#ffce8c', .05)
def armchair(x, y, turn, col, name):
    vel = M('vel'+name, col, .85, vary=.1)
    with at(x, y, 0, turn):
        for sx in (-1, 1):
            for sy in (-1, 1): tube('chair_leg', [(sx*.3, sy*.27, .2), (sx*.35, sy*.32, 0)], [.02, .012], walnut, 12)
        soft('chair_base', 0, 0, .17, .76, .7, .16, vel, .15, .002, 2); soft('chair_seat', 0, -.05, .3, .58, .6, .15, vel, .35, .006, 2, 1)
        with at(0, .3, .3, 0, -11): soft('chair_back', 0, 0, 0, .7, .17, .72, vel, .3, .006, 2, 2)
        for s in (-1, 1): soft('chair_arm', s*.36, -.02, .2, .13, .66, .38, vel, .35, .003, 2, 3)
def packing(items):
    """Boxes that arrive first and go once things are unpacked."""
    arr(.06, .6)
    for i, (x, y, z, w, d, h, t) in enumerate(items):
        arr(.05+.035*i, .5+.04*i)
        with at(x, y, z, t): crate(0, 0, 0, w, d, h, i % 2 == 0)
BOX = [(1.0, 1.75, 0, .56, .44, .42, 6), (1.62, 1.95, 0, .5, .42, .46, -8), (1.02, 1.78, .422, .42, .34, .3, -5), (1.55, 1.2, 0, .46, .36, .28, 14)]
def cup(x, y, z, m=china):
    lathe('mug', [(0, .005), (.034, .005), (.037, 0), (.04, .08), (.037, .08), (.034, .012), (0, .012)], m, x, y, z); tube('mug_h', [(x+.038, y, z+.063), (x+.065, y, z+.058), (x+.062, y, z+.028), (x+.036, y, z+.02)], .005, m, 8, 2)

# ---------- flat 1: Ines, who teaches the piano ----------
def f1():
    arr(.3); rugq(1.3, 1.25, 1.9, 1.25); pw = M('piano', '#2c1d17', .16, coat=.5)
    arr(.36)
    with at(1.55, 2.55, 0):
        cbox('piano_body', 0, .1, .08, 1.45, .3, 1.12, pw, .012); cbox('piano_lid', 0, .08, 1.2, 1.52, .4, .035, pw, .01); cbox('piano_key_bed', 0, -.17, .6, 1.45, .32, .09, pw, .01); cbox('piano_foot', 0, .05, .0, 1.5, .5, .08, pw, .01)
        for s in (-1, 1): cbox('cheek', s*.7, -.17, .69, .06, .32, .12, pw, .012); tube('piano_leg', [(s*.66, -.28, .6), (s*.66, -.28, .05)], [.035, .025], pw, 12)
        cbox('keys', 0, -.22, .69, 1.32, .17, .022, M('ivory', '#f6efdd', .2), .002)
        for i in range(36): 
            if i % 7 not in (2, 6): cbox('black_key', -.64+i*.0366+.018, -.185, .712, .014, .1, .012, black, 0)
        for i in range(1, 36): box('key_gap', -.66+i*.0366-.0008, -.66+i*.0366+.0008, -.305, -.2, .711, .7125, C('#9a907c'), 0)
        cbox('music_desk', 0, -.06, .84, .8, .02, .26, pw, .004)
        arr(.84)
        for s, t in ((-1, 3), (1, -3)):
            with at(s*.11, -.078, .85, 0, -7): 
                cbox('sheet', 0, 0, 0, .2, .003, .27, paper, 0)
                for j in range(6): cbox('stave', 0, -.0022, .035+j*.038, .16, .001, .009, C('#6b655c'), 0)
        lathe('bust_', [(0, 0), (.06, 0), (.05, .02), (.03, .05), (.06, .09), (.05, .13)], china, .55, .08, 1.235); soft('bust_head', .55, .08, 1.345, .09, .1, .13, china, .9, .004, 2)
        with at(-.52, .06, 1.235):    # metronome
            prism('metro', [(-.055, -.05), (.055, -.05), (.055, .05), (-.055, .05)], 0, .02, walnut); sheet('metro_f', lambda u, v: Vector(((u-.5)*(.1-.06*v), -.045+.02*v, .02+.2*v)), 3, 3, walnut); sheet('metro_b', lambda u, v: Vector(((.5-u)*(.1-.06*v), .045-.02*v, .02+.2*v)), 3, 3, walnut)
            for s in (-1, 1): sheet('metro_s', lambda u, v: Vector((s*(.05-.03*v), s*(u-.5)*(.09-.04*v), .02+.2*v)), 3, 3, walnut)
            tube('metro_arm', [(0, -.055, .05), (.045, -.04, .2)], .003, steel, 6); cbox('metro_w', .031, -.05, .145, .02, .01, .02, brass)
        P_trail(.2, .09, 1.235, .06, .09, 7, .16, C('#33668b', .2), 71, 0, (3.6, 5.8))
    arr(.5)
    with at(1.55, 1.75, 0): soft('stool_seat', 0, 0, .46, .46, .32, .08, C('#8c2f2a', .8), .25, .002, 2); [tube('stool_leg', [(sx*.18, sy*.11, .47), (sx*.19, sy*.12, 0)], [.02, .014], pw, 10) for sx in (-1, 1) for sy in (-1, 1)]
    arr(.62)     # cello leaning in the corner
    with at(.34, 2.55, .02, 24, -9):
        cw = M('cello', '#a4501f', .18, vary=.15); o = []
        for i in range(64):
            t = i/64*2*math.pi; z = -math.cos(t); wd = .215*(1-.12*z)*(1-.42*math.exp(-((z-.08)/.2)**2)) * math.sqrt(max(0, 1-abs(z)**5)); o.append((wd*(1 if math.sin(t) > 0 else -1)*min(1, abs(math.sin(t))*3), z*.38+.4))
        with at(0, 0, .12):
            with at(tilt=90): prism('cello_body', o, -.055, .055, cw, .012)
            box('fingerboard', -.022, .022, -.09, -.07, .5, 1.12, black, .004); box('cello_neck', -.02, .02, -.07, -.03, .74, 1.14, cw, .008); soft('scroll', 0, -.06, 1.12, .05, .08, .1, cw, .8, 0, 2); cbox('bridge', 0, -.08, .37, .09, .012, .06, oak); prism('tail', [(-.02, -.075), (.02, -.075), (.02, -.065), (-.02, -.065)], .1, .33, black)
            for i in range(4): tube('string', [(-.015+i*.01, -.092, .3), (-.012+i*.008, -.094, 1.12)], .0012, steel, 5)
            for s in (-1, 1): tube('f_hole', [(s*.075, -.0565, .44), (s*.06, -.0565, .4), (s*.07, -.0565, .34), (s*.055, -.0565, .3)], .004, black, 6, 2)
        tube('spike', [(0, 0, 0), (0, 0, .15)], .005, steel, 6)
    arr(.56); floorlamp(2.5, 2.35)
    arr(.6)
    for i, x in enumerate((.42, .95)):
        with at(x, .72+.06*i, 0, 150-60*i+40): chair_wood(0, 0, 0)
    arr(.9); soft('satchel', .42, .72, .46, .28, .1, .22, C('#7a4a25', .6), .3, .003, 2, 1)
    arr(.68)
    with at(2.32, 1.1, 0, -28):   # music stand
        for i in range(3): a = i*2.094; tube('stand_leg', [(0, 0, .3), (math.cos(a)*.24, math.sin(a)*.24, 0)], .007, iron, 8)
        tube('stand_pole', [(0, 0, .28), (0, 0, 1.12)], .007, iron, 8)
        with at(0, -.01, 1.08, 0, -18): cbox('stand_desk', 0, 0, 0, .46, .01, .28, iron, .002); cbox('stand_lip', 0, -.02, 0, .46, .04, .008, iron, 0); cbox('sheet', -.09, -.009, .012, .19, .002, .25, paper, 0); cbox('sheet', .1, -.009, .012, .19, .002, .25, paper, 0); [cbox('stave', sx, -.011, .04+j*.04, .15, .001, .009, C('#6b655c'), 0) for j in range(5) for sx in (-.09, .1)]
    arr(.86); pic(2.35, 1.95, .3, .38, '#2a4a5e', (('o', -.2, .2, .05, '#e6c169'), ('o', .3, -.3, .07, '#d98f6a')))
    pic(1.55, 1.98, .7, .42, '#d8d2c0', (('|', -.6, 0, .015, '#5b4a3a'), ('|', -.3, .1, .015, '#5b4a3a'), ('o', -.1, -.2, .05, '#8c2f2a'), ('o', .45, .1, .08, '#d9a031')))
    arr(.46); curtain('curtain', .58, .86, 2.82, .06, 2.36, C('#7c3a34', .95), 4, .03, 1); tube('rod', [(0, 2.82, 2.38), (.95, 2.82, 2.38)], .011, brass)

# ---------- flat 2: Walter, whose scarf has got out of hand ----------
def f2():
    ys = [C(c, .95) for c in ('#c8452f', '#e0a52f', '#2b7a74', '#efe3c9', '#4d6d92', '#d98a86', '#6b7b3a')]
    arr(.3); rugq(1.5, 1.2, 1.7, 1.2, 'rug.png')
    arr(.38); armchair(1.75, 1.55, 20, '#4f6b57', 'walter')
    arr(.44)     # wall of pigeonholes for wool
    with at(.72, 2.72, .5):
        cbox('cubby_back', 0, .15, 0, 1.12, .02, 1.5, oak, 0)
        for i in range(5): cbox('cubby_v', -.55+i*.275, 0, 0, .022, .3, 1.5, oak, .002)
        for j in range(6): cbox('cubby_h', 0, 0, j*.296, 1.12, .3, .022, oak, .002)
    with at(.72, 2.72, 0): cbox('cubby_base', 0, 0, .0, 1.14, .32, .5, oak, .006); [cbox('cubby_door', s*.28, -.165, .05, .53, .02, .4, oak, .006) for s in (-1, 1)]
    arr(.66); g = random.Random(12)
    for j in range(5):
        arr(.66+.03*j)
        for i in range(4):
            c = ys[(i*2+j*3) % 7]
            for q in range(3 if (i+j) % 4 else 1): yarn(.72-.41+i*.275+(-.06, .065, 0)[q], 2.68-.03*q, .522+j*.296+(0, 0, .105)[q], .062, c, i+j+q)
    # the scarf: from his lap, down over the floor and out of the building
    arr(.93)
    path = [(1.72, 1.45, .5), (1.68, 1.2, .5), (1.64, 1.08, .42), (1.6, 1.02, .22), (1.5, .95, .06), (1.25, .8, .02), (.9, .75, .022), (.62, .62, .02), (.6, .42, .022), (.85, .26, .02), (1.05, .12, .02), (1.1, .0, .02), (1.1, -.03, -.03), (1.11, -.035, -.35), (1.1, -.035, -.75), (1.12, -.035, -1.05)]
    P = [Vector(p) for p in path]
    for _ in range(2): P = [P[0]]+[q for a, b in zip(P, P[1:]) for q in (a.lerp(b, .25), a.lerp(b, .75))]+[P[-1]]
    n = len(P)-1; W = .13
    for s0 in range(0, n, 3):
        c = ys[(s0//3) % 5]
        def f(u, v, s0=s0):
            t = s0+u*min(3, n-s0); i = min(n-1, int(t)); p = P[i].lerp(P[i+1], t-i); d = (P[min(n, i+1)]-P[max(0, i-1)]); sd = Vector((-d.y, d.x, 0)) if abs(d.z) < d.length*.9 else Vector((1, 0, 0)); sd = sd.normalized() if sd.length > 1e-4 else Vector((1, 0, 0))
            if sd.x < 0 and p.z < -.02: sd = -sd
            return p+sd*(v-.5)*2*W+Vector((0, -.004 if p.z < -.02 else 0, .008*math.sin(v*9+t)))
        sheet('scarf', f, 9, 9, c)
    for i in range(9): tube('fringe', [(1.0+i*.027, -.04, -1.04), (.998+i*.028, -.042, -1.14)], .004, ys[3], 5)
    for s in (-1, 1): tube('needle', [(1.62+s*.02, 1.38, .52), (1.72+s*.2, 1.3, .66)], .005, C('#c9b78a', .3), 6)
    arr(.72)     # basket
    lathe('basket', [(0, .01), (.17, .01), (.2, .2), (.215, .21), (.2, .225), (.185, .2), (.16, .03), (0, .03)], M('wicker', '#b98a50', .9, vary=.3, vscale=30), 2.38, .85, 0); [yarn(2.38+a, .85+b, .12+c_, .075, ys[q], q) for q, (a, b, c_) in enumerate(((-.07, .02, 0), (.08, .04, .0), (0, -.08, .02), (.01, .03, .1)))]
    arr(.88); yarn(.42, 1.35, 0, .07, ys[0], 3); yarn(2.1, .42, 0, .06, ys[2], 4)
    arr(.5); floorlamp(2.45, 2.2); table(1.18, 1.65, .4, .4, .52, walnut); arr(.8); cup(1.14, 1.6, .52, ys[1]); cbox('biscuits', 1.25, 1.72, .52, .14, .1, .04, C('#c8452f'), .01)
    arr(.56)     # an old television
    table(2.42, 1.62, .5, .4, .42, walnut)
    with at(2.42, 1.62, .42, -52): cbox('tv', 0, 0, .0, .52, .34, .4, walnut, .02); cbox('tv_face', -.05, -.172, .05, .36, .01, .3, black, .01); soft('tv_glass', -.05, -.172, .07, .32, .03, .26, M('tvglass', '#5b6b66', .06), .2, 0, 2); [cyl('tv_knob', .2, -.19, z, .02, .02, brass) for z in (.12, .25)]; [tube('aerial', [(0, .05, .4), (s*.22, .05, .72)], .003, steel, 5) for s in (-1, 1)]
    arr(.86); pic(2.46, 1.85, .28, .34, '#efe3c9', (('o', 0, 0, .06, '#c8452f'),))
def yarn(x, y, z, r, m, seed=0):
    soft('yarn', x, y, z, 2*r, 2*r, 2*r, m, 1, 0, 2, seed); g = random.Random(seed)
    for i in range(3):
        a, b = g.uniform(0, 3), g.uniform(-.9, .9); R = r*.93; ax = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(b, 3, 'X')
        tube('strand', [Vector((x, y, z+r))+ax @ Vector((math.cos(t)*R, math.sin(t)*R, .25*R*(i-1))) for t in (q*math.pi/7 for q in range(14))], .0045, m, 5, 0, True)

# ---------- flat 3: Amara, asleep in the daytime ----------
def f3():
    dk = C('#3b3350', .95)
    arr(.3); rugq(1.55, .55, 1.3, .7, 'rug_red.png', 4)
    arr(.36); bed(1.2, 1.75, 1.35, 1.95, M('duvet', '#7f9fb5', .9, vary=.1), 0, True); arr(.74); soft('sleeper', 1.03, 1.62, .47, .46, 1.05, .2, M('duvet', '#7f9fb5', .9, vary=.1), .8, .03, 2, 8); soft('hair', .92, 2.33, .59, .23, .2, .14, C('#241812', .9), .95, .02, 2, 3)
    arr(.44); curtain('blackout', -.05, .78, 2.82, .5, 2.35, dk, 7, .035, 3); tube('rod', [(-.15, 2.82, 2.37), (.9, 2.82, 2.37)], .011, brass)
    arr(.48)     # wardrobe with the uniform on its door
    with at(2.36, 2.42, 0, -14):
        cbox('wardrobe', 0, .1, .06, .95, .5, 1.95, C('#c7b79a', .45), .01); [cbox('ward_door', s*.235, -.155, .1, .455, .02, 1.86, C('#d3c4a8', .45), .008) for s in (-1, 1)]; [lathe('ward_knob', [(0, 0), (.014, 0), (.016, .015), (0, .02)], brass, s*.04, -.18, 1.05) for s in (-1, 1)]
        arr(.5); tube('hanger', [(-.24, -.2, 1.9), (-.24, -.2, 1.82), (-.42, -.2, 1.72), (-.06, -.2, 1.72), (-.24, -.2, 1.82)], .005, oak, 6)
        nb = M('scrubs', '#3f7fa8', .9, vary=.08)
        sheet('scrubs', lambda u, v: Vector((-.24+(u-.5)*(.44 if v > .75 else .36), -.205-.03*math.sin(u*math.pi)-.008*math.sin(u*14), 1.05+.7*v-(.09*abs(u-.5)*2 if v > .9 else 0))), 18, 18, nb); cbox('pocket', -.17, -.24, 1.42, .09, .004, .1, C('#336b90', .9), 0); cbox('badge', -.32, -.238, 1.46, .05, .004, .07, white, 0); tube('fob', [(-.3, -.24, 1.45), (-.3, -.245, 1.38)], .003, steel, 5)
    arr(.54); table(.3, 2.35, .36, .36, .5, walnut); arr(.84)
    with at(.3, 2.3, .5, 10): cbox('alarm', 0, 0, 0, .16, .08, .09, C('#c8452f', .3), .015); cbox('alarm_face', 0, -.0415, .02, .12, .002, .05, black, 0); text('alarm_t', '14:44', 0, -.044, .045, .042, num, ARCH, .001)
    cup(.19, 2.44, .5, C('#7f9fb5', .3)); cyl('glasswater', .42, 2.44, .5, .03, .1, C('#cfe0e4', .08))
    arr(.88)
    for s in (-1, 1):
        with at(.5+s*.075, .62, 0, 12*s+8): soft('clog', 0, 0, 0, .095, .25, .085, white, .55, .002, 2); soft('clog_in', 0, .055, .055, .066, .1, .036, C('#4a4a4a'), .5, 0, 2)
    arr(.9); soft('bag', .3, 1.3, 0, .36, .2, .28, C('#3b3350', .7), .35, .008, 2, 6); tube('bag_h', [(.2, 1.3, .26), (.22, 1.3, .42), (.38, 1.3, .42), (.4, 1.3, .26)], .009, C('#3b3350', .7), 7, 1)
    arr(.86); pic(1.35, 1.75, .8, .5, '#e9dcc3', (('o', -.45, .1, .1, '#c98a48'), ('o', .1, -.1, .13, '#6d5a86'), ('o', .55, .25, .07, '#7f9fb5')))
    arr(.6); pendant(1.5, 1.2, 2.05, C('#6d5a86', .4), .01); 
def on3():
    arr(.95)
    with splay(-1): 
        dc = LW-.84; cbox('sign', dc, .0, 1.16, .3, .006, .2, white, .003); text('sign_t', 'SHH', dc, .006, 1.29, .085, C('#3b3350'), ARCH, .002, (90, 0, 180)); text('sign_t', 'NIGHT SHIFT', dc, .006, 1.2, .033, C('#c8452f'), ARCH, .002, (90, 0, 180)); tube('sign_s', [(dc-.1, .004, 1.36), (dc, .004, 1.47), (dc+.1, .004, 1.36)], .002, linen, 4)

# ---------- flat 7: Idris, who looks up ----------
def f7():
    arr(.3); rugq(1.35, 1.15, 1.7, 1.15, 'rug_red.png', -3)
    arr(.4)      # telescope
    with at(.98, 1.55, 0, 24):
        for i in range(3): a = i*2.094+.5; tube('tri', [(0, 0, 1.0), (math.cos(a)*.42, math.sin(a)*.42, 0)], [.022, .014], oak, 10)
        lathe('tri_top', [(0, 0), (.06, 0), (.06, .06), (.03, .1), (0, .1)], brass, 0, 0, .98)
        with at(0, 0, 1.17, 0, -58): lathe('scope', [(0, -.55), (.03, -.55), (.03, -.42), (.05, -.42), (.05, -.1), (.062, -.1), (.062, .55), (.078, .55), (.078, .72), (.066, .72), (.06, .6), (0, .6)], M('scope', '#efe3c9', .25)); [lathe('ring', [(r, z), (r+.008, z), (r+.008, z+.03), (r, z+.03)], brass) for r, z in ((.05, -.4), (.062, -.08), (.062, .5), (.05, -.14))]; tube('finder', [(0, -.095, -.3), (0, -.095, .05)], .016, brass, 10)
    arr(.44); table(1.98, 2.45, 1.0, .5, .74, walnut); arr(.72)
    with at(2.25, 2.5, .74): lathe('globe_f', [(0, 0), (.08, 0), (.08, .012), (.015, .03), (.012, .06), (0, .06)], brass); soft('starglobe', 0, 0, .06, .27, .27, .27, M('starglobe', '#1e3157', .25), 1, 0, 2); tube('meridian', [(math.cos(t)*.15, 0, .195+math.sin(t)*.15) for t in (i*math.pi/10 for i in range(20))], .005, brass, 6, 0, True); [cbox('st', .137*math.cos(a)*math.cos(b), -.137*math.sin(a)*math.cos(b)-.0, .195+.137*math.sin(b), .008, .008, .008, C('#f3dc9a'), 0) for a, b in ((.6, .2), (1.2, .6), (1.9, -.1), (2.4, .5), (1.5, -.5), (.9, -.4), (2.1, .1))]
    with at(1.78, 2.42, .74, 8): cbox('chart', 0, 0, .002, .42, .3, .003, C('#1e3157', .8), 0); [cbox('chart_l', 0, y, .005, .36, .002, .0006, C('#8fa3c4'), 0) for y in (-.1, 0, .1)]; [cbox('chart_s', x, y, .0055, .012, .012, .0008, C('#f3dc9a'), 0) for x, y in ((-.12, .06), (-.05, -.03), (.03, .07), (.09, -.08), (.14, .02))]; tube('pencil', [(-.1, -.19, .008), (.05, -.17, .008)], .004, C('#e0a52f'), 6)
    lathe('desk_lamp', [(0, 0), (.07, 0), (.07, .015), (.01, .02), (0, .02)], brass, 1.58, 2.62, .74); tube('desk_arm', [(1.58, 2.62, .75), (1.56, 2.62, 1.02), (1.68, 2.56, 1.16)], .007, brass, 8); lathe('desk_shade', [(.02, .08), (.07, 0), (.066, 0), (.015, .075)], C('#c8452f', .3), 1.7, 2.55, 1.09); light('desk', 1.7, 2.54, 1.07, 7, '#ffcf92', .04)
    arr(.5)
    with at(1.98, 1.98, 0, 185): chair_wood(0, 0, 0)
    arr(.48); shelf(1.4, 2.68, 1.42); shelf(1.4, 2.68, 1.8); arr(.76); e = books(1.44, 2.8, 1.446, 14, 7); books(1.95, 2.8, 1.446, 9, 8); e = books(1.46, 2.8, 1.826, 9, 9); lathe('orr_b', [(0, 0), (.05, 0), (.05, .01), (.008, .02), (.008, .12), (0, .12)], brass, 2.2, 2.79, 1.826); soft('orr_s', 2.2, 2.79, 1.93, .05, .05, .05, C('#e9b23c', .3), 1, 0, 2); [soft('orr_p', 2.2+a, 2.76, 1.945, .024, .024, .024, C(c, .3), 1, 0, 1) for a, c in ((-.09, '#4d6d92'), (.13, '#c8452f'))]; tube('orr_a', [(2.11, 2.77, 1.955), (2.33, 2.77, 1.955)], .002, brass, 5); P_snake(2.5, 2.79, 1.446, .05, .08, 6, .2, C('#e9b7ae', .4), 72)
    arr(.88)     # planets on strings
    for x, y, z, r, c, ring in ((.5, 1.0, 2.08, .1, '#d98f3f', 0), (.95, .8, 2.24, .055, '#c4543a', 0), (1.45, 1.0, 2.0, .13, '#e6c98f', 1), (2.0, .85, 2.2, .075, '#5f93b8', 0), (2.4, 1.05, 2.05, .06, '#8fb09a', 0)):
        soft('planet', x, y, z-r, 2*r, 2*r, 2*r, M('pl'+c, c, .6, vary=.25, vscale=7), 1, 0, 2); tube('thread', [(x, y, z+r), (x, y, CEIL)], .0018, linen, 4)
        if ring:
            with at(x, y, z, 10, 16): lathe('ringp', [(r*1.35, 0), (r*1.95, .002), (r*1.95, .006), (r*1.35, .006)], C('#c9a26c', .5))
    arr(.84); pic(.62, 1.35, .01, .01, '#24375c')
    arr(.46); curtains(.28, .98, 2.36, C('#7c3a34', .95), .22, .5)
    arr(.8); cup(2.05, 2.36, .74, C('#e0a52f', .3)); arr(.58); soft('pouffe', 2.35, 1.05, 0, .46, .46, .32, C('#7c3a34', .9), .8, .006, 2); arr(.9); books(2.25, 1.05, .325, 0); cbox('book', 2.35, 1.05, .32, .2, .15, .03, C('#23645f'), .003); cbox('book', 2.34, 1.06, .35, .18, .14, .025, C('#e6d9b8'), .003)

# ---------- flat 8: Rosa and the twins, currently living in a fort ----------
def f8():
    cols = [C(c, .5) for c in ('#d2553a', '#e9b23c', '#3f8f8a', '#f3ead4', '#33668b')]
    arr(.3); rugq(1.0, .95, 1.5, 1.2, 'rug.png')
    arr(.36)     # bunk bed on the right
    with at(2.25, 1.9, 0):
        fr = C('#e9dfc6', .45)
        for sx in (-1, 1):
            for sy in (-1, 1): cbox('bunk_post', sx*.43, sy*.9, 0, .06, .06, 1.72, fr, .008)
        for z, c in ((.3, '#d2553a'), (1.15, '#3f8f8a')):
            cbox('bunk_base', 0, 0, z, .86, 1.8, .07, fr, .005); soft('bunk_mat', 0, 0, z+.07, .8, 1.74, .13, linen, .1, 0, 2); soft('bunk_cov', 0, -.25, z+.13, .84, 1.2, .1, C(c, .95), .2, .01, 2, 3); soft('pillow', 0, .68, z+.18, .5, .3, .11, white, .6, .008, 2, 2); cbox('bunk_rail', -.43, .15, z+.24, .03, 1.45, .06, fr, .005)
        for i in range(4): cbox('rung', -.2, -.93, .38+i*.28, .34, .03, .035, fr, .005)
        cbox('rung_p', -.38, -.93, 0, .035, .035, 1.5, fr, .005); cbox('rung_p', -.03, -.93, 0, .035, .035, 1.5, fr, .005)
    arr(.62)     # the fort: two chairs, a clothes prop and a big sheet
    with at(.98, 1.62, 0):
        for x, t in ((-.62, 80), (.6, -80)):
            with at(x, .1, 0, t): chair_wood(0, 0, 0)
        arr(.7); tube('prop', [(0, .25, 0), (0, .2, 1.42)], .016, oak, 8)
        def fort(u, v):
            a = (u-.5)*2; top = 1.44-.5*abs(a)**1.15; b = (v-.45)
            z = top*(1-min(1, abs(b)/.55)**1.7*(.98 if b > 0 else .34)); x = a*(.82+.12*abs(b)); y = .2+b*1.35
            return Vector((x, y, max(.02, z+.02*math.sin(u*17+v*5)*min(1, abs(b)*3))))
        o = sheet('fort', fort, 60, 48, M('fortsheet', '#f0e2c4', .95, vary=.06)); 
        for i in range(7): soft('bunting', -.7+i*.235, -.17-.02*(i % 2), .72+.24*(1-abs(i-3)/3)-.12, .1, .012, .12, cols[i % 5], .2, 0, 1)
        arr(.9); warm = M('fairy', '#ffd27a', emit=4)
        for i in range(12): a = -1+i*2/11; soft('fairy', a*.78, -.2, 1.0-.4*abs(a)**.8+.02*math.sin(i*2), .028, .028, .034, warm, 1, 0, 1)
        light('fort_light', 0, .3, .5, 9, '#ffc46b', .1); soft('fort_cushion', -.2, .35, 0, .5, .4, .16, cols[0], .6, .01, 2, 3); soft('fort_cushion', .3, .3, 0, .42, .4, .16, cols[2], .6, .01, 2, 5)
        with at(.05, -.1, 0): soft('bear', 0, 0, 0, .17, .14, .18, C('#a9743f', .95), .9, .004, 2, 1); soft('bear_h', 0, -.01, .16, .13, .12, .12, C('#a9743f', .95), 1, .002, 2, 2); [soft('bear_e', s*.05, -.005, .245, .045, .03, .045, C('#a9743f', .95), 1, 0, 1) for s in (-1, 1)]; [soft('bear_a', s*.09, -.04, .06, .05, .09, .05, C('#a9743f', .95), 1, 0, 1) for s in (-1, 1)]; [soft('bear_l', s*.055, -.09, .0, .06, .11, .06, C('#a9743f', .95), 1, 0, 1) for s in (-1, 1)]; [cbox('bear_y', s*.025, -.07, .225, .012, .006, .012, black, 0) for s in (-1, 1)]; soft('bear_n', 0, -.068, .19, .03, .02, .022, black, 1, 0, 1)
    arr(.82)     # wooden train on an oval track
    cx, cy, rx, ry = 1.02, .62, .55, .27; tr = lambda t, r=1: (cx+math.cos(t)*rx*r, cy+math.sin(t)*ry*r)
    for e in (-.02, .02): tube('track', [(cx+math.cos(t)*(rx+e), cy+math.sin(t)*(ry+e), .02) for t in (i*math.pi/18 for i in range(36))], .006, oak, 6, 0, True)
    for i in range(28): t = i*math.pi/14; x, y = tr(t); cb = math.degrees(math.atan2(math.cos(t)*ry, -math.sin(t)*rx)); [None for _ in [0]]; exec("with at(x, y, .006, cb): cbox('sleeper', 0, 0, 0, .02, .07, .01, walnut, 0)")
    for i in range(4):
        t = -1.75+i*.27; x, y = tr(t); cb = math.degrees(math.atan2(math.cos(t)*ry, -math.sin(t)*rx))
        with at(x, y, .026, cb):
            cbox('wagon', 0, 0, .018, .11, .06, .045 if i else .035, cols[(i+0) % 5], .006); [lathe('wheel', [(0, -.035), (.016, -.035), (.016, .035), (0, .035)], black, sx*.035, 0, .016) if 0 else cbox('wheel', sx*.035, 0, 0, .03, .07, .03, black, .008) for sx in (-1, 1)]
            if i == 3: cbox('cab', -.03, 0, .05, .045, .058, .055, cols[1], .005); lathe('funnel', [(0, 0), (.01, 0), (.014, .04), (0, .04)], black, .035, 0, .05, 12)
    arr(.88); g = random.Random(6)
    for i, (x, y, z) in enumerate(((2.35, .55, 0), (2.44, .57, 0), (2.4, .56, .08), (2.52, .5, 0), (.3, .5, 0), (.36, .7, 0))):
        with at(x, y, z, g.uniform(0, 90)): cbox('block', 0, 0, 0, .078, .078, .078, cols[i % 5], .006)
    soft('ball', .32, 1.0, 0, .2, .2, .2, cols[0], 1, 0, 2)
    arr(.84)     # drawings stuck to the wall
    for i, (x, z, bg, sh) in enumerate(((.45, 1.75, '#f3ead4', (('o', 0, .3, .04, '#e9b23c'), ('-', 0, -.4, .09, '#3f8f8a'))), (.8, 1.9, '#f3ead4', (('=', 0, -.2, .05, '#d2553a'), ('o', .4, .4, .025, '#e9b23c'))), (.2, 1.62, '#dfe9ea', (('o', -.2, 0, .045, '#33668b'), ('o', .3, -.1, .03, '#d2553a'))), (.62, 1.4, '#f3ead4', (('|', -.3, 0, .012, '#3f8f8a'), ('|', .2, -.1, .012, '#d2553a'), ('o', .2, .5, .03, '#e9b23c'))))):
        pic(x, z, .24, .19 if i % 2 else .28, bg, sh, paper, 2.895)
    arr(.5); pendant(1.2, 1.1, 2.1, C('#e9b23c', .4), 18)
def on8():
    arr(.94)
    with splay(1):
        for i, (x, c, s) in enumerate(((1.42, '#d2553a', 1), (1.5, '#d2553a', 1), (1.62, '#e9b23c', .75), (1.69, '#e9b23c', .75), (1.78, '#3f8f8a', .7), (1.845, '#3f8f8a', .7))):
            with at(x, .16, 0, 185, scale=s): soft('welly_foot', 0, -.04, 0, .085, .22, .08, C(c, .3), .6, 0, 2); lathe('welly', [(.044, .04), (.045, .2), (.054, .28), (.05, .28), (.04, .1)], C(c, .3), 0, .025, 0)

# ---------- flat 10: June, who paints the sky from up here ----------
def f10():
    pc = [C(c, .25) for c in ('#d2452a', '#e9b23c', '#2f7f9a', '#e58f86', '#2f6b4a', '#f3ead4', '#2c2a35')]
    arr(.3); g = random.Random(21)
    sheet('floorcloth', lambda u, v: Vector((.35+1.95*u, .45+1.55*v, .008+.018*max(0, noise.noise(Vector((u*6, v*6, 5)))))), 48, 40, M('dust', '#e6e0d2', .9, vary=.05))
    arr(.78)
    for i in range(46):
        r = g.choice((.008, .012, .02, .032)); lathe('spat', [(0, .0025), (r*.8, .0015), (r, 0)], g.choice(pc), g.uniform(.45, 2.2), g.uniform(.52, 1.9), .028, 14, None, .3, i)
    arr(.4)      # easel with a big sky on it
    with at(1.18, 1.5, 0, 14):
        for s in (-1, 1): tube('easel', [(s*.34, -.1, 0), (s*.1, .08, 1.95)], .02, oak, 8)
        tube('easel', [(0, .6, 0), (0, .1, 1.8)], .018, oak, 8); cbox('easel_bar', 0, -.03, .68, .8, .06, .04, oak); cbox('easel_bar', 0, .04, 1.55, .5, .03, .05, oak)
        arr(.72)
        with at(0, -.085, .72, 0, -5): canvas(0, 0, .92, .86, 1)
    arr(.6)
    for i, (x, w, h, t) in enumerate(((.26, .62, .8, 14), (.34, .5, .62, 11))):
        with at(x+.1, 2.72-.1*i, 0, 6*i, -t): canvas(0, 0, w, h, 2+i)
    arr(.86)
    with at(2.2, 2.89, 1.32): canvas(0, 0, .86, .7, 4)
    arr(.44); table(2.18, 2.45, .95, .5, .78, oak); arr(.74)
    for i in range(7): 
        x = 1.82+.12*i; y = 2.42+.07*(i % 2); lathe('pot_', [(0, 0), (.036, 0), (.036, .075), (.032, .075), (.032, .06), (0, .06)], white, x, y, .78); lathe('pt', [(0, .064), (.032, .064)], pc[i], x, y, .78)
    lathe('jar_b', [(0, 0), (.05, 0), (.052, .13), (.047, .13), (.045, .02), (0, .02)], C('#8fb3b0', .1), 2.5, 2.55, .78)
    for i in range(7): a = i*.9; tube('brush', [(2.5, 2.55, .82), (2.5+.05*math.cos(a), 2.55+.05*math.sin(a), 1.06)], .004, oak, 5); soft('bristle', 2.5+.052*math.cos(a), 2.55+.052*math.sin(a), 1.055, .013, .013, .035, C('#6b3f22'), .6, 0, 1)
    arr(.52)
    with at(1.72, 1.02, 0): cyl('st', 0, 0, .56, .16, .04, oak, 32, .008); [tube('st_leg', [(math.cos(a)*.1, math.sin(a)*.1, .56), (math.cos(a)*.18, math.sin(a)*.18, 0)], [.015, .011], oak, 8) for a in (.4, 2.5, 4.6)]; arr(.84); soft('palette', 0, 0, .6, .3, .22, .014, oak, .9, 0, 2); [soft('blob', .1*math.cos(a), .07*math.sin(a), .612, .035, .035, .016, pc[i], 1, .002, 1, i) for i, a in enumerate((0, .8, 1.6, 2.4, 3.2, 4.1))]
    arr(.5); floorlamp(.35, 1.95, 1.55); arr(.66); P_rubber(2.55, 1.5, 0, .13, .2, .85, white, 81, 13)
    arr(.9); radio(.4, 1.0)
def canvas(x, y, w, h, k):
    """June's skies: bands of colour with one sun."""
    cbox('canvas', x, y, 0, w, .025, h, linen, .002); sets = {1: ('#2f5f86', '#5f93b8', '#e3b7a0', '#ef9a6a', '#d2553a'), 2: ('#e9b23c', '#ef9a6a', '#d98a86', '#6d5a86'), 3: ('#a9cbd3', '#dfe6dc', '#f3d9a8'), 4: ('#24375c', '#3f5f8a', '#8f86a8', '#e3a58f', '#f0c77a')}[k]
    n = len(sets)
    for i, c in enumerate(sets):
        z1 = h*(1-i/n); z0 = h*(1-(i+1)/n)
        def f(u, v, z0=z0, z1=z1, i=i): return Vector((x+(u-.5)*w, y-.0135-.0004*i, (z0 if i == n-1 else z0-.03*math.sin(u*7+i*2)-.02*(1 if i < n-1 else 0))*(1-v)+(z1 if i == 0 else z1+.004)*v if v < 1 else z1))
        sheet('sky', f, 36, 3, C(c, .6))
    with at(x+w*.18, y-.0165, h*.42):
        with at(tilt=90): lathe('sun_', [(0, .001), (w*.09, 0)], C('#f7e3b0', .6), n=28)
def radio(x, y):
    with at(x, y, 0, 35): cbox('radio_box', 0, 0, 0, .34, .26, .3, oak, .01); cbox('radio', 0, 0, .3, .28, .1, .17, C('#d2452a', .3), .025); cyl_ = lathe; [cbox('radio_g', -.05, -.052, .335+i*.02, .14, .004, .008, C('#efe3c9'), 0) for i in range(5)]; cbox('radio_d', .085, -.053, .4, .06, .006, .04, C('#efe3c9'), .002); tube('radio_a', [(.1, 0, .46), (.2, 0, .8)], .002, steel, 4)

# ---------- flats 4 and 9: to let. What turns up when they are taken ----------
def fyours(k):
    arr(.12)
    with at(1.0, 1.95, 0, 4): soft('mattress', 0, 0, 0, 1.25, 1.75, .2, linen, .1, .004, 2); arr(.5); soft('duvet', -.05, -.25, .16, 1.3, 1.25, .12, C('#c8705a', .95), .35, .02, 2, 4); soft('pillow', -.25, .66, .19, .5, .32, .13, white, .6, .01, 2, 3); soft('pillow', .3, .64, .19, .5, .32, .13, white, .6, .01, 2, 7)
    arr(.2)
    for x, y, z, w, d, h, t, tt in ((2.2, 2.2, 0, .56, .44, .42, 6, .2), (2.22, 2.2, .422, .44, .36, .32, -7, .28), (2.35, 1.55, 0, .46, .4, .36, -14, .34)):
        arr(tt)
        with at(x, y, z, t): crate(0, 0, 0, w, d, h)
    arr(.62); 
    with at(2.36, 1.55, .362): lamp_table(0, 0, 0, 1.1); arr(.62)
    arr(.4); 
    with at(.55, .72, 0, 200): chair_wood(0, 0, 0)
    arr(.7); P_fern(2.22, 2.2, .745, .08, .12, 13, .26, C('#e0a52f', .3), 91); arr(.55); rugq(1.5, .8, 1.1, .62, 'rug.png', -4); arr(.8); cup(.55, .72, .465, C('#33668b', .3)); arr(.9); pic(2.12 if k == 4 else .62, 1.75, .4, .5, '#f0e2c4', (('o', 0, .1, .08, '#d2452a'), ('-', 0, -.5, .12, '#2b7a74')))

# things you can stand outside your own door; the page shows one
def door_things(side):
    dc = .84 if side > 0 else LW-.84; s = 1 if side > 0 else -1
    with splay(side):
        with at(dc+s*.66, .2, 0):
            gid(1); P_fern(0, 0, 0, .1, .15, 16, .3, C('#e0a52f', .3), 95)
            gid(2)
            for i, x in enumerate((-.06, .06)):
                with at(x, 0, 0, 180): soft('welly_foot', 0, -.04, 0, .085, .24, .08, C('#e0a52f', .3), .6, 0, 2); lathe('welly', [(.046, .04), (.047, .2), (.058, .32), (.053, .32), (.04, .1)], C('#e0a52f', .3), 0, .025, 0)
            gid(3); lathe('brolly_stand', [(0, 0), (.1, 0), (.1, .45), (.092, .45), (.09, .02), (0, .02)], C('#33668b', .25))
            for q, (a, c) in enumerate(((.5, '#c8452f'), (2.6, '#efe3c9'), (4.4, '#2b5b45'))): tube('brolly', [(0, 0, .05), (math.cos(a)*.05, math.sin(a)*.05, .72)], [.012, .03], C(c, .8), 9); tube('brolly_h', [(math.cos(a)*.05, math.sin(a)*.05, .7), (math.cos(a)*.056, math.sin(a)*.056, .84), (math.cos(a)*.056+.03, math.sin(a)*.056, .87), (math.cos(a)*.056+.05, math.sin(a)*.056, .83)], .008, oak, 8, 2)
            gid(4); 
            with at(0, .02, 0, 12): crate(0, 0, 0, .34, .26, .22); cbox('ribbon', 0, 0, 0, .03, .264, .224, C('#c8452f'), 0); crate(.02, .0, .222, .22, .18, .13, False)
            gid(5)
            with at(0, 0, 0, 80, 0, 0):
                with at(0, .0, .4, 0, 80): soft('deck', 0, 0, 0, .19, .72, .012, C('#2b7a74', .5), .5, 0, 2) if 0 else cbox('deck', 0, 0, -.006, .19, .72, .014, C('#2b7a74', .5), .006); [cbox('truck', 0, q, .006, .14, .03, .03, steel) for q in (-.23, .23)]; [cbox('wh', sx*.075, q, .02, .032, .05, .05, C('#e9b23c', .4), .015) for q in (-.23, .23) for sx in (-1, 1)]
    gid(0)

# ---------- above and below ----------
def roof():
    z = 0
    box('roof_slab', -HW-.36, HW+.36, -.04, 3.24, -.0, .1, conc, .004); box('roof_felt', -HW-.1, HW+.1, .2, 3.0, .1, .12, M('felt', '#6a6d70', .95, vary=.15), 0)
    for q in ((-HW-.36, HW+.36, 3.0, 3.24), (-HW-.36, -HW-.12, -.04, 3.0), (HW+.12, HW+.36, -.04, 3.0)): box('parapet', *q, .1, .62, brick, 0); box('coping', q[0]-.03, q[1]+.03, q[2]-.03, q[3]+.03, .62, .69, conc, .006)
    # winding room, cut open
    for s in (-1, 1): box('wr_wall', *sorted((s*1.05, s*1.27)), .6, 3.0, .1, 2.1, brick, 0); 
    box('wr_back', -1.05, 1.05, 2.8, 3.0, .1, 2.1, M('wrback', '#d9cfb8', .8, vary=.12), 0); box('wr_roof', -1.42, 1.42, .45, 3.1, 2.1, 2.24, conc, .006); box('wr_floor', -1.05, 1.05, .6, 2.8, .1, .14, M('wrfloor', '#7b6a58', .7, vary=.15), 0)
    cbox('motor_bed', .1, 2.15, .14, 1.0, .5, .14, red, .01); lathe_y('motor', .52, 2.1, .55, .19, .5, C('#3f6f6b', .4)); cbox('gear', .12, 2.1, .28, .3, .36, .42, C('#3f6f6b', .4), .03)
    cbox('panel', -.75, 2.72, .6, .5, .14, .9, C('#8fa09a', .4), .01); [cyl('dialp', -.88+i*.13, 2.64, 1.3, .001, .001, brass) for i in range(1)]; [cbox('sw', -.9+i*.1, 2.63, 1.0, .05, .03, .12, black, .005) for i in range(4)]
    light('wr', 0, 1.7, 1.9, 20, '#ffd9a0', .1); lathe('dish', [(0, -.05), (.1, -.045), (.13, 0)], glow, 0, 1.7, 2.1)
    # water tank, aerials, washing
    with at(-3.4, 1.7, .12):
        for sx in (-1, 1):
            for sy in (-1, 1): cbox('tank_leg', sx*.5, sy*.4, 0, .07, .07, .5, iron, .005)
        cbox('tank', 0, 0, .5, 1.3, 1.05, .95, C('#7f8f92', .5, vary=.2), .02); cbox('tank_lid', 0, 0, 1.45, 1.38, 1.12, .05, C('#7f8f92', .5), .01); [cbox('tank_rib', x, -.53, .52, .03, .03, .9, C('#6c7b7e', .5), .004) for x in (-.33, 0, .33)]; tube('pipe', [(.45, -.2, .5), (.45, -.2, 0)], .03, steel, 8)
    for x, h in ((3.95, 1.9), (3.4, 1.5)):
        tube('mast', [(x, 2.7, .1), (x, 2.7, .1+h)], .014, steel, 6); tube('boom', [(x-.4, 2.7, h-.05), (x+.4, 2.7, h-.05)], .008, steel, 5); [tube('el', [(x-.36+i*.14, 2.5+.012*i, h-.05), (x-.36+i*.14, 2.9-.012*i, h-.05)], .005, steel, 5) for i in range(6)]
    for x in (1.7, 4.2): tube('line_post', [(x, 1.2, .1), (x, 1.2, 1.75)], .02, C('#c9c2b2'), 7)
    tube('line', [(1.7, 1.2, 1.7), (2.95, 1.2, 1.6), (4.2, 1.2, 1.7)], .003, linen, 4, 2)
    for i, (x, w, h, c) in enumerate(((2.05, .5, .8, '#f3ead4'), (2.62, .36, .5, '#d98a86'), (3.05, .34, .46, '#e0a52f'), (3.55, .56, .85, '#8fb8c9'))): sheet('wash', lambda u, v: Vector((x+(u-.5)*w, 1.2+.05*math.sin(u*8+i)*(1-v)+.06*(1-v), 1.64-h*(1-v)-.02*abs(x-2.95))), 18, 12, C(c, .95))
def lathe_y(n, x, y, z, r, l, m):
    with at(x, y, z, 90):
        with at(tilt=90): lathe(n, [(0, -l/2), (r*.85, -l/2), (r, -l/2+.03), (r, l/2-.03), (r*.85, l/2), (0, l/2)], m)
def sheave():
    with at(-.1, 2.05, .62, 90):
        with at(tilt=90): lathe('sheave', [(.06, -.03), (.06, .03), (.24, .03), (.27, .045), (.27, .02), (.255, 0), (.27, -.02), (.27, -.045), (.24, -.03), (.06, -.03)], red, n=40); [box('spoke', *( (.1, .22, -.02, .02)), .031, .036, brass, 0) if q == 0 else spoke(q) for q in range(6)]
def spoke(q):
    with at(0, 0, 0, q*60): box('spoke', .1, .22, -.02, .02, .031, .036, brass, 0)
def ground():
    e = M('earth', img='earth.png', size=1.4, rough=1)
    box('pave', -7.2, 7.2, -.9, 3.3, -.14, 0, M('pave', img='concrete.png', size=1.2, rough=.8), .006); box('kerb', -7.2, 7.2, -1.05, -.9, -.2, .0, conc, .01)
    box('earth', -7.2, -SX-.2, -.85, 3.3, -8, -.14, e, 0); box('earth', SX+.2, 7.2, -.85, 3.3, -8, -.14, e, 0); box('earth', -SX-.2, SX+.2, -.85, 3.3, -8, -1.5, e, 0)
    for s in (-1, 1): box('pit_wall', *sorted((s*(SX+.02), s*(SX+.2))), -.86, 3.2, -1.5, -.14, brick, 0); box('footing', *sorted((s*(HW-.2), s*(HW+.5))), -.87, 3.2, -1.1, -.14, conc, .01)
    box('pit_floor', -SX, SX, -.86, 3.2, -1.52, -1.46, conc, 0); box('pit_back', -SX, SX, 3.0, 3.2, -1.46, -.14, M('shaft', '#6d655c', .9, vary=.2), 0)
    for x in (-.3, .3): tube('spring', [(x+.09*math.cos(t), 2.2+.09*math.sin(t), -1.46+t*.0135) for t in (i*.55 for i in range(80))], .012, red, 6); cbox('buffer', x, 2.2, -.88, .22, .22, .04, iron)
    tube('drain', [(-7, -.6, -.75), (-2, -.6, -.8), (-1.4, -.6, -.95)], .07, C('#a9522f', .7), 10); tube('water', [(7, -.6, -.6), (1.6, -.6, -.62)], .03, C('#4d7da0', .5), 8)
    g = random.Random(9); [soft('stone', g.choice((-1, 1))*g.uniform(1.4, 6.8), -.86, g.uniform(-5.0, -.4), g.uniform(.08, .22), .06, g.uniform(.06, .15), C('#9a8f80', .9), .9, .01, 2, i) for i in range(40)]
