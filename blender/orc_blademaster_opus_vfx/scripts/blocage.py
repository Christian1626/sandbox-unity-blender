"""Blocking pass: retiming, camera, dark set, dummies and flat-colour effects. V = video frame, A = action frame. Everything is keyed or a function of time: no simulation."""
import bpy, bmesh, math, random, json
import numpy as np
from mathutils import Matrix, Vector, Euler
import noeuds, mesure, deux_mains as dm

# Continuous time map: (video frame, action frame, playback speed). Contacts at V9, V26, V56. Blows slow down on the hit, nothing ever freezes.
RYTHME = [(0, 0, .9), (7, 7.1, 1.1), (9, 9, .6), (10.5, 9.85, .75), (13, 12.6, 1.45), (15.5, 16, 1.03), (20, 19.83, .78), (24.5, 22.95, .75), (26, 24, .62), (27.5, 25, .95), (30, 28.3, 1.35), (33, 31.7, 1.05), (36, 34.8, .95), (41, 38.1, .7), (46, 41.2, .6), (50, 43.5, .68), (53, 45.8, 1.), (56, 49, .75), (59, 50.6, .42), (66, 53.7, .45), (74, 57.1, .42), (84, 61.4, .42), (95, 65, .15)]
def _rythme(v):
    i = min(max(np.searchsorted([r[0] for r in RYTHME], v, 'right')-1, 0), len(RYTHME)-2); (a, p, m), (b, q, n) = RYTHME[i], RYTHME[i+1]; h = b-a; t = (v-a)/h; return (2*t**3-3*t**2+1)*p+(t**3-2*t**2+t)*h*m+(3*t**2-2*t**3)*q+(t**3-t**2)*h*n
TV = [float(v) for v in np.arange(0, 95.5, .5)]; TA = [float(_rythme(v)) for v in TV]; assert min(np.diff(TA)) > 0
FIN = 95; A_de = lambda v: float(np.interp(v, TV, TA)); IMP = Vector((-.1, -3.4, 0))
MANNEQUINS = {'01': (-.40, -2.45), '02': (.80, -2.80), '03': (.0, -3.65)}
COUPS = {'C1': dict(a=(7, 10.5), ext=.15, fin=22, force=1.6), 'C2': dict(a=(20, 25), ext=.35, fin=42, force=2.), 'C3': dict(a=(45, 49), ext=.55, fin=68, force=2.6)}
SC = lambda: bpy.context.scene
V_de = lambda a: float(np.interp(a-1e-4, TA, TV))                                             # first video frame showing action frame a
unit = lambda v: v/max(np.linalg.norm(v), 1e-9)

# ------------------------------------------------------------------ tools
def collection(nom, parent=None):
    c = bpy.data.collections.get(nom)
    if not c: c = bpy.data.collections.new(nom); (parent or SC().collection).children.link(c)
    return c
def nettoyer():
    c = bpy.data.collections.get('COL_FX_Combo')
    if c:
        for o in list(c.all_objects): bpy.data.objects.remove(o)
        for k in list(c.children_recursive)+[c]: bpy.data.collections.remove(k)
    for t in (bpy.data.meshes, bpy.data.lights, bpy.data.cameras):
        for x in list(t):
            if x.users == 0: t.remove(x)
def objet(nom, V, F, col, mats=(), uv=None, lisse=False, idx=None):
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); o = bpy.data.objects.new(nom, me); collection(col, collection('COL_FX_Combo')).objects.link(o)
    for m in mats: me.materials.append(bpy.data.materials[m])
    if uv is not None: l = me.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', uv[x.vertex_index]) for i, x in enumerate(me.loops)]
    if idx: [setattr(p, 'material_index', i) for p, i in zip(me.polygons, idx)]
    if lisse: me.shade_smooth()
    o.visible_shadow = not any(m.startswith('MAT_FX') for m in mats); return o
def cles(o, prop, paires, interp='LINEAR'):
    """Keys on a custom property ('[x]') or a normal one."""
    custom = prop not in ('location', 'rotation_euler', 'scale', 'hide_render', 'energy', 'lens', 'shift_x', 'shift_y')
    for f, v in paires:
        if custom: o[prop] = float(v); o.keyframe_insert(f'["{prop}"]', frame=f)
        else: setattr(o, prop, v); o.keyframe_insert(prop, frame=f)
    a = o.animation_data.action; path = f'["{prop}"]' if custom else prop
    for _, c in dm.fcurves(a):
        if c.data_path == path:
            for k in c.keyframe_points: k.interpolation = 'CONSTANT' if prop == 'hide_render' else interp
def fx(o, teinte=.5, opacite=1., force=2., tete=1., queue=-1., **k):
    for n, v in dict(teinte=teinte, opacite=opacite, force=force, tete=tete, queue=queue, **k).items(): o[n] = float(v)
    return o

