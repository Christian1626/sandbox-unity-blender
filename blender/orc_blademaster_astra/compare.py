"""Compose the three review sheets without altering the Blender renders."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

here = Path(__file__).resolve().parent
stage = int(sys.argv[1])
folder = here / 'renders' / f'{stage:02}'
reference = Image.open(sys.argv[2] if len(sys.argv) > 2 else Path.home() / 'Downloads/lame.png').convert('RGB')
paper, wine, sand = '#f0e1d3', '#792524', '#c5a58e'
fonts = Path('/System/Library/Fonts/Supplemental')


def title(draw, pos, text, size, serif=False, fill=wine):
    font = ImageFont.truetype(str(fonts / ('Georgia.ttf' if serif else 'Arial Bold.ttf')), size)
    draw.text(pos, text, fill=fill, font=font, anchor='lm')


def canvas(w, h, note):
    im = Image.new('RGB', (w, h), paper)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 77), fill=wine)
    title(d, (29, 39), 'MAÎTRE DES LAMES', 34, True, paper)
    title(d, (w - 458, 40), f'ASTRA    /    0{stage}     +     {note}', 17, fill=paper)
    d.line((21, h-16, w-21, h-16), fill=sand, width=2)
    return im, d


def shot(name):
    im = Image.open(folder / (name + '.png')).convert('RGBA')
    bounds = im.getbbox()
    if name != 'face':
        x, y, r, b = bounds
        if min(x, y, im.width-r, im.height-b) <= 1:
            raise ValueError(f'{name} is cropped: {bounds} / {im.size}')
        im = im.crop(bounds)
    return im


def place(im, item, rect):
    x, y, w, h = rect
    item = ImageOps.contain(item, (w, h), Image.Resampling.LANCZOS)
    at = (x + (w-item.width)//2, y + (h-item.height)//2)
    im.paste(item, at, item if item.mode == 'RGBA' else None)


label = ['VOLUMES', 'VISAGE & ARMURE', 'COULEUR & LUMIÈRE'][stage-1]
board, pen = canvas(1500, 1064, label)
title(pen, (28, 107), '01    /    MAQUETTE', 16)
title(pen, (657, 107), '02    /    BLENDER', 16)
place(board, reference.crop((0, 30, 707, 1040)), (20, 132, 616, 896))
place(board, shot('hero'), (644, 135, 522, 888))
pen.line((1179, 95, 1179, 1028), fill=sand)
if stage == 1:
    title(pen, (1200, 107), '03    /    FACE ET PROFIL', 16)
    place(board, shot('front'), (1190, 135, 300, 436))
    place(board, shot('side'), (1190, 600, 300, 426))
else:
    title(pen, (1200, 107), '03    /    PORTRAIT', 16)
    place(board, reference.crop((573, 716, 906, 1079)), (1195, 140, 290, 327))
    place(board, shot('face'), (1195, 475, 290, 325))
    place(board, shot('play'), (1195, 812, 290, 214))
board.save(folder / 'comparatif.png')

turn, pen = canvas(1260, 1180, 'VUES ORTHOGRAPHIQUES')
for k, (name, label, box) in enumerate([
        ('front', 'FACE', (716, 92, 954, 415)), ('side', 'PROFIL', (956, 92, 1180, 415)),
        ('back', 'DOS', (1185, 92, 1415, 415))]):
    x = 420*k
    title(pen, (x+25, 110), label, 17)
    ref = reference.crop(box)
    if name != 'side':
        ref = ImageOps.mirror(ref)
    place(turn, ref, (x+14, 140, 392, 478))
    place(turn, shot(name), (x+14, 647, 392, 489))
title(pen, (22, 1148), 'MAQUETTE EN HAUT  /  FACE ET DOS EN MIROIR POUR ALIGNER L’ÉPAULIÈRE SUR LA VUE PRINCIPALE', 12)
turn.save(folder / 'vues.png')
if stage == 3:
    for name in ('hero', 'face'):
        image = Image.open(folder / (name+'.png')).convert('RGBA')
        matte = Image.new('RGB', image.size, paper)
        matte.paste(image, (0, 0), image)
        matte.save(folder / (name + '_papier.png'))
