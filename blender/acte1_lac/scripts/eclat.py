"""The piece of the Moon that fell in the ash forest, and its small stones. Blender 5.2, windowless:
  Blender -b --python eclat.py -- sculpter cuire      (then lac.py -- modele cuire json fbx Cendre, which takes the light meshes from travail/eclat.blend)
Carved out of a field of distances (OpenVDB), then worked at each point: old crust with its craters on one side, thick as a shell; under it fresh breaks, stepped, with pale clasts; a cleft open to the way in, crystals at its back, and cracks that start from it.
Two textures, linear. T_Acte1_Eclat: RG normal in the space of the object (same packing as acte1_pierre/scripts/jeu.py), B sky seen by the small forms, A wear (.5 none). T_Acte1_Eclat_Lueur: R light that comes out of the cracks, traced, x / (1 + x); G crust; B pale clasts.
Space of the shard: x right, y towards the way out, z up, metres, as in lac.py. uv.x below zero: a crystal, nothing of it in the textures."""
import bpy, os, sys, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
ICI = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, ICI+'/../../'+d+'/scripts') for d in ('porte_ramures', 'acte1_pierre')]
from porte import bruit, fbm
import jeu
TR = ICI+'/../travail'; DEPOT = os.path.abspath(os.environ.get('ORC_DEPOT', ICI+'/../../..')); TAU = 2*np.pi
lis = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
u = lambda *v: np.array(v, float)/np.linalg.norm(v)
VERS, COTE = u(.50, -.87, 0), u(.87, .50, 0)                                                 # where the cleft opens: to the player who comes in; its side
PIED = np.array([.75, -.35, 0])                                                             # the cleft at the ground

# ------------------------------------------------------------------ the big shapes
def corps(h):
    """Blocks of the rock: planes (normal, offset) round a foot. The tall one leans, its top falls to the right; a shoulder, a buttress, a back, two stumps."""
    L = []
    for (x, y), r, H, som, n, p, tour in (((-.75, .20), 2.75, 7.9, (.62, -.10, .78), 6, (.10, .34), .3), ((1.75, .45), 2.35, 5.7, (.50, -.28, .82), 6, (.10, .36), 1.1), ((-2.35, -1.05), 1.75, 4.5, (-.42, -.42, .80), 5, (.16, .42), .5), ((.45, 1.95), 2.25, 6.2, (.25, .45, .86), 6, (.08, .32), 2.0), ((3.55, -.45), 1.15, 2.5, (.55, -.35, .76), 5, (.12, .46), .2), ((-1.35, -2.45), 1.05, 2.1, (-.15, -.55, .82), 5, (.14, .46), .9)):
        o = np.array([x, y, 0.]); B = [(u(np.cos(a), np.sin(a), h.uniform(*p)), r*h.uniform(.82, 1.12)) for a in np.linspace(0, TAU, n+1)[:-1]+tour+h.normal(size=n)*.16]
        B += [(u(*som), H*u(*som)[2]), (u(-som[0]*.8, som[1]+.3, .80), H*1.02*.77), (u(som[0]+.6, som[1]-.5, .60), H*.62)]; L.append(([n for n, _ in B], [k+n@o for n, k in B]))
    return L
def fente(P):
    """The cleft: how far across (s), how far out of the heart of the rock (t), half width there. A low mouth; above it only a crack goes on, see faille."""
    q = P-PIED; z = np.clip(P[:, 2], 0, 9); s = q@COTE+.10*z-.30*np.sin(z*.95+.6)-.13*np.sin(z*2.3)+.10*bruit(P*[0, 0, 1], 2.1, 3); t = q@VERS; w = (.78*np.clip(1-z/3.6, 0, 1)**.75+.70*np.exp(-z/.30))*(.30+.70*lis(t, .1, 1.9))-.08; return s, t, w
