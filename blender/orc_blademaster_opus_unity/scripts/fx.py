"""Unity export: every combo effect as plain data (meshes, particle points, sampled curves) in Effets/fx.json.
Points stay in Blender coordinates except mesh vertices, normals and transforms, converted by C: (x, y, z) -> (-x, z, -y). The orc looks along -Y in Blender, +Z in Unity."""
import bpy, sys, json, math, numpy as np
sys.path.insert(0, '/Users/christian/Documents/repo/blender/orc_blademaster_opus_vfx/scripts')
import mesure, blocage as B
from mathutils import Matrix, Vector
OUT = '/Users/christian/Documents/repo/unity-blademaster/Assets/Orc/Effets/fx.json'
mesure.CACHE = '/Users/christian/Documents/repo/blender/orc_blademaster_opus_unity/travail/lame.json'                 # path of the new blade, see tryndamere.py
sc = bpy.context.scene; C = np.array([[-1, 0, 0], [0, 0, 1], [0, -1, 0]], float); FIN, PAS = 95, .5; TV = np.arange(0, FIN+.01, PAS)
r5 = lambda a: [round(float(x), 5) for x in np.asarray(a, float).ravel()]
CONTACT = {f'FX_{c}_{n}' for c in ('C1', 'C2') for n in ('Etincelles', 'Paille', 'Etoile', 'Halo', 'Lumiere')} | {'FX_C2_Feu'}
AVANCE = {'FX_C3_Halo': 4.9, 'FX_C3_Etoile': 5., 'FX_C1_Etoile': .6, 'FX_C2_Etoile': .6, 'FX_C1_Halo': .4, 'FX_C2_Halo': .4, 'FX_C3_Choc': -7.}
PROPS = ('graine', 'longueur', 'force', 'vie', 'trou', 'trait', 'opacite', 't0', 'rayon', 'chaleur', 'teinte', 'tete', 'queue')
def coup(o):
    if o.name in CONTACT: return o.name[3:5]+'c'
    c = o.users_collection[0].name; return {'FX_C1': 'C1', 'FX_C2': 'C2', 'FX_C3': 'C3', 'FX_Decor': 'Decor', 'FX_Lame': 'Lame'}.get(c)
objs = [o for o in list(bpy.data.collections['COL_FX_Combo'].all_objects)+[x for x in bpy.data.collections['FX_Lame'].objects if x.name in sc.objects] if coup(o) and o.type in ('MESH', 'LIGHT') and o.name != 'FX_Sol']
for o in bpy.data.objects:                                                     # nothing but keyed values is read below: skip the heavy character
    if o.type == 'MESH' and not o.name.startswith('FX_'): o.hide_viewport = True
sc.frame_set(0); cam = bpy.data.objects['CAM_vfx']; cl = cam.location.copy(); CR = cam.rotation_euler.to_matrix().transposed()
studio = [bpy.data.objects[n] for n in ('LGT_Rim', 'LGT_Key', 'LGT_Fill')]
# ---- sampled channels
H = {o.name: dict(vis=[], loc=[], rot=[], ech=[], energie=[], **{p: [] for p in PROPS if p in o}) for o in objs}; ST = {o.name: [] for o in studio}; glob = dict(lueur=[], secx=[], secy=[], focale=[])
for v in TV:
    sc.frame_set(int(v), subframe=v % 1)
    for o in objs:
        h = H[o.name]; h['vis'].append(not o.hide_render); h['loc'].append(tuple(o.location)); h['rot'].append(np.array(o.rotation_euler.to_matrix())); h['ech'].append(tuple(o.scale))
        if o.type == 'LIGHT': h['energie'].append(o.data.energy)
        for p in PROPS:
            if p in h: h[p].append(o[p])
    for o in studio: ST[o.name].append(o.data.energy)
    glob['lueur'].append(sc['lueur']); glob['secx'].append(cam.data.shift_x); glob['secy'].append(cam.data.shift_y); glob['focale'].append(cam.data.lens)
def quat(R): q = Matrix((C@R@C.T).tolist()).to_quaternion(); return (q.x, q.y, q.z, q.w)
def canal(n, a, w):
    a = np.asarray(a, float).reshape(len(TV), w); return dict(n=n, l=w, d=r5(a[:1]) if np.ptp(a, axis=0).max() < 1e-6 else r5(a))
