"""Where everything stands in the two places: writes plan.txt, read by the Unity menu (Editor/Acte1_Pierre.cs) and by voir_lieu.py. Plain python3.
Frame of a place in Unity: x right, z towards the way out, metres, degrees. Rotation: Unity's, y then x then z.
  pose <place> <mesh> x y z  rx ry rz  sx sy sz  <flags>      flags: o casts a shadow, h may stand between the camera and the orc, - none
  obst <place> x z radius            what stops the feet: added by obstacles.py, from the meshes
  vide <place> x z                   edge of the void on the left of the bridge, then on its right, each one a closed line that starts far away: the floor has a hole there, see pont.py and Acte1.cs
  semis <kit> <mesh> radius <flags>"""
import math, os, random
L = []; h = random.Random(8)
def pose(lieu, m, x, z, ry=0, y=0, rx=0, rz=0, s=1., mir=False, f='oh'):
    L.append('pose %s %s %.3f %.3f %.3f %.2f %.2f %.2f %.3f %.3f %.3f %s' % (lieu, m, x, y, z, rx, ry, rz, -s if mir else s, s, s, f or '-'))
# ------------------------------------------------------------------ the avenue. He walks along z on a bridge; the guards stand out of it, on bastions, so that between two of them the deck just stops and the void is seen. Every guard faces him as he comes, turned a little towards the way; the hand that holds the halberd is on the side of the way
A = 'Allee'; E = 3.65; HAUT = 1.98; PIED = .19                                                       # top of a pedestal; the slab under the feet
def garde(q, c, z, x=10.9, sans='', y=0., rx=0., rz=0., ry=None, socle='A', hampe=True, yaw_s=0, lean=38, droite=False):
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
# broken stumps first, on the cliff, half lost in the ash; then one every 11.6 m, on his right, on his left, each on a bastion of its own: on either side 19 m of bare edge are left between two of them. In pairs they hid the void from the middle of the way; the last pair on the other cliff, a few steps from the pillars of the forecourt
garde('C', 1, -31., 10.3, 'H', y=-.95, rx=-4, rz=5); pose(A, 'Socle_C', -10.4, -31.2, 12, -.18, 3, -4)
pose(A, 'Garde_C_Haut', -12.8, -33.6, 168, .15, 78, 12, f='o'); pose(A, 'Garde_C_Tete', -6.7, -25.0, 60, -4.95, 12, 25, f='o'); gravats(-8.2, -29.6, 9, 2.4); gravats(8.4, -29.4, 5, 2.2)
garde('A', -1, -15.7); gravats(-7.6, -12.6, 5, 1.2); gravats(7.4, -17.2, 4, 1.2)
garde('C', 1, -4.1); gravats(7.4, -8., 5, 1.2)
garde('B', -1, 7.5, socle='B'); gravats(-7.2, 11.6, 6, 1.3)
garde('A', 1, 19.1); pose(A, 'Hallebarde_Fer', -5.6, 21.6, 25, .12, 86, 4, f='o'); gravats(3.2, 23.4, 4, .9)
garde('A', 1, 33.8, 10.3); garde('C', -1, 33.8, 10.3); gravats(8.2, 31.8, 4, 1.4)
# ------------------------------------------------------------------ the field. He comes in at z -23; the sword on his right, the ram on his left, the middle is his
# ------------------------------------------------------------------ the void on both sides. The bridge goes from cliff to cliff, then the forecourt stands on its own spur, and the wall of the castle on the edge
TABLIER, DEBUT, BOUT, EPERON, MUR = 8.6, -27.3, 30.7, 15.4, 74.4                                     # half width of the deck; where it leaves one cliff and reaches the other; half width of the spur; where the ledge at the foot of the wall ends
PILES, BASTIONS, AILE, COIN, NEZ = (-15.7, -4.1, 7.5, 19.1), {-1: (-15.7, 7.5), 1: (-4.1, 19.1)}, 2.25, 12.3, 13.3                               # the piers; those that carry a guard, on his left and on his right: half their length along the bridge, where their corners are cut, how far out they go
ENTAILLES = {-1: ((-21.6, 1.4, .7), (-9.9, 3.3, 3.8), (.4, 1.6, 1.), (14.6, 1.7, 1.2), (24.4, 1.5, .9)), 1: ((-20.8, 1.7, 1.1), (-9.2, 1.3, .7), (2.6, 1.6, 1.1), (13.3, 3.3, 3.8), (25.4, 1.6, 1.2))}      # bites in the edge of the deck, between two bastions: z, half length, depth. The two deep ones took the vault with them: see Pont_Arc_Casse
def vide(c):
    k = random.Random(31+c); ligne = lambda a, b, pas: [a+(b-a)*i/max(1, round(abs(b-a)/pas)) for i in range(max(1, round(abs(b-a)/pas)))]; B = [k.uniform(-1, 1) for _ in range(64)]
    def br(x, e): x = x/e+20; i = math.floor(x); f = x-i; f = f*f*(3-2*f); return B[i % 64]*(1-f)+B[(i+1) % 64]*f
    P = [(300, DEBUT-6), (120, DEBUT-5)]+[(x, DEBUT-min(1, (x-TABLIER)/9)*2.2+(1.5*br(x, 7)+.8*br(x+99, 2.6)+.35*br(x, .9))*min(1, (x-TABLIER)/3)) for x in ligne(70, TABLIER+.4, .9)]
    a = DEBUT
    for s in BASTIONS[c]+(None,):
        P += [(TABLIER-max([0]+[d*max(0, 1-abs((z-m)/l)**2.2)*(1+.35*br(z, .8)) for m, l, d in ENTAILLES[c]]), z) for z in ligne(a, BOUT if s is None else s-AILE, .45)]
        if s is not None: P += [(COIN, s-AILE), (NEZ, s-AILE/2), (NEZ, s+AILE/2), (COIN, s+AILE)]; a = s+AILE
    P += [(x, BOUT+(x-TABLIER)*.25) for x in ligne(TABLIER+.4, EPERON, .9)]+[(EPERON+.9*br(z, 6)+.5*br(z+50, 2.1)+.25*br(z, .8), z) for z in ligne(BOUT+2.2, MUR-1.6, .9)]+[(x, MUR-1.6*max(0, 1-(x-EPERON)/3)+.8*br(x, 5)+.4*br(x+33, 1.7)) for x in ligne(EPERON+.4, 62, .9)]+[(63, 125), (300, 125)]
    return [(c*x, z) for x, z in P]
