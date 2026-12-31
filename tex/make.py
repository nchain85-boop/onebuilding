"""Draws every repeating surface: wallpapers, terrazzo, brick, cut concrete, wood, lino."""
import numpy as np, math, random, os
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R = random.Random(4); G = np.random.default_rng(4)
def hx(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def fbm(n, octs, seed=0, ax=1, ay=1):
    g = np.random.default_rng(seed); out = np.zeros((n, n)); amp = 1
    for o in octs:
        a = g.random((max(2, o*ay), max(2, o*ax)))
        a = np.pad(a, ((2, 2), (2, 2)), mode='wrap')
        im = Image.fromarray((a*255).astype('uint8')); w, h = im.size
        sx = n/(w-4); sy = n/(h-4)
        im = im.resize((int(w*sx), int(h*sy)), Image.BICUBIC)
        x, y = int(2*sx), int(2*sy); b = np.asarray(im, float)[y:y+n, x:x+n]/255
        out += amp*(b-.5); amp *= .55
    return out/out.std()
def save(a, n): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(n)
def aged(im, amt, seed):
    a = np.asarray(im.convert('RGB'), float); n = a.shape[0]
    return a*(1+amt*fbm(n, (3, 7, 17, 60, 200), seed)[..., None])

# terrazzo, repeats every 1.2 m
def chips(n, base, cols, count, lo, hi, seed, name):
    r = random.Random(seed); S = 2; im = Image.new('RGB', (n*S, n*S), base); d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = r.random()*n*S, r.random()*n*S; s = (lo+(hi-lo)*r.random()**2.6)*S; k = r.randint(4, 7); a0 = r.random()*6
        p = [(math.cos(a0+i*2*math.pi/k)*s*r.uniform(.6, 1.1), math.sin(a0+i*2*math.pi/k)*s*r.uniform(.6, 1.1)) for i in range(k)]
        c = tuple(int(v*r.uniform(.88, 1.08)) for v in hx(r.choice(cols)))
        for ox in (-n*S, 0, n*S):
            for oy in (-n*S, 0, n*S):
                if -60 < x+ox < n*S+60 and -60 < y+oy < n*S+60: d.polygon([(x+ox+a, y+oy+b) for a, b in p], fill=c)
    im = im.resize((n, n), Image.LANCZOS); save(aged(im, .02, seed), name)
chips(1536, hx('#e4dccb'), ['#b7563f', '#3d6e69', '#f7f3e8', '#8d8577', '#d2a349', '#4d4640', '#cfc4b0'], 9000, 3, 17, 1, 'terrazzo.png')
chips(1024, hx('#a9a49a'), ['#8d877d', '#c7c1b4', '#77716a', '#b5a78f', '#d8d2c6', '#6b6660'], 7000, 2, 15, 2, 'concrete.png')

# brick seen on its cut end, 0.9 x 0.9 m
n = 1024; W, H = 4, 12; m = 9
im = Image.new('RGB', (n, n), hx('#c9bfae')); hh = Image.new('L', (n, n), 60); d = ImageDraw.Draw(im); dh = ImageDraw.Draw(hh)
for j in range(H):
    for i in range(-1, W+1):
        x = (i+(j % 2)*.5)*n/W; y = j*n/H; r = random.Random(j*9+i % W)
        f = r.uniform(.84, 1.1); c = tuple(int(v*f) for v in hx(r.choice(['#97543f', '#8a4a38', '#a5644c', '#7d4335', '#9c5b45'])))
        q = [x+m/2+r.uniform(0, 3), y+m/2+r.uniform(0, 2), x+n/W-m/2-r.uniform(0, 3), y+n/H-m/2-r.uniform(0, 2)]
        d.rounded_rectangle(q, 4, fill=c); dh.rounded_rectangle(q, 4, fill=210)
save(aged(im, .06, 3), 'brick.png'); a = np.asarray(hh.filter(ImageFilter.GaussianBlur(2)), float); save(a+8*fbm(n, (40, 120, 300), 5), 'brick_h.png')

# glazed tiles, 6 x 6 over 0.9 m, each a little different, with a height map
def tiles(name, col, k, n=1536, grout='#d9d3c3', spread=.09, gap=6, seed=0):
    im = Image.new('RGB', (n, n), hx(grout)); hh = Image.new('L', (n, n), 20); d = ImageDraw.Draw(im); dh = ImageDraw.Draw(hh); s = n/k
    r = random.Random(seed)
    for i in range(k):
        for j in range(k):
            f = r.uniform(1-spread, 1+spread); t = r.uniform(-.05, .05)
            c = hx(col); c = tuple(int(max(0, min(255, v*f*(1+t*e)))) for v, e in zip(c, (1, 0, -1)))
            q = [i*s+gap/2, j*s+gap/2, (i+1)*s-gap/2, (j+1)*s-gap/2]
            d.rounded_rectangle(q, 6, fill=c); dh.rounded_rectangle(q, 8, fill=235)
    a = np.asarray(im, float); save(a*(1+.018*fbm(n, (9, 30, 90), seed)[..., None]), name)
    b = np.asarray(hh.filter(ImageFilter.GaussianBlur(4)), float); save(b+3.5*fbm(n, (5, 12, 25), seed+9), name.replace('.png', '_h.png'))
tiles('tile_green.png', '#1f7f79', 6, seed=1)
tiles('tile_white.png', '#efe9dc', 6, spread=.035, grout='#b9b0a0', seed=2)

# checked lino, 1.2 m
n = 1024; im = Image.new('RGB', (n, n)); d = ImageDraw.Draw(im)
for i in range(4):
    for j in range(4): d.rectangle([i*256, j*256, i*256+255, j*256+255], fill=hx('#efe4cb') if (i+j) % 2 else hx('#a93f2c'))
a = np.asarray(im, float); marb = fbm(n, (6, 14, 40, 110), 7); a = a*(1+.05*marb[..., None]) + 10*(np.abs(fbm(n, (5, 12, 30), 8)) < .05)[..., None]
save(a, 'lino.png')

# boards along x, 1.6 x 1.6 m
def boards(name, k, cols, seed, n=1536):
    g = random.Random(seed); out = np.zeros((n, n, 3)); hh = np.full((n, n), 200.); w = n//k
    for j in range(k):
        off = g.randint(0, n-1); c = np.array(hx(g.choice(cols)), float)*g.uniform(.92, 1.06)
        gr = np.roll(fbm(n, (4, 9, 22), seed*31+j, 1, 14), off, 1)[:w] ; fine = np.roll(fbm(n, (6, 14), seed*17+j, 1, 40), off, 1)[:w]
        out[j*w:j*w+w] = c*(1+.07*gr[..., None]+.05*fine[..., None])
        out[j*w:j*w+4] *= .42; hh[j*w:j*w+4] = 40
        x = (off*7) % n; out[j*w:j*w+w, x:x+4] *= .45; hh[j*w:j*w+w, x:x+4] = 40
    save(out, name); save(hh, name.replace('.png', '_h.png'))
boards('boards.png', 12, ['#b07a47', '#a56e3d', '#bd8852', '#9c6536'], 5)
boards('boards_old.png', 12, ['#97826a', '#8c775f', '#a38f76'], 6)
def wood(name, col, seed, n=1024):
    a = np.array(hx(col), float)*(1+.10*fbm(n, (3, 7, 15), seed, 1, 12)[..., None]+.06*fbm(n, (5, 11), seed+1, 1, 50)[..., None]); save(a, name)
wood('walnut.png', '#6b3f22', 11); wood('oak.png', '#c39360', 12); wood('ply.png', '#d8b888', 13)

# wallpapers, 0.53 m rolls
n = 1024
def paper(name, bg, draw, seed, age=.018):
    S = 2; im = Image.new('RGB', (n*S, n*S), hx(bg)); draw(ImageDraw.Draw(im), n*S); im = im.resize((n, n), Image.LANCZOS)
    save(aged(im, age, seed), name)
def sun(d, n):      # baker: rising suns, 1960s
    k = n//4
    for j in range(-1, 6):
        for i in range(-1, 5):
            cx = i*k+(j % 2)*k//2+k//2; cy = n-j*k//1.0*.5*1.0
            cy = (j*k*.5)
            pass
    for j in range(9):
        for i in range(-1, 5):
            cx = i*k+(j % 2)*k/2+k/2; cy = j*k/2
            for r, c in ((k*.5, '#d98f1f'), (k*.42, '#f6dd9a'), (k*.33, '#c9602a'), (k*.24, '#f6dd9a'), (k*.14, '#d98f1f')):
                d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=hx(c))
