"""Les trois planches d'ecorce des cartes de sort (Cartes.cs, Hud_Cartes.shader). Blender 5.2, sans fenetre :
  Blender -b --python cartes.py -- <dossier>       (Resources/Hud du jeu)
Hud_Cartes.png : trois cases cote a cote, bois froid, eclaire par la lune, bords casses, pendu a ses racines ; alpha. Hud_Cartes_Braise.png : R lumiere que les fissures jettent autour d'elles, en racine carree, G coeur des fissures, B creux du bois.
Une unite = 100 unites d'ecran ; case 3.3 x 6.8, planche 2.5 x 3.7 centree a l'origine de sa case, 2.15 au-dessus du bas. Ecorce : Poly Haven, bark_willow_02 (CC0)."""
import bpy, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI+'/../acte1_bois/scripts'); sys.path.insert(0, ICI+'/../porte_ramures/scripts')
from bois import *
ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.abspath(sys.argv[sys.argv.index('--')+1]); REF = ICI+'/../acte1_bois/ref/bark_willow_02/bark_willow_02_'; CASE, HAUT, BAS, LX, LZ, ECH = 3.3, 6.8, -2.15, 1.25, 1.85, .21        # ECH: repeats of the scan in one unit
def image(n):
    i = bpy.data.images.load(REF+n+'.jpg'); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w*h*4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)[:, :, 0]
DISP = image('disp')
def lire(I, u, v): h, w = I.shape; x, y = (u % 1)*w, (v % 1)*h; i, j = x.astype(int), y.astype(int); a, b = x-i, y-j; g = lambda p, q: I[q % h, p % w]; return (g(i, j)*(1-a)+g(i+1, j)*a)*(1-b)+(g(i, j+1)*(1-a)+g(i+1, j+1)*a)*b
lis = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def planche(k, x0):
    """A field of heights towards the player: the scan, the broken outline, the cracks."""
    nx, nz = 560, 820; X, Zz = np.meshgrid(np.linspace(-1.5, 1.5, nx), np.linspace(-2.13, 2.13, nz)); P = np.stack([X.ravel(), np.zeros(X.size), Zz.ravel()], 1); g = k*17.3; q = lambda f, s, d=3: fbm(P*np.array(f), 1., int(g)+s, d)
    fibre = bruit(P*[13, 1, .35]+g, 1., 1+k)*.6+bruit(P*[31, 1, .5]+g, 1., 2+k)*.4                                        # splinters: long in the grain
    dx = LX-np.abs(P[:, 0]+.05*q((0, 0, .9), 1))+.055*q((1, 1, 2.3), 2)+.045*np.floor(2.2*q((.2, 1, 1.5), 3))/2.2; dz = LZ-np.abs(P[:, 2])+.20*fibre+.10*q((1.6, 1, .1), 4)+.05*np.floor(3*q((3.2, 1, .2), 5))/3; d = np.minimum(dx, dz)
    W = P+np.stack([.20*q((1.5, 1, 1.5), 6)+.055*q((7, 1, 7), 16), 0*d, .20*q((1.5, 1, 1.5), 7)+.055*q((7, 1, 7), 17)], 1); h = np.random.default_rng(40+k); G = np.stack([h.uniform(-1.7, 1.7, 46), h.uniform(-2.4, 2.4, 46)], 1); D = np.sort(np.hypot((W[:, :1]-G[:, 0])*1.25, W[:, 2:]-G[:, 1])+0, 1); f = (D[:, 1]-D[:, 0]).reshape(nz, nx); g0, g1 = np.gradient(f, 4.26/(nz-1), 3/(nx-1)); f = (f/np.clip(np.hypot(g0, g1), .35, 3)).ravel()*1.6
    pres = np.clip(1-lis(d, .10, .62)+.35*q((.8, 1, .8), 8), 0, 1)*lis(q((1.1, 1, 1.1), 9)+.55*(1-lis(d, 0, .5)), -.10, .22); large = .007+.030*pres*np.clip(.45+1.1*bruit(P*4+g, 1., 5), .1, 1.4); fente = (1-lis(f, large*.35, large*1.25))*lis(pres, .12, .40)
    relief = lire(DISP, (P[:, 0]+x0)*ECH, P[:, 2]*ECH+.31*k); Y = .42*(relief-.5)+.035*q((1.2, 1, .5), 11)-.13*fente-.05*(1-lis(f, .02, .11))*lis(pres, .1, .5); Y = np.where(d > 0, Y-.24*(1-lis(d, 0, .13))**2, -.32)
    F = (np.arange(nz-1)[:, None]*nx+np.arange(nx-1)).ravel(); F = np.stack([F, F+1, F+nx+1, F+nx], 1); F = F[(d[F] > -.004).all(1)]; V = np.stack([P[:, 0]+x0, -Y, P[:, 2]], 1); return V, F, fente