_J, _A = np.random.default_rng(9).random((64, 64, 64, 3))*.86+.07, np.random.default_rng(10).normal(size=(64, 64, 64, 3))*.55
def pans(P, pas, amp, g):
    """Broken rock: each spot belongs to a small plane of its own, higher than wide, a little in or out of its neighbours. The breaks between them stay sharp."""
    q = P*[1, 1, .60]/pas+g*7.3; o = np.floor(q).astype(int); loin = np.full(len(P), 9.); r = np.zeros(len(P))
    for k in range(27): c = o+[k % 3-1, k//3 % 3-1, k//9-1]; j = tuple((c & 63).T); e = q-c-_J[j]; d = (e*e).sum(1); m = d < loin; loin[m] = d[m]; a = _A[j][m]; r[m] = a[:, 0]*1.4+(e[m]*a).sum(1)
    return amp*np.clip(r, -1.7, 1.7)
def ecorce(P):
    """1 on the old skin of the Moon: the two flanks. The rock broke open in the middle, round the cleft."""
    s = fente(P)[0]; return np.maximum(lis((-s-1.5)/1.5+1.3*fbm(P, .45, 71)+.25*fbm(P, 2.4, 72), .10, .20), lis((s-2.3)/1.2+1.3*fbm(P, .45, 73)+.25*fbm(P, 2.4, 74), .10, .20))
def champ(P, B):
    """Distance to the skin, about."""
    Q = P+.22*np.stack([fbm(P, .55, k, 2) for k in (1, 2, 3)], 1)+.035*np.stack([fbm(P, 2.1, k, 2) for k in (4, 5, 6)], 1); d = np.full(len(P), 9.)
    for n, k in B: e = np.max([Q@a-b for a, b in zip(n, k)], 0); m = np.clip(.5+(d-e)/.10, 0, 1); d = d+(e-d)*m-.05*m*(1-m)
    s, t, w = fente(P); pres = np.abs(d) < .45
    if pres.any(): p = Q[pres]; c = 1-.40*ecorce(P[pres]); d[pres] -= c*(pans(p, 1.55, .20, 1)+pans(p, .62, .070, 2)*lis(fbm(p, .7, 23), -.25, .05)); 
    return np.maximum(d, -np.maximum(np.abs(s)-w, np.maximum(.35-t, P[:, 2]-4.)))
def peau(f, bas, haut, pas, bande=.5):
    """Quads on the zero of the field f, worked out in full only near it."""
    import openvdb; g = 4; n = np.ceil((np.array(haut)-bas)/pas/g).astype(int); I = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), 3).reshape(-1, 3); big = f((I+.5)*g*pas+bas); V = np.repeat(np.repeat(np.repeat(big.reshape(n), g, 0), g, 1), g, 2).astype(np.float32); pres = I[np.abs(big) < bande]; o = np.stack(np.meshgrid(*[np.arange(g)]*3, indexing='ij'), 3).reshape(-1, 3)
    J = (pres[:, None]*g+o).reshape(-1, 3); V[tuple(J.T)] = np.concatenate([f(j*pas+bas) for j in np.array_split(J, max(1, len(J)//400000))]); G = openvdb.FloatGrid(9.); G.copyFromArray(V); P, F = G.convertToQuads(0.); return P.astype(float)*pas+bas, F.astype(int)
def normales(P, F): d = np.cross(P[F[:, 2]]-P[F[:, 0]], P[F[:, 3]]-P[F[:, 1]]); N = np.zeros_like(P); [np.add.at(N, F[:, i], d) for i in range(4)]; return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
def moyenne(X, F, n=1):
    """Mean of the neighbours, n times."""
    c = np.bincount(F.ravel(), minlength=len(X)).astype(float)*2
    for _ in range(n): X = np.stack([sum(np.bincount(F[:, i], x[F[:, i-1]]+x[F[:, (i+1) % 4]], len(X)) for i in range(4))/c for x in (X.T if X.ndim > 1 else [X])], -1); X = X if X.shape[-1] > 1 else X[:, 0]
    return X
def cellules(P, S):
    """The two nearest of these seeds: numbers of the first, distances."""
    k = KDTree(len(S)); [k.insert(s, i) for i, s in enumerate(S)]; k.balance(); q = [k.find_n(p, 2) for p in P]; return np.array([a[1] for a, _ in q]), np.array([a[2] for a, _ in q]), np.array([b[2] for _, b in q])

# ------------------------------------------------------------------ the skin: crust, craters, breaks, cracks
def travailler(P, F, h, croute, e=1., coeur=None, faille=9.):
    """croute: 1 on the old skin. e: size of the forms. coeur: strength of the light behind the cracks at each point; faille: distance to the one that goes up from the cleft. Returns points and what the textures need."""
    N = normales(P, F); aire = np.ptp(P, 0).prod()**(2/3)*3.4; D = np.zeros(len(P)); graines = lambda pas: P[h.choice(len(P), max(6, int(aire/pas**2)))]+h.normal(size=(max(6, int(aire/pas**2)), 3))*pas*.2
    # fresh breaks: chips, then steps along the beds
    casse = 1-croute; ch = P+.10*e*np.stack([fbm(P, 1.7/e, k, 2) for k in (1, 2, 3)], 1); D += casse*pans(P, .17*e, .010*e, 5)*lis(fbm(P, 1.1/e, 24), -.12, .12)
    lit = ch@u(.32, .10, .94)/(.40*e)+.45*fbm(P, .5/e, 21, 2)+.10*fbm(P, 3/e, 26, 2); f = lit-np.floor(lit); D += casse*lis(fbm(P, .7/e, 22)+.8*fbm(P*[.2, .2, 1], 1.3/e, 25), .10, .32)*(.065 if e == 1 else .012)*(f/.93*(f < .93)+(1-f)/.07*(f >= .93)-.5)
    # the crust lies on them like a shell, crumbled at its edge; the craters, from the widest to the smallest, some on the edge of others, two out of three of the widest on the side of the player
    D += croute*(.075*e+.050*e*fbm(P, .75/e, 5)+.012*e*fbm(P, 5/e, 6)); creuse = np.maximum(croute, .92*(1-lis(coeur, .25, .6)) if coeur is not None else .6); ou = np.where(creuse > .6)[0]; ou = ou if len(ou) > 50 else np.arange(len(P)); devant = ou[(N[ou]@VERS > .45) & (P[ou, 2] > 1)] if coeur is not None else ou; plein = []; k0 = KDTree(len(P)); [k0.insert(p, i) for i, p in enumerate(P)]; k0.balance()
    for r in np.r_[1.05, .80, .66, .56, .50, .45, .41, .37, .34, .31, np.sort((.050*(1-h.random(int(aire*creuse.mean()*4)))**-.60).clip(0, .27))[::-1]]*e:
        for _ in range(12):
            c = P[h.choice(devant if len(plein) < 18 and len(plein) % 3 else ou)]
            if c[2] > .2 and all(np.linalg.norm(c-q) > (1.0 if r > .3*e else .55)*(r+k) or k > 2.5*r and r < .3*e for q, k in plein): break
        else: continue
        plein.append((c, r)); q = k0.find_range(c, r*2.2); i = np.array([a[1] for a in q]); x = np.array([a[2] for a in q])/r; x = x*(1+.16*fbm(P[i], 2.2/r, 9, 2)); prof = .40 if r < .35*e else .32; D[i] += creuse[i]*lis(N[i]@N[i[x.argmin()]], .05, .45)*r*(-prof*np.clip(1-x**2.6, 0, 1)+.10*np.exp(-((x-1.08)/.20)**2)*(1+.6*fbm(P[i], 5/r, 8, 2)))
    piqure = np.clip(1-cellules(P, graines(.085*e))[1]/(.030*e), 0, 1); D -= .020*e*piqure*(.35+.65*croute)
    # breccia: pale angular pieces held in the grey, a little proud of it
    i, d1, d2 = cellules(ch, graines(.17*e)); a = h.random(i.max()+1)[i]; pale = lis((d2-d1)/e, .010, .035)*(a > .74)*(.55+.45*(a > .88))*casse; D += .008*e*pale
    # cracks that start from the cleft and thin out away from it
    if coeur is not None:
        S = h.uniform(P.min(0), P.max(0), (26, 3)); g = P+.26*np.stack([fbm(P, 1.1, k) for k in (11, 12, 13)], 1)+.05*np.stack([fbm(P, 5, k, 2) for k in (14, 15, 16)], 1); q = np.sort(np.linalg.norm((g[:, None]-S)*[1, 1, .55], axis=2), 1); fis = np.minimum(q[:, 1]-q[:, 0], faille); force = coeur*lis(fbm(P, .55, 31)+.6*coeur, .0, .35); large = .020+.060*force; creux = np.clip(1-(fis/large)**2, 0, 1)*(force > .02); D -= (.05+.24*force)*np.sqrt(creux)*np.minimum(1, force*3); lum = lis(creux, .35, .9)*force
    else: lum = np.zeros(len(P))
    N = moyenne(N, F, 5); D = np.maximum(D, -.34*e); P = P+N*D[:, None]/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), .5); N = normales(P, F); us = sum(((P-moyenne(P, F, n))*N).sum(1)*g for n, g in ((2, 16.), (10, 4.5)))/e; return P, dict(use=np.clip(.5+us, 0, 1), croute=croute, pale=pale, lum=lum)
def rocher(g=5, pas=.030):
    h = np.random.default_rng(g); B = corps(h); P, F = peau(lambda p: champ(p, B), (-5.4, -5.0, -.45), (5.6, 5.4, 9.0), pas); s, t, w = fente(P); N = moyenne(normales(P, F), F, 6); dedans = (np.abs(s) < w+.10) & (t < 3.9) & (P[:, 2] < 3.9) & (np.abs(N@COTE) > .5) | (t < .55) & (np.abs(s) < w+.05) & (P[:, 2] < 3.9)
    coeur = np.exp(-np.maximum(np.abs(s)-w, 0)/1.15)*lis(t, .2, 1.4)*(1-lis(P[:, 2], 5.2, 7.4))*(1-.85*moyenne(dedans.astype(float), F, 3)); P, A = travailler(P, F, h, ecorce(P)*(1-dedans), 1., coeur, np.where((t > .3) & (P[:, 2] > 2.6), np.abs(s+.10*fbm(P, 1.6, 41))*.8, 9.)); s, t, w = fente(P); A['lum'] = np.maximum(A['lum']*.75, (1-lis(t, .42, .60))*(t > .1)*(np.abs(s) < w+.03)*(P[:, 2] < 6.0)); print('rocher', len(P), 'points, croute', A['croute'].mean().round(2), 'haut', P.max(0).round(2), P.min(0).round(2), flush=True); return P, F, A
def pierre(g, pas=.030):
    """A stone of the same rock, about 1 m across its middle."""
    h = np.random.default_rng(g); D = h.normal(size=(10, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); k = h.uniform(.58, 1.0, 10); f = lambda p: np.max([(p+.08*np.stack([fbm(p, 1.6, g+j, 2) for j in (1, 2, 3)], 1))@a-b for a, b in zip(D, k)]+[np.linalg.norm(p, axis=1)-1.15], 0)-pans(p, .75, .06, g % 9)-pans(p, .30, .018, g % 7); P, F = peau(f, [-1.4]*3, [1.4]*3, pas, .3); N = moyenne(normales(P, F), F, 5); vieux = lis(N@D[0]*.8+N@D[1]*.4+.5*fbm(P, 1.1, g), .15, .30); return (*travailler(P, F, h, vieux, .55)[:1], F, travailler(P, F, np.random.default_rng(g), vieux, .55)[1])
def cristaux(g=8):
    """Moon quartz at the back of the cleft: six-sided, each ends in a slanted point, all lean towards the opening. Points, triangles, how high on it and its number: no point is shared, each side keeps its own normal."""
    h = np.random.default_rng(g); V, T, H = [], [], []
    for i in range(46):
        z = 2.7*h.random()**1.25+.05; s0, _, w0 = [float(x[0]) for x in fente(np.array([PIED+[0, 0, z]]))]; gros = h.random()**1.6; l = (.32+.95*gros)*(1-.08*z); r = l*h.uniform(.065, .115); a = h.uniform(-1, 1); c = PIED+VERS*h.uniform(.20, .55)+COTE*(-s0+a*w0*.7)+[0, 0, z]; d = u(*(VERS*h.uniform(.35, .9)+COTE*(a*.40+h.normal()*.16)+np.array([0, 0, 1])*h.uniform(.45, 1.35))); x = u(*np.cross(d, [0, 0, 1])); y = np.cross(d, x); w = np.arange(6)*TAU/6+h.uniform(0, 1)+h.normal(size=6)*.12; ro = np.stack([np.cos(w), np.sin(w)], 1)*r*h.uniform(.8, 1.15, 6)[:, None]
        bas = c-d*.25+ro@np.array([x, y])*.85; haut = c+d*(l*h.uniform(.62, .80, 6))[:, None]+ro@np.array([x, y]); p = c+d*l+x*r*h.normal()*.3; n = len(V)
        for j in range(6): k = (j+1) % 6; q = [bas[j], bas[k], haut[k], bas[j], haut[k], haut[j], haut[j], haut[k], p]; V += q; H += [(x, (i*.618) % 1) for x in (0, 0, .7, 0, .7, .7, .7, .7, 1)]; T += [[n+j*9+m for m in t] for t in ((0, 1, 2), (3, 4, 5), (6, 7, 8))]
    print('cristaux', len(T), 'triangles'); return np.array(V), np.array(T), np.array(H)

# ------------------------------------------------------------------ into Blender, then textures
def sculpter():
    for d in (bpy.data.objects, bpy.data.meshes): [d.remove(x) for x in list(d)]
    formes = {'Eclat': rocher()}; formes.update({f'Pierre_{i}': pierre(60+i) for i in range(5)}); np.savez_compressed(TR+'/eclat.npz', **{f'{n}|{k}': v for n, (P, F, A) in formes.items() for k, v in dict(P=P, F=F, **A).items()}, **dict(zip(('Cristaux|P', 'Cristaux|F', 'Cristaux|H'), cristaux())))
def cuire(taille=2048, tris=dict(Eclat=34000, Pierre=600)):
    for d in (bpy.data.objects, bpy.data.meshes): [d.remove(x) for x in list(d)]
    Z = np.load(TR+'/eclat.npz'); sc = bpy.context.scene; H, L = [], []; mat = lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n)
    for i, n in enumerate(sorted({k.split('|')[0] for k in Z}-{'Cristaux'})):
        P, F = Z[n+'|P'], Z[n+'|F']; e = 1. if n == 'Eclat' else .55; o0 = (0, 0, 0) if n == 'Eclat' else (20+4*i, 0, 0); C = np.stack([Z[n+'|use'], Z[n+'|croute'], Z[n+'|pale'], np.ones(len(P))], 1); g = jeu.objet(n+'_fin', P*e, F, C=C, aire=1); a = g.data.attributes.new('lum', 'FLOAT', 'POINT'); a.data.foreach_set('value', Z[n+'|lum'].astype(np.float32)); me = jeu.alleger(g, tris[n.split('_')[0]]); me.name = n; o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); [me.attributes.remove(me.attributes[k]) for k in ('Col', 'lum') if k in me.attributes]; me.normals_split_custom_set_from_vertices([(0, 0, 0)]*len(me.vertices)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); jeu.normaliser(me, 1); g.location = o.location = o0; H.append(g); L.append(o)
    V, T = Z['Cristaux|P'], Z['Cristaux|F']; q = Z['Cristaux|H']; 
    vrai = [np.array([v.co for v in o.data.vertices]) for o in L]                             # unwrapped on a worn copy of itself: the small facets would each make an island, the texture would be crumbs
    for o, p in zip(L, vrai):
        a = np.array([e.vertices for e in o.data.edges]); c = np.bincount(a.ravel(), minlength=len(p))[:, None]; x = p.copy()
        for _ in range(25): x = np.stack([np.bincount(a[:, 0], x[a[:, 1], k], len(p))+np.bincount(a[:, 1], x[a[:, 0], k], len(p)) for k in range(3)], 1)/c
        o.data.vertices.foreach_set('co', x.ravel())
    cr = jeu.objet('Cristaux', V, np.c_[T, T[:, 2]], C=np.stack([q[:, 1], 1+0*q[:, 0], 1+0*q[:, 0], 1+0*q[:, 0]], 1), U=np.stack([0*q[:, 0]-1, q[:, 0]], 1), mats=('cristal',)); jeu.etat(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(66), island_margin=.002, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.object.mode_set(mode='OBJECT'); [(o.data.vertices.foreach_set('co', p.ravel()), o.data.update()) for o, p in zip(L, vrai)]; bpy.ops.object.mode_set(mode='EDIT')
    sc.tool_settings.use_uv_select_sync = True; bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.uv.select_overlap(); print('replies', sum(o.data.count_selected_items()[2] for o in L), 'faces'); bpy.ops.uv.smart_project(angle_limit=np.radians(50), island_margin=.002, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.mesh.select_all(action='SELECT')      # where the worn copy folds on itself, by the true shape
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.004, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    im = bpy.data.images.new('cuit', taille, taille, float_buffer=True, is_data=True); m = mat('cuit'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeTexImage'); a.image = im; t.nodes.active = a; b = t.nodes.new('ShaderNodeBsdfDiffuse'); s = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(b.outputs[0], s.inputs[0])
    def lumineux(n, couleur=None):                                                              # what the sculpture is made of: its numbers as light, or pale stone lit by its own cracks
        f = mat(n); f.use_nodes = True; t = f.node_tree; t.nodes.clear(); s = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission')
        if couleur: a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; t.links.new(a.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], s.inputs[0]); return f
        a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'lum'; k = t.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 9; t.links.new(a.outputs[2], k.inputs[0]); t.links.new(k.outputs[0], e.inputs[1]); d = t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.75,)*3+(1,); p = t.nodes.new('ShaderNodeAddShader'); t.links.new(d.outputs[0], p.inputs[0]); t.links.new(e.outputs[0], p.inputs[1]); t.links.new(p.outputs[0], s.inputs[0]); return f
    chiffres, pierre_ = lumineux('chiffres', True), lumineux('pierre'); c = mat('cristal'); c.use_nodes = True; t = c.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = 5; t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, 0)); sol = bpy.context.object; f = mat('cendre'); f.use_nodes = True; f.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.3, .3, .3, 1); sol.data.materials.append(f)
    for o in L: o.data.materials.clear(); o.data.materials.append(m)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 3; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.use_nodes = True; [setattr(n.inputs[1], 'default_value', 0) for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND']; sc.world.light_settings.distance = .9; sc.render.bake.margin_type = 'EXTEND'; r = {}
    for typ, spp in (('NORMAL', 4), ('AO', 32), ('EMIT', 4), ('COMBINED', 96)):
        sc.cycles.samples = spp; sc.cycles.use_denoising = False; im.pixels.foreach_set(np.zeros(taille*taille*4, np.float32))
        for o in H: o.data.materials.clear(); o.data.materials.append(pierre_ if typ == 'COMBINED' else chiffres)
        for i, (g, o) in enumerate(zip(H, L)):
            cage = .08 if o.name == 'Eclat' else .035
            for x in H+L: x.hide_render = x not in (g, o)
            cr.hide_render = sol.hide_render = typ != 'COMBINED' or i > 0; jeu.etat([g, o]); bpy.ops.object.bake(type=typ, use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=cage*3, normal_space='OBJECT', use_clear=i == 0, margin=10, margin_type='EXTEND')
        q = np.empty(taille*taille*4, np.float32); im.pixels.foreach_get(q); r[typ] = q.reshape(taille, taille, 4)[..., :3].copy(); print('cuit', typ, flush=True)
    vide = r['NORMAL'].max(2) < 1e-4; n = r['NORMAL']*2-1; n = np.stack([-n[..., 0], n[..., 2], -n[..., 1]], -1); n[vide] = (0, 1, 0); n /= np.linalg.norm(n, axis=2, keepdims=True); k = np.sqrt(8*np.maximum(n[..., 1], -.9995)+8); srgb = lambda w: np.where(w <= .0031308, 12.92*w, 1.055*np.maximum(w, 1e-6)**(1/2.4)-.055)
    lum = np.nan_to_num(r['COMBINED'].mean(2)); print('lumiere', np.percentile(lum[~vide], (10, 50, 90, 99)).round(3)); A = [(n[..., 0]/k+.5, n[..., 2]/k+.5, r['AO'][..., 0], np.where(vide, .5, srgb(r['EMIT'][..., 0]))), (np.sqrt(lum/(1+lum)), srgb(r['EMIT'][..., 1]), srgb(r['EMIT'][..., 2]), np.ones_like(lum))]
    for nom, c in zip(('T_Acte1_Eclat', 'T_Acte1_Eclat_Lueur'), A): i = bpy.data.images.new('T', taille, taille, alpha=True, is_data=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(np.stack(c, -1), 0, 1).astype(np.float32).ravel()); i.filepath_raw = f'{DEPOT}/Assets/Orc/Textures/{nom}.png'; i.file_format = 'PNG'; i.save(); print('texture', nom, 'plein', round(float((~vide).mean()), 3), np.stack(c, -1)[~vide].mean(0).round(3))
    for x in H+[sol]: d = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(d)
    for o in L: o.data.materials.clear(); o.location = (0, 0, 0); o.data.calc_loop_triangles(); print(f'  {o.name:10s} {len(o.data.loop_triangles)} triangles')
    bpy.ops.wm.save_as_mainfile(filepath=TR+'/eclat.blend')
def lunes(noter):
    """What lac.py puts in the ash forest: the shard with its crystals, twelve stones held in the air around it, two that lie by it, two handfuls for the way in. noter(object, radius on the ground)."""
    with bpy.data.libraries.load(TR+'/eclat.blend') as (a, b): b.meshes = list(a.meshes)
    M = {m.name.split('.')[0]: m for m in b.meshes}; h = np.random.default_rng(3); eclis = []; P = lambda i: M[f'Pierre_{i % 5}']
    def reunir(nom, L, part=70, eclis=()):
        """L: mesh, size, centre, number. uv: place in the textures; C1, C2: x, y, height of the stone and its number: 0 the shard, -1 lying, 0 to 1 it turns in the air, 1 to 2 a chip that rises."""
        V, F, U, K, C, n = [], [], [], [], [], 0
        for m, e, o, num in L:
            m.calc_loop_triangles(); lire = lambda x, nom, t, k: (lambda q: (x.foreach_get(nom, q), q.reshape(-1, k) if k > 1 else q)[1])(np.empty(len(x)*k, t)); l = lire(m.loop_triangles, 'loops', int, 3).ravel(); V.append(lire(m.vertices, 'co', float, 3)*e+o); F.append(lire(m.loop_triangles, 'vertices', int, 3)+n); n += len(V[-1]); U.append(lire(m.uv_layers['UV'].data, 'uv', float, 2)[l]); K.append(np.tile([*o, num], (len(l), 1))); C.append(lire(m.color_attributes['Col'].data, 'color_srgb', float, 4) if m.name.startswith('Cristaux') else np.tile([.5, 1, 1, 1.], (len(V[-1]), 1)))
        for w, o, num in eclis:
            t = np.array([(a, b, c) if (a+b//2+c//2) % 2 == 0 else (b, a, c) for a in (0, 1) for b in (2, 3) for c in (4, 5)]); t = np.array([q if np.dot(np.cross(w[q[1]]-w[q[0]], w[q[2]]-w[q[0]]), w[q].mean(0)) > 0 else q[::-1] for q in t]); V.append(w[t].reshape(-1, 3)+o); F.append(np.arange(24).reshape(-1, 3)+n); n += 24; U.append(np.tile([-1, .35], (24, 1))); K.append(np.tile([*o, num], (24, 1))); C.append(np.tile([.5, 1, 1, 1.], (24, 1)))
        V, U, K = np.concatenate(V), np.concatenate(U), np.concatenate(K); o = jeu.objet(nom, V, np.concatenate(F), mats=('Eclat',), C=np.concatenate(C), aire=1)
        for x, u_ in (('UV', U), ('C1', K[:, :2]), ('C2', K[:, 2:])): (o.data.uv_layers.get(x) or o.data.uv_layers.new(name=x)).data.foreach_set('uv', u_.ravel())
        d = np.hypot(V[:, 0], V[:, 1]); noter(o, float(np.percentile(d[(V[:, 2] > -.05) & (V[:, 2] < 1.2)] if part > 70 else d, part)))
    reunir('Eclat', [(M['Eclat'], 1, (0, 0, 0), 0), (M['Cristaux'], 1, (0, 0, 0), 0)], 80); L = []
    for i in range(12): a, d = i*2.4+h.normal()*.5, h.uniform(5.2, 8.2); L.append((P(i), .16+.62*h.random()**2.2, (np.cos(a)*d, np.sin(a)*d, h.uniform(1.4, 8.4)), (i+.5)/12))
    
    for i in range(110):                                                                         # chips of its glass that rise from the ash: number 1 to 2, see the vertex shader
        a, d, w = h.uniform(0, TAU), h.uniform(3.7, 6.6), (h.normal(size=(6, 3))*.30+np.array([[1, 0, 0], [-1, 0, 0], [0, .8, 0], [0, -.8, 0], [0, 0, 1.3], [0, 0, -1.]]))*h.uniform(.35, 1.2, 3); eclis.append((w*(.020+.055*h.random()**3), (np.cos(a)*d, np.sin(a)*d, 0), 1.001+.998*(i+.5)/110))
    reunir('Pierres', L, eclis=eclis); reunir('Lune_A', [(P(1), 1.45, (0, 0, .22), -1)]); reunir('Lune_B', [(P(3), .78, (0, 0, .12), -1)])
    for nom, R in (('A', (.26, .13, .09, .06)), ('B', (.15, .10, .07, .05, .05))): reunir('Semis_Lune_'+nom, [(P(i+(nom == 'B')*2), r*1.8, (*h.normal(size=2)*.5, r*.25), -1) for i, r in enumerate(R)])
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['sculpter']
    if 'sculpter' in quoi: sculpter()
    if 'cuire' in quoi: cuire()
