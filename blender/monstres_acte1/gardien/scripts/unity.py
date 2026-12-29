"""What the game takes besides Gardien.fbx. b.sh unity.py -- <steps, comma separated> <folder>
sorts: Gardien_Sorts.fbx, the clips of the spells and of what he does to those behind him, on the skeleton alone. All the clips in one file are over the 100 MB of GitHub.
barreaux: Gardien_Herse.fbx, the bars of herse.py, each one around its own foot, and the piece that fell; one atlas, three textures T_Gardien_Barre_*.png.
gobo: T_Gardien_Grille.png, what the bars of the mask let through once they are bent (phare.py). Tangents from -1.5 to 1.5, x to the right, z up, in the space of the head."""
import bpy, os, sys, math, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); t0 = time.time(); a = sys.argv[sys.argv.index('--') + 1:]; DOSSIER = a[1]; SORTS = ('Moulinet', 'Herse', 'Cage', 'Chute', 'Volte', 'Assise'); N = 2048
FBX = dict(use_selection=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL', add_leaf_bones=False, path_mode='STRIP')
def propre(f):
    """The repository is public: Blender writes the path of the file inside the FBX."""
    b = open(f, 'rb').read(); ch = bpy.data.filepath.encode(); b = b.replace(ch, b'x' * len(ch)) if ch else b; assert os.path.expanduser('~').encode() not in b; open(f, 'wb').write(b); print('UNITY', os.path.basename(f), len(b) // 1000, 'ko %.0f s' % (time.time() - t0), flush=True)
def sorts():
    import modele as M
    bpy.ops.wm.open_mainfile(filepath=os.path.join(M.TR, 'anime.blend')); r = bpy.data.objects[M.NOM].parent; [bpy.data.actions.remove(x) for x in list(bpy.data.actions) if x.name not in SORTS]; bpy.ops.object.select_all(action='DESELECT'); r.select_set(True); bpy.context.view_layer.objects.active = r; f = os.path.join(DOSSIER, 'Gardien_Sorts.fbx')
    bpy.ops.export_scene.fbx(filepath=f, object_types={'ARMATURE'}, use_armature_deform_only=False, bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=True, bake_anim_force_startend_keying=True, bake_anim_step=1., bake_anim_simplify_factor=.2, **FBX); propre(f)
def barreaux():
    import herse; from mathutils import Matrix
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; S = bpy.context.scene; H = herse.Herse(S, Matrix.Identity(3), (0, 0, 0)); L = H.o; m = L[0].data.materials[0]
    for i, o in enumerate(L): o.matrix_world = Matrix.Translation((3.4 * i, 0, 0)); o.hide_render = False; o.data.uv_layers[0].name = 'UV'; o.data.uv_layers.new(name='ATLAS'); o.data.uv_layers['ATLAS'].active = True; o.data.uv_layers['UV'].active_render = True
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
    mt = bpy.ops.object; mt.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0, area_weight=0.); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0012, shape_method='CONCAVE'); mt.mode_set(mode='OBJECT')
    S.render.engine = 'CYCLES'; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'METAL'; P.get_devices(); [setattr(z, 'use', z.type != 'CPU') for z in P.devices]; S.cycles.device = 'GPU'; S.cycles.use_denoising = False; S.cycles.use_adaptive_sampling = False
    n = m.node_tree; b = next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED'); s = next(x for x in n.nodes if x.type == 'OUTPUT_MATERIAL'); t = n.nodes.new('ShaderNodeTexImage'); e = n.nodes.new('ShaderNodeEmission'); n.nodes.active = t; t.select = True
    def suivre(x, y): n.links.new(x.links[0].from_socket, y) if x.links else setattr(y, 'default_value', x.default_value)
    def couleur(): suivre(b.inputs['Base Color'], e.inputs[0]); e.inputs[1].default_value = 1 / 1.35; n.links.new(e.outputs[0], s.inputs[0])      # Solide.shader brightens by 1.35
    def masque():
        k = n.nodes.new('ShaderNodeMath'); k.operation = 'SUBTRACT'; k.inputs[0].default_value = 1; k.use_clamp = True; suivre(b.inputs['Roughness'], k.inputs[1]); c = n.nodes.new('ShaderNodeCombineColor'); n.links.new(k.outputs[0], c.inputs[0]); [n.links.remove(l) for l in list(e.inputs[0].links)]; n.links.new(c.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1
    for x, srgb, genre, spp, regler in (('Normale', False, 'NORMAL', 16, None), ('Couleur', True, 'EMIT', 24, couleur), ('Masque', False, 'EMIT', 4, masque)):
        if regler: regler()
        i = bpy.data.images.new(x, N, N, alpha=False); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; t.image = i; S.cycles.samples = spp; bpy.ops.object.bake(type=genre, margin=8, use_clear=True); i.filepath_raw = os.path.join(DOSSIER, f'T_Gardien_Barre_{x}.png'); i.file_format = 'PNG'; i.save(); print('UNITY texture', x, '%.0f s' % (time.time() - t0), flush=True)
    for o in L: o.matrix_world = Matrix.Identity(4); me = o.data; me.uv_layers.remove(me.uv_layers['UV']); [me.attributes.remove(me.attributes[q]) for q in ('C', 'FIB', 'REPOS', 'piece') if q in me.attributes]
    f = os.path.join(DOSSIER, 'Gardien_Herse.fbx'); bpy.ops.export_scene.fbx(filepath=f, object_types={'MESH'}, mesh_smooth_type='OFF', use_mesh_modifiers=False, use_triangles=True, bake_anim=False, **FBX); propre(f); print('UNITY', sum(len(o.data.polygons) for o in L), 'triangles,', len(L), 'pieces, hauteurs', ['%.2f' % h for h in herse.HAUT], flush=True); print('UNITY azimuts', ['%.1f' % x for x in herse.AZ], 'penche', [tuple(round(v, 1) for v in x) for x in herse.PENCHE], 'retard', ['%.3f' % x for x in herse.RETARD], flush=True)
def gobo():
    import modele as M, phare
    bpy.ops.wm.open_mainfile(filepath=os.path.join(M.TR, 'anime.blend')); o = bpy.data.objects[M.NOM]; phare.Ombres.N = n = 256; g = np.pad(phare.Ombres(o, phare.groupes(o)).gobo * 1., 3); g = sum(g[i:i + n, j:j + n] for i in range(7) for j in range(7)) / 49; g[[0, -1]] = 0; g[:, [0, -1]] = 0
    i = bpy.data.images.new('grille', n, n, alpha=False); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.stack([g, g, g, g * 0 + 1], -1).astype('f').ravel()); i.filepath_raw = os.path.join(DOSSIER, 'T_Gardien_Grille.png'); i.file_format = 'PNG'; i.save(); print('UNITY grille, ouverte a %.0f %%' % (100 * g.mean()), '%.0f s' % (time.time() - t0), flush=True)
for e in a[0].split(','): dict(sorts=sorts, barreaux=barreaux, gobo=gobo)[e]()