paper('wp_baker.png', '#f6dd9a', sun, 21)
def arch(d, n):     # plants: stacked petals in pinks
    k = n//4
    for j in range(5):
        for i in range(-1, 5):
            x = i*k+(j % 2)*k/2+k/2; y = j*k
            for s, c in ((.94, '#d9828a'), (.72, '#f3c3bf'), (.46, '#c4606e')):
                w = k*.44*s; h = k*.95*s/2
                p = [(x+w*math.sin(t)*abs(math.sin(t))**.35, y-h*math.cos(t)) for t in (q*math.pi/40 for q in range(80))]
                d.polygon(p, fill=hx(c))
paper('wp_plants.png', '#f3cfc9', arch, 22)
def stripe(cols):
    def f(d, n):
        x = 0; k = n/8
        for i in range(8): d.rectangle([i*k, 0, i*k+k*.5, n], fill=hx(cols[0])); d.rectangle([i*k+k*.62, 0, i*k+k*.68, n], fill=hx(cols[1]))
    return f
paper('wp_blue.png', '#c9d3d6', stripe(['#8fa9b8', '#e9e4d6']), 23, .05)
def dots(d, n):
    k = n/6
    for i in range(6):
        for j in range(6):
            x = (i+.5)*k; y = (j+.5)*k; q = k*.36
            d.polygon([(x, y-q), (x+q, y), (x, y+q), (x-q, y)], fill=hx('#8e9b62')); q *= .45
            d.polygon([(x, y-q), (x+q, y), (x, y+q), (x-q, y)], fill=hx('#e2dfc0'))