# ------------------------------------------------------------------ set, camera, retiming
def decor():
    sc = SC(); w = sc.world; t = w.node_tree; t.nodes.clear(); G = noeuds.Graphe(t); w['choc'] = 0.
    cam = G.n('ShaderNodeLightPath').outputs['Is Camera Ray']; ch = G.n('ShaderNodeAttribute', attribute_type='VIEW_LAYER', attribute_name='choc').outputs['Fac']; mix = G.n('ShaderNodeMix', {0: G.m('MULTIPLY', cam, ch), 6: (.0012, .0015, .0028, 1), 7: noeuds.lin('FFE9C4')}, data_type='RGBA')
    G.n('ShaderNodeOutputWorld', {0: G.n('ShaderNodeBackground', {0: mix.outputs[2], 1: 1.})}); sc['choc'] = 0.
    for f, v in ((55, 0), (56, 1), (57, 0)): sc['choc'] = float(v); sc.keyframe_insert('["choc"]', frame=f)
    for _, c in dm.fcurves(sc.animation_data.action):
        for k in c.keyframe_points: k.interpolation = 'CONSTANT'
    for n, e, creux in (('LGT_Key', 2.6, 1.5), ('LGT_Fill', .6, .35), ('LGT_Rim', 5., 3.4)):
        L = bpy.data.objects[n].data; cles(L, 'energy', [(0, e), (48, e), (50, creux), (55, creux), (56, 0), (57, e*.8), (64, e)])
    a = np.linspace(0, 2*math.pi, 97)[:-1]; o = objet('FX_Sol', [(0, 0, 0)]+[(40*math.cos(x), 40*math.sin(x)-2, 0) for x in a], [(0, i+1, (i+1) % 96+1) for i in range(96)], 'FX_Decor', ['MAT_Sol']); cles(o, 'hide_render', [(0, False), (56, True), (57, False)])

def camera():
    sc = SC(); c = bpy.data.objects.new('CAM_vfx', bpy.data.cameras.new('CAM_vfx')); collection('FX_Decor', collection('COL_FX_Combo')).objects.link(c); vise = Vector((-.15, -2.05, 1.66)); el = math.radians(32); d = Vector((.80, -.72, 0)).normalized()
    c.location = vise+Vector((d.x*math.cos(el), d.y*math.cos(el), math.sin(el)))*13.6; c.rotation_euler = (vise-c.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; D = c.data
    cles(D, 'lens', [(0, 40), (44, 40), (55, 41.5), (56, 38.5), (68, 40)], 'BEZIER'); rng = random.Random(4); X = {f: [0., 0.] for f in range(FIN+1)}
    for f0, px, n, (dx, dy) in ((9, 4, 5, (.7, .7)), (26, 8, 7, (1, .1)), (56, 22, 14, (-.1, -1)), (60, 7, 5, (.3, 1)), (62, 8, 5, (-.4, 1)), (64, 9, 7, (.2, 1))):
        for i in range(n):
            k = px*(1-i/n)**2; s = math.cos(i*2.4); X[f0+i][0] += k*(dx*s+.35*rng.uniform(-1, 1)); X[f0+i][1] += k*(dy*s+.35*rng.uniform(-1, 1))
    cles(D, 'shift_x', [(f, v[0]/1280) for f, v in X.items()]); cles(D, 'shift_y', [(f, v[1]/1280) for f, v in X.items()]); return c

def temps():
    arm = bpy.data.objects['ARM_Orc']; ad = arm.animation_data; ad.action = None; act = bpy.data.actions[dm.DST]
    for t in list(ad.nla_tracks):
        if t.name == dm.DST: ad.nla_tracks.remove(t)
        else: t.mute = True
    t = ad.nla_tracks.new(); t.name = dm.DST; s = t.strips.new(dm.DST, 0, act); s.use_animated_time = True
    for v, a in zip(TV, TA): s.strip_time = a; s.keyframe_insert('strip_time', frame=v)
    for c in s.fcurves:
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
    s.frame_end = FIN+1; s.extrapolation = 'HOLD'; sc = SC(); sc.frame_start, sc.frame_end = 0, FIN; sc.render.fps = 30

# ------------------------------------------------------------------ blade arcs
def trace(a0, a1, S):
    """Blade base and tip along the window, spline-smoothed, tip steps of 5 cm at most and 4 degrees at most."""
    m = (S[:,0] >= a0-1e-6)&(S[:,0] <= a1+1e-6); a, P = S[m,0], S[m,1:]; k = np.array([1, 2, 1.])/4; Q = np.stack([np.convolve(np.pad(P[:,i], 1, 'reflect', reflect_type='odd'), k, 'valid') for i in range(6)], 1)
    h = np.gradient(Q, a, axis=0); t = np.linspace(a0, a1, 1200); i = np.clip(np.searchsorted(a, t, 'right')-1, 0, len(a)-2); d = (a[i+1]-a[i])[:,None]; u = ((t-a[i])[:,None])/d
    R = (2*u**3-3*u**2+1)*Q[i]+(u**3-2*u**2+u)*d*h[i]+(3*u**2-2*u**3)*Q[i+1]+(u**3-u**2)*d*h[i+1]
    T = np.diff(R[:,3:], axis=0); L = np.linalg.norm(T, axis=1); ang = np.r_[0, np.degrees(np.arccos(np.clip((T[1:]*T[:-1]).sum(1)/np.maximum(L[1:]*L[:-1], 1e-12), -1, 1)))]; c = np.r_[0, np.cumsum(np.maximum(L/.05, ang/3.))]; n = int(c[-1])+2; keep = np.unique(np.searchsorted(c, np.linspace(0, c[-1], n)).clip(0, len(t)-1)); return t[keep], R[keep]
def nappe(nom, col, t, R, s0, s1, mat, K=7, dz=0.):
    n = len(t); u = (t-t[0])/(t[-1]-t[0]); B, T = R[:,:3], R[:,3:]; V, uv = [], []
    for i in range(n):
        a, b = s0(u[i]), s1(u[i])
        for k in range(K): x = k/(K-1); V.append(B[i]+(T[i]-B[i])*(a+(b-a)*x)+np.array([0, 0, dz])); uv.append((u[i], x))
    F = [(i*K+k, (i+1)*K+k, (i+1)*K+k+1, i*K+k+1) for i in range(n-1) for k in range(K-1)]; return objet(nom, V, F, col, [mat], uv, True)
def arcs():
    S = mesure.lire(); bilan = {}
    for c, p in COUPS.items():
        a0, a1 = p['a']; t, R = trace(a0, a1, S); e = p['ext']; g = lambda u: min(1., .25+1.1*u)*(1-.8*max(0, u-.72)/.28)
        L = [nappe(f'FX_{c}_Ruban', f'FX_{c}', t, R, lambda u: .02, lambda u: 1., 'MAT_FX_Arc'), nappe(f'FX_{c}_Arc_Large', f'FX_{c}', t, R, lambda u: .30, lambda u: 1+e*g(u)*1.15, 'MAT_FX_Arc_Sombre', dz=-.02), nappe(f'FX_{c}_Arc_Moyen', f'FX_{c}', t, R, lambda u: .45, lambda u: 1+e*g(u)*.9, 'MAT_FX_Arc'), nappe(f'FX_{c}_Arc_Fin', f'FX_{c}', t, R, lambda u: .93+.68*e*g(u), lambda u: 1+e*g(u)*.8, 'MAT_FX_Arc', dz=.01)]
        v0 = V_de(a0); v1 = max(v for v in range(FIN) if A_de(v) <= a1+1e-6)
        for o, (te, op, fo, retard) in zip(L, ((.62, .5, 1., 0), (.12, .75, 1., 4), (.5, .8, p['force'], 1), (1., .9, p['force']*1.5, -2))):
            fx(o, te, op, fo); cles(o, 'tete', [(v, np.clip((A_de(v)-a0)/(a1-a0), 0, 1.01)) for v in range(int(v0)-1, v1+2)]); fin = p['fin']+retard; cles(o, 'queue', [(v1-1, -.25), (v1+2, -.12), ((v1+fin)/2, .35), (fin, 1.05)]); cles(o, 'hide_render', [(0, True), (int(v0), False), (fin, True)])
        T = R[:,3:]; D = np.diff(T, axis=0); ln = np.linalg.norm(D, axis=1); an = np.degrees(np.arccos(np.clip((D[1:]*D[:-1]).sum(1)/(ln[1:]*ln[:-1]), -1, 1))); st = S[(S[:,0] >= a0)&(S[:,0] <= a1)]; ec = max(np.min(np.linalg.norm(T-x, axis=1)) for x in st[:,4:7]); bilan[c] = dict(segments=len(t), pas_max_cm=round(float(ln.max())*100, 1), angle_max=round(float(an.max()), 1), ecart_pointe_cm=round(float(ec)*100, 1))
    return bilan

# ------------------------------------------------------------------ dummies
def tour(profil, n=20, c=(0, 0)):
    V = [(c[0]+r*math.cos(2*math.pi*i/n), c[1]+r*math.sin(2*math.pi*i/n), z) for r, z in profil for i in range(n)]; F = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(profil)-1) for i in range(n)]; F += [tuple(range(n))[::-1], tuple(range((len(profil)-1)*n, len(profil)*n))]; return V, F
