import sys, glob
from PIL import Image

falhou = False
for path in sorted(glob.glob('frames/*.png')):
    im = Image.open(path).convert('RGB')
    px = list(im.getdata())
    rosa = sum(1 for r, g, b in px if r > 200 and g < 90 and b > 200)
    pct = 100.0 * rosa / len(px)
    print(path, 'rosa', rosa, 'de', len(px), '%.3f%%' % pct, flush=True)
    if pct > 0.05:
        falhou = True
if falhou:
    print('ERRO rosa-erro acima de 0.05%', flush=True)
    sys.exit(1)
print('OK 0 rosa-erro (<=0.05%)', flush=True)
