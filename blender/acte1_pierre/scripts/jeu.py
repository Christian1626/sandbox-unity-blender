"""From carved blocks of half a million faces to what the game draws: light meshes, one atlas whose texture keeps the lost relief, light baked in the vertices, one FBX. Shared by allee.py and siege.py.
Texture (linear): RG normal in the space of the object (Lambert azimuthal, straight down is the only bad place), B sky seen by the small forms, A wear (.5 none, above: sharp edge, below: hollow).
Vertex colour, as in porte.py: R wear, G sky seen by the big forms, B number of the piece, A share of the fill light. Share of the moon: uv.x of the first set without an atlas, of the second one with it."""
import bpy, os, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def vers(v, cap): v = np.array(v, float)/np.linalg.norm(v); a = np.radians(cap); c, s = np.cos(a), np.sin(a); x, y, z = v; x, z = c*x-s*z, s*x+c*z; return np.array([-x, -z, y])        # act -> place of heading cap -> Blender (Unity x, y, z = Blender -x, z, -y)
APPOINT, LUNE = lambda cap: vers((-.26, .62, -.74), cap), lambda cap: vers((-.337, .339, .878), cap)
def objet(nom, P, F, M=0, mats=('Pierre',), C=None, U=None, U2=None, aire=2):
    """Mesh with normals weighted by the area of the faces, so that flat faces stay flat."""
    me = bpy.data.meshes.new(nom); me.from_pydata(np.asarray(P).tolist(), [], [list(dict.fromkeys(f)) for f in (F.tolist() if isinstance(F, np.ndarray) else F)]); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); n = len(P)
    if np.ndim(M): me.polygons.foreach_set('material_index', np.asarray(M, int))
    C = np.tile([.5, 1, .5, 1.], (n, 1)) if C is None else C; me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT').data.foreach_set('color_srgb', np.clip(C, 0, 1).ravel()); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
    for k, u in (('UV', U), ('UV2', U2)):
        if u is not None or k == 'UV': me.uv_layers.new(name=k).data.foreach_set('uv', (np.tile([1., 0], (n, 1)) if u is None else np.asarray(u, float))[li].ravel())
    normaliser(me, aire)
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o); return o
def normaliser(me, aire=2):
    me.calc_loop_triangles(); t = me.loop_triangles; k = len(t); a = np.empty(k); q = np.empty(3*k); v = np.empty(3*k, int); t.foreach_get('area', a); t.foreach_get('normal', q); t.foreach_get('vertices', v); q = q.reshape(-1, 3)*(a**aire)[:, None]; v = v.reshape(-1, 3); N = np.zeros((len(me.vertices), 3)); [np.add.at(N, v[:, i], q) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20); me.normals_split_custom_set_from_vertices(N.tolist())
def alleger(o, tris):
    me = o.data; me.calc_loop_triangles(); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris/len(me.loop_triangles)); m.use_collapse_triangulate = True; bpy.context.view_layer.update(); n = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); return n
def etat(objs): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[-1]
def atlas(nom, pieces, mat, depot, taille=2048, marge=.0035, cage=.05, ao=.9):
    """pieces: (name, P, quads, wear, triangles wanted). Metres of the game. Returns the light objects; writes T_Acte1_<nom>.png."""
    sc = bpy.context.scene; H, L = [], []
    for n, P, Q, us, tris in pieces:
        h = objet(n+'_fin', P, Q, C=np.stack([us, us, us, np.ones(len(us))], 1), aire=1); H.append(h); me = alleger(h, tris); me.name = n; o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); L.append(o); me.attributes.remove(me.color_attributes['Col']) if 'Col' in me.color_attributes else None; me.normals_split_custom_set_from_vertices([(0, 0, 0)]*len(me.vertices)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); normaliser(me, 1)
    etat(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(62), island_margin=marge, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=marge, shape_method='CONCAVE' if len(L) < 3 else 'AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    u = np.concatenate([np.array([d.uv for d in o.data.uv_layers['UV'].data]) for o in L]); print('atlas', nom, 'uv', u.min(0).round(3), u.max(0).round(3))
    m = bpy.data.materials.new('cuit'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); im = bpy.data.images.new('cuit', taille, taille, float_buffer=True, is_data=True); a = t.nodes.new('ShaderNodeTexImage'); a.image = im; t.nodes.active = a; b = t.nodes.new('ShaderNodeBsdfDiffuse'); s = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(b.outputs[0], s.inputs[0])
    f = bpy.data.materials.new('fin'); f.use_nodes = True; t = f.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; b = t.nodes.new('ShaderNodeEmission'); g = t.nodes.new('ShaderNodeSeparateColor'); s = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], s.inputs[0])
    for o in L: o.data.materials.clear(); o.data.materials.append(m)
    for o in H: o.data.materials.clear(); o.data.materials.append(f)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'          # each bake would load the Metal kernels again: longer than the bake
    sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance = ao; r = {}; sc.render.bake.margin = 12; sc.render.bake.margin_type = 'EXTEND'
    for typ, spp in (('NORMAL', 4), ('AO', 32), ('EMIT', 4)):
        sc.cycles.samples = spp; im.generated_color = (0, 0, 0, 0); im.pixels.foreach_set(np.zeros(taille*taille*4, np.float32))
        for i, (h, o) in enumerate(zip(H, L)):
            for x in H+L: x.hide_render = x not in (h, o)
            etat([h, o]); bpy.ops.object.bake(type=typ, use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=cage*2.2, normal_space='OBJECT', use_clear=i == 0, margin=12, margin_type='EXTEND')
        q = np.empty(taille*taille*4, np.float32); im.pixels.foreach_get(q); r[typ] = q.reshape(taille, taille, 4)
    n = r['NORMAL'][..., :3]*2-1; vide = r['NORMAL'][..., :3].max(2) < 1e-4; n = np.stack([-n[..., 0], n[..., 2], -n[..., 1]], -1); n[vide] = (0, 1, 0); n /= np.linalg.norm(n, axis=2, keepdims=True)                          # Unity x, y, z; the pole is y
    k = np.sqrt(8*np.maximum(n[..., 1], -.9995)+8); w = r['EMIT'][..., 0]; w = np.where(w <= .0031308, 12.92*w, 1.055*np.maximum(w, 1e-6)**(1/2.4)-.055); o_ = np.stack([n[..., 0]/k+.5, n[..., 2]/k+.5, np.clip(r['AO'][..., 0], 0, 1), np.where(vide, .5, w)], -1).astype(np.float32); o_[vide, 2] = 1
    i = bpy.data.images.new('T', taille, taille, alpha=True, is_data=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(o_.ravel()); i.filepath_raw = f'{depot}/Assets/Orc/Textures/T_Acte1_{nom}.png'; i.file_format = 'PNG'; i.save(); print('texture', nom, 'plein', round(float((~vide).mean()), 3), 'moyenne', o_[~vide].mean(0).round(3))
    for o in L:                                                                                    # wear at the vertices comes from the block
        me = o.data; me.materials.clear(); me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat)); v = np.zeros((len(me.vertices), 4)); v[:] = (.5, 1, .5, 1); me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT').data.foreach_set('color_srgb', v.ravel()); me.calc_loop_triangles(); print(f'  {o.name:14s} {len(me.loop_triangles)} triangles')
    for h in H: x = h.data; bpy.data.objects.remove(h); bpy.data.meshes.remove(x)
    return L
