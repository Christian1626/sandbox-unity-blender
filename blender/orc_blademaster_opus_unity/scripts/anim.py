"""Unity export, step 2b. Clean skeleton (deform bones only) with four clips at 60 fps, plus the three meshes, in Modele/Orc.fbx.
Idle is new: the guard pose with a slow breath. The combo is sampled on the validated video time, and its root motion is stripped: Unity replays it from fx.json."""
import bpy, math, sys, os, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tryndamere as T
from mathutils import Matrix, Vector
OUT = os.environ.get('ORC_FBX', '/Users/christian/Documents/repo/unity-blademaster/Assets/Orc/Modele/Orc.fbx'); t0 = time.time(); sc = bpy.context.scene; A = bpy.data.objects['ARM_Orc']; ad = A.animation_data
meshes = [bpy.data.objects[n] for n in ('Orc_Corps', 'Orc_Tenue', 'Orc_Sabre', 'Orc_Cheveux', 'FX_Lame_Aura') if n in bpy.data.objects]
for o in meshes: o.hide_viewport = True
os_ = [b.name for b in A.data.bones if b.use_deform or b.name == 'root']; par = [os_.index(A.data.bones[n].parent.name) if A.data.bones[n].parent else -1 for n in os_]; rest = np.array([np.array(A.data.bones[n].matrix_local) for n in os_]); assert all(p < i for i, p in enumerate(par))
def lire(): return np.array([np.array(A.pose.bones[n].matrix) for n in os_])
def piste(nom):
    ad.action = None
    for t in ad.nla_tracks: t.mute = t.name != nom
clips = {}
def prendre(nom, piste_, temps, fixer=False):
    piste(piste_); M = []
    for v in temps: sc.frame_set(int(v), subframe=v % 1); M.append(lire())
    M = np.array(M)
    if fixer: M = np.einsum('ij,fjk,fbkl->fbil', rest[0], np.linalg.inv(M[:, 0]), M)          # root back to its rest place, everything else follows
    clips[nom] = M; print(nom, len(M), '%.0fs' % (time.time()-t0), flush=True)
with bpy.data.libraries.load('/Users/christian/Documents/repo/blender/orc_blademaster_opus_unity/travail/locomotion.blend') as (_, d): d.actions = ['AN_Orc_Walk', 'AN_Orc_Run']
for clip, a in zip(('Marche', 'Course'), d.actions):                                         # the rebuilt cycles take the place of the ones of the video file
    s = ad.nla_tracks[a.name.split('.')[0]].strips[0]; N = int(a.frame_range[1]); s.action = a; s.action_slot = a.slots[0]; s.action_frame_start, s.action_frame_end = 0, N; s.scale, s.repeat = 1., 4.; prendre(clip, a.name.split('.')[0], np.arange(0, N+.01, .5))
prendre('Combo', 'AN_Orc_Attack_Combo_2M', np.arange(0, 95.01, .5), True)
with bpy.data.libraries.load('/Users/christian/Documents/repo/blender/orc_blademaster_opus_unity/travail/surf.blend') as (_, d): d.actions = ['AN_Orc_Surf']   # surf.py
piste(''); ad.action = d.actions[0]; ad.action_slot = d.actions[0].slots[0]; M = []
for v in np.arange(0, 18.01, .5): sc.frame_set(int(v), subframe=v % 1); M.append(lire())
clips['Surf'] = np.array(M); ad.action = None
def local(M):
    L = np.empty_like(M)
    for i, p in enumerate(par):
        r = rest[i] if p < 0 else np.linalg.inv(rest[p])@rest[i]; m = M[:, i] if p < 0 else np.linalg.inv(M[:, p])@M[:, i]; L[:, i] = np.linalg.inv(r)@m
    return L
B = {k: local(M) for k, M in clips.items()}
# idle: guard pose, 3 s breath. Small rotations about the side axis of the armature, later down the chains
n = 181; g = np.repeat(B['Combo'][:1], n, 0); w = np.arange(n)/(n-1)*2*math.pi
def respirer(nom, deg, ph, axe=(1, 0, 0)):
    i = os_.index(nom); ax = Vector((np.linalg.inv(rest[i][:3, :3])@np.array(axe)).tolist()).normalized()
    for f in range(n): g[f, i] = g[f, i]@np.array(Matrix.Rotation(math.radians(deg)*math.sin(w[f]-ph), 4, ax))
for a in ((('spine_01', .7, 0), ('spine_02', .9, .2), ('spine_03', 1.1, .4), ('neck', -1., .6), ('head', -1.1, .8), ('R_arm_upper', .9, .7), ('L_arm_upper', 1.2, .6), ('L_arm_lower', 1.2, 1.))): respirer(*a)
respirer('L_clavicle', 1.1, .3, (0, 1, 0)); respirer('R_clavicle', -1.1, .3, (0, 1, 0))
for ch, m, d in (('hair_tail_0', 7, 1.), ('ribbon_a_0', 5, 1.4), ('ribbon_b_0', 5, 1.4), ('banner_0', 5, .7), ('back_0', 4, .6), ('tails_0', 3, .9), ('tassel_0', 2, 2.)):
    for k in range(1, m+1): respirer(f'{ch}{k}', d*(.5+.25*k), 1.+.45*k)
