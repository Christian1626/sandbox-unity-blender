"""From the model to the game. jeu.py -- <monster folder> <steps, comma separated> [atlas size]
maille: 4 bones per vertex, ATLAS uv -> travail/maille.blend ; clips: skeleton and clips -> travail/anime.blend, and a trial <Nom>.fbx ; cuire: three textures ; final: <Nom>.blend, the game mesh with its three textures packed inside, its skeleton and its clips.
The monster gives scripts/modele.py (NOM, construire(), DETAIL {group of vertices: size in the atlas}), scripts/rig.py (OS, squelette(), chaines()) and scripts/clips.py (ecrire_clips(armature))."""
import bpy, bmesh, sys, os, math, time
ICI = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--') + 1:]; D = os.path.join(ICI, '..', a[0]); sys.path[:0] = [ICI, os.path.join(D, 'scripts')]; TR = os.path.join(D, 'travail'); os.makedirs(TR, exist_ok=True); t0 = time.time(); N = int(a[2]) if len(a) > 2 else 4096
import modele as M, apercu, squelette, matieres
MAILLE, ANIME, FBX = os.path.join(TR, 'maille.blend'), os.path.join(TR, 'anime.blend'), os.path.join(TR, M.NOM + '.fbx')
def dire(*x): print('JEU', *x, '%.0f s' % (time.time() - t0), flush=True)

def maille():
    apercu.neuf(); o = M.construire(); me = o.data; bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    me.uv_layers.new(name='ATLAS').active = True; me.uv_layers['UV'].active_render = True; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=0.); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    # the head and the hands take more room, what is hidden inside almost none
    P = me.attributes['piece'].data; u = me.uv_layers['ATLAS'].data; G = {g.index: g.name for g in o.vertex_groups}; taille = {}; noms = [x.name for x in me.materials]; bas = me.attributes['dessous'].data
    for p in me.polygons:
        k = P[p.vertices[0]].value
        if k not in taille: g = max(me.vertices[p.vertices[0]].groups, key=lambda g: g.weight); taille[k] = {'SOMBRE': .30, 'OEIL': 3., 'EAU': .3, 'TROU': .1}.get(noms[p.material_index]) or next((v for n, v in M.DETAIL.items() if G[g.group].startswith(n)), 1.)
        for l in p.loop_indices: u[l].uv = u[l].uv * taille[k] * (.45 if bas[p.index].value else 1)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0005, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    u = me.uv_layers['ATLAS'].data; aire = sum(abs((u[p.loop_start + 1].uv - u[p.loop_start].uv).cross(u[p.loop_start + 2].uv - u[p.loop_start].uv)) / 2 for p in me.polygons); s = sum(p.area for p in me.polygons)
    dire('maille', len(me.polygons), 'triangles', len(me.vertices), 'sommets, atlas rempli a %.0f %%, %.1f m2, environ %.1f mm par pixel' % (aire * 100, s, 1000 * math.sqrt(s / aire) / N)); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=MAILLE)
def clips():
    import rig as G, clips as C
    bpy.ops.wm.open_mainfile(filepath=MAILLE); M.alea.seed(5); garde = bpy.data.objects[M.NOM]; x = M.construire(); bpy.data.objects.remove(x); G.squelette()        # built again only for the joints that the model works out itself
    S = bpy.context.scene; S.render.fps = 60; o = garde; r = squelette.armature(o, G.OS, M.NOM + '_Os'); C.ecrire_clips(r); bpy.ops.wm.save_as_mainfile(filepath=ANIME)
    me = o.data; me.uv_layers.remove(me.uv_layers['UV']); [me.color_attributes.remove(c) for c in list(me.color_attributes)]; me.materials.clear(); me.materials.append(bpy.data.materials.new('MAT_' + M.NOM)); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); o.name = M.NOM + '_Corps'; me.name = o.name
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); r.select_set(True); bpy.context.view_layer.objects.active = r
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={'ARMATURE', 'MESH'}, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL', add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, use_triangles=True, bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=True, bake_anim_force_startend_keying=True, bake_anim_step=1., bake_anim_simplify_factor=0., path_mode='STRIP')
    # the repository is public: Blender writes the path of the file inside the FBX
    b = open(FBX, 'rb').read(); ch = bpy.data.filepath.encode(); n = b.count(ch); b = b.replace(ch, b'x' * len(ch)); assert os.path.expanduser('~').encode() not in b; open(FBX, 'wb').write(b); dire('fbx (essai d export)', len(b) // 1000, 'ko', len(r.data.bones), 'os,', n, 'chemins effaces')
def cuire():
    bpy.ops.wm.open_mainfile(filepath=MAILLE); matieres.cuire(bpy.data.objects[M.NOM], M.NOM, TR, N); dire('textures', N)
def final():
    bpy.ops.wm.open_mainfile(filepath=ANIME); o = bpy.data.objects[M.NOM]; r = o.parent; me = o.data; me.uv_layers.remove(me.uv_layers['UV']); [me.attributes.remove(x) for x in [me.color_attributes['C'], me.attributes['piece'], me.attributes['dessous']]]; r.animation_data.action = bpy.data.actions['Repos']; bpy.context.scene.frame_set(0)
    A = matieres.Arbre('MAT_' + M.NOM); T = {}
    for x in ('Couleur', 'Normale', 'Masque'): t = A.N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TR, f'T_{M.NOM}_{x}.png')); t.image.colorspace_settings.name = 'sRGB' if x == 'Couleur' else 'Non-Color'; t.image.pack(); t.image.filepath = f'//T_{M.NOM}_{x}.png'; T[x] = t.outputs[0]
    R_, G_ = (A.n('SeparateColor', i, _0=T['Masque']) for i in (0, 1)); v = A.N.new('ShaderNodeValue'); v.name = 'Battement'; d = v.outputs[0].driver_add('default_value').driver; x = d.variables.new(); x.name = 's'; x.type = 'TRANSFORMS'; c = x.targets[0]; c.id = r; c.bone_target = 'coeur'; c.transform_type = 'SCALE_Y'; c.transform_space = 'LOCAL_SPACE'; d.expression = '1 + 7 * (s - 1)'       # the heart glows as it swells
    # same reading as Solide.shader: colour times 1.35, red smoothness, green squared times 40 for the glow
    A.fin(A.mel(1., T['Couleur'], (1.35, 1.35, 1.35), 'MULTIPLY'), A.ma('SUBTRACT', 1., R_), A.n('NormalMap', _1=T['Normale']), force=A.mul(A.mul(A.mul(G_, G_), 40.), v.outputs[0]))
    me.materials.clear(); me.materials.append(A.m); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); o.name = me.name = M.NOM + '_Corps'; bpy.ops.outliner.orphans_purge(do_recursive=True); f = os.path.join(D, M.NOM + '.blend'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); dire('final', os.path.getsize(f) // 1000, 'ko', [x.name for x in bpy.data.actions])
for e in a[1].split(','): dict(maille=maille, clips=clips, cuire=cuire, final=final)[e]()
