"""silhouettes.py -- <output prefix> [width] : the Ecorce and the Noye as black shapes at the same distance, from the front, three quarters and side, at rest then walking. Needs travail/ecorce_pose.blend, written by pose_ecorce.py."""
import bpy, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modele as M, rig as G, clips as C, apercu as A; from squelette import *
a = sys.argv[sys.argv.index('--') + 1:]; A.neuf(); S = bpy.context.scene; w = int(a[1]) if len(a) > 1 else 900
o = M.construire(); G.squelette(); r = armature(o, G.OS, 'Os'); r.hide_render = True
for f, P in ((1, C.repos(0.) if hasattr(C, 'V_MARCHE') else {}), (2, C.marche(.25) if hasattr(C, 'V_MARCHE') else G.TROIS)):
    ch = Chaines(G.chaines(), G.OS)
    for i in range(60): p = ch.pas(G.poser(P), V(), 1 / 30)
    ecrire(r, G.OS, p, f)
with bpy.data.libraries.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'travail', 'ecorce_pose.blend')) as (s, d): d.objects = ['Ecorce_Repos', 'Ecorce_Marche']
E = d.objects; [S.collection.objects.link(x) for x in E]
n = bpy.data.materials.new('noir'); n.use_nodes = True; N = n.node_tree.nodes; e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.004, .006, .010, 1); n.node_tree.links.new(e.outputs[0], next(x for x in N if x.type == 'OUTPUT_MATERIAL').inputs[0])
for x in [o] + list(E): x.data.materials.clear(); x.data.materials.append(n); x.data.polygons.foreach_set('material_index', [0] * len(x.data.polygons))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; next(x for x in W.node_tree.nodes if x.type == 'BACKGROUND').inputs[0].default_value = (.060, .100, .160, 1); S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'
A.camera((0, -30, 1.45), (0, 0, 1.45), largeur=6.4)
for f in (1, 2):
    S.frame_set(f); E[0].hide_render, E[1].hide_render = f != 1, f != 2
    for nom, az in (('face', 0), ('trois', 40), ('profil', -90)):
        q = Rz(az).to_4x4()
        for x, dx in ((E[f - 1], -1.55), (r, 1.45)): x.matrix_world = Matrix.Translation((dx, 0, 0)) @ q
        A.rendre(f'{a[0]}_{f}_{nom}.png', w, int(w * .55), 16, True)
