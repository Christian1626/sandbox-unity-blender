"""Silhouette du chateau de l'acte 1, vue de loin, pour le ciel (_Chateau de Ciel.shader). Blender 5.2, sans fenetre :
  Blender -b --python chateau.py -- <sortie.png>
La porte et son rempart sont les vrais (porte_ramures/travail/porte.blend), le reste est bati autour. Metres ; x droite, y vers le fond, z haut, 0 au pied du mur. Image 2:1, 260 m x 130 m, bas a -30.
Rendu en trois calques lus par masque.py : couverture, lumiere, distance."""
import bpy, os, sys, math, numpy as np
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); PORTE = ICI+'/../../porte_ramures/travail/porte.blend'; OUT = sys.argv[sys.argv.index('--')+1]
h = np.random.default_rng(1812); D = bpy.data; bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); sc = bpy.context.scene; col = sc.collection
V, F = [], []
def bo(x, y, z0, l, p, z1, a=0.):
    """Upright block: centre, foot, width, depth, top."""
    n = len(V); c, s = math.cos(a), math.sin(a)
    for zz in (z0, z1):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): u, v = i*l/2, j*p/2; V.append((x+u*c-v*s, y+u*s+v*c, zz))
    F.extend([[n, n+1, n+5, n+4], [n+1, n+2, n+6, n+5], [n+2, n+3, n+7, n+6], [n+3, n, n+4, n+7], [n+4, n+5, n+6, n+7]])
def cone(x, y, z, r, ht, n=8, r1=0., tors=0.):
    k = len(V); w = np.linspace(0, 2*np.pi, n, endpoint=False)+np.pi/8
    for q, zz in ((r, z), (max(r1, .02), z+ht)): V.extend((x+math.cos(a)*q, y+math.sin(a)*q, zz) for a in w)
    F.extend([k+i, k+(i+1) % n, k+n+(i+1) % n, k+n+i] for i in range(n)); F.append([k+n+i for i in range(n)])
def tour(x, y, l, z1, fleche=0., ruine=0., z0=-6., etages=3):
    """Square tower in stages that shrink, string courses, corner buttresses, narrow blind windows; then battlements, a spire with its four pinnacles, or a broken top."""
    H = z1-z0; bo(x, y, z0, l, l, z1)
    for i in range(1, etages+1): z = z0+H*i/etages; bo(x, y, z-.5, l+1.1, l+1.1, z+.35)
    for i in (-1, 1):
        for j in (-1, 1):
            for q, t in ((.62, 1.0), (.30, 1.9)): bo(x+i*l/2, y+j*l/2, z0, l*.10*t+.6, l*.10*t+.6, z0+H*q)
            bo(x+i*l/2, y+j*l/2, z0, l*.10+.4, l*.10+.4, z1)
    for i in range(etages):
        a, b = z0+H*(i+.28)/etages, z0+H*(i+.80)/etages; nb = 2 if l > 8 else 1
        for k in range(nb): fen.append((x+(k-(nb-1)/2)*l*.34, y-l/2, l*(.13 if nb > 1 else .2), a, b))
    if ruine:
        # bitten off on one side: courses fall away in steps
        n = max(4, int(l/1.1)); s = h.choice([-1, 1]); g = 0
        for i in range(n):
            u = (i+.5)/n; g = max(0, ruine*(.15+.85*u**1.6)+h.normal()*.6*(ruine*.12)); bo(x+s*(u-.5)*l, y, z1-.2, l/n*1.02, l*.9, z1+g)
    elif fleche:
        bo(x, y, z1, l+1.4, l+1.4, z1+1); cone(x, y, z1+.8, l*.50, fleche, tors=.0)
        for i in (-1, 1):
            for j in (-1, 1): bo(x+i*l*.54, y+j*l*.54, z1-l*.5, l*.16+.3, l*.16+.3, z1+l*.28); cone(x+i*l*.54, y+j*l*.54, z1+l*.28, l*.10+.22, fleche*.30+1, 6)
        cone(x, y, z1+.8+fleche*.97, .22, 4, 4)
        for q in (.18, .42):                                                                # dormers break the slope of the spire
            for i in (-1, 1): bo(x+i*l*.5*(1-q)*.92, y-.2*l, z1+fleche*q, l*.13, l*.2, z1+fleche*q+l*.20); cone(x+i*l*.5*(1-q)*.92, y-.2*l, z1+fleche*q+l*.20, l*.09, l*.40, 4)
    else:
        for i in np.arange(-l/2, l/2+.1, l/5):
            if h.random() > .15: bo(x+i, y-l/2, z1, l/9, .8, z1+1.5+h.random()*.4); bo(x+i, y+l/2, z1, l/9, .8, z1+1.5)
