"""Unity export of one spell clip alone: the skeleton of Orc.fbx with one clip at 60 fps in Modele/<name>.fbx, and what the game needs to replay it in Effets/<name>.json: how far he has walked, path of the blade. Name after --: Salve (default) or Acier.
Runs on travail/orc_uv.blend after salve.py or acier.py. Same code as anim.py up to the clean skeleton: that part is read from it."""
import os, sys, json, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); NOM = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'Salve'; nom = NOM.lower(); D = os.environ.get('ORC_ASSETS', '/Users/christian/Documents/repo/unity-blademaster/Assets/Orc'); src = open(ICI+'/anim.py').read(); g = {'__name__': 'anim', '__file__': ICI+'/anim.py'}
def bloc(a, b): i = src.index(a); return src[i:src.index(b, i)]
exec(src[:src.index("with bpy.data.libraries.load(")], g); bpy, A, ad, sc = g['bpy'], g['A'], g['ad'], g['sc']
with bpy.data.libraries.load(ICI+f'/../travail/{nom}.blend') as (_, d): d.actions = [f'AN_Orc_{NOM}_2M']
g['piste'](''); ad.action = d.actions[0]; ad.action_slot = d.actions[0].slots[0]; N = int(ad.action.frame_range[1]); M = []
for v in np.arange(0, N+.01, .5): sc.frame_set(int(v), subframe=v % 1); M.append(g['lire']())
M = np.array(M); r0 = g['rest'][0]; M = np.einsum('ij,fjk,fbkl->fbil', r0, np.linalg.inv(M[:, 0]), M); g['clips'][NOM] = M      # root back to its rest place: the game walks him
# blade: the points of its edge and back at the guard and at the tip, seen from the root, in Unity axes
from pose import B0, G0
X = g['T'].points('Orc_Sabre'); s = X[:, :3]@B0; a, b = X[np.argmin(np.abs(s-(s.min()+.42*(s.max()-s.min()))))][:3], X[np.argmax(s)][:3]; ih = g['os_'].index('R_hand'); lame = []
for v in np.arange(0, N+.001, .125):
    sc.frame_set(int(v), subframe=v % 1); W = np.array(A.pose.bones['R_hand'].matrix)@np.linalg.inv(g['rest'][ih]); R0 = r0@np.linalg.inv(np.array(A.pose.bones['root'].matrix))
    for p in (a, b): q = (R0@W@np.r_[p, 1])[:3]; lame += [round(float(x), 4) for x in (-q[0], q[2], -q[1])]
ad.action = None; av = json.load(open(ICI+f'/../travail/{nom}.json'))['avance']; json.dump(dict(avance=[round(x, 4) for x in av], lame=lame), open(D+f'/Effets/{nom}.json', 'w')); print('LAME', len(lame)//6, 'longueur %.2f' % np.linalg.norm(a-b))
exec(bloc('def local(M):', '# idle:'), g); exec(bloc('# clean skeleton', "E.animation_data.action = bpy.data.actions['Repos']"), g); E = g['E']
sc.render.fps = 60; sc.frame_start, sc.frame_end = 0, 2*N; act = bpy.data.actions[NOM]; E.animation_data.action = act; E.animation_data.action_slot = act.slots[0]; E.name = 'Orc'; bpy.data.objects.remove(A)
bpy.ops.object.select_all(action='DESELECT'); E.select_set(True); bpy.context.view_layer.objects.active = E; g['OUT'] = D+f'/Modele/{NOM}.fbx'; g['meshes'] = []; exec(bloc('bpy.ops.export_scene.fbx(', "print('FBX"), g); print(NOM, 2*N+1, 'images')
