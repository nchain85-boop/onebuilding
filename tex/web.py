"""Swatches and lettering for the page. The Chinese font keeps only the characters the page uses, plus common ones for names and mats."""
import os, re, subprocess, sys; from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
for p in ('grey', 'blue', 'green', 'brown', 'baker', 'plants', 'night', 'kids', 'dusk', 'plaster'): Image.open(f'tex/wp_{p}.png').resize((128, 128), Image.LANCZOS).save(f'img/wp-{p}.webp', quality=80)
t = ''.join(open(f).read() for f in ('js/words.js', 'js/app.js')); cjk = ''.join(sorted(set(re.findall(r'[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]', t))))+'欢迎回家请脱鞋不在你好出入平安快递放门口勿扰别敲门开心猫狗主人的我们爱今天早点睡福喜家和王李张刘陈杨赵黄周吴徐孙胡朱高林何郭马罗小大老'
src = '/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'
for w, f in ((600, 'Medium' if os.path.exists(src % 'Medium') else 'Bold'), (900, 'Black')): subprocess.run([sys.executable, '-m', 'fontTools.subset', src % f, '--font-number=2', f'--text={cjk}', '--flavor=woff2', f'--output-file=fonts/sc-{w}.woff2'], check=True)
