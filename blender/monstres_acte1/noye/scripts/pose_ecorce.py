"""pose_ecorce.py : the Ecorce at rest and walking, frozen into two meshes in travail/ecorce_pose.blend, for silhouettes.py. Run apart: its scripts have the same names as ours."""
import bpy, sys, os; I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(I, *['..'] * 3, 'ecorce_concept', 'v2', 'scripts')); sys.dont_write_bytecode = True
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import modele as M, rig as G; from mathutils import Vector as V, Matrix
o = M.construire(); r = G.armature(o); S = bpy.context.scene; out = []
for i, (nom, P) in enumerate((('Ecorce_Repos', G.attaque(0)), ('Ecorce_Marche', G.marche(.35)))):
    L = G.Lambeaux()
    for k in range(60): p = G.poser(P); L.pas(p, (V((0, 0, 0)), Matrix.Identity(3)), 1 / 30)
    G.ecrire(r, p, i + 1); S.frame_set(i + 1); d = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); d.materials.clear(); q = bpy.data.objects.new(nom, d); S.collection.objects.link(q); out.append(q)
[bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x not in out]; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(I, '..', 'travail', 'ecorce_pose.blend'))
