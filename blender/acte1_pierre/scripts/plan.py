"""Where everything stands in the two places: writes plan.txt, read by the Unity menu (Editor/Acte1_Pierre.cs) and by voir_lieu.py. Plain python3.
Frame of a place in Unity: x right, z towards the way out, metres, degrees. Rotation: Unity's, y then x then z.
  pose <place> <mesh> x y z  rx ry rz  sx sy sz  <flags>      flags: o casts a shadow, h may stand between the camera and the orc, - none
  obst <place> x z radius            what stops the feet
  semis <kit> <mesh> radius <flags>"""
import math, os, random
L = []; h = random.Random(8)
def pose(lieu, m, x, z, ry=0, y=0, rx=0, rz=0, s=1., mir=False, f='oh', r=None):
    L.append('pose %s %s %.3f %.3f %.3f %.2f %.2f %.2f %.3f %.3f %.3f %s' % (lieu, m, x, y, z, rx, ry, rz, -s if mir else s, s, s, f or '-'))
    if r: obst(lieu, x, z, r)
def obst(lieu, x, z, r): L.append('obst %s %.2f %.2f %.2f' % (lieu, x, z, r))
# ------------------------------------------------------------------ the avenue. He walks along z, between two rows at 8 m; every guard looks at the gate; their left hand is on his side, or their right one when they are mirrored
A = 'Allee'; E = 3.65; HAUT = 1.98; PIED = .19                                                       # top of a pedestal; the slab under the feet
def garde(q, c, z, x=8., sans='', y=0., rx=0., rz=0., ry=None, socle='A', hampe=True, yaw_s=0):
    """c: 1 the row on his right, -1 on his left. sans: T head, B arm, H the upper half."""
    ry = h.uniform(-5, 5) if ry is None else ry; k = dict(ry=ry, y=y+HAUT+PIED, rx=rx, rz=rz, mir=c < 0); X = c*(x+h.uniform(-.12, .12)); pose(A, 'Socle_'+socle, X, z, yaw_s+h.choice((0, 90, 180, 270))+h.uniform(-2, 2), y, rx, rz, f='oh', r=1.75)
    P = {'A': ('Corps', 'Tete', 'Bras'), 'B': ('Corps', 'Tete'), 'C': ('Bas', 'Haut', 'Tete')}[q]
    for p in P:
        if (p == 'Tete' and ('T' in sans or 'H' in sans)) or (p == 'Bras' and 'B' in sans) or (p == 'Haut' and 'H' in sans): continue
        pose(A, f'Garde_{q}_{p}', X, z, f='oh', **k)
    a = math.radians(ry); loc = lambda bx, by: (X+math.cos(a)*(-bx*E*c)+math.sin(a)*(-by*E), z-math.sin(a)*(-bx*E*c)+math.cos(a)*(-by*E))
    if q == 'A' and 'B' not in sans and hampe: px, pz = loc(-.02, -.235); pose(A, 'Hallebarde_A', px, pz, ry, y+HAUT+.02, 0, 30*c, mir=c < 0, f='oh')
    if q == 'C' and 'H' not in sans and hampe: px, pz = loc(-.30-.12*2.36, -.24+.05*2.36); pose(A, 'Hallebarde_A', px, pz, ry, y-.35, -2.9, -6.8*c, mir=c > 0, f='oh')
def gravats(x, z, n, r):
    for _ in range(n): a = h.uniform(0, 6.28); d = r*math.sqrt(h.random()); X, Z = x+math.cos(a)*d, z+math.sin(a)*d; m = h.choice('ABCDDD'); s = h.uniform(.7, 1.25); pose(A, 'Gravat_'+m, X, Z, h.uniform(0, 360), h.uniform(-.10, .06), h.uniform(-14, 14), h.uniform(-14, 14), s, f='')
