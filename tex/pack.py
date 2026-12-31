"""One tall strip of every repeating surface; the alpha channel holds its height."""
import os; from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
L = ['', 'terrazzo', 'concrete', 'brick', 'tile_green', 'tile_white', 'lino', 'boards', 'boards_old', 'walnut', 'oak', 'ply', 'coir', 'card', 'rug', 'rug_red', 'earth', 'view',
     'wp_baker', 'wp_plants', 'wp_blue', 'wp_green', 'wp_brown', 'wp_grey', 'wp_night', 'wp_kids', 'wp_plaster', 'wp_dusk']
S = 512; o = Image.new('RGBA', (S, S*len(L)), (255, 255, 255, 255))
for i, n in enumerate(L):
    if not n: continue
    im = Image.open(n+'.png').convert('RGB').resize((S, S), Image.LANCZOS); h = n+'_h.png'
    a = Image.open(h).convert('L').resize((S, S), Image.LANCZOS).point(lambda v: 128+v//2) if os.path.exists(h) else Image.new('L', (S, S), 255)
    im.putalpha(a); o.paste(im, (0, i*S))
o.save('../data/surfaces.webp', quality=82, method=6, exact=True); print(os.path.getsize('../data/surfaces.webp')//1024, 'KB')
