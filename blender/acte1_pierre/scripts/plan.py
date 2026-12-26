"""Where everything stands in the two places: writes plan.txt, read by the Unity menu (Editor/Acte1_Pierre.cs) and by voir_lieu.py. Plain python3.
Frame of a place in Unity: x right, z towards the way out, metres, degrees. Rotation: Unity's, y then x then z.
  pose <place> <mesh> x y z  rx ry rz  sx sy sz  <flags>      flags: o casts a shadow, h may stand between the camera and the orc, - none
  obst <place> x z radius            what stops the feet: added by obstacles.py, from the meshes
  semis <kit> <mesh> radius <flags>"""
import math, os, random
L = []; h = random.Random(8)
def pose(lieu, m, x, z, ry=0, y=0, rx=0, rz=0, s=1., mir=False, f='oh'):
    L.append('pose %s %s %.3f %.3f %.3f %.2f %.2f %.2f %.3f %.3f %.3f %s' % (lieu, m, x, y, z, rx, ry, rz, -s if mir else s, s, s, f or '-'))
# ------------------------------------------------------------------ the avenue. He walks along z, between two rows at 8 m; every guard faces him as he comes, turned a little towards the way; the hand that holds the halberd is on the side of the way
A = 'Allee'; E = 3.65; HAUT = 1.98; PIED = .19                                                       # top of a pedestal; the slab under the feet
def garde(q, c, z, x=8., sans='', y=0., rx=0., rz=0., ry=None, socle='A', hampe=True, yaw_s=0, lean=32, droite=False):
    """c: 1 the row on his right, -1 on his left. sans: T head, B arm, H the upper half."""
    ry = 180+c*h.uniform(7, 15) if ry is None else ry; mir_ = (q == 'C' and hampe and not droite); k = dict(ry=ry, y=y+HAUT+PIED, rx=rx, rz=rz, mir=(c > 0) != mir_); X = c*(x+h.uniform(-.12, .12)); pose(A, 'Socle_'+socle, X, z, yaw_s+h.choice((0, 90, 180, 270))+h.uniform(-2, 2), y, rx, rz, f='oh')
    P = {'A': ('Corps', 'Tete', 'Bras'), 'B': ('Corps', 'Tete'), 'C': ('Bas', 'Haut', 'Tete')}[q]
    for p in P:
        if (p == 'Tete' and ('T' in sans or 'H' in sans)) or (p == 'Bras' and 'B' in sans) or (p == 'Haut' and 'H' in sans): continue
        pose(A, f'Garde_{q}_{p}', X, z, f='oh', **k)
    a = math.radians(ry); m = c if mir_ else -c; loc = lambda bx, by: (X+math.cos(a)*(-bx*E*m)+math.sin(a)*(-by*E), z-math.sin(a)*(-bx*E*m)+math.cos(a)*(-by*E))
    if not hampe or 'H' in sans or (q == 'A' and 'B' in sans): return
    # the pole goes through his fist and leans over the way; droite: C holds it on the far side, upright. b: how far its butt is below the fist
    fx, fy, fz, b = {'A': (.655, -.235, 1.17, 9.), 'B': (0, -.275, 1.01, 3.1), 'C': (-.30, -.24, 1.235, 3.7)}[q]; L_ = math.radians(6.8 if droite else lean); haut = fz*E+(PIED if q != 'A' else 0); b = haut/math.cos(L_) if q == 'A' else (haut+HAUT+PIED+.3)/math.cos(L_) if droite else b; px, pz = loc(fx, fy)
    pose(A, 'Hallebarde_A', px-c*math.sin(L_)*b*math.cos(a), pz+c*math.sin(L_)*b*math.sin(a), ry, y+HAUT+(.02 if q == 'A' else 0)+haut-b*math.cos(L_), 0, -math.degrees(L_)*c, mir=c > 0, f='oh')
def gravats(x, z, n, r):
    for _ in range(n): a = h.uniform(0, 6.28); d = r*math.sqrt(h.random()); X, Z = x+math.cos(a)*d, z+math.sin(a)*d; m = h.choice('ABCDDD'); s = h.uniform(.7, 1.25); pose(A, 'Gravat_'+m, X, Z, h.uniform(0, 360), h.uniform(-.10, .06), h.uniform(-14, 14), h.uniform(-14, 14), s, f='')