def objet(nom, V, F, fente, mat):
    u = np.unique(F); inv = np.zeros(len(V), int); inv[u] = np.arange(len(u)); me = bpy.data.meshes.new(nom); me.from_pydata(V[u].tolist(), [], inv[F].tolist()); me.update(); me.attributes.new('fente', 'FLOAT', 'POINT').data.foreach_set('value', fente[u].astype(np.float32)); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.materials.append(mat); o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o); return o
def corde(k, x0, mat):
    """The roots it hangs from: they come twisted out of the dark, part above the edge, and grip the face."""
    S = Piece('Corde%d' % k, g=60+k, detail=1.6); h = S.h
    for i in range(4):
        t = np.linspace(0, 1, 30); z = 4.9-t*(4.9-LZ+h.uniform(.05, .75)); a = i*np.pi/2+z*h.uniform(2.0, 2.6)+k; ec = lis(t, .62, 1); r0 = .075+.02*np.sin(z*2+i); X = np.cos(a)*r0*(1-ec)+ec**1.4*(i-1.5)*h.uniform(.20, .34)+.05*bruit(np.stack([z*2, 0*z+i, 0*z], 1)); Y = np.sin(a)*r0*(1-ec)-ec*.17-.05
        S.brin(np.stack([X+x0+.04*np.sin(z*1.3+k), Y, z], 1), np.interp(t, [0, .6, 1], [.066, .058, .020])*h.uniform(.8, 1.15), tors=1.2, amp=.20, bout='pointe')
    for i in range(9):
        z = h.uniform(LZ+.05, 4.4); a = h.uniform(0, 6.3); n = 9; t = np.linspace(0, 1, n); dx, dz = h.normal()*.32, -h.uniform(.10, .55); S.brin(np.stack([x0+np.cos(a)*.06+dx*t**1.5+.03*np.sin(t*7+i), np.full(n, -.10)-.05*t, z+dz*t], 1), .017*(1-.8*t)+.003, tors=.4, amp=.1, bout='pointe')
    R = S.fini().R; return objet('Corde%d' % k, R[0], R[5], np.zeros(len(R[0])), mat)

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as e: print('CPU', e)
m = bpy.data.materials.new('Ecorce'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); n = lambda t, **k: (lambda x: ([setattr(x, a, b) for a, b in k.items()], x)[1])(N.new('ShaderNode'+t))
co = n('TexCoord'); mp = n('Mapping'); mp.inputs['Scale'].default_value = (ECH,)*3; L.new(co.outputs['Object'], mp.inputs[0])
def tex(f, cs): t = n('TexImage', projection='BOX', projection_blend=.3); t.image = bpy.data.images.load(REF+f+'.jpg', check_existing=False); t.image.colorspace_settings.name = cs; L.new(mp.outputs[0], t.inputs[0]); return t
col, rug = tex('diff', 'sRGB'), tex('rough', 'Non-Color'); hsv = n('HueSaturation'); hsv.inputs['Saturation'].default_value = 1.25; hsv.inputs['Value'].default_value = .30; L.new(col.outputs[0], hsv.inputs['Color']); at = n('Attribute', attribute_name='fente'); noir = n('MixRGB', blend_type='MIX'); noir.inputs[2].default_value = (.006, .005, .005, 1); L.new(at.outputs['Fac'], noir.inputs[0]); L.new(hsv.outputs[0], noir.inputs[1])
bs = n('BsdfPrincipled'); L.new(noir.outputs[0], bs.inputs['Base Color']); L.new(rug.outputs[0], bs.inputs['Roughness']); em = n('Emission'); em.inputs[0].default_value = (1, 1, 1, 1); fo = n('Math', operation='MULTIPLY'); fo.inputs[1].default_value = 0; L.new(at.outputs['Fac'], fo.inputs[0]); L.new(fo.outputs[0], em.inputs[1]); ad = n('AddShader'); L.new(bs.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); so = n('OutputMaterial'); L.new(ad.outputs[0], so.inputs[0])
for k in range(3): x0 = (k-1)*CASE; objet('Planche%d' % k, *planche(k, x0), m); corde(k, x0, m)
def soleil(d, e, c, a): l = bpy.data.lights.new('S', 'SUN'); l.energy, l.color, l.angle = e, c, a; o = bpy.data.objects.new('S', l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o
from mathutils import Vector
S_ = [soleil((.80, .42, -.95), 4.2, (1, .90, .78), .06), soleil((-1, -.12, .15), 2.2, (.55, .68, 1), .3)]; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; fond = w.node_tree.nodes['Background']; fond.inputs[0].default_value = (.30, .36, .50, 1); fond.inputs[1].default_value = .22
cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.location = (0, -20, BAS+HAUT/2); cam.rotation_euler = (np.pi/2, 0, 0); cam.data.ortho_scale = 3*CASE; sc.render.resolution_x, sc.render.resolution_y = 2016, round(2016*HAUT/3/CASE)
def rendre(f): sc.render.filepath = f; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(f, check_existing=False); i.colorspace_settings.name = 'Non-Color'; a = np.empty(i.size[0]*i.size[1]*4, np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)
os.makedirs(SORTIE, exist_ok=True); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; A = rendre(SORTIE+'/Hud_Cartes.png'); T = os.environ.get('TMPDIR', '/tmp')+'/cartes_'
for s in S_: s.hide_render = True
fond.inputs[1].default_value = 0; fo.inputs[1].default_value = 1; sc.view_settings.view_transform = 'Raw'; L.new(em.outputs[0], so.inputs[0]); C = rendre(T+'c.png'); os.remove(T+'c.png')
def flou(I, r):
    for ax in (0, 1):
        for _ in range(3): c = np.cumsum(np.pad(I, [(r+1, r) if a == ax else (0, 0) for a in (0, 1)], mode='edge'), ax); n = I.shape[ax]; I = (np.take(c, np.arange(n)+2*r+1-1, ax)-np.take(c, np.arange(n), ax)+0)/(2*r)
    return I
lueur = np.zeros(C.shape[:2]); q = C.shape[1]//3
for k in range(3): c = C[:, k*q:(k+1)*q, 0]*C[:, k*q:(k+1)*q, 3]; lueur[:, k*q:(k+1)*q] = np.clip(1.1*flou(c, 5)+1.5*flou(c, 16)+1.7*flou(c, 44), 0, 1)
O = np.ones_like(C); O[..., 0] = np.sqrt(lueur); O[..., 1] = C[..., 0]; lum = A[..., :3].mean(-1); O[..., 2] = lum
i = bpy.data.images.new('O', O.shape[1], O.shape[0]); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(O.astype(np.float32).ravel()); i.filepath_raw = SORTIE+'/Hud_Cartes_Braise.png'; i.file_format = 'PNG'; i.save(); print('CARTES', A.shape, 'braise', O[..., 0].max(), O[..., 1].mean())