paper('wp_green.png', '#c5c79a', dots, 24, .05)
def leafy(d, n):
    k = n/5
    for i in range(5):
        for j in range(5):
            x = (i+.5)*k; y = (j+.5)*k; s = 1 if (i+j) % 2 else -1
            for t in range(-3, 4):
                cx = x+t*k*.05*s; cy = y+t*k*.13
                for e in (-1, 1): d.ellipse([cx+e*k*.13-k*.09, cy-k*.045, cx+e*k*.13+k*.09, cy+k*.045], fill=hx('#b98a72'))
paper('wp_brown.png', '#e6d3bd', leafy, 25, .05)
paper('wp_grey.png', '#d8d3cc', stripe(['#c3a9a4', '#b0928c']), 26, .05)

# rug, 1 x 1 (whole)
n = 1024; im = Image.new('RGB', (n, n), hx('#e8dcc2')); d = ImageDraw.Draw(im)
for i, c in enumerate(['#23645f', '#e8dcc2', '#d99a2b', '#e8dcc2', '#b8493a', '#23645f', '#e8dcc2', '#d99a2b']):
    q = 60+i*58; d.ellipse([q, q, n-q, n-q], fill=hx(c))
a = np.asarray(im, float)*(1+.06*fbm(n, (60, 200), 31)[..., None]); save(a, 'rug.png')
# coir doormat
save(np.array(hx('#a77b48'), float)*(1+.14*fbm(1024, (90, 250), 41)[..., None]), 'coir.png')
save(np.array(hx('#b98b5c'), float)*(1+.035*fbm(1024, (4, 60), 42, 1, 8)[..., None]), 'card.png')