def mannequin():
    """Straw bust and head, wooden post and crossbar. 1.80 m."""
    bm = bmesh.new(); parts = [(tour([(.05, 0), (.05, .75)]), 1), (tour([(.12, .62), (.20, .72), (.22, .95), (.21, 1.25), (.23, 1.42), (.10, 1.50)]), 0), (tour([(.055, 1.46), (.055, 1.60)]), 1), (tour([(.05, 1.56), (.115, 1.61), (.135, 1.69), (.11, 1.77), (.04, 1.80)]), 0), (tour([(.20, 0), (.16, .06)]), 1)]
    v, f = tour([(.035, -.42), (.035, .42)], 12); parts.append((([(z, y, x+1.36) for x, y, z in v], f), 1))
    for (V, F), m in parts:
        vs = [bm.verts.new(p) for p in V]
        for q in F: x = bm.faces.new([vs[i] for i in q]); x.material_index = m
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def couper(bm, co, no, garder):
    b = bm.copy(); g = bmesh.ops.bisect_plane(b, geom=list(b.verts)+list(b.edges)+list(b.faces), plane_co=co, plane_no=no, clear_outer=garder < 0, clear_inner=garder > 0); e = [x for x in g['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
    if e:
        for x in bmesh.ops.holes_fill(b, edges=e, sides=0)['faces']: x.material_index = 2
    return b
def poser(nom, bm, pos, centre):
    me = bpy.data.meshes.new(nom); bmesh.ops.translate(bm, verts=bm.verts, vec=-Vector(centre)); bm.to_mesh(me); bm.free(); [me.materials.append(bpy.data.materials[m]) for m in ('MAT_Paille', 'MAT_Bois', 'MAT_FX_Coupe')]; o = bpy.data.objects.new(nom, me); collection('FX_Mannequins', collection('COL_FX_Combo')).objects.link(o); o.location = Vector((*pos, 0))+Vector(centre); o['brulure'] = 0.; o['chaleur'] = 0.; return o
def plan(cible, a0, a1, zmin=0.):
    """Plane really swept by the blade through the dummy axis: contact time, point, normal."""
    S = mesure.lire(); best = None
    for i in np.where((S[:,0] >= a0)&(S[:,0] <= a1))[0]:
        for s in np.linspace(0, 1, 60):
            p = S[i,1:4]+(S[i,4:7]-S[i,1:4])*s; d = math.hypot(p[0]-cible[0], p[1]-cible[1])
            if zmin <= p[2] < 1.8 and (best is None or d < best[0]): best = (d, i, s, p)
    d, i, s, p = best; q = lambda j: S[j,1:4]+(S[j,4:7]-S[j,1:4])*s; v = q(min(i+1, len(S)-1))-q(i-1); n = unit(np.cross(S[i,4:7]-S[i,1:4], v)); n = n if n[2] > 0 or abs(n[2]) < .2 else -n; return S[i,0], p, n, unit(v)
def vol(o, v0, lib, vit, spin, feu, sol=.12, avant=None):
    """v0 cut, lib release after the hit-stop. Ballistic flight with one key per frame, settles on the floor."""
    p0, r0 = o.location.copy(), Euler((0, 0, 0)).to_matrix(); cl, cr = [], []; z_ = p0.z; arr = None; av = avant or (lambda k: (Vector(), Matrix.Identity(3)))
    for v in range(int(v0)-1, FIN+1):
        if v < v0: d, R = Vector(), Matrix.Identity(3)
        elif v < lib: d, R = av((v-v0)/max(lib-v0, 1))
        else:
            t = (v-lib)/30; d0, R0 = av(1); f = (1-math.exp(-1.2*t))/1.2; d = d0+Vector((vit[0]*f, vit[1]*f, vit[2]*t-4.905*t*t)); ang = math.radians(spin[3])*t; z = p0.z+d.z
            if z < sol:
                if arr is None: arr = (ang, v)
                d.z = sol-p0.z+.10*abs(math.sin((v-arr[1])*.55))*math.exp(-(v-arr[1])*.25); ang = arr[0]+(ang-arr[0])*math.exp(-(v-arr[1])*.3)*.3
            R = Matrix.Rotation(ang, 3, Vector(spin[:3]).normalized())@R0
        cl.append((v, p0+d)); cr.append((v, R.to_euler('XYZ', cr[-1][1]) if cr else R.to_euler()))
    cles(o, 'location', cl); cles(o, 'rotation_euler', cr); cles(o, 'brulure', [(feu[0], 0), (feu[1], 1.05)]); cles(o, 'hide_render', [(0, False), (feu[1]+1, True)])
    cles(o, 'chaleur', [(int(v0)-1, 1), (v0+3, 1), (v0+14, .1)])
def pied(o, angle, axe, haut):
    """Rotation about the foot of the post, for an object whose origin is 'haut' above the floor."""
    R = Matrix.Rotation(angle, 3, axe); b = Vector((0, 0, -haut)); return b-R@b, R
def mannequins():
    info = {}
    for k, w in (('01', (8, 9.3)), ('02', (23.5, 24.5)), ('03', (46, 49, 1.4))):
        pos = MANNEQUINS[k]; a, p, n, v = plan(pos, *w); vc = V_de(a); co = Vector((p[0]-pos[0], p[1]-pos[1], p[2])); no = Vector(n); bm = mannequin()
        if k == '03': no = Vector((unit(np.array([n[0], n[1], 0]))).tolist()); no = no if no.x > 0 else -no; co = Vector((p[0]-pos[0], 0, 1)); co.x = max(-.06, min(.06, co.x))
        A, B = couper(bm, co, no, 1), couper(bm, co, no, -1); bm.free(); cen = lambda b: sum((x.co for x in b.verts), Vector())/len(b.verts)
        if k == '01':
            h, b = poser('FX_Dummy_01_Haut', A, pos, cen(A)), poser('FX_Dummy_01_Bas', B, pos, (0, 0, .5)); vol(h, vc, 10, (1.1, -1.5, 3.6), (.3, 1, .4, 420), (15, 29), avant=lambda s: (Vector((.05, -.04, .10))*s, Matrix.Rotation(.12*s, 3, 'Y')))
            vol(b, vc, 10, (0, 0, 0), (1, 0, 0, 0), (13, 30), sol=-9); tenir(b, [(vc, 0), (11, .05), (15, .34), (19, .30), (30, .36)], (1, .35, 0), .5)
        if k == '02':
            h, b = poser('FX_Dummy_02_Tete', A, pos, cen(A)), poser('FX_Dummy_02_Corps', B, pos, (0, 0, .8)); vol(h, vc, 27, (4.2, -.9, 2.9), (.2, 1, .1, 760), (42, 54), avant=lambda s: (Vector((.07, 0, .02))*s, Matrix.Rotation(.10*s, 3, 'Y')))
            vol(b, vc, 57, (3.4, 1.1, 3.0), (-.3, 1, .2, 300), (62, 80), sol=.2); tenir(b, [(vc, 0), (29, -.03), (31, -.20), (34, .10), (38, -.05), (42, .02), (46, 0)], (0, 1, 0), .8, 56)
        if k == '03':
            for o, s in ((poser('FX_Dummy_03_G', A, pos, cen(A)), 1), (poser('FX_Dummy_03_D', B, pos, cen(B)), -1)): vol(o, vc, 57, (s*3.2, -1.3, 3.3), (0, s, .25, 330), (63, 84), sol=.15, avant=lambda q, s=s, o=o: pied(o, s*.16*q**1.5, 'Y', o.location.z))
        info[k] = dict(A=round(float(a), 2), V=round(vc, 1), hauteur=round(float(p[2]), 2), normale=[round(float(x), 2) for x in no])
    return info
def tenir(o, cl, axe, haut, fin=FIN):
    """Rocking about the foot, replaces the flight keys up to 'fin'."""
    base = Vector((o.location.x, o.location.y, haut)); base.x, base.y = MANNEQUINS[o.name[9:11]]; ax = Vector(axe).normalized(); L, R = [], []
    for v in range(int(cl[0][0])-1, fin+1): a = float(np.interp(v, [c[0] for c in cl], [c[1] for c in cl])); d, r = pied(o, a, ax, haut); L.append((v, base+d)); R.append((v, r.to_euler()))
    cles(o, 'location', L); cles(o, 'rotation_euler', R)

# ------------------------------------------------------------------ particles and ground
def formes():
    c = 'FX_Formes'; e = objet('FX_Forme_Eclat', [(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1.6), (0, 0, -1.6)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], c); r = random.Random(2)
    for nom, sub, br in (('FX_Forme_Pierre', 1, .35), ('FX_Forme_Bouffee', 2, .12)):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); [setattr(v, 'co', v.co*(1+r.uniform(-br, br))) for v in bm.verts]; me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nom, me); bpy.data.collections[c].objects.link(o)
    for o in bpy.data.collections[c].objects: o.hide_render = True; o.location = (0, 0, -20)