def monde(L):
    M = np.empty_like(L)
    for i, p in enumerate(par): M[:, i] = (rest[i] if p < 0 else M[:, p]@np.linalg.inv(rest[p])@rest[i])@L[:, i]
    return M
from pose import WR, M as MIROIR                                               # the breath must not move the tip: the wrist keeps the blade on the floor
i = os_.index('R_hand'); p = par[i]; W = monde(g); X = T.points('Orc_Sabre'); w = WR*MIROIR; r = np.linalg.inv(rest[p])@rest[i]
for f in range(n): D = W[f, i]@np.linalg.inv(rest[i]); a, axe = T.lever(D, w, X, 0.); g[f, i] = np.linalg.inv(r)@np.linalg.inv(W[f, p])@T.tourner(D, w, axe, a)@rest[i]
W = monde(g); print('REPOS bas de lame mm %.2f..%.2f' % tuple(1000*h(T.bas(W[f, i]@np.linalg.inv(rest[i]), X) for f in range(n)) for h in (min, max)))
B['Repos'] = g
# clean skeleton
E = A.copy(); E.data = A.data.copy(); E.name = 'Orc_Squelette'; E.animation_data_clear(); sc.collection.objects.link(E); piste('')
for pb in E.pose.bones:
    for c in list(pb.constraints): pb.constraints.remove(c)
    pb.rotation_mode = 'QUATERNION'; pb.matrix_basis = Matrix()
bpy.ops.object.select_all(action='DESELECT'); E.select_set(True); bpy.context.view_layer.objects.active = E; bpy.ops.object.mode_set(mode='EDIT')
for b in list(E.data.edit_bones):
    if b.name not in os_: E.data.edit_bones.remove(b)
bpy.ops.object.mode_set(mode='OBJECT')
if E.data.animation_data: E.data.animation_data_clear()
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
E.animation_data_create()
for nom, L in B.items():
    a = bpy.data.actions.new(nom); s = a.slots.new('OBJECT', E.name); cb = a.layers.new('L').strips.new(type='KEYFRAME').channelbag(s, ensure=True); F = len(L)
    for i, b in enumerate(os_):
        q = np.array([Matrix(m.tolist()).to_quaternion()[:] for m in L[:, i]])
        for f in range(1, F):
            if q[f]@q[f-1] < 0: q[f] *= -1
        for path, d in ((f'pose.bones["{b}"].location', L[:, i, :3, 3]), (f'pose.bones["{b}"].rotation_quaternion', q)):
            for k in range(d.shape[1]): c = cb.fcurves.new(path, index=k); c.keyframe_points.add(F); c.keyframe_points.foreach_set('co', np.stack([np.arange(F), d[:, k]], 1).astype(np.float32).ravel()); c.update()
    a.use_fake_user = True; a.use_frame_range = True; a.frame_start, a.frame_end = 0, F-1
E.animation_data.action = bpy.data.actions['Repos']; E.animation_data.action_slot = bpy.data.actions['Repos'].slots[0]; sc.render.fps = 60; sc.frame_start, sc.frame_end = 0, 190
# the clean skeleton must give the same pose as the original
sc.frame_set(0); E.animation_data.action = bpy.data.actions['Combo']; E.animation_data.action_slot = bpy.data.actions['Combo'].slots[0]; err = 0
for f in (0, 18, 45, 112, 150): sc.frame_set(f); err = max(err, max(np.abs(np.array(E.pose.bones[b].matrix)[:3, 3]-clips['Combo'][f, i][:3, 3]).max() for i, b in enumerate(os_)))
print('ECART POSE max %.4f mm' % (err*1000))
E.animation_data.action = bpy.data.actions['Repos']; E.animation_data.action_slot = bpy.data.actions['Repos'].slots[0]; sc.frame_set(0)
for o in meshes:                                                             # one material per mesh; the aura keeps its rest coordinates for its noise
    o.hide_viewport = False; o.hide_render = False; o.hide_set(False); me = o.data
    if o.name == 'FX_Lame_Aura':
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
        for nom, k in (('XY', (0, 1)), ('Z', (2, 2))): me.uv_layers.new(name=nom).data.foreach_set('uv', co[vi][:, k].ravel())
        o.animation_data_clear()
    else:
        for l in list(me.uv_layers):
            if l.name not in ('ATLAS', 'METRE', 'COUCHE'): me.uv_layers.remove(l)
    m = bpy.data.materials.new('MAT_'+o.name); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), np.int32)); mw = o.matrix_world.copy(); o.parent = E; o.matrix_world = mw
    for x in o.modifiers:
        if x.type == 'ARMATURE': x.object = E
E.name = 'Orc'; bpy.data.objects.remove(A); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in meshes+[E]]; bpy.context.view_layer.objects.active = E
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={'ARMATURE', 'MESH'}, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL', add_leaf_bones=False, use_armature_deform_only=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, use_triangles=True, bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False, bake_anim_use_all_actions=True, bake_anim_force_startend_keying=True, bake_anim_step=1., bake_anim_simplify_factor=0., path_mode='STRIP')
print('FBX %.0fs' % (time.time()-t0))