def cuire(objs, cap, ensemble=None, ciel=2.5, sol=None, lune=False, taches=None):
    """G and A of the vertex colours, and the share of the moon when nothing casts a shadow in the game. objs hide each other; ensemble: more that hides. sol: height of the floor."""
    h = np.random.default_rng(1); V, F, n = [], [], 0; ap, lu = APPOINT(cap), LUNE(cap)
    for o in list(objs)+list(ensemble or []): M = o.matrix_world; V += [M@v.co for v in o.data.vertices]; F += [[i+n for i in p.vertices] for p in o.data.polygons]; n = len(V)
    if sol is not None: V += [Vector(c) for c in ((-60, -60, sol), (60, -60, sol), (60, 60, sol), (-60, 60, sol))]; F.append([n, n+1, n+2, n+3])
    jet = BVHTree.FromPolygons(V, F).ray_cast
    for o in objs:
        me = o.data; M = o.matrix_world; k = len(me.vertices); N = np.empty(3*k); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)@np.array(M.to_3x3()).T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); R = h.normal(size=(k, 14, 3)); R /= np.linalg.norm(R, axis=2, keepdims=True); R += N[:, None]*1.05; R /= np.linalg.norm(R, axis=2, keepdims=True); S = ap+h.normal(size=(k, 8, 3))*.075; c = me.color_attributes['Col']; C = np.empty(4*k); c.data.foreach_get('color_srgb', C); C = C.reshape(-1, 4); m = np.ones(k)
        for i, v in enumerate(me.vertices):
            p = M@v.co+Vector(N[i])*.03; C[i, 1] *= .25+.75*sum(jet(p, d, ciel)[0] is None for d in R[i].tolist())/14; C[i, 3] = sum(jet(p, d, 9)[0] is None for d in S[i].tolist())/8 if N[i]@ap > -.25 else 0
            if lune: m[i] = sum(jet(p, d, 30)[0] is None for d in (lu+h.normal(size=(6, 3))*.03).tolist())/6 if N[i]@lu > -.1 else 0
        c.data.foreach_set('color_srgb', np.clip(C, 0, 1).ravel())
        if lune: li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); (me.uv_layers.get('UV2') or me.uv_layers.new(name='UV2')).data.foreach_set('uv', np.stack([m[li], 0*m[li]], 1).ravel())
def fbx(fichier, blend):
    """Every object at its own origin. Blender writes the folder of the source in the file: wiped, the repository is public."""
    for o in bpy.data.objects: o.location = (0, 0, 0)
    ici = os.path.dirname(os.path.abspath(__file__)); open(ici+'/matieres_'+os.path.basename(fichier)[6:-4]+'.txt', 'w').write(''.join(' '.join([o.name]+[m.name for m in o.data.materials])+'\n' for o in bpy.data.objects))        # for the Unity menu
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=fichier, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, colors_type='SRGB', prioritize_active_color=True, add_leaf_bones=False, bake_anim=False, path_mode='STRIP'); b = open(fichier, 'rb').read()
    for x in {os.path.abspath(blend).encode(), blend.encode(), os.path.expanduser('~').encode()}: b = b.replace(x, b'/'+b'_'*(len(x)-1))
    open(fichier, 'wb').write(b); print('FBX', len(b)//1024, 'Ko, chemin local dedans :', os.path.expanduser('~').encode() in b)
if __name__ == '__main__':
    v = APPOINT(0); assert np.allclose(v, np.array([.26, .74, .62])/np.linalg.norm([.26, .74, .62])), v; assert LUNE(-20)[0]*-1 > -.05 and LUNE(-20)[1] < 0, LUNE(-20); print('jeu ok', APPOINT(0).round(2), LUNE(-20).round(2), LUNE(0).round(2))
