"""Draws the two pictures of the HUD (Fil.cs): python3 signes.py <folder>. Needs Playwright.
Hud_Signes.png: ten cells of 160 px, one per spell in the order of Sorts.NOMS; a sign is 96 px wide in the middle of its cell. Hud_Trait.png: the line of life, 10 px for one unit of a screen 1080 high.
White on a dark edge: the game tints them, the edge stays dark and keeps them readable over fire."""
import base64, json, sys
from playwright.sync_api import sync_playwright
SIGNES = [
    'M5 9.5v5M9 6.5c2 3.5 2 7.5 0 11M13 4c3.2 5 3.2 11 0 16M17 1.5c4.4 6.5 4.4 14.5 0 21',                                  # Cri
    'M12 2l8 5v9l-8 6-8-6V7zM4 7l8 3 8-3M12 10l-3 6 3 6',                                                                    # Colosse
    'M2.5 16.5L16.5 2.5l5 5L7.5 21.5zM8 11l5 5M11 8l5 5',                                                                    # Bande
    'M2 16c5 0 6.5-10 12.5-10 4 0 6 2.8 5.3 5.5-1-1.8-4-2.2-4.8-.3-.9 2.3 2 4.8 6.5 4.8M2 20.5h20',                           # Surf
    'M2.5 4c5 2.4 14 2.4 19 0M5 8.8c4 2 10 2 14 0M7.5 13.4c3 1.5 6.5 1.5 9 0M10 17.8c1.3.8 3 .8 4.3 0M12.2 21.5l.1.5',         # Tornade
    'M3 21c2-5 16-5 18 0M2.5 14.5c2-6.5 17-6.5 19 0M2 8c2-7.5 18-7.5 20 0',                                                   # Salve
    'M2.5 19a2.3 2.3 0 1 0 4.6 0a2.3 2.3 0 1 0-4.6 0M8.7 13a2.7 2.7 0 1 0 5.4 0a2.7 2.7 0 1 0-5.4 0M15.4 6a3.1 3.1 0 1 0 6.2 0a3.1 3.1 0 1 0-6.2 0M6.5 17.3l2.7-2.5M13.3 11l2.8-2.8',   # Lien
    'M10 15.5V2c5 3 6 9 4.5 13.5zM6.5 15.5h11.5M12.2 15.5V22',                                                               # Acier
    'M12 2.5a9.5 9.5 0 1 0 0 19a9.5 9.5 0 1 0 0-19M14.5 3c-6.5 4-6.5 14 0 18M7 9.5a1.4 1.4 0 1 0 .01 0M6.5 15.2a.8.8 0 1 0 .01 0',      # Lune
    'M12 2.5c4 5.6 6.6 9 6.6 12.4a6.6 6.6 0 1 1-13.2 0c0-3.4 2.6-6.8 6.6-12.4zM8.9 15.2a3.2 3.2 0 0 0 3.1 3.1',               # Soin
]
JS = """d => { const f = (w, h, g) => { const k = document.createElement('canvas'); k.width = w; k.height = h; g(k.getContext('2d')); return k.toDataURL().split(',')[1]; }, nuit = 'rgba(6,9,17,', C = 160;
  const signes = f(C * d.length, C, c => d.forEach((s, i) => { const p = new Path2D(s); c.save(); c.beginPath(); c.rect(i * C, 0, C, C); c.clip(); c.translate(i * C + 32, 32); c.scale(4, 4); c.lineCap = c.lineJoin = 'round'; c.shadowColor = nuit + '.85)'; c.shadowBlur = 26; c.strokeStyle = nuit + '.62)'; c.lineWidth = 5.5; c.stroke(p); c.shadowColor = 'transparent'; c.strokeStyle = '#fff'; c.lineWidth = 1.9; c.stroke(p); c.restore(); }));
  const trait = f(1024, 256, c => { const a = 26, b = 998, m = (a + b) / 2, y = 128, h = 26; c.beginPath(); c.moveTo(a, y); c.quadraticCurveTo((a + m) / 2, y - h, m, y - h); c.quadraticCurveTo((b + m) / 2, y - h, b, y); c.quadraticCurveTo((b + m) / 2, y + h, m, y + h); c.quadraticCurveTo((a + m) / 2, y + h, a, y); c.shadowColor = nuit + '.85)'; c.shadowBlur = 90; c.fillStyle = '#fff'; c.fill(); });
  return [signes, trait]; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(); r = g.evaluate(JS, SIGNES); b.close()
for n, x in zip(('Hud_Signes', 'Hud_Trait'), r): open(f'{sys.argv[1]}/{n}.png', 'wb').write(base64.b64decode(x))
