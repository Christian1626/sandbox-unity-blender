"""Turns the one-handed sabre into a heavy two-handed one. Works in rest space on WP_Sabre; vertex order of the original part is kept."""
import bpy, bmesh
import numpy as np
from mathutils import Vector

LONG, LARGE, EPAIS = 1.42, 1.75, 2.2       # blade scale: length, width, thickness
AVANCE = .18                               # guard and blade moved away from the hand, so that it holds the middle of the grip
GARDE, POMMEAU = 1.45, 1.35                # guard and pommel scale
BASE, POINTE = 945, 2939                   # blade base and tip vertices

def unit(v): return v/np.linalg.norm(v)

def axes(me):
    co = np.array([v.co for v in me.vertices]); mats = {}
    for p in me.polygons: mats.setdefault(me.materials[p.material_index].name, set()).update(p.vertices)
    red = np.array(sorted(mats['M_Red'])); c = co[red].mean(0); h = np.linalg.svd(co[red]-c, full_matrices=False)[2][0]
    if h@(co[POINTE]-co[BASE]) < 0: h = -h
    return co, {k: np.array(sorted(v)) for k, v in mats.items()}, c, h

def agrandir():
    o = bpy.data.objects['WP_Sabre']; me = o.data
    if o.get('deux_mains'): print('déjà agrandi'); return
    co, mats, c, h = axes(me); new = co.copy(); red = mats['M_Red']; pas = np.ptp((co[red]-c)@h)              # length of one wrap
    blade = np.array(sorted(set(mats['M_Blade'])|set(mats['M_BladeEdge'])|set(mats['M_BladeLine'])))
    L = unit(co[POINTE]-co[BASE]); B = co[blade]; T = np.linalg.svd(B-B.mean(0), full_matrices=False)[2][2]; T = unit(T-(T@L)*L); W = np.cross(L, T)
    near = B[((B-co[BASE])@L) < .10]; o0 = near.mean(0); o0 = o0-((o0-co[BASE])@L)*L                          # centre of the blade root
    d = B-o0; new[blade] = o0+np.outer(d@L*LONG, L)+np.outer(d@W*LARGE, W)+np.outer(d@T*EPAIS, T)
    gold = mats['M_Gold']; t = (co[gold]-c)@h; g, p = gold[t > 0], gold[t <= 0]
    cg = co[g].mean(0); new[g] = cg+(co[g]-cg)*GARDE; low = ((co[red]-c)@h).min()
    top = ((new[g]-c)@h).min()-((co[g]-c)@h).min(); new[g] += (AVANCE-top)*h; new[blade] += (AVANCE+abs(top)*.5)*h               # guard grows away from the hand
    cp = co[p].mean(0); new[p] = cp+(co[p]-cp)*POMMEAU-pas*h
    n = 3; haut = pas+AVANCE+pas; morceau = haut/n; k = 1.05*morceau/pas; tmin = low                                 # three wraps laid end to end from pommel to guard
    grip = np.concatenate([red, mats['M_LeatherWarm']]); t = (co[grip]-c)@h; new[grip] = co[grip]+np.outer(tmin-pas+(t-tmin)*k-t, h)
    me.vertices.foreach_set('co', new.ravel()); me.update()
    bm = bmesh.new(); bm.from_mesh(me); idx = [i for i, m in enumerate(me.materials) if m.name in ('M_Red', 'M_LeatherWarm')]; faces = [f for f in bm.faces if f.material_index in idx]
    es = list({e for f in faces for e in f.edges}); vs0 = list({v for f in faces for v in f.verts})
    for i in range(1, n):
        r = bmesh.ops.duplicate(bm, geom=faces+es+vs0); bmesh.ops.translate(bm, verts=[x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)], vec=Vector(i*morceau*h))
    bm.to_mesh(me); bm.free(); me.update()
    o['deux_mains'] = True; o['prise_G'] = (c-pas*h*.86).tolist(); o['axe'] = h.tolist(); o['prise_D'] = c.tolist()
    n = np.array([v.co for v in me.vertices]); s = (n-c)@h
    print(f"lame {np.linalg.norm(n[POINTE]-n[BASE]):.2f} m, largeur {np.ptp((n[blade]-o0)@W):.3f} m, épaisseur {np.ptp((n[blade]-o0)@T):.3f} m, longueur totale {np.ptp(s):.2f} m, poignée {haut:.2f} m, main droite à {(0.04-tmin+pas)/haut:.0%} du pommeau, sommets {len(n)}")

if __name__ == '__main__': agrandir()
