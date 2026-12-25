"""What must be true of a place, read from its .blend: Blender -b travail/x.blend --python verif.py -- ossuaire|riviere. Nothing tall in the free zone, nothing low above it, obstacles where bones stand, triangles."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
import ossuaire as os_, riviere as ri
q = sys.argv[-1]; O = [o for o in bpy.data.objects if o.get('coins')]; J = json.load(open(DEPOT+f'/Assets/Orc/Modele/Acte1_{q.capitalize()}.json')); ob = np.array(J['obstacles']).reshape(-1, 3); n = 0; bad = 0
libre = (lambda x, z: (os_.dehors(x, z) < 0) | ((np.abs(x+.8+np.maximum(z-20, 0)*.11+np.maximum(z-26.4, 0)*.14) < 4.5) & (z > 11) & (z < 40)) | ((np.abs(x+1.2) < 4.5) & (z < -11) & (z > -34))) if q == 'ossuaire' else (lambda x, z: np.abs(ri.rive(x, z)[0]) < 4.4)
for o in O:
    P = monde(o); n += len(tris(o.data)); k = libre(P[:, 0], P[:, 1]); m = k & (P[:, 2] > .42) & (P[:, 2] < 6.5)
    if m.any(): R = P[m]; bad += 1; print(f'{o.name}: {m.sum()} sommets entre .42 et 6.5 m dans la zone libre, x {R[:, 0].min():.1f} a {R[:, 0].max():.1f}, z {R[:, 1].min():.1f} a {R[:, 1].max():.1f}, haut {R[:, 2].min():.2f} a {R[:, 2].max():.2f}')
    if o.name.startswith('Cote_') and 'Couchee' not in o.name: b = P[(P[:, 2] > .3) & (P[:, 2] < 1.6)]; c = b[:, :2].mean(0); d = np.hypot(*(ob[:, :2]-c).T); i = d.argmin(); r = np.hypot(*(b[:, :2]-ob[i, :2]).T).max(); print(f'  {o.name} pied {c.round(1)}, obstacle a {d[i]:.2f} m, rayon {ob[i, 2]:.2f} pour {r:.2f}') if d[i] > .5 or abs(ob[i, 2]-r) > .35 else None
print('triangles', n, '| objets', len(O), '| obstacles', len(ob), '| pieces en faute', bad, '| bois au-dessus du passage au plus bas', *(f'{o.name} {monde(o)[np.abs(monde(o)[:, 0]+1.5) < 4.5][:, 2].min():.2f}' for o in O if o.name == 'Ramure_D'))