def vrai(o, d): c = cl; p = Vector(d); a = AVANCE.get(o.name, 0.); return p-(c-p).normalized()*a if o.name in AVANCE else p
def tri_mesh(me, plat):
    me.calc_loop_triangles(); L = me.loop_triangles; uvl = me.uv_layers.active; tv = me.attributes.get('tv'); V, N, UV, T, I = [], [], [], [], []
    if plat:                                                                   # flat shading: one vertex per corner
        for t in L:
            b = len(V)
            for k, vi in enumerate(t.vertices): V.append(me.vertices[vi].co[:]); N.append(t.normal[:])
            I += [b, b+2, b+1]
        return V, N, UV, T, I
    V = [v.co[:] for v in me.vertices]; N = [v.normal[:] for v in me.vertices]
    if uvl:
        UV = [(0, 0)]*len(V)
        for t in L:
            for vi, li in zip(t.vertices, t.loops): UV[vi] = tuple(uvl.data[li].uv)
    if tv: T = [d.value for d in tv.data]
    for t in L: a, b, c = t.vertices; I += [a, c, b]
    return V, N, UV, T, I
def particules(o):
    m = o.modifiers[0]; ids = {s.name: s.identifier for s in m.node_group.interface.items_tree if s.in_out == 'INPUT'}; g = lambda n: getattr(m.properties.inputs, ids[n]).value
    reg = {n.lower(): float(g(n)) for n in ('Gravite', 'Frein', 'Etirement', 'Grossit', 'Sol', 'Turbulence', 'Panneau')}; me = o.data; n = len(me.vertices)
    def at(k, w):
        a = me.attributes.get(k)
        if not a: return np.zeros((n, w))
        x = np.empty(n*w, np.float32); a.data.foreach_get('vector' if w == 3 else 'value', x); return x.reshape(n, w)
    P = np.array([v.co[:] for v in me.vertices]); vit = at('vit', 3); axe = at('axe', 3); tour = at('tour', 1); reg['suivre'] = 0.
    if o.name in ('FX_C2_Flammes', 'FX_C3_Flammes'):                           # tongues trail behind the blade on screen: keep the direction, redo the angle for the live camera
        reg['suivre'] = 1.; d = vit-np.array([0, 0, .4]); d /= np.linalg.norm(d, axis=1)[:, None]; s = (np.array(CR)@(-d).T).T; tour = tour-np.arctan2(-s[:, 0], s[:, 1])[:, None]; axe = d
    return g('Matiere').name, g('Forme').name, reg, np.hstack([P, vit, at('t0', 1), at('vie', 1), at('taille', 1), axe, tour, at('graine', 1)])
out = dict(fin=FIN, pas=PAS, objets=[], lumieres=[]); PLATS = ('MAT_Dalle', 'MAT_Rocher', 'MAT_Pierre')
for o in objs:
    h = H[o.name]; vis = np.array(h['vis']); k = np.where(vis)[0]; v0, v1 = (float(TV[k[0]]), float(TV[k[-1]]+PAS)) if len(k) else (0., 0.)
    if k.size and k[0] == 0: v0 = -999.
    if v1 > FIN: v1 = 9999.
    pos = [C@np.array(vrai(o, l)) for l in h['loc']]
    if o.type == 'LIGHT': out['lumieres'].append(dict(nom=o.name, coup=coup(o), couleur=r5(o.data.color), rayon=round(o.data.shadow_soft_size, 3), canaux=[canal('pos', pos, 3), canal('energie', h['energie'], 1)])); continue
    e = dict(nom=o.name, coup=coup(o), v0=v0, v1=v1, avance=AVANCE.get(o.name, 0.), prof=round((o.matrix_world.translation-bpy.context.scene.camera.matrix_world.translation).dot(-bpy.context.scene.camera.matrix_world.col[2].xyz), 4), props=[], canaux=[]); 
    if o.modifiers and o.modifiers[0].type == 'NODES':
        e['mat'], e['forme'], reg, P = particules(o); e['genre'] = 'particules'; e['points'] = r5(P); e['nb'] = len(P); e['props'] = [dict(n=a, v=round(b, 5)) for a, b in reg.items()]
    elif not o.data.materials or o.name.startswith('FX_Lame_Aura'): 
        if o.name.startswith('FX_Lame_Aura'): out.setdefault('aura', []).append(dict(nom=o.name, mat=o.data.materials[0].name, canaux=[canal(p, h[p], 1) for p in ('opacite', 'teinte', 'force') if p in h]))
        continue
    else:
        e['mat'] = o.data.materials[0].name; e['genre'] = 'ruban' if 'Eclair' in e['mat'] else 'carte' if o.name in AVANCE else 'maille'; V, N, UV, T, I = tri_mesh(o.data, e['mat'] in PLATS); V = np.array(V)
        if e['genre'] == 'ruban':                                              # centre line + signed half-width: the shader turns the ribbon towards the live camera
            M = (V[0::2]+V[1::2])/2; hw = np.linalg.norm(V[0::2]-V[1::2], axis=1)/2; brk = np.r_[0, np.where(hw[1:] > hw[:-1]+1e-9)[0]+1, len(M)]; T3 = np.zeros_like(M)
            for a, b in zip(brk[:-1], brk[1:]): T3[a:b] = np.gradient(M[a:b], axis=0) if b-a > 1 else 0
            V = np.repeat(M, 2, 0); N = np.repeat(T3, 2, 0); UV = np.stack([np.repeat(hw, 2)*np.tile([1, -1], len(M)), np.zeros(2*len(M))], 1)
        N = np.array(N); e.update(sommets=r5(V@C.T), normales=r5(N@C.T), uv=r5(UV), tv=r5(T), tris=[int(i) for i in I])
        e['canaux'] = [canal('pos', pos, 3), canal('rot', [quat(R) for R in h['rot']], 4), canal('ech', [(s[0], s[2], s[1]) if e['genre'] != 'carte' else s for s in h['ech']], 3)]
    e['canaux'] += [canal(p, h[p], 1) for p in PROPS if p in h]; out['objets'].append(e)