fen = []
def mur(x0, x1, y, z1, z0=-6., p=2., breche=None):
    """Curtain wall with buttresses and battlements, partly down."""
    n = max(2, int(abs(x1-x0)/2.1)); X = np.linspace(x0, x1, n+1)
    for i in range(n):
        x = (X[i]+X[i+1])/2; z = z1 if not breche else min(z1, breche(x)); bo(x, y, z0, X[1]-X[0]+.02, p, z)
        if z == z1 and i % 2 == 0 and h.random() > .2: bo(x, y-.4, z1, (X[1]-X[0])*.8, .8, z1+1.5)
        if i % 4 == 0: bo(x, y-p/2-.6, z0, 1.3, 1.4, z*.82); 
def nef(x0, x1, y, zc, toit, p=12):
    """Nave: tall wall with pointed blind bays between buttresses that end in pinnacles, steep roof."""
    bo((x0+x1)/2, y, -6, x1-x0, p, zc); k = len(V); V.extend([(x0, y-p/2-.4, zc), (x1, y-p/2-.4, zc), (x1, y, zc+toit), (x0, y, zc+toit), (x1, y+p/2, zc), (x0, y+p/2, zc)]); F.extend([[k, k+1, k+2, k+3], [k+3, k+2, k+4, k+5], [k, k+3, k+5], [k+1, k+4, k+2]])
    n = max(2, int((x1-x0)/6))
    for i in range(n+1):
        x = x0+(x1-x0)*i/n; bo(x, y-p/2-1.2, -6, 1.3, 3.2, zc*.92); cone(x, y-p/2-1.8, zc*.92, .9, 6, 6)
        if i < n: fen.append((x+(x1-x0)/n/2, y-p/2, 2.4, zc*.30, zc*.80))
def objet(nom, V, F, m):
    me = D.meshes.new(nom); me.from_pydata([tuple(map(float, v)) for v in V], [], [list(map(int, f)) for f in F]); me.materials.append(m); ob = D.objects.new(nom, me); col.objects.link(ob); return ob
def matiere(n, c):
    m = D.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (c, c, c, 1); b.inputs['Roughness'].default_value = .9; return m
PIE, NOIR, ROC = matiere('pie', .62), matiere('noir', .06), matiere('roc', .34)

# ---- the real gate, a little larger: it stands far in front of the keep
E = 1.55
with D.libraries.load(PORTE) as (a, b): b.objects = [o for o in a.objects if o.split('.')[0] in ('Cadre', 'Vantail_G', 'Vantail_D', 'Rempart_A', 'Rempart_B')]
P = {o.name.split('.')[0]: o for o in b.objects}
for o in P.values(): o.data.materials.clear(); o.data.materials.append(PIE)
for n in ('Vantail_G', 'Vantail_D'): P[n].data.materials.clear(); P[n].data.materials.append(matiere(n, .20))
def placer(o, x, z): q = o.copy(); col.objects.link(q); q.location = (x*E, 0, z); q.scale = (E, E, E); return q
for n, x in (('Cadre', 0), ('Vantail_G', -4.9), ('Vantail_D', 4.9)): q = placer(P[n], x, 0); q.location.y = P[n].location.y*E
pente = lambda x: -max(0, abs(x+3)-30)**1.42*.085                                    # the wall follows the hill down
for i in range(3):
    for s in (-1, 1):
        if (i, s) == (2, 1): continue                                                 # fallen there
        x = s*(9.72+12*(i+.5)); placer(P['Rempart_A' if (i+s) % 2 else 'Rempart_B'], x, pente(x*E)*.55)

# ---- the keep behind: higher and higher towards the great tower, left of the gate; ruined on its flanks
tour(-10, 62, 11, 60, 36, etages=5); tour(-20, 66, 6, 57, 21, etages=4); tour(1, 64, 5.5, 52, 18, etages=4); tour(13, 56, 8.5, 45, 27, etages=4); tour(-32, 50, 9, 44, 0, 13); tour(23, 60, 6.5, 36, 20); tour(-4, 44, 5, 33, 13); tour(33, 48, 9.5, 39, 0, 12); tour(-43, 40, 5.5, 32, 18); tour(44, 40, 4.5, 24, 13); tour(-54, 34, 7.5, 24, 0, 8); tour(18, 36, 4, 25, 11); tour(-20, 34, 4.2, 27, 12); tour(-66, 24, 4, 13, 9); tour(53, 30, 6.5, 14, 0, 9); tour(-49, 46, 3.6, 34, 10); tour(28, 40, 3.4, 27, 10); tour(66, 22, 5, 2, 0, 7)
nef(-27, 20, 74, 30, 15); nef(-13, 9, 40, 21, 9, 9); nef(24, 44, 52, 17, 9, 8); nef(-50, -32, 48, 20, 9, 8)
dent = lambda x, a, b, f, g: a-b*max(0, math.sin(x*f+g))**2-b*.5*max(0, math.sin(x*f*2.7+g*3))**4
mur(-62, -28, 30, 15, breche=lambda x: dent(x, 15, 8, .21, 1)); mur(24, 64, 30, 14, breche=lambda x: dent(x, 14, 11, .16, .4)-max(0, x-48)*.45); mur(-40, 44, 28, 17, breche=lambda x: dent(x, 18, 5, .31, 2))
# flying buttresses against the great tower
for x0, z0, x1, z1 in ((-31, 26, -17, 40), (13, 30, -3, 44), (32, 22, 16, 34), (-43, 18, -33, 30)):
    for i in range(9): u = i/8; bo(x0+(x1-x0)*u, 52, z0+(z1-z0)*u**.7-.9, abs(x1-x0)/8+.3, 1.4, z0+(z1-z0)*u**.7+.7)