VIDE = {c: vide(c) for c in (-1, 1)}
def dehors(x, z, m=.7):
    for Q in VIDE.values():
        d = False
        for (a, b), (e, f) in zip(Q, Q[1:]+Q[:1]):
            t = max(0, min(1, ((x-a)*(e-a)+(z-b)*(f-b))/((e-a)**2+(f-b)**2 or 1)))
            if math.hypot(x-a-t*(e-a), z-b-t*(f-b)) < m: return True
            if (b > z) != (f > z) and x < (e-a)*(z-b)/(f-b)+a: d = not d
        if d: return True
L = [l for l in L if not (l.startswith(f'pose {A} Gravat') and dehors(float(l.split()[3]), float(l.split()[5])))]      # what lay there fell too
for c in (-1, 1): L += ['vide %s %.3f %.3f' % (A, *q) for q in VIDE[c]]
for m in ['Pont_Coeur']+[f'Pont_Roche_{q}{i}' for q in 'GD' for i in range(6)]: pose(A, m, 0, 0, f='')
for q in 'GD':
    c = 1 if q == 'D' else -1; [pose(A, f'Pont_Rive_{q}{i}', 0, 0, f='o') for i in (0, 1)]; [pose(A, 'Pont_Pile' if z in BASTIONS[c] else 'Pont_Bec', c*TABLIER, z, 90*c, f='') for z in PILES]; [pose(A, 'Pont_Arc'+('_Casse' if any(d > 2 and abs(z-z0) < 1 for z0, _, d in ENTAILLES[c]) else ''), c*TABLIER, z, 90*c, f='') for z in (-21.5, -9.9, 1.7, 13.3, 24.9)]
h = random.Random(40)
for c in (-1, 1):                                                                                    # broken rock along the rim of the cliffs
    for (x, z), (x1, z1) in zip(VIDE[c], VIDE[c][1:]):
        if abs(x) > 45 or (DEBUT-.5 < z < BOUT+.5 and abs(x) < TABLIER+.3) or h.random() > .34: continue
        d = math.hypot(x1-x, z1-z) or 1; t = h.uniform(.35, 1.3); n = (-(z1-z)/d*t*c, (x1-x)/d*t*c); m = h.choice('EEAAB'); s = h.uniform(.6, 1.5); pose(A, 'Gravat_'+m, x+n[0], z+n[1], h.uniform(0, 360), h.uniform(-.12, .05), h.uniform(-20, 20), h.uniform(-20, 20), s, f='o')
# out in the void, lower than the deck and 30 to 60 m away: from the camera of the game the edge hides everything steeper than 17 degrees
for m, x, z, ry, s, y in (('B', -33, 3, 75, .8, -2.5), ('A', -47, -9, 160, 1.1, -7), ('C', -31, 42, 20, .8, -13), ('A', -58, 32, 250, 1.3, -5), ('B', 47, 26, 300, .8, -7), ('C', 45, -7, 130, 1., -8), ('A', 31, 44, 40, .8, -14), ('B', 60, 33, 200, 1.4, -2)): pose(A, 'Pont_Aiguille_'+m, x, z, ry, y, s=s, f='')
for x, z, ry, y, s in ((-50, 14, 8, -6, 1.15), (43, 60, 80, -7.5, 1.05), (51, 12, -10, -7, 1.15), (-44, 62, 102, -7.5, 1.05)): pose(A, 'Pont_Vieux', x, z, ry, y, s=s, f='')      # what is left of older bridges
V = 'Vaincus'; h = random.Random(8); [h.getrandbits(32) for _ in range(1023)]                        # the field keeps the dice it had after the first avenue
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