# broken stumps first, half lost in the ash; whole ones later; the last pair a few steps from the pillars of the forecourt
garde('C', 1, -29, 8.6, 'H', y=-.95, rx=-4, rz=5, socle='A'); pose(A, 'Socle_C', -8.5, -28.2, 12, -.18, 3, -4, r=1.6)
pose(A, 'Garde_C_Haut', -11.0, -25.6, 140, .15, 78, 12, f='o', r=1.7); pose(A, 'Garde_C_Tete', -6.7, -24.2, 60, -4.95, 12, 25, f='o', r=.7); gravats(-9, -27, 9, 3.2); gravats(8.5, -28.5, 5, 2.8)
garde('B', 1, -20, 8.3, 'T', y=-.45, rx=2, rz=-3.5, socle='B'); garde('C', -1, -20, 8.2, 'H', y=-.35, socle='B'); pose(A, 'Hallebarde_B', -5.9, -17.6, 8, .02, 89, 0, f='o'); gravats(-8.4, -18, 8, 3); gravats(8.6, -19, 5, 2.6)
garde('A', 1, -11, sans='T'); garde('A', -1, -11, sans='B'); pose(A, 'Hallebarde_Fer', -5.7, -8.2, 25, .12, 86, 4, f='o'); gravats(-7.6, -9.5, 7, 2.4)
garde('C', 1, -2); garde('B', -1, -2, socle='B'); gravats(8, -1, 4, 2.4)
pose(A, 'Socle_A', 7.95, 7, 90, 0, f='oh', r=1.75); pose(A, 'Trainee', 7.0, 8.7, -9, 0, f=''); garde('A', -1, 7); gravats(7.4, 9.0, 8, 1.8); gravats(5.8, 18.5, 5, 1.3)
garde('A', 1, 16); garde('C', -1, 16, sans='T'); gravats(-8, 17, 5, 2.4)
garde('B', 1, 25, socle='B'); garde('A', -1, 25)
garde('C', 1, 34, 8.7, hampe=False); garde('B', -1, 34, 8.7); gravats(8.5, 33, 4, 2.5)
# ------------------------------------------------------------------ the field. He comes in at z -23; the sword on his right, the ram on his left, the middle is his
V = 'Vaincus'
pose(V, 'Souche', 10.8, 5.5, 20, r=2.3); pose(V, 'Epee', 10.8, 5.5, 26, 0, 2.2, -3.2)
bx, bz, by = -13.6, 4.8, 14
pose(V, 'Belier', bx, bz, by, s=1.08); pose(V, 'Tete_Belier', bx, bz, by, s=1.08); a = math.radians(by); [obst(V, bx+math.cos(a)*d, bz-math.sin(a)*d, r) for d, r in ((-3.4, 2.3), (-1.0, 2.2), (1.4, 2.2), (3.4, 1.3), (4.9, .9))]
pose(V, 'Tour', -13.5, 27, -28, r=4.6)
def fichee(m, x, z, r, inc=9, y=0., f='oh', souche=False):
    pose(V, m, x, z, h.uniform(0, 360), y, h.gauss(0, inc), h.gauss(0, inc), r=r, f=f)
    if souche: pose(V, 'Souche_B', x, z, h.uniform(0, 360), -.10, f='')