# ---- studio lights, root motion, blade path, contacts, camera
out['studio'] = [dict(nom=o.name, dir=r5(C@np.array(o.matrix_world.to_3x3()@Vector((0, 0, -1)))), couleur=r5(o.data.color), energie=r5(ST[o.name])) for o in studio]
out['globaux'] = [canal(k, v, 1) for k, v in glob.items()]; TF = np.arange(0, FIN+.01, .25); arm = bpy.data.objects['ARM_Orc']; rac = []; y0 = None
for v in TF:
    sc.frame_set(int(v), subframe=v % 1); m = arm.pose.bones['root'].matrix; q = m.to_3x3()@arm.data.bones['root'].matrix_local.to_3x3().inverted(); a = math.atan2(q[1][0], q[0][0]); a = a if y0 is None else y0+math.remainder(a-y0, 2*math.pi); y0 = a; t = C@np.array(m.translation); rac += [t[0], t[1], t[2], -math.degrees(a)]
out['racine'] = r5(rac); S = mesure.lire(); TL = np.arange(0, FIN+.01, .125); A = [B.A_de(v) for v in TL]; out['lame'] = r5(np.hstack([np.stack([np.interp(A, S[:, 0], S[:, i]) for i in j], 1)@C.T for j in ((1, 2, 3), (4, 5, 6))]))
out['coups'] = [dict(v0=B.V_de(p['a'][0]), v1=B.V_de(p['a'][1]), ext=p['ext']) for p in B.COUPS.values()]; out['contacts'] = []
for k, w in (('01', (8, 9.3)), ('02', (23.5, 24.5)), ('03', (46, 49, 1.4))): a, p, n, d = B.plan(B.MANNEQUINS[k], *w); out['contacts'].append(dict(v=round(B.V_de(a), 3), p=r5(C@p), d=r5(C@d), n=r5(C@n), pied=r5(C@np.array([*B.MANNEQUINS[k], 0]))))
out['impact'] = r5(C@np.array(B.IMP)); vise = np.array([-.15, -2.05, 1.66]); out['camera'] = dict(pos=r5(C@np.array(cl)), vise=r5(C@vise), focale=40., capteur=36.)
bm = B.mannequin(); me = bpy.data.meshes.new('m'); bm.to_mesh(me); V, N, _, _, I = tri_mesh(me, True); out['mannequin'] = dict(sommets=r5(np.array(V)@C.T), normales=r5(np.array(N)@C.T), tris=I, mats=[me.polygons[t.polygon_index].material_index for t in me.loop_triangles])
out['formes'] = []
for n in ('FX_Forme_Eclat', 'FX_Forme_Pierre', 'FX_Forme_Panneau'): V, N, UV, _, I = tri_mesh(bpy.data.objects[n].data, n == 'FX_Forme_Pierre'); out['formes'].append(dict(nom=n, sommets=r5(V), normales=r5(N), uv=r5(UV), tris=I))
json.dump(out, open(OUT, 'w'), separators=(',', ':'))
from collections import Counter
print('OBJETS', len(out['objets']), Counter((e['coup'], e['genre']) for e in out['objets'])); print('MATS', Counter(e['mat'] for e in out['objets'])); print('LUM', [(l['nom'], l['coup']) for l in out['lumieres']]); print('AURA', [(a['nom'], a['mat']) for a in out['aura']]); print('STUDIO', [(s['nom'], s['dir'], s['couleur']) for s in out['studio']]); print('CONTACTS', out['contacts']); print('COUPS', out['coups'], 'RACINE fin', out['racine'][-4:])
