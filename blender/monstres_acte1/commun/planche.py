"""Pictures side by side (Apple python3, Pillow). planche.py cote <mock-up> x0,y0,x1,y1 <render> <output>  |  clip <output> <columns> <pictures...>"""
import sys
from PIL import Image, ImageDraw
def cote(maq, boite, rendu, sortie):
    r = Image.open(rendu).convert('RGB'); m = Image.open(maq).convert('RGB').crop([int(x) for x in boite.split(',')]).resize(r.size, Image.LANCZOS); w, h = r.size; vertical = w > h * 1.3; W = Image.new('RGB', (w, h * 2 + 6) if vertical else (w * 2 + 6, h), (255, 255, 255)); W.paste(m, (0, 0)); W.paste(r, (0, h + 6) if vertical else (w + 6, 0)); W.save(sortie)
def clip(sortie, col, fichiers):
    I = [Image.open(f).convert('RGB') for f in fichiers]; w, h = I[0].size; n = int(col); W = Image.new('RGB', (n * (w + 4), -(-len(I) // n) * (h + 4)), (255, 255, 255)); d = ImageDraw.Draw(W)
    for i, x in enumerate(I): p = (i % n * (w + 4), i // n * (h + 4)); W.paste(x, p); d.text((p[0] + 6, p[1] + 4), fichiers[i].rsplit('_', 1)[-1][:-4], fill=(255, 230, 120))
    W.save(sortie)
if __name__ == '__main__': cote(*sys.argv[2:6]) if sys.argv[1] == 'cote' else clip(sys.argv[2], sys.argv[3], sys.argv[4:])