def gerbe(nom, col, pts, forme, mat, **reg):
    """pts: list of (position, speed, frame of birth, life in s, size, spin axis)."""
    o = objet(nom, [p[0] for p in pts], [], col, []); me = o.data
    for n, t, i in (('vit', 'FLOAT_VECTOR', 1), ('t0', 'FLOAT', 2), ('vie', 'FLOAT', 3), ('taille', 'FLOAT', 4), ('axe', 'FLOAT_VECTOR', 5)):
        a = me.attributes.new(n, t, 'POINT'); a.data.foreach_set('vector' if 'VEC' in t else 'value', np.array([p[i] for p in pts], np.float32).ravel())
    m = o.modifiers.new('GN', 'NODES'); m.node_group = noeuds.balistique(); ids = {s.name: s.identifier for s in m.node_group.interface.items_tree if s.in_out == 'INPUT'}
    for k, v in dict(Forme=bpy.data.objects[forme], Matiere=bpy.data.materials[mat], **{k: float(v) for k, v in reg.items()}).items(): getattr(m.properties.inputs, ids[k]).value = v
    o.visible_shadow = forme == 'FX_Forme_Pierre'; return o
def cone(r, d, ouv): v = np.array([r.gauss(0, 1) for _ in range(3)]); return unit(unit(np.asarray(d, float))+ouv*v)
def particules(info):
    r = random.Random(11); S = mesure.lire(); z3 = (0, 0, 0)
    for c, k, vf, n, vmax in (('C1', '01', 9, 30, 13), ('C2', '02', 26, 60, 15)):
        a, p, _, v = plan(MANNEQUINS[k], info[k]['A']-.05, info[k]['A']+.05); gerbe(f'FX_{c}_Etincelles', f'FX_{c}', [(p, cone(r, v+np.array([0, 0, .25]), .45)*r.uniform(.3, 1)*vmax, vf+r.choice((0, 0, 0, 1, 2)), r.uniform(.2, .5), r.uniform(.010, .022), z3) for _ in range(n)], 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Frein=3., Etirement=.9)
        gerbe(f'FX_{c}_Paille', f'FX_{c}', [(p+np.array([r.gauss(0, .08) for _ in range(3)]), cone(r, v+np.array([0, 0, .4]), .8)*r.uniform(1, 5), vf, r.uniform(.4, .9), r.uniform(.012, .025), (r.gauss(0, 3), r.gauss(0, 3), r.gauss(0, 3))) for _ in range(26)], 'FX_Forme_Eclat', 'MAT_Paille', Frein=2.5, Etirement=.6)
    I = np.array(IMP); el = lambda h: np.array([math.cos(h), math.sin(h), 0]); rad = lambda: r.uniform(0, 2*math.pi)
    gerbe('FX_C3_Etincelles', 'FX_C3', [(I, unit(el(rad())+np.array([0, -.2, r.uniform(.3, 1.6)]))*r.uniform(5, 17), 57+r.choice((0, 0, 0, 1, 2)), r.uniform(.3, .8), r.uniform(.012, .03), z3) for _ in range(120)], 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Frein=2.2, Etirement=.8)
    gerbe('FX_C3_Eclats', 'FX_C3', [(I+el(h)*r.uniform(.1, .9), unit(el(h)*r.uniform(.4, 1)+np.array([0, 0, r.uniform(.8, 1.8)]))*r.uniform(3, 8), 57, r.uniform(.9, 1.5), r.uniform(.035, .12), (r.gauss(0, 4), r.gauss(0, 4), r.gauss(0, 4))) for h in (rad() for _ in range(40))], 'FX_Forme_Pierre', 'MAT_Pierre', Frein=.5, Etirement=0., Sol=.03)
    gerbe('FX_C3_Fumee', 'FX_C3', [(I+el(h)*r.uniform(.4, 1.6), el(h)*r.uniform(.8, 2.6)+np.array([0, 0, r.uniform(.2, .9)]), 58+r.uniform(0, 5), r.uniform(.8, 1.15), r.uniform(.22, .5), (0, 0, 1)) for h in (rad() for _ in range(34))], 'FX_Forme_Bouffee', 'MAT_FX_Fumee', Gravite=-.4, Frein=2.4, Etirement=0., Grossit=1., Sol=.05)
    for nom, v0, ctr, n, ray in (('FX_C2_Poussiere', 23, (0, -.55, 0), 30, .7), ('FX_C3_Envol', 42, (0, -.6, 0), 20, .35)):
        gerbe(nom, nom[:5], [(np.array(ctr)+el(h)*ray, el(h+.5)*r.uniform(2, 4)+np.array([0, 0, .25]), v0+r.uniform(0, 3), r.uniform(.4, .75), r.uniform(.10, .22), (0, 0, 1)) for h in (rad() for _ in range(n))], 'FX_Forme_Bouffee', 'MAT_FX_Fumee', Gravite=-.2, Frein=3., Etirement=0., Grossit=1., Sol=.04)
    gerbe('FX_C3_Braises', 'FX_C3', [(I+el(h)*r.uniform(.2, 2.1), el(h)*r.uniform(0, .5)+np.array([0, 0, r.uniform(.4, 1.5)]), 60+r.uniform(0, 16), r.uniform(.5, .62), r.uniform(.008, .016), z3) for h in (rad() for _ in range(60))], 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Gravite=-1.2, Frein=.8, Etirement=.5)
    # energy drawn to the blade: thrown so that each spark reaches the blade at the end of its life
    def aspire(nom, v0, v1, n, ray, taille):
        P = []
        for _ in range(n):
            b = r.uniform(v0, v1); vie = r.uniform(.18, .32); arr = min(b+vie*30, v1+1); x = S[int(round(A_de(arr)*16))]; q = x[1:4]+(x[4:7]-x[1:4])*r.uniform(.1, 1); d = np.array([r.gauss(0, 1) for _ in range(3)]); d = unit(d)*r.uniform(.5, 1)*ray; d[2] = -abs(d[2])*.6; p = q+d; k = 1.; f = (1-math.exp(-k*vie))/k; P.append((p, (q-p)/f, b, vie, r.uniform(.6, 1)*taille, z3))
        gerbe(nom, nom[:5], P, 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Gravite=0., Frein=1., Etirement=.9)
    aspire('FX_C1_Armement', 0, 5, 22, .8, .010); aspire('FX_C3_Charge', 38, 48, 170, 2.0, .022)

