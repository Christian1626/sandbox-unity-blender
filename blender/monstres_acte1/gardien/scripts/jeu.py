"""From the parts to the game. jeu.py -- <steps, comma separated> [atlas size, 4096]
maille: joins the light parts of travail/monte.blend, two atlases (Corps: skin, cloth, heart, eyes; Fer: iron and stone) -> travail/maille.blend ; cuire: three textures for each atlas, the carved parts are baked onto the light ones ; clips: skeleton and clips -> travail/anime.blend, and a trial fbx ; final: Gardien.blend, one mesh, two materials, textures packed inside.
commun/jeu.py makes one atlas from a mesh built all at once: it does not fit carved parts, hence this file. commun/ is only imported."""
import sys, os, math, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np, modele as M, fer, formes as F, rig as G, assemble as X, matiere as T, apercu, matieres, squelette; from modele import *
a = sys.argv[sys.argv.index('--') + 1:]; N = int(a[1]) if len(a) > 1 else 4096; ANGLE = float(a[2]) if len(a) > 2 else 80; t0 = time.time(); D = os.path.join(M.ICI, '..'); f_ = lambda n: os.path.join(M.TR, n); S = bpy.context.scene
def dire(*x): print('JEU', *x, '%.0f s' % (time.time() - t0), flush=True)
A_, B_ = ('PEAU', 'CRANE', 'LINGE', 'BOURRE', 'COEUR', 'OEIL'), ('FER', 'PIERRE'); ATLAS = dict(Corps=A_, Fer=B_)
DETAIL = {'COEUR': .5, 'OEIL': 2.5}; OS_DETAIL = (('patte', 1.35), ('orteil', 1.35), ('ferp', 1.35), ('bloc', 1.12), ('jambe', 1.15), ('tete', 1.25), ('barreau', 1.25), ('oeil', 1.), ('d0', 1.2), ('main', 1.15), ('cheville', 1.3), ('long', .85))
def seul(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def joindre(L, nom): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = nom; return o
def nettoie(o):
    """One slot per material that is really used."""
    me = o.data; ix = np.empty(len(me.polygons), int); me.polygons.foreach_get('material_index', ix); noms = [m.name.split('.')[0] if m else '' for m in me.materials]; u = sorted({noms[i] for i in set(ix)}); n = np.array([u.index(noms[i]) if noms[i] in u else 0 for i in range(len(noms))]); me.materials.clear(); [me.materials.append(bpy.data.materials.get(x) or bpy.data.materials.new(x)) for x in u]; me.polygons.foreach_set('material_index', n[ix]); return u
def maille():
    bpy.ops.wm.open_mainfile(filepath=f_('monte.blend')); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('haut_')]; k = 100000
    for o in [o for o in bpy.data.objects if o.name.startswith('bas_')]:
        q = o.data.attributes.new('piece', 'INT', 'POINT'); q.data.foreach_set('value', [k] * len(o.data.vertices)); k += 1; o.data.uv_layers.new(name='UV')
    p = bpy.data.objects['pieces']; seul(p); [m.__setattr__('name', m.name.split('.')[0]) for m in p.data.materials]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT'); L = {n: [] for n in ATLAS}
    for o in [o for o in bpy.data.objects if o.type == 'MESH']: u = nettoie(o); L['Corps' if u[0] in A_ else 'Fer'].append(o)
    for nom, l in L.items():
        o = joindre(l, nom); u = nettoie(o); seul(o); m = o.modifiers.new('t', 'TRIANGULATE'); m.keep_custom_normals = True; bpy.ops.object.modifier_apply(modifier='t'); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False); me = o.data
        me.uv_layers.new(name='ATLAS').active = True; me.uv_layers['UV'].active_render = True; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=rad(ANGLE), island_margin=0, area_weight=0.); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        # what the player sees at his height takes more room: feet, ankles, stones, head. Weight by point, so an island is never torn
        G_ = {g.index: g.name for g in o.vertex_groups}; w = np.array([next((x for d, x in OS_DETAIL if G_[max(v.groups, key=lambda g: g.weight).group].startswith(d)), 1.) for v in me.vertices]); tri = np.empty(3 * len(me.polygons), int); me.polygons.foreach_get('vertices', tri); tri = tri.reshape(-1, 3); uv = np.empty(6 * len(me.polygons)); me.uv_layers['ATLAS'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); mi = np.empty(len(tri), int); me.polygons.foreach_get('material_index', mi); k_ = np.array([DETAIL.get(x, 1.) for x in u])[mi]
        q = {}; pere = list(range(len(tri)))                                      # islands: faces that share a corner of the uv map
        def racine_(i):
            while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
            return i
        for i in range(len(tri)):
            for j in range(3): c = (tri[i, j], round(uv[i, j, 0], 6), round(uv[i, j, 1], 6)); (pere.__setitem__(racine_(i), racine_(q[c])) if c in q else q.__setitem__(c, i))
        r = np.array([racine_(i) for i in range(len(tri))]); fw = w[tri].mean(1) * k_; s = np.bincount(r, fw, len(tri)) / np.maximum(np.bincount(r, minlength=len(tri)), 1); uv *= s[r][:, None, None]; me.uv_layers['ATLAS'].data.foreach_set('uv', uv.ravel()); print('   ', nom, len(set(r)), 'ilots')
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0006, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
        me.uv_layers['ATLAS'].data.foreach_get('uv', uv.ravel()); uv = np.empty(6 * len(tri)); me.uv_layers['ATLAS'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); e, g = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; aire = np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]).sum() / 2; s = sum(p.area for p in me.polygons); dire('atlas', nom, u, len(tri), 'triangles', len(me.vertices), 'sommets, rempli a %.0f %%, %.0f m2, environ %.1f mm par pixel' % (aire * 100, s, 1000 * math.sqrt(s / aire) / N))
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f_('maille.blend'))
def ecarter(o):
    """For the baking only: the spare links wait all at the same place, each in the shadow of the others. They are laid out far away, one by one."""
    me = o.data; P = X.coord(me); g = {x.index: x.name for x in o.vertex_groups}; n = 0
    for v in me.vertices:
        x = g[max(v.groups, key=lambda z: z.weight).group]
        if x.startswith('long'): P[v.index] += (40 + 1.5 * int(x[4:6]), 0 if x[-1] == 'L' else 9, 0); n += 1
    me.vertices.foreach_set('co', P.ravel()); me.update()
