"""Unity export, step 1. Joins the orc into three meshes, one texture atlas each, and unwraps them. Reads the VFX file, writes travail/orc_uv.blend. The source is never saved."""
import bpy, time, numpy as np
R = '/Users/christian/Documents/repo/blender/orc_blademaster_opus_unity/'
GROUPES = {'Orc_Corps': ('SK_', 'HR_', 'HF_', 'AC_'), 'Orc_Tenue': ('AR_', 'CL_'), 'Orc_Sabre': ('WP_',)}
t0 = time.time(); sc = bpy.context.scene; sc.frame_set(0)
src = {g: [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(p)] for g, p in GROUPES.items()}
for L in src.values():
    for o in L: assert np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-5), o.name      # materials use object coordinates: joining must not move anything
garder = {o for L in src.values() for o in L} | {bpy.data.objects['ARM_Orc'], bpy.data.objects['FX_Lame_Aura']}
for o in list(bpy.data.objects):
    if o not in garder: bpy.data.objects.remove(o)
for g, L in src.items():
    for o in L: o.hide_viewport = o.hide_render = False; o.hide_set(False)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; a = L[0]; bpy.context.view_layer.objects.active = a
    if len(L) > 1: bpy.ops.object.join()
    a.name = a.data.name = g; me = a.data
    if 'ATLAS' not in me.uv_layers: me.uv_layers.new(name='ATLAS')
    me.uv_layers['ATLAS'].active = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.reveal(); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0., area_weight=0., correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0004, shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops)*2, np.float32); me.uv_layers['ATLAS'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); me.calc_loop_triangles(); tr = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('loops', tr); q = uv[tr.reshape(-1, 3)]; s = np.abs(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])).sum()/2
    print('ATLAS', g, 'tris', len(me.loop_triangles), 'verts', len(me.vertices), 'uv min/max', uv.min(), uv.max(), 'coverage %.2f' % s, 'attrs', [x.name for x in me.attributes if x.name in ('Col', 'FN')], 't %.0fs' % (time.time()-t0), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=R+'travail/orc_uv.blend', copy=True); print('SAVED %.0fs' % (time.time()-t0))