for m, x, z, ry, s in (('Banniere_A', -10.2, -13.2, 160, 1), ('Banniere_C', 13.6, -10.4, 205, 1), ('Banniere_B', -20.5, -7.5, 150, 1), ('Banniere_C', -18.5, 15.5, 20, 1.1), ('Banniere_A', 19.6, 13.0, 200, 1.05), ('Banniere_B', 8.5, 23.5, 170, 1), ('Banniere_B', 21.6, -3.5, 185, 1.1)): pose(V, m, x, z, ry, 0, s=s, r=.35); pose(V, 'Souche_B', x, z, h.uniform(0, 360), -.12, f='')
for i, (x, z) in enumerate(((-9.1, -15.0), (-11.9, -11.6), (12.1, -13.0), (15.0, -8.8), (14.6, 9.6), (7.4, 10.4), (-8.2, 13.8), (-19.5, 2.2), (20.7, 4.9), (-5.2, 20.6), (13.4, 19.8), (-15.0, -17.0), (17.4, -13.6))): fichee('Lance_'+'ABC'[i % 3], x, z, .25, 11)
pose(V, 'Lance_A', -5.6, -27.5, 40, 0, 7, -13, r=.25); pose(V, 'Lance_C', 6.3, -24.6, 0, 0, -9, 6, r=.25)                                                       # the first spear, alone
for x, z, m, ry, rx, rz, y in ((-10.9, -14.6, 'A', 155, -62, 8, .42), (13.0, -11.9, 'A', 215, -58, -10, .30), (8.0, 8.4, 'B', 170, -66, 14, .60), (-8.9, -.9, 'B', 60, -8, 5, -.10), (17.2, 1.6, 'A', 20, -5, 7, -.12), (-6.8, 17.2, 'A', 190, -48, 0, .35), (5.9, 21.6, 'B', 80, -10, 0, -.10)): pose(V, 'Bouclier_'+m, x, z, ry, y, rx, rz, f='o', r=.9 if y > 0 else None)
for x, z, m, ry, rx, rz, y in ((-7.4, -16.6, 'A', 30, 18, -24, -.30), (10.6, -15.3, 'B', 200, -20, 30, -.28), (16.0, 6.9, 'A', 120, 30, 10, -.34), (-10.6, 11.9, 'B', 300, 12, -30, -.32), (3.6, 24.6, 'A', 190, 24, 12, -.42)): pose(V, 'Casque_'+m, x, z, ry, y, rx, rz, f='o', r=.65)
def ligne(m, x, z, ry, n, s=1.): pose(V, m, x, z, ry, s=s); a = math.radians(ry); [obst(V, x+math.cos(a)*(i-(n-1)/2)*.9, z-math.sin(a)*(i-(n-1)/2)*.9, .75) for i in range(n)]
ligne('Pieux_A', -18.8, -13.2, 58, 3); ligne('Pieux_B', 19.4, -9.4, -48, 2); ligne('Pieux_A', 17.6, 16.8, 38, 3); ligne('Pieux_B', -20.8, 10.0, -70, 2); ligne('Pieux_A', -3.4, 24.6, 8, 3); ligne('Pieux_B', 9.4, 28.2, 24, 2, .9)
pose(V, 'Echelle_A', -17.4, 9.3, 70, .18, 84, 0, f='o', r=.8); pose(V, 'Echelle_B', 12.6, 7.7, 205, -.2, -38, 5, f='o'); pose(V, 'Echelle_B', -8.6, 22.8, 130, .1, 80, 10, f='o')
for m, x, z, ry, s, y in (('A', 13.6, 3.4, 40, 1., .1), ('B', 8.1, 6.9, 100, 1.1, .1), ('C', 13.7, 8.0, 200, 1., 0), ('D', 8.7, 3.0, 20, 1.2, 0), ('C', -18.9, 6.9, 70, 1.1, 0), ('B', -9.2, 7.2, 10, 1., 0), ('D', -8.3, 2.0, 80, 1.3, 0), ('A', -13.8, -15.2, 150, .9, -.1), ('C', -11.2, -15.9, 15, .8, -.1), ('B', 15.6, -12.0, 60, 1.1, 0), ('D', 11.2, -11.4, 0, 1.2, 0), ('A', 22.4, 1.0, 30, 1.3, 0), ('B', -22.6, -1.6, 90, 1.5, 0), ('C', -21.6, 13.4, 30, 1.3, 0), ('A', 21.4, 9.8, 310, 1.1, 0), ('B', 14.9, 21.9, 10, 1.5, 0), ('A', -10.0, 24.4, 70, 1., 0), ('D', -4.4, 22.2, 0, 1.3, 0), ('C', 20.6, -7.0, 120, 1.2, 0), ('D', -7.0, -21.6, 40, 1.4, 0), ('C', 8.8, -20.2, 75, 1., -.1), ('D', 4.9, 26.9, 10, 1.1, 0)):
    pose(V, 'Roc_'+m, x, z, ry, y, h.uniform(-9, 9), h.uniform(-9, 9), s, f='o', r={'A': .95, 'B': .7, 'C': 1.15, 'D': .4}[m]*s)
# ------------------------------------------------------------------ the kits that announce them
for k, m, r in (('Vaincus', 'Lance_B', .25), ('Vaincus', 'Lance_C', .25), ('Vaincus', 'Semis_Bouclier', .8), ('Vaincus', 'Semis_Casque', .6), ('Vaincus', 'Semis_Perche', .3), ('Vaincus', 'Semis_Pieux', .6), ('Allee', 'Semis_Main', .45), ('Allee', 'Semis_Tete', .55), ('Allee', 'Semis_Coin', .8), ('Allee', 'Semis_Fer', 0), ('Allee', 'Semis_Dalle_A', 0), ('Allee', 'Semis_Dalle_B', 0)): L.append('semis %s %s %.2f o' % (k, m, r))
open(os.path.dirname(os.path.abspath(__file__))+'/plan.txt', 'w').write('\n'.join(L)+'\n'); print(len(L), 'lignes', sum(l.startswith('pose Allee') for l in L), sum(l.startswith('pose Vaincus') for l in L))
