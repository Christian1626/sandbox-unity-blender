"""appui.py : what mesures.py cannot tell for a foot that drags on purpose. Reads travail/anime.blend and gives, for each base of roots, how much it slides while it carries the body (must be 0) and while it is torn out or dragged (wanted)."""
import bpy, sys, os; import numpy as np; I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I)
import modele as M, clips as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(I, '..', 'travail', 'anime.blend')); o = bpy.data.objects[M.NOM]; o.parent.animation_data.action = bpy.data.actions['Marche']; S = bpy.context.scene; n = round(C.MARCHE * 60)
noms = {g.index: g.name for g in o.vertex_groups}; chef = [noms[max(v.groups, key=lambda g: g.weight).group] for v in o.data.vertices]
for c, depart, d in (('L', 0., C.D_L), ('R', C.P_R, C.D_R)):
    k = [v.index for v in o.data.vertices if chef[v.index] == 'patte_' + c and v.co.z < .01]; prec, L = None, {'appui': [], 'air': []}
    for i in range(n + 1):
        S.frame_set(i); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices; x = np.array([e[j].co[:] for j in k]); x[:, 1] -= C.V_MARCHE * i / 60; p = (i / n - depart) % 1
        if prec is not None: L['appui' if 1 / n < p <= d else 'air'].append((1000 * float(np.median(np.linalg.norm((x - prec)[:, :2], axis=1))), 1000 * float(x[:, 2].min())))
        prec = x
    print(f"base {c} : porte le corps {len(L['appui'])} images, glisse de {np.mean([a for a, _ in L['appui']]):.2f} mm par image (max {max(L['appui'])[0]:.2f}); arrachee ou trainee {len(L['air'])} images, {np.mean([a for a, _ in L['air']]):.0f} mm par image, dessous jusqu'a {max(z for _, z in L['air']):.0f} mm du sol")
