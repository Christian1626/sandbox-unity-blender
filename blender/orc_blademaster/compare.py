"""Build a side-by-side comparison sheet: reference crops (top) vs renders (bottom)."""
import sys, os
from PIL import Image, ImageDraw

REF = "/Users/christian/Downloads/lame.png"
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
tag = sys.argv[1] if len(sys.argv) > 1 else "pass"
ref = Image.open(REF).convert("RGB")
crops = {
    "front": (720, 90, 950, 415),
    "side": (960, 90, 1180, 415),
    "back": (1180, 90, 1410, 415),
    "hero": (0, 40, 700, 1000),
    "face": (572, 715, 905, 1080),
}
H = 420
tiles = []
for k, box in crops.items():
    r = ref.crop(box)
    r = r.resize((int(r.width * H / r.height), H))
    m0 = Image.open(os.path.join(D, f"{k}.png")).convert("RGBA")
    m = Image.new("RGBA", m0.size, (233, 225, 211, 255)); m.alpha_composite(m0); m = m.convert("RGB")
    m = m.resize((int(m.width * H / m.height), H))
    tiles.append((r, m))
W = sum(max(r.width, m.width) for r, m in tiles) + 10 * len(tiles)
sheet = Image.new("RGB", (W, 2 * H + 30), (40, 40, 40))
x = 0
for r, m in tiles:
    sheet.paste(r, (x, 0))
    sheet.paste(m, (x, H + 30))
    x += max(r.width, m.width) + 10
ImageDraw.Draw(sheet).text((10, H + 8), f"{tag}  (top: maquette / bottom: Blender)", fill=(255, 255, 255))
out = os.path.join(D, f"compare_{tag}.png")
sheet.save(out)
print(out)