# view outside: hazy roofs, no real place
w, h = 2048, 1024; a = np.zeros((h, w, 3)); t = np.linspace(0, 1, h)[:, None, None]
a[:] = np.array(hx('#b9cfda'))*(1-t)+np.array(hx('#fbe6cc'))*t
im = Image.fromarray(a.astype('uint8')); d = ImageDraw.Draw(im); r = random.Random(8)
for row, (c, y0) in enumerate((('#c9ccca', 500), ('#b7aca6', 600), ('#a17f72', 720))):
    x = -20
    while x < w:
        ww = r.randint(70, 190); y = y0+r.randint(-90, 50); ff = r.uniform(.93, 1.05); cc = tuple(int(v*ff) for v in hx(c)); d.rectangle([x, y, x+ww, h], fill=cc)
        if r.random() < .5: d.polygon([(x, y), (x+ww/2, y-40), (x+ww, y)], fill=cc)
        for wy in range(y+18, h, 34):
            for wx in range(x+12, x+ww-14, 26):
                q = r.choice((.86, .9, 1.08))
                if r.random() < .7: d.rectangle([wx, wy, wx+10, wy+16], fill=tuple(int(v*q) for v in cc))
        x += ww+r.randint(-4, 12)
im.filter(ImageFilter.GaussianBlur(5)).save('view.png')

def stars(d, n):
    r = random.Random(3); k = n/5
    for i in range(5):
        for j in range(5):
            x = (i+.5+(j % 2)*.5) % 5*k; y = (j+.5)*k; q = k*(.2 if (i+j) % 2 else .11)
            p = [(x+math.sin(t*math.pi/4)*(q if t % 2 == 0 else q*.32), y-math.cos(t*math.pi/4)*(q if t % 2 == 0 else q*.32)) for t in range(8)]
            d.polygon(p, fill=hx('#d9b45c' if (i+j) % 2 else '#8fa3c4'))
paper('wp_night.png', '#24375c', stars, 31, .03)
def kites(d, n):
    k = n/4
    for i in range(4):
        for j in range(4):
            x = (i+.5)*k; y = (j+.5+.25*(i % 2))*k % n; q = k*.2; c = ('#d2553a', '#e9b23c', '#3f8f8a', '#f3ead4')[(i*3+j) % 4]
            d.polygon([(x, y-q*1.3), (x+q, y-q*.2), (x, y+q*1.4), (x-q, y-q*.2)], fill=hx(c)); d.line([(x, y-q*1.3), (x, y+q*1.4)], fill=hx('#5f7f8f'), width=4)
            for t in range(3): d.ellipse([x-6+14*(-1)**t, y+q*1.6+t*16, x+6+14*(-1)**t, y+q*1.6+t*16+10], fill=hx(c))
paper('wp_kids.png', '#a9cbd3', kites, 32, .02)
paper('wp_plaster.png', '#ece6da', lambda d, n: None, 33, .03)
def reeds(d, n):
    k = n/8
    for i in range(8):
        for j in range(8):
            x = (i+.5)*k; y = (j+.5)*k; s = 1 if (i+j) % 2 else -1
            d.arc([x-k*.4, y-k*.4, x+k*.4, y+k*.4], 0 if s > 0 else 180, 180 if s > 0 else 360, fill=hx('#9883ad'), width=14)
paper('wp_dusk.png', '#d3c5dd', reeds, 34, .025)
n = 1024; im = Image.new('RGB', (n, n), hx('#6b2f2a')); d = ImageDraw.Draw(im); d.rectangle([40, 40, n-40, n-40], outline=hx('#d9b06a'), width=26); d.rectangle([110, 110, n-110, n-110], outline=hx('#2a4a5e'), width=50)
for i in range(3):
    for j in range(3):
        x = 300+i*212; y = 300+j*212
        for q, c in ((96, '#d9b06a'), (72, '#2a4a5e'), (40, '#c4543a')): d.polygon([(x, y-q), (x+q, y), (x, y+q), (x-q, y)], fill=hx(c))
save(np.asarray(im, float)*(1+.06*fbm(n, (60, 200), 35)[..., None]), 'rug_red.png')
save(np.array(hx('#5a4433'), float)*(1+.16*fbm(1024, (5, 14, 40, 120, 300), 36)[..., None]), 'earth.png')