objet('Chateau', V, F, PIE); V2, F2 = [], []
for x, y, l, a, b in fen:                                                          # blind windows, pointed: only a darker stone, never a hole nor a light
    k = len(V2); V2.extend([(x-l/2, y-.12, a), (x+l/2, y-.12, a), (x+l/2, y-.12, b-l*.8), (x+l*.28, y-.12, b-l*.25), (x, y-.12, b), (x-l*.28, y-.12, b-l*.25), (x-l/2, y-.12, b-l*.8)]); F2.append(list(range(k, k+7)))
objet('Fenetres', V2, F2, NOIR)

# ---- the hill: crags, then scree, dead trees on its shoulders
_B = h.random((40, 40))*2-1
def br(x, y): i, j = math.floor(x), math.floor(y); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v); g = lambda a, b: _B[a % 40, b % 40]; return (g(i, j)*(1-u)+g(i+1, j)*u)*(1-v)+(g(i, j+1)*(1-u)+g(i+1, j+1)*u)*v
def fbm(x, y): return sum(br(x*2**k+k*7, y*2**k)*.5**k for k in range(5))
def crete(x, y): return sum((1-abs(br(x*2**k+k*7, y*2**k))*2)*.5**k for k in range(5))
def colline(x, y):
    """Flat under the walls, then cliffs cut by gullies, then scree."""
    u = max(0, (abs(x-1)-71+6*fbm(x*.05+3, .5))/56); d = max(0, (-3-y)/47); k = min(1.5, (u**2+d**2)**.5); z = pente(x)*.55-.4-30*min(1, k*1.15)**.55*(k > 0); c = min(1, k*5)
    return max(-34, z+c*(4.5*fbm(x*.07, y*.07)+3.2*crete(x*.11, y*.05+z*.03)-1.5))
nx, ny = 420, 110; X = np.linspace(-134, 134, nx); Y = np.linspace(-50, 34, ny); W = [(x, y, colline(x, y)) for y in Y for x in X]; objet('Colline', W, [[j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i] for j in range(ny-1) for i in range(nx-1)], ROC)
V.clear(); F.clear()
def arbre(p, d, r, l, k):
    n = len(V); q = p+d*l; u = Vector((1, 0, 0)) if abs(d.x) < .8 else Vector((0, 0, 1)); s = d.cross(Vector((0, 1, 0))).normalized()
    V.extend([tuple(p-s*r), tuple(p+s*r), tuple(q+s*r*.6), tuple(q-s*r*.6)]); F.append([n, n+1, n+2, n+3])
    if k: [arbre(q, (d+Vector((h.normal()*.55, 0, h.normal()*.28+.05))).normalized(), r*.62, l*h.uniform(.62, .85), k-1) for _ in range(2 if k < 5 else 3)]
for x in (-74, -84, -95, 74, 88, 69, -60): y = -9.; arbre(Vector((x, y, colline(x, y)-1)), Vector((h.normal()*.15, 0, 1)).normalized(), .34, h.uniform(2.2, 3.4), 5)
objet('Arbres', V, F, NOIR)

# ---- the Moon behind, high on the right as seen from the lake; the pale night above. Two renders: light, then distance
def soleil(e, d, a=.03): l = D.lights.new('s', 'SUN'); l.energy = e; l.angle = a; o = D.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(o)
soleil(5, (-.30, -.62, -.72)); soleil(.55, (.45, .70, -.55), .4)
w = D.worlds.new('n'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .22
c = D.objects.new('c', D.cameras.new('c')); col.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = 260; c.location = (0, -300, 35); c.rotation_euler = (math.pi/2, 0, 0); c.data.clip_end = 900
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = 2048, 1024; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'; sc.view_settings.view_transform = 'Raw'
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
sc.view_layers[0].material_override = m = D.materials.new('loin'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = -50; r.inputs[2].default_value = 80; e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Position'], s.inputs[0]); t.links.new(s.outputs[1], r.inputs[0]); t.links.new(r.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0])
sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.render.filepath = OUT.replace('.png', '_loin.png'); bpy.ops.render.render(write_still=True)
