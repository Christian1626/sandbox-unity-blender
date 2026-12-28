"""Ce qui est grave dans les cartes de sort : uv run --with numpy --with scipy --with pillow --with playwright==<version deja installee> python gravures.py <dossier>      (Resources/Hud du jeu)
Hud_Gravures.png, 2048 x 1024, un canal : distance au bord du trait, .5 sur le bord, 1 a 24 px dedans, 0 a 24 px dehors. En haut, deux rangs de huit cases de 256 : les huit sorts de l'orc (ordre de Sorts.NOMS), l'attaque I, II, III ; puis les niveaux I, II, III. En bas, trois rangs de quatre cases de 512 x 170 : les titres, dans l'ordre de Cartes.TITRES, puis « Tourbillon », la tornade avant son niveau III.
Lettres : Cinzel, OFL (blender/fonts)."""
import base64, io, os, re, sys, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
from playwright.sync_api import sync_playwright
ICI = os.path.dirname(os.path.abspath(__file__)); SIGNES = re.findall(r"'(M[^']+)'", open(ICI+'/signes.py').read())[:8]
TITRES = ['CRI', 'COLOSSE|DE BASALTE', 'BANDE', 'SURF', 'TORNADE', 'SALVE', 'LIEN', 'ACIER|GÉANT', 'ATTAQUE', 'TOURBILLON']
# one blade: a long leaf with a guard, drawn from the tip; x along the blade
LAME = 'M-9.6 0C-5 -1.5 1 -1.7 5.4 -1.15L5.4 -2.5L6.5 -2.5L6.5 -.62L9.6 -.5L9.6 .5L6.5 .62L6.5 2.5L5.4 2.5L5.4 1.15C1 1.2 -5 .8 -9.6 0Z'
JS = """async d => { const f = new FontFace('C', 'url(data:font/ttf;base64,' + d.police + ')', { weight: '400 900' }); await f.load(); document.fonts.add(f); const k = document.createElement('canvas'), E = 2; k.width = 2048 * E; k.height = 1024 * E; const c = k.getContext('2d'); c.scale(E, E); c.fillStyle = '#000'; c.fillRect(0, 0, 2048, 1024); c.fillStyle = c.strokeStyle = '#fff'; c.lineCap = 'butt'; c.lineJoin = 'miter'; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
  const en = (i, g) => { c.save(); c.translate(i % 8 * 256 + 128, (i >> 3) * 256 + 128); g(); c.restore(); };
  d.signes.forEach((s, i) => en(i, () => { c.scale(8, 8); c.translate(-12, -12); c.lineWidth = 1.7; c.lineJoin = 'round'; c.stroke(new Path2D(s)); }));
  const l = new Path2D(d.lame), lame = (a, x, y, e) => { c.save(); c.translate(x, y); c.rotate(a * Math.PI / 180); c.scale(e, e); c.fill(l); c.restore(); };
  en(8, () => lame(-45 + 180, 0, 0, 10.4)); en(9, () => { lame(-45 + 180, 0, 0, 10.4); c.save(); c.globalCompositeOperation = 'source-over'; lame(45, 0, 0, 10.4); c.restore(); }); en(10, () => { lame(-45 + 180, -10, 6, 9.4); lame(45, 10, 6, 9.4); lame(90, 0, -4, 10.6); });
  ['I', 'II', 'III'].forEach((t, i) => en(11 + i, () => { c.font = '800 150px C'; c.fillText(t, 0, 54); }));
  d.titres.forEach((t, i) => { const m = t.split('|'), x = i % 4 * 512 + 256, y = 512 + (i >> 2) * 170 + 85, h = m.length > 1 ? 66 : 82; c.font = '800 ' + h + 'px C'; c.letterSpacing = '4px'; m.forEach((w, j) => { const l = c.measureText(w).width, e = Math.min(1, 440 / l); c.save(); c.translate(x, y + h * .36 + (j - (m.length - 1) / 2) * h * 1.04); c.scale(e, e); c.fillText(w, 0, 0); c.restore(); }); });
  return k.toDataURL().split(',')[1]; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); r = b.new_page().evaluate(JS, dict(signes=SIGNES, titres=TITRES, lame=LAME, police=base64.b64encode(open(ICI+'/../fonts/Cinzel.ttf', 'rb').read()).decode())); b.close()
a = np.array(Image.open(io.BytesIO(base64.b64decode(r))).convert('L')) > 127; d = (edt(a)-edt(~a))/2; d = d.reshape(1024, 2, 2048, 2).mean((1, 3)); Image.fromarray((np.clip(.5+d/48, 0, 1)*255+.5).astype(np.uint8)).save(sys.argv[1]+'/Hud_Gravures.png'); print('gravures', d.max())
