"""Second version of the orc: new parts on the validated blade, skeleton and animations. Opens travail/tryndamere.blend of the first version (never saved), adds the groups written by piece.py, writes travail/orc_v2.blend."""
import bpy, bmesh, sys, os, time, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); R = ICI+'/../../'; sys.dont_write_bytecode = True
sys.path[:0] = [ICI, R+'orc_blademaster_opus_anim/scripts']
import look, sword, rig, prep, piece
from mathutils import Vector
t0 = time.time(); D = bpy.data; sc = bpy.context.scene; sc.frame_set(0); arm = D.objects['ARM_Orc']; arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
PRE = ('SK_', 'HR_', 'HF_', 'AC_', 'AR_', 'CL_'); avant = {o.name for o in D.objects if o.type == 'MESH' and o.name.startswith(PRE)}
for n in avant: D.objects.remove(D.objects[n])
for me in [m for m in D.meshes if not m.users]: D.meshes.remove(me)
look.materials(); M = {m.name: m for m in D.materials}
for g in piece.G:
    with D.libraries.load(f'{ICI}/../travail/piece_{g}.blend') as (a, b): b.objects = a.objects
    for o in b.objects:
        look.coll('Orc').objects.link(o)
        for s in o.material_slots: s.material = M[s.material.name.split('.')[0]]
for m in [m for m in D.materials if m.name not in M]: D.materials.remove(m)
apres = {o.name for o in D.objects if o.type == 'MESH' and o.name.startswith(PRE)}; assert avant == apres, avant ^ apres
noeud = sword.poignee()
for o in D.objects:                                                               # every shell faces outwards
    if o.type == 'MESH' and o.name.startswith(PRE+('WP_',)) and o.name not in ('SK_Torso', 'SK_Head', 'SK_Hand_L', 'SK_Hand_R', 'HR_Strands', 'HR_Ponytail', 'HF_Hair'):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); me = o.data; P = rig.verts(o); I, k = rig.islands(me); me.calc_loop_triangles()
        tr = np.array([t.vertices[:] for t in me.loop_triangles]); isl = I[tr[:,0]]; c = np.stack([np.bincount(I, P[:,j])/np.bincount(I) for j in range(3)], 1)[isl]; q = P[tr]-c[:,None]; vol = np.bincount(isl, (q[:,0]*np.cross(q[:,1], q[:,2])).sum(1), k); mal = {i for i in range(k) if vol[i] < 0}
        if mal:                                                                   # open shells such as the blade fool the tool above: the signed volume does not lie
            print('RETOURNE', o.name, len(mal), 'sur', k); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if I[f.verts[0].index] in mal]); bm.to_mesh(me); bm.free()
prep.fix_normals()
# bones that must follow the new shapes: tail of hair, back cloth, tassel. The others keep their place, so do all the animations
CH = rig.chains(); CH['tassel'] = ('R_hand', [noeud, noeud+(-.010, .010, -.150), noeud+(-.035, .025, -.330)]); B = arm.data.bones
for n in CH:
    if n not in ('hair_tail', 'back', 'tassel'): L = [b for b in B if b.name[:-3] == n]; CH[n] = (CH[n][0], [np.array(b.head_local) for b in L]+[np.array(L[-1].tail_local)])
arm.hide_set(False); arm.hide_viewport = False; bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n in ('hair_tail', 'back', 'tassel'):
    J = CH[n][1]
    for i in range(len(J)-1): b = arm.data.edit_bones[f'{n}_{i+1:02d}']; b.head, b.tail = Vector(J[i]), Vector(J[i+1]); b.align_roll(Vector((0,0,1) if n == 'hair_tail' else (0,-1,0)))
bpy.ops.object.mode_set(mode='OBJECT')
lab, _ = rig.plates(); print(rig.weights(arm, lab, CH), 'mouth', rig.mouth()); o = D.objects['AR_Skirt']; n = len(o.data.vertices); f = np.empty(n, np.float32); o.data.attributes['milieu'].data.foreach_get('value', f); w = rig.W(n)
for b in set(lab): m = (lab == b)*1.; w.add(b, m*(1-f*.5*b.endswith('02'))); b.endswith('02') and w.add(b[:-1]+'1', m*f*.5)
w.write(o, arm); o = D.objects['WP_Poignee']; n = len(o.data.vertices); rig.W(n).add('R_hand', np.ones(n)).write(o, arm)
print('MODELE %.1fs' % (time.time()-t0)); rig.audit(); arm.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=ICI+'/../travail/orc_v2.blend', copy=True); print('FAIT %.1fs' % (time.time()-t0))