# broken stumps first, half lost in the ash; whole ones later; the last pair a few steps from the pillars of the forecourt. One pair every 7.8 m
garde('C', 1, -29.5, 8.6, 'H', y=-.95, rx=-4, rz=5); pose(A, 'Socle_C', -8.6, -28.7, 12, -.18, 3, -4)
pose(A, 'Garde_C_Haut', -11.0, -26.3, 140, .15, 78, 12, f='o'); pose(A, 'Garde_C_Tete', -7.0, -25.2, 60, -4.95, 12, 25, f='o'); gravats(-9, -27.5, 9, 3.2); gravats(8.5, -29, 5, 2.8)
garde('B', 1, -21.7, 8.3, 'T', y=-.45, rx=2, rz=-3.5, socle='B', hampe=False); garde('C', -1, -21.7, 8.2, 'H', y=-.35, socle='B'); pose(A, 'Hallebarde_B', -6.6, -19.6, 5, .02, 89, 0, f='o'); gravats(-8.4, -19.4, 8, 2.6); gravats(8.6, -20.6, 5, 2.6)
garde('A', 1, -13.9, sans='T'); garde('A', -1, -13.9); gravats(-7.6, -12.2, 7, 2.2)
garde('C', 1, -6.1); garde('B', -1, -6.1, socle='B'); gravats(8, -5, 4, 2.4)
pose(A, 'Socle_A', 7.95, 1.7, 90, 0, f='oh'); pose(A, 'Trainee', 6.5, 3.4, -14, 0, f=''); garde('A', -1, 1.7); gravats(7.4, 3.7, 7, 1.5); gravats(4.2, 14.2, 4, .9)
garde('A', 1, 9.5); garde('C', -1, 9.5, sans='T'); gravats(-8, 10.6, 5, 2.2)
garde('B', 1, 17.3, socle='B'); garde('A', -1, 17.3, sans='B'); pose(A, 'Hallebarde_Fer', -6.0, 20.0, 25, .12, 86, 4, f='o')
garde('C', 1, 25.1, droite=True); garde('B', -1, 25.1)
garde('A', 1, 32.9, 8.7); garde('C', -1, 32.9, 8.7); gravats(8.5, 32, 4, 2.4)
# ------------------------------------------------------------------ the field. He comes in at z -23; the sword on his right, the ram on his left, the middle is his
V = 'Vaincus'
def roc(m, x, z, s=1., y=0.): pose(V, 'Roc_'+m, x, z, h.uniform(0, 360), y, h.uniform(-9, 9), h.uniform(-9, 9), s, f='o')
def bouclier(m, x, z, ry, rx=-60., rz=0., y=.4): pose(V, 'Bouclier_'+m, x, z, ry, y, rx, rz, f='o')
def casque(m, x, z, ry, rx=18., rz=-24., y=-.3): pose(V, 'Casque_'+m, x, z, ry, y, rx, rz, f='o')
def talus(x, z, ry, s=1.): pose(V, 'Talus', x, z, ry, -.06, s=s, f='o')
def gerbe(x, z, n, r=1.1, inc=13):
    """Spears that a whole rank left in the ground together: they fan out from the same place."""
    d = h.uniform(0, 6.28)
    for i in range(n): a = d+i*2.4; q = h.uniform(.35, 1)*r; X, Z = x+math.cos(a)*q, z+math.sin(a)*q; i_ = inc*h.uniform(.5, 1.2); pose(V, 'Lance_'+'ABAC'[i % 4], X, Z, h.uniform(-20, 20), 0, i_*math.sin(a), -i_*math.cos(a))