def polyligne(r, p, a, L, n):
    P = [np.array(p, float)]
    for i in range(n): a += r.gauss(0, .33); P.append(P[-1]+np.array([math.cos(a), math.sin(a)])*L/n*r.uniform(.7, 1.3))
    return np.array(P), a
def sol():
    r = random.Random(7); I = IMP; V, F, uv = [], [], []
    def bande(P, l0, d0, dt):
        n = len(P); T = np.gradient(P, axis=0); N = np.stack([-T[:,1], T[:,0]], 1)/np.linalg.norm(T, axis=1)[:,None]; b = len(V)
        for i in range(n): w = l0*(1-i/(n-1))**.7+.003; V.extend([(*(P[i]+N[i]*w), .012), (*(P[i]-N[i]*w), .012)]); uv.extend([((d0+(dt-d0)*i/(n-1)), 0)]*2)
        F.extend([(b+2*i, b+2*i+1, b+2*i+3, b+2*i+2) for i in range(n-1)])
    for i in range(11):
        a = -math.pi/2+(i-5)*2*math.pi/11+r.gauss(0, .12); av = max(0, math.cos(a+math.pi/2)); L = .95+1.45*av**2+r.uniform(-.1, .2); P, _ = polyligne(r, (I.x, I.y), a, L, 9); bande(P, .035+.03*av, 0, L/2.6)
        for j in (3, 5, 7):
            if r.random() < .75: s = r.choice((-1, 1)); Q, _ = polyligne(r, P[j], a+s*r.uniform(.5, 1.1), L*r.uniform(.2, .4), 5); bande(Q, .018, L/2.6*j/9, L/2.6*j/9+.2)
    o = fx(objet('FX_C3_Fissures', V, F, 'FX_C3', ['MAT_FX_Fissure'], uv), 1., 1., 5., 0.); cles(o, 'tete', [(56, 0), (57, .45), (60, 1.1)]); cles(o, 'teinte', [(57, 1), (64, .8), (74, .5), (84, .25), (90, 0)]); cles(o, 'force', [(57, 5), (66, 3), (84, 1), (90, .25)]); cles(o, 'hide_render', [(0, True), (57, False)])
    # slabs: Voronoi cells around the impact, thrown outwards then settled on the rim
    pts = [(I.x+q*math.cos(h), I.y+q*math.sin(h)) for q, h in [(r.uniform(.05, .2), r.uniform(0, 6.28))]+[(r.uniform(.45, .65), i*6.283/6+r.uniform(-.25, .25)) for i in range(6)]+[(r.uniform(.95, 1.25), i*6.283/10+r.uniform(-.2, .2)) for i in range(10)]]; bord = [(I.x+1.45*math.cos(h)*r.uniform(.85, 1.1), I.y+1.45*math.sin(h)*r.uniform(.85, 1.1)) for h in np.linspace(0, 6.283, 17)[:-1]]
    def clip(poly, m, n):
        out = []
        for i, p in enumerate(poly):
            q = poly[(i+1) % len(poly)]; dp, dq = (p-m)@n, (q-m)@n
            if dp <= 0: out.append(p)
            if dp*dq < 0: out.append(p+(q-p)*dp/(dp-dq))
        return out
    trou = objet('FX_C3_Cratere', [(I.x, I.y, .004)]+[(x, y, .004) for x, y in bord], [(0, i+1, (i+1) % 16+1) for i in range(16)], 'FX_C3', ['MAT_FX_Plat_Sombre']); fx(trou, .2, 1., 1.); cles(trou, 'teinte', [(57, .75), (66, .5), (80, .22), (90, 0)]); cles(trou, 'force', [(57, 2.5), (66, 1.2), (84, .5), (90, .2)]); cles(trou, 'hide_render', [(0, True), (57, False)])
    for i, p in enumerate(pts):
        poly = [np.array(b) for b in bord]
        for j, q in enumerate(pts):
            if j != i and len(poly) > 2: a, b = np.array(p), np.array(q); poly = clip(poly, (a+b)/2, b-a)
        if len(poly) < 3: continue
        c = np.mean(poly, 0); W = [(*((q-c)*.985), 0) for q in poly]+[(*((q-c)*.9), -.14) for q in poly]; n = len(poly); o = objet(f'FX_C3_Dalle_{i:02d}', W, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(k, k+n, (k+1) % n+n, (k+1) % n) for k in range(n)], 'FX_C3', ['MAT_Dalle'])
        d = np.array([c[0]-I.x, c[1]-I.y]); ray = np.linalg.norm(d); d = unit(d) if ray > .1 else np.array([0, -1.]); ax = Vector((-d[1], d[0], 0)); haut = r.uniform(.25, .55)*(1.2-ray*.35); tilt = math.radians(r.uniform(14, 34)); L, R = [], []
        for v in range(56, 72):
            t = v-56; h = haut*math.sin(math.pi/2*min(1, t/3)) if t <= 3 else haut*max(0, 1-((t-3)/10)**2); s = min(1, t/3); fz = .035+.07*min(1, ray); kk = min(1, t/13); z = h+fz*s; ou = .22*s+.08*kk; ti = tilt*(1.5*s if t <= 3 else 1.5-.5*min(1, (t-3)/10)); L.append((v, (c[0]+d[0]*ou, c[1]+d[1]*ou, z+.01))); R.append((v, Matrix.Rotation(-ti, 3, ax).to_euler()))
        cles(o, 'location', L); cles(o, 'rotation_euler', R); cles(o, 'hide_render', [(0, True), (57, False)])
    # shock ring
    n = 72; ir = [r.uniform(.55, 1) for _ in range(n)]; V = [(math.cos(2*math.pi*i/n)*q, math.sin(2*math.pi*i/n)*q, z) for q, z in ((1, .02), (.96, .10), (.86, .02)) for i in range(n)]; V = [(x*(1-(1-ir[i % n])*.12*(i//n)), y*(1-(1-ir[i % n])*.12*(i//n)), z*(.4+ir[i % n])) for i, (x, y, z) in enumerate(V)]; F = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(2) for i in range(n)]
    for nom, col, ctr, v0, v1, r1, te, fo in (('FX_C2_Onde', 'FX_C2', (0, -.55, 0), 23, 31, 1.9, .4, .5), ('FX_C3_Onde', 'FX_C3', IMP, 57, 65, 2.5, .62, 1.6)):
        o = fx(objet(nom, V, F, col, ['MAT_FX_Plat'], lisse=True), te, 1., fo); o.location = ctr; e = lambda s: .3+(r1-.3)*(1-(1-s)**2.6); cles(o, 'scale', [(v, (e((v-v0)/(v1-v0)),)*2+(1+2*(1-(v-v0)/(v1-v0)),)) for v in range(v0, v1+1)]); cles(o, 'opacite', [(v0, .8), ((v0+v1)//2, .5), (v1, 0)]); cles(o, 'hide_render', [(0, True), (v0, False), (v1, True)])
    # chained geysers
    for i, (v0, d, h) in enumerate(((60, .7, 1.5), (62, 1.35, 2.1), (64, 2.0, 2.9))):
        for j, (te, ra, fo, op) in enumerate(((.25, 1.25, 1.2, .5), (.5, 1., 2., .7), (1., .45, 3., .9))):
            n = 18; V, F = [], []; K = 7
            for k in range(K+1):
                for q in range(n): a = 2*math.pi*q/n; x = k/K; w = ra*.24*(1+.9*(1-x)**4)*(1-.75*x**1.6); pic = (1+.30*r.uniform(-1, 1)) if k == K else 1; V.append((w*math.cos(a)*(1+.15*r.uniform(-1, 1)), w*math.sin(a)*(1+.15*r.uniform(-1, 1)), x*pic))
            F = [(k*n+q, k*n+(q+1) % n, (k+1)*n+(q+1) % n, (k+1)*n+q) for k in range(K) for q in range(n)]; o = fx(objet(f'FX_C3_Geyser_{i+1}_{"abc"[j]}', V, F, 'FX_C3', ['MAT_FX_Plat'], lisse=True), te, op, fo); o.location = (I.x+.06*(-1)**i, I.y-d, 0)
            cles(o, 'scale', [(v0-1, (.4, .4, .02)), (v0, (1.25, 1.25, h*.7)), (v0+1, (1, 1, h)), (v0+4, (.95, .95, h*.95)), (v0+10, (1.15, 1.15, h*.25))]); cles(o, 'opacite', [(v0, op), (v0+3, op), (v0+10, 0)]); cles(o, 'hide_render', [(0, True), (v0, False), (v0+10, True)])

# ------------------------------------------------------------------ flashes, impact frame, lights
def eclairs(info):
    cam = SC().camera; q = cam.matrix_world.to_quaternion() if False else cam.rotation_euler.to_quaternion(); vers = lambda p, d: Vector(p)+(cam.location-Vector(p)).normalized()*d
    def etoile(nom, col, p, R, br, seq, te, fo, rot=0.):
        n = len(br); V = [(0, 0, 0)]; ang = [rot+2*math.pi*i/n for i in range(n)]
        for i in range(n): V += [(math.cos(ang[i])*br[i], math.sin(ang[i])*br[i], 0), (math.cos(ang[i]+math.pi/n)*.10, math.sin(ang[i]+math.pi/n)*.10, 0)]
        F = [(0, 2*i+1, 2*i+2) for i in range(n)]+[(0, 2*i+2, (2*i+2) % (2*n)+1) for i in range(n)]; o = fx(objet(nom, V, F, col, ['MAT_FX_Plat']), te, 1., fo); o.location = vers(p, .5); o.rotation_euler = q.to_euler(); cles(o, 'scale', [(v, (s*R,)*3) for v, s in seq]); cles(o, 'hide_render', [(0, True), (seq[0][0], False), (seq[-1][0], True)])
    for c, k, v, R in (('C1', '01', 9, .75), ('C2', '02', 26, 1.15)):
        _, p, _, _ = plan(MANNEQUINS[k], info[k]['A']-.05, info[k]['A']+.05); etoile(f'FX_{c}_Flash', f'FX_{c}', p, R, (1, .35, .7, .3, 1, .35, .7, .3), [(v, 1), (v+1, 1.25), (v+2, .7), (v+3, .3), (v+4, 0)], 1., 4., .35)
    etoile('FX_C3_Flash', 'FX_C3', IMP+Vector((0, 0, .35)), 2.4, (1, .4, .8, .35, 1.1, .4, .75, .35, .9, .45), [(57, 1.1), (58, .9), (59, .55), (60, .3), (61, 0)], 1., 5., .5)
    # impact frame: dark rays radiating from the hit on the bright background
    r = random.Random(3); V, F = [], []
    for i in range(46):
        a = r.uniform(0, 6.283); w = r.uniform(.006, .03); r0 = r.uniform(1.5, 3.2); b = len(V); V += [(r0*math.cos(a), r0*math.sin(a), 0), (12*math.cos(a-w), 12*math.sin(a-w), 0), (12*math.cos(a+w), 12*math.sin(a+w), 0)]; F.append((b, b+1, b+2))
    o = fx(objet('FX_C3_Choc', V, F, 'FX_C3', ['MAT_FX_Plat_Sombre']), 0., 1., 1.); o.location = vers(IMP+Vector((0, 0, .4)), -7); o.rotation_euler = q.to_euler(); cles(o, 'hide_render', [(0, True), (56, False), (57, True)])
def lumieres(info):
    def L(nom, col, p, coul, seq, r=.3): d = bpy.data.lights.new(nom, 'POINT'); d.color = noeuds.lin(coul)[:3]; d.shadow_soft_size = r; o = bpy.data.objects.new(nom, d); collection(col, collection('COL_FX_Combo')).objects.link(o); o.location = p; cles(d, 'energy', seq)
    P = {k: plan(MANNEQUINS[k], info[k]['A']-.05, info[k]['A']+.05)[1] for k in ('01', '02')}
    L('FX_C1_Lumiere', 'FX_C1', Vector(P['01'])+Vector((0, .2, .2)), 'FF8A3C', [(6, 0), (9, 260), (11, 160), (18, 0)]); L('FX_C2_Lumiere', 'FX_C2', Vector(P['02'])+Vector((-.3, .1, .3)), 'FF6A2A', [(21, 0), (26, 480), (29, 280), (38, 0)]); L('FX_C3_Charge_Lumiere', 'FX_C3', (-.3, -.9, 3.6), 'FF7A30', [(38, 0), (44, 120), (46, 60), (48, 240), (51, 140), (55, 260), (56, 0)]); L('FX_C3_Lumiere', 'FX_C3', IMP+Vector((0, -.2, .7)), 'FF7A30', [(56, 0), (57, 2600), (59, 1400), (60, 1700), (64, 1500), (72, 380), (84, 60), (90, 0)], .5)
def lame():
    """Glow on the blade itself: a copy of the blade faces pushed out by 6 mm."""
    s = bpy.data.objects['WP_Sabre']; o = s.copy(); o.data = s.data.copy(); o.name = 'FX_Lame_Aura'; collection('FX_Lame', collection('COL_FX_Combo')).objects.link(o); me = o.data; bm = bmesh.new(); bm.from_mesh(me); idx = {i for i, m in enumerate(me.materials) if m and 'Blade' in m.name}; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in idx], context='FACES')
    bm.normal_update()
    for v in bm.verts: v.co += v.normal*.006
    for f in bm.faces: f.material_index = 0
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(bpy.data.materials['MAT_FX_Plat']); fx(o, .55, 0., 1.); o.visible_shadow = False
    cles(o, 'opacite', [(0, 0), (6, .45), (9, .9), (14, .2), (20, .25), (26, .9), (32, .15), (38, .15), (42, .5), (43, .25), (46, .7), (47, .4), (49, .9), (51, .7), (55, 1), (57, .9), (70, .25), (84, 0)]); cles(o, 'teinte', [(0, .5), (38, .5), (50, .85), (57, .9), (72, .4)])

def compositeur():
    sc = SC(); g = bpy.data.node_groups.get('CMP_FX')
    if g: bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new('CMP_FX', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); G = noeuds.Graphe(g); r = G.n('CompositorNodeRLayers'); b = G.n('CompositorNodeGlare', {0: r.outputs[0], 'Threshold': .95, 'Strength': .38, 'Size': .55, 'Type': 'Bloom', 'Maximum': 6., 'Clamp': True})
    d = G.n('CompositorNodeLensdist', {0: b.outputs[0]}, name='Aberration'); G.n('NodeGroupOutput', {0: d.outputs[0]}); sc.compositing_node_group = g; e = d.inputs['Dispersion']
    for f, v in ((55, 0), (56, .05), (57, .06), (60, 0)): e.default_value = v; e.keyframe_insert('default_value', frame=f)

def construire():
    sc = SC(); nettoyer(); noeuds.matieres(); sc.frame_set(0); temps(); decor(); camera(); formes(); b = arcs(); info = mannequins(); particules(info); sol(); eclairs(info); lumieres(info); lame(); compositeur()
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = False; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 50; sc.eevee.taa_render_samples = 16; sc.render.use_motion_blur = False; sc.view_settings.view_transform = 'Standard'; sc.frame_set(0)
    print('rubans', b); print('mannequins', info); print('objets', len(bpy.data.collections['COL_FX_Combo'].all_objects))
