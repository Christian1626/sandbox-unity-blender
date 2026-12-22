"""python3 planche.py dossier_images sortie gris(0/1) : labelled contact sheet of the requested frames."""
import sys
from PIL import Image, ImageDraw, ImageFont
d, out, gris = sys.argv[1], sys.argv[2], sys.argv[3] == '1'
N = {6: 'armé 1', 9: 'contact 1', 12: 'fin de taille', 24: 'tour', 26: 'contact 2', 30: 'fin du tour', 41: 'relais', 47: 'charge', 51: 'creux', 54: 'coup 3', 56: 'image de choc', 57: 'explosion', 60: 'réplique 1', 64: 'réplique 3', 75: 'retombée', 90: 'refroidi'}
W, H = 640, 360; S = Image.new('RGB', (4*(W+6)+6, 4*(H+34)+6), '#faf6f0'); D = ImageDraw.Draw(S); f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 20)
for i, (k, n) in enumerate(N.items()):
    x, y = 6+(i % 4)*(W+6), 6+(i//4)*(H+34); im = Image.open(f'{d}/{k:03d}.png').convert('RGB').resize((W, H)); S.paste(im.convert('L').convert('RGB') if gris else im, (x, y+28)); D.text((x+2, y+2), f'V{k}  {n}', fill='#2a1a14', font=f)
S.save(out)