def banniere(m, x, z, ry, s=1.): pose(V, 'Banniere_'+m, x, z, ry, 0, s=s); pose(V, 'Souche_B', x, z, h.uniform(0, 360), -.12, f='')
# the sword, first thing seen, and what is caught in its broken ground
sx, sz = 8.2, 2.; pose(V, 'Souche', sx, sz, 20); pose(V, 'Epee', sx, sz, 26, 0, 2.2, -3.2); talus(sx+3.2, sz-1.8, 0, 1.15); talus(sx+2., sz+3.4, 130, .9); roc('A', sx+2.8, sz-2.3, 1., .1); roc('B', sx-2.5, sz+1.2, 1.1, .05); roc('C', sx+3., sz+2.4, 1.); roc('D', sx-1.9, sz-2.3, 1.2); bouclier('B', sx-2.7, sz+2.6, 170, -66, 14, .60); pose(V, 'Lance_B', sx+2.9, sz+1.4, 30, 0, 9, -14); pose(V, 'Echelle_B', sx+1.9, sz+2.3, 205, -.2, -38, 5, f='o')
# the ram: its head on the free ground
bx, bz, by = -12., 1.5, 14; pose(V, 'Belier', bx, bz, by, s=1.08); pose(V, 'Tete_Belier', bx, bz, by, s=1.08); talus(bx-2.8, bz-3.4, 40, 1.2); talus(bx+1.4, bz+4., 200, 1.); roc('C', bx-5.2, bz+2.3, 1.1); roc('B', bx+4.6, bz+3., .9); roc('D', bx+5.6, bz-2.6, 1.3); bouclier('B', bx+4.4, bz-5.2, 60, -8, 5, -.10)
pose(V, 'Tour', -13.5, 27, -28)
# gear in heaps, where a rank fell; nothing between two heaps
banniere('A', -10.4, -13.4, 160); gerbe(-11.6, -14.6, 5, 1.7); bouclier('A', -10.3, -15.4, 155, -62, 8, .42); bouclier('B', -12.9, -12.5, 118, -58, -6, .45); casque('A', -7.9, -15.7, 30); casque('B', -9.2, -11.7, 250, 24, 16, -.34); talus(-13.0, -14.4, 90, .95); roc('A', -14.2, -16.2, .9, -.1); roc('C', -11.6, -17.4, .8, -.1); roc('D', -8.4, -13.6, 1.3); pose(V, 'Pieux_A', -16.4, -12.6, 58)
banniere('C', 13.0, -10.6, 205); gerbe(14.0, -11.8, 5, 1.6); bouclier('A', 12.5, -12.5, 215, -58, -10, .30); casque('B', 10.9, -14.3, 200, -20, 30, -.28); casque('A', 11.6, -9.4, 310, 14, 20, -.36); talus(15.2, -10.4, 250, .95); roc('B', 15.9, -12.9, 1.1); roc('D', 11.4, -11.0, 1.2); roc('C', 16.6, -8.4, 1.); pose(V, 'Pieux_B', 17.6, -11.4, -48)
banniere('B', -16.4, 11.4, 150, 1.25); banniere('C', -13.6, 13.0, 20, 1.15); gerbe(-15.0, 11.2, 6, 1.7); pose(V, 'Echelle_A', -18.0, 9.8, 70, .18, 84, 0, f='o'); casque('B', -12.6, 11.4, 300, 12, -30, -.32); bouclier('A', -13.6, 10.8, 128, -58, 6, .38); pose(V, 'Pieux_B', -18.4, 8.4, -70); roc('C', -17.6, 13.2, 1.3); roc('B', -13.2, 15.0, 1.2)
banniere('A', 15.8, 10.6, 200, 1.2); banniere('B', 17.8, 8.6, 230, 1.15); gerbe(14.8, 11.4, 6, 1.7); bouclier('A', 13.8, 9.8, 236, -60, 4, .38); bouclier('B', 16.2, 13.0, 40, -10, 6, -.12); casque('A', 12.8, 11.6, 120, 30, 10, -.34); talus(16.6, 9.6, 20, 1.15); pose(V, 'Pieux_A', 14.8, 14.6, 38); roc('A', 18.6, 11.2, 1.1); roc('D', 13.4, 8.4, 1.2)
banniere('B', 17.6, -3.0, 185, 1.2); gerbe(16.8, -1.8, 4, 1.3); roc('A', 18.8, -1.0, 1.3); casque('B', 15.2, -3.6, 80, 26, 12, -.34); banniere('B', -17.8, -6.0, 150, 1.15); gerbe(-17.0, -4.8, 4, 1.3); roc('B', -18.8, -4.2, 1.5); bouclier('A', -15.9, -6.4, 96, -56, 6, .34); talus(-18.4, -7.0, 300, 1.1)
banniere('A', -8.0, 18.4, 165, 1.15); bouclier('A', -6.6, 17.2, 190, -48, 0, .35); gerbe(-7.2, 18.6, 5, 1.6); pose(V, 'Echelle_B', -8.8, 21.4, 130, .1, 80, 10, f='o'); talus(-8.8, 18.6, 160, .9); roc('A', -10.0, 21.0)
banniere('C', 9.2, 19.0, 170, 1.15); gerbe(10.2, 17.8, 5, 1.5); casque('A', 7.1, 19.2, 190, 24, 12, -.42); roc('B', 11.6, 19.6, 1.3); pose(V, 'Pieux_B', 11.0, 21.8, 24, s=.9)
# before and after: a lone spear, then less and less
pose(V, 'Lance_A', -5.6, -27.5, 40, 0, 7, -13); pose(V, 'Lance_C', 6.3, -24.6, 0, 0, -9, 6); roc('D', -7.0, -22.2, 1.4); pose(V, 'Pieux_A', -3.6, 26.4, 8); roc('D', 7.8, 28.2, 1.1)
# ------------------------------------------------------------------ the kits that announce them
for k, m, r in (('Vaincus', 'Lance_B', .25), ('Vaincus', 'Lance_C', .25), ('Vaincus', 'Semis_Bouclier', .8), ('Vaincus', 'Semis_Casque', .6), ('Vaincus', 'Semis_Perche', .3), ('Vaincus', 'Semis_Pieux', .6), ('Allee', 'Semis_Main', .45), ('Allee', 'Semis_Tete', .55), ('Allee', 'Semis_Coin', .8), ('Allee', 'Semis_Fer', 0), ('Allee', 'Semis_Dalle_A', 0), ('Allee', 'Semis_Dalle_B', 0)): L.append('semis %s %s %.2f o' % (k, m, r))
open(os.path.dirname(os.path.abspath(__file__))+'/plan.txt', 'w').write('\n'.join(L)+'\n'); print(len(L), 'lignes', sum(l.startswith('pose Allee') for l in L), sum(l.startswith('pose Vaincus') for l in L))