def cuire():
    bpy.ops.wm.open_mainfile(filepath=f_('maille.blend')); S = bpy.context.scene
    with bpy.data.libraries.load(f_('monte.blend')) as (s, d): d.objects = [n for n in s.objects if n.startswith('haut_')]
    H = d.objects; [S.collection.objects.link(o) for o in H]; Mx = T.toutes(tuple(J['coeur']))
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for i, m in enumerate(o.data.materials): o.data.materials[i] = Mx[m.name.split('.')[0]]
    ecarter(bpy.data.objects['Fer']); L = []
    for nom in ATLAS:                                                             # light carved parts on one side, plain pieces on the other
        seul(bpy.data.objects[nom]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT'); q = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('haut_') and o not in [x for l in L for x in l[1:]]]
        sc = [o for o in q if o.data.materials[o.data.polygons[0].material_index]['couche'] in ('PEAU', 'CRANE', 'PIERRE') and any(m['couche'] in A_ if nom == 'Corps' else m['couche'] in B_ for m in [o.data.materials[o.data.polygons[0].material_index]])]; pl = [o for o in q if o not in sc and o.data.materials[o.data.polygons[0].material_index]['couche'] in ATLAS[nom]]; sc = joindre(sc, nom + '_sculpte'); pl = joindre(pl, nom + '_pieces'); L.append((nom, sc, pl))
    S.render.engine = 'CYCLES'; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'METAL'; P.get_devices(); [setattr(z, 'use', z.type != 'CPU') for z in P.devices]; S.cycles.device = 'GPU'; S.cycles.use_denoising = False; S.cycles.use_adaptive_sampling = False
    def ombre(o, oui): [setattr(o, 'visible_' + x, oui) for x in ('diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow')]
    nt = []
    for m in Mx.values(): A = m.node_tree.nodes; t = A.new('ShaderNodeTexImage'); nt.append((m.node_tree, next(n for n in A if n.type == 'BSDF_PRINCIPLED'), next(n for n in A if n.type == 'OUTPUT_MATERIAL'), t, A.new('ShaderNodeEmission')))
    cible = bpy.data.materials.new('cible'); cible.use_nodes = True; tc = cible.node_tree.nodes.new('ShaderNodeTexImage'); cible.node_tree.nodes.active = tc
    def suivre(n, x, y): n.links.new(x.links[0].from_socket, y) if x.links else setattr(y, 'default_value', x.default_value)
    def reg_couleur(n, b, s, e): suivre(n, b.inputs['Base Color'], e.inputs[0]); n.links.new(e.outputs[0], s.inputs[0]); e.inputs[1].default_value = 1 / 1.35      # same convention as commun/matieres.py: Solide.shader brightens by 1.35
    def reg_masque(n, b, s, e):
        c = n.nodes.new('ShaderNodeCombineColor'); d = n.nodes.new('ShaderNodeMath'); d.operation = 'DIVIDE'; q = n.nodes.new('ShaderNodeMath'); q.operation = 'SQRT'; suivre(n, b.inputs['Emission Strength'], d.inputs[0]); d.inputs[1].default_value = 40; n.links.new(d.outputs[0], q.inputs[0]); n.links.new(q.outputs[0], c.inputs[1]); k = n.nodes.new('ShaderNodeMath'); k.operation = 'SUBTRACT'; k.inputs[0].default_value = 1; k.use_clamp = True; suivre(n, b.inputs['Roughness'], k.inputs[1]); n.links.new(k.outputs[0], c.inputs[0]); [n.links.remove(l) for l in list(e.inputs[0].links)]; n.links.new(c.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1
    def reg_couvre(n, b, s, e): n.links.new(e.outputs[0], s.inputs[0]); e.inputs[0].default_value = (1, 1, 1, 1); e.inputs[1].default_value = 1
    couvert = {}
    for x, srgb, genre, spp, regler in (('Normale', False, 'NORMAL', 16, None), ('Couvre', False, 'EMIT', 1, reg_couvre), ('Couleur', True, 'EMIT', 32, reg_couleur), ('Masque', False, 'EMIT', 4, reg_masque)):
        if regler: [regler(n, b, s, e) for n, b, s, t, e in nt]
        for nom, sc, pl in L:
            im = bpy.data.images.new(f'{nom}_{x}', N, N, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; S.cycles.samples = spp
            for o in (sc, pl):
                hauts = o is sc
                for _, s2, p2 in L: ombre(s2, False); s2.hide_render = s2 is not o; p2.hide_render = hauts and p2 is not o; ombre(p2, not hauts); s2.data.uv_layers['ATLAS'].active = True; p2.data.uv_layers['ATLAS'].active = True; p2.data.uv_layers['UV'].active_render = True
                if hauts:                                                         # skin and stone: the carved parts give, the light ones receive; the pieces cast no shadow on them, they move
                    o.data.materials.clear(); o.data.materials.append(cible); tc.image = im; seul(o); [h.select_set(h.data.materials[0]['couche'] in ATLAS[nom]) for h in H]; bpy.ops.object.bake(type=genre, margin=0, use_clear=True, use_selected_to_active=True, cage_extrusion=.07, max_ray_distance=.16)
                else:
                    seul(o)
                    for n, b, s, t, e in nt: t.image = im; [setattr(z, 'select', False) for z in n.nodes]; t.select = True; n.nodes.active = t
                    bpy.ops.object.bake(type=genre, margin=0, use_clear=False)
            q = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(N, N, 4); bpy.data.images.remove(im)
            if x == 'Normale': normale = globals().setdefault('_n', {}); normale[nom] = q; continue
            if x == 'Couvre': couvert[nom] = q[..., 0] > .5; print('  couverture', nom, '%.0f %%' % (100 * couvert[nom].mean())); sortir(_n[nom], couvert[nom], nom, 'Normale', False); continue
            sortir(q, couvert[nom], nom, x, srgb)
def sortir(q, plein, nom, x, srgb):
    """The colours spill over the edge of the islands, so that no seam shows; then the file is written."""
    plein = plein.copy()
    if x == 'Normale': plein &= q[..., 2] > .58                                   # a ray that came out behind a neighbour: taken from the points around
    for _ in range(10):
        s = np.zeros((N, N, 3), np.float32); c = np.zeros((N, N), np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): z = np.roll(plein, (dy, dx), (0, 1)); s += np.roll(q[..., :3], (dy, dx), (0, 1)) * z[..., None]; c += z
        n = ~plein & (c > 0); q[n, :3] = s[n] / c[n][:, None]; plein |= n
    q[~plein, :3] = (.5, .5, 1) if x == 'Normale' else q[plein, :3].mean(0) if x == 'Couleur' else 0; q[..., 3] = 1; im = bpy.data.images.new('sortie', N, N, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; im.pixels.foreach_set(q.ravel()); im.filepath_raw = f_(f'T_{M.NOM}_{nom}_{x}.png'); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); dire('texture', nom, x)
def un_seul():
    """The game mesh: both atlases in one object, two materials."""
    for n in ATLAS:
        o = bpy.data.objects[n]; me = o.data; me.materials.clear(); me.materials.append(bpy.data.materials.get('MAT_%s_%s' % (M.NOM, n)) or bpy.data.materials.new('MAT_%s_%s' % (M.NOM, n))); me.polygons.foreach_set('material_index', [0] * len(me.polygons))
    return joindre([bpy.data.objects[n] for n in ATLAS], M.NOM)
def clips():
    import clips as C
    bpy.ops.wm.open_mainfile(filepath=f_('maille.blend')); S = bpy.context.scene; fer.construire(); G.squelette(); o = un_seul(); S.render.fps = 60; r = squelette.armature(o, G.OS, M.NOM + '_Os'); o.modifiers['Os'].use_deform_preserve_volume = False; C.ecrire_clips(r); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f_('anime.blend')); dire('clips', [x.name for x in bpy.data.actions])
def allege(o):
    me = o.data; [me.uv_layers.remove(me.uv_layers[n]) for n in ('UV',) if n in me.uv_layers]; [me.attributes.remove(me.attributes[n]) for n in ('C', 'FIB', 'REPOS', 'piece') if n in me.attributes]
def fbx():
    bpy.ops.wm.open_mainfile(filepath=f_('anime.blend')); o = bpy.data.objects[M.NOM]; r = o.parent; allege(o); o.name = o.data.name = M.NOM + '_Corps'; seul(o); r.select_set(True); bpy.context.view_layer.objects.active = r; FBX = f_(M.NOM + '.fbx')
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={'ARMATURE', 'MESH'}, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL', add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, use_triangles=True, bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=True, bake_anim_force_startend_keying=True, bake_anim_step=1., bake_anim_simplify_factor=0., path_mode='STRIP')
    b = open(FBX, 'rb').read(); ch = bpy.data.filepath.encode(); n = b.count(ch); b = b.replace(ch, b'x' * len(ch)); assert os.path.expanduser('~').encode() not in b; open(FBX, 'wb').write(b); dire('fbx (essai d export)', len(b) // 1000, 'ko', len(r.data.bones), 'os,', n, 'chemins effaces')
def matiere_jeu(n, r):
    A = matieres.Arbre('MAT_%s_%s' % (M.NOM, n)); t = {}
    for x in ('Couleur', 'Normale', 'Masque'): i = A.N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f_(f'T_{M.NOM}_{n}_{x}.png')); i.image.colorspace_settings.name = 'sRGB' if x == 'Couleur' else 'Non-Color'; i.image.pack(); i.image.filepath = f'//T_{M.NOM}_{n}_{x}.png'; t[x] = i.outputs[0]
    R_, G_ = (A.n('SeparateColor', i, _0=t['Masque']) for i in (0, 1)); g = A.mul(A.mul(G_, G_), 40.)
    if r: v = A.N.new('ShaderNodeValue'); v.name = 'Battement'; d = v.outputs[0].driver_add('default_value').driver; x = d.variables.new(); x.name = 's'; x.type = 'TRANSFORMS'; c = x.targets[0]; c.id = r; c.bone_target = 'coeur'; c.transform_type = 'SCALE_Y'; c.transform_space = 'LOCAL_SPACE'; d.expression = '1 + 7 * (s - 1)'; g = A.mul(g, v.outputs[0])
    A.fin(A.mel(1., t['Couleur'], (1.35, 1.35, 1.35), 'MULTIPLY'), A.ma('SUBTRACT', 1., R_), A.n('NormalMap', _1=t['Normale']), force=g); return A.m      # same reading as Solide.shader
def final():
    bpy.ops.wm.open_mainfile(filepath=f_('anime.blend')); o = bpy.data.objects[M.NOM]; r = o.parent; me = o.data; allege(o); r.animation_data.action = bpy.data.actions['Repos']; bpy.context.scene.frame_set(0)
    for i, m in enumerate(list(me.materials)): n = m.name.split('.')[0].rsplit('_', 1)[1]; m.name = 'vieux'; me.materials[i] = matiere_jeu(n, r)
    o.name = me.name = M.NOM + '_Corps'; bpy.ops.outliner.orphans_purge(do_recursive=True); f = os.path.join(D, M.NOM + '.blend'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); dire('final', os.path.getsize(f) // 1000, 'ko', [m.name for m in me.materials], [x.name for x in bpy.data.actions])
for e in a[0].split(','): dict(maille=maille, cuire=cuire, clips=clips, fbx=fbx, final=final)[e]()
