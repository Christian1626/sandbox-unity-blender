"""Anatomical landmarks and primary shapes, built in the same space as the turnaround."""
from math import cos, sin, pi, tau

from mathutils import Matrix, Vector as V

import forge as g
from forge import X, Y, Z, loft, oval, sweep, surface, band, strip

skin = ('Skin', '938F31')
shade = ('Skin', '786825')
light = ('Skin', 'C3AD41')
hair = ('Locks', '2C202C')
streak = ('Locks', '493343')
ink = ('Locks', '1B121C')
red = ('Silk', '9E2425')
fold = ('Silk', '671A20')
flash = ('Silk', 'DA4130')
paint = ('Enamel', '9D2724')
trousers = ('Silk', '403043')
hide = ('Leather', '563734')
dark = ('Leather', '301F24')
oak = ('Leather', '805038')
gold = ('Metal', 'E5A451')
rim = ('Metal', 'E3C1A6')
iron = ('Metal', '8D7780')
blade = ('Metal', 'C4B8CB')
ivory = ('Ivory', 'F4D69D')
wood = ('Enamel', '603229')
joint = {}
head_rot = Matrix.Rotation(.17, 3, 'Z') @ Matrix.Rotation(-.11, 3, 'X')


def H(x, y, z):
    return V((0, -6, 196)) + head_rot @ V((x, y, z))


def landmarks():
    spine = [('Pelvis', (0, 1, 107)), ('Lumbar', (0, 1, 133)), ('Chest', (0, 0, 158)),
             ('Neck', (0, 0, 181)), ('Skull', H(0, 0, 0)), ('Human180', (100, 0, 180))]
    for name, p in spine:
        g.guide(name, p)
    for s in (-1, 1):
        right = s < 0
        chain = dict(Shoulder=(38*s, 0, 166), Elbow=(58*s, -4 if right else 3, 137),
                     Wrist=(66*s, -19 if right else -9, 109),
                     Hand=(68*s, -25 if right else -13, 101),
                     Hip=(17*s, 0, 106), Knee=(36*s, -16 if right else 6, 55),
                     Ankle=(44*s, -18 if right else 12, 16))
        joint[s] = {k: V(p) for k, p in chain.items()}
        for key, p in chain.items():
            g.guide(key + ('_R' if right else '_L'), p, 3)


def anatomy():
    loft(body, 'Core', skin, [
        (0, 2, 103, 19, 14), (0, 2, 122, 21, 15), (0, 1, 132, 21, 15),
        (0, 0, 140, 25, 17), (0, 0, 153, 34, 20), (0, 1, 161, 38, 21),
        (0, 2, 169, 36, 17), (0, 2, 174, 26, 14), (0, 1, 179, 14, 12),
        (0, 0, 188, 11, 10), (0, -2, 195, 9, 8)], 24, .88, soft=True)
    for s in (-1, 1):
        j = joint[s]
        a, b, w = j['Shoulder'], j['Elbow'], j['Wrist']
        sweep(body, 'Trapezius', skin, [(4*s, 2, 182), (16*s, 4, 173),
              (31*s, 3, 168), a], [(5, 5), (11, 7), (12, 8), (8, 6)], 12, Y, soft=True)
        sweep(body, 'Sternomastoid', skin, [(9*s, -4, 191), (8*s, -9, 181),
              (5*s, -13, 174), (3*s, -15, 166)], [2, 3.3, 2.6, .8], 10, soft=True)
        loft(body, 'Pectoral', skin, [(s*15, -14, 151, 9, 4), (s*16, -15, 153, 14, 6),
             (s*16, -15, 159, 16, 8.4), (s*17, -12, 166, 16, 8),
             (s*21, -8, 171, 11, 5), (s*26, -6, 172, 5, 3)], 16, .83, soft=True)
        for i in range(2):
            oval(body, 'Oblique', skin, (s*7, -15.1 + i, 146 - i*9),
                 (7.5, 4.8, 6.6), 12, 6, soft=True)
        loft(body, 'Deltoid', skin, [(s*42, 0, 148, 6, 7), (s*42, -.5, 154, 10.6, 13),
             (s*39, 0, 164, 15, 16), (s*38, 1, 171, 14, 14.5),
             (s*37, 2, 177, 9, 10), (s*36, 2, 179, 4, 4)], 16, .94, soft=True)
        sweep(body, 'UpperArm', skin, [a, a.lerp(b, .32), a.lerp(b, .63), b, b.lerp(w, .22)],
              [11.4, 13, 12.2, 9, 9], 14, Y, soft=True)
        sweep(body, 'Biceps', skin, [a-Y*6, a.lerp(b, .39)-Y*7, a.lerp(b, .65)-Y*7,
              a.lerp(b, .85)-Y*6, b-Y*5], [(4,5), (7,9), (8,9.6), (6,7.8), (2.5,4)],
              12, Y, soft=True)
        sweep(body, 'Triceps', skin, [a+Y*4, a.lerp(b, .43)+Y*7, a.lerp(b, .68)+Y*7,
              b+Y*4], [6, 8.8, 7.7, 4.5], 12, Y, soft=True)
        sweep(body, 'Forearm', skin, [b+Z*4, b, b.lerp(w, .28), b.lerp(w, .8), w,
              j['Hand']], [6, 9, 10.5, 7.2, 6.4, 5.6], 14, Y, soft=True)
        sweep(armor, 'Bracer', dark, [b.lerp(w, .08), b.lerp(w, .24), b.lerp(w, .83),
              b.lerp(w, .96)], [11.5, 12, 8.4, 8.1], 14, Y)
        for f, r in [(.11, 13), (.89, 9.6)]:
            band(armor, 'VambraceRim', rim, b.lerp(w, f), w-b, r, 3.3)
        oval(body, 'Palm', skin, j['Hand'], (8.6, 7.4, 9.5), 12, 6, square=.74, soft=True)
        if s > 0:
            sweep(body,'Metacarpals',skin,[j['Hand']+Z*3,j['Hand']+X*2-Z*2,
                  j['Hand']+X*3-Z*6,j['Hand']+X*3-Z*8],[(5.3,5.74),(6.2,7.73),
                  (5.85,7.72),(4.36,6.93)],14,Y,soft=True)


def skull():
    rows = [(-13, -9, 6, 5.8), (-11.5, -8, 10, 9), (-9, -6.1, 12, 11.5),
            (-5, -5, 11.3, 11.5), (-2, -3, 11.2, 10.8), (1, -1, 11.5, 10.5),
            (4, -.3, 11, 11.6), (9, 0, 10.2, 10.4), (12, 1, 8, 8), (14, 3, 4, 5)]
    grid = []
    for z, cy, w, d in rows:
        grid.append([H(g.power(sin(a*pi/12), .76)*w, cy-g.power(cos(a*pi/12), .76)*d, z)
                     for a in range(24)])
    surface(head, 'Mandible', skin, grid, soft=True)
    for s in (-1,1):
        ear = [(9,-2,4), (14,-.5,4.6), (21,2,7.7), (17,1,.1), (13.5,.6,-4.4),
               (10,0,-5), (9,-1,-2)]
        base = [H(x*s,y,z) for x,y,z in ear]
        mid = H(13.5*s, .6, .6)
        surface(head, 'Pinna', skin, [[p.lerp(mid,.35) + 2*Y for p in base],
                base, [p.lerp(mid,.16)-Y*.95 for p in base], [p.lerp(mid,.9) for p in base]])
    sweep(head, 'Scalp', hair, [H(0,5,-5), H(0,4,1), H(0,2,6), H(0,1.8,10),
          H(0,2,13), H(0,3,17)], [(8,6), (11.5,8), (11.6,10.4), (10.7,11.2),
          (9,9), (5,5)], 18, soft=True)
    sweep(head, 'Goatee', hair, [H(0,-14,-10), H(0,-16,-13), H(0,-17,-17),
          H(0,-18,-21), H(0,-19,-24), H(0,-20,-29), H(1,-21,-32)],
          [(6,2), (6.8,3.6), (5,3.7), (2.3,2.2), (1.7,2), (2.5,1.5), (.2,.1)], 10)
    band(head, 'GoateeKnot', red, H(0,-19,-23), (0,-1,-4), 2.6, 2.8)
    sweep(head, 'Crest', hair, [(0,-3,210), (-1,-2,215), (-3,1,221), (-6,9,226),
          (-10,20,226), (-13,32,220), (-15,44,209), (-15,50,193), (-13,55,181), (-10,58,175)],
          [4,6,(10,7),(13,8.5),(13,8),(12,8),(11,7),(8,6),(5,4),.2], 14,curve=True)
    band(head, 'QueueWrap', red, (0,-3,212), (0,2,5), 6.2, 6)
    band(head, 'QueueClasp', gold, (-.5,-1.4,216), (0,2,5), 6.9, 3)
    for i in (-1, 1):
        strip(head, 'Streamer', red, [(0,-2,212), (i*9,3,207), (i*17,8,206),
              (i*26,14,211), (i*35,24,211-i*5), (i*41,34,209-i*7),
              (i*46,43,200-i*8)], [3,5,5,4,7,7,.4], depth=.45)


def leggings():
    loft(cloth, 'Hakama', trousers, [(0,0,77,22,14),(0,1,90,29,18),(0,1,111,23,17)],
         20, folds=.06)
    for s in (-1, 1):
        j = joint[s]
        x,y,z = j['Knee']
        a,b,h = j['Ankle']
        loft(cloth, 'Breeches', trousers, [
            (x,y,52,11,12), (x,y,57,16,16), (x-s*1,y,63,19,19),
            (x-s*5,y*.64,72,18,19), (x-s*12,y*.27,84,15,16),
            (x-s*15,y*.2,94,14,15), (17*s,1,110,15,16)], 24, .86, .077)
        loft(cloth, 'Gaiters', dark, [(a,b,9,8,9),(a,b,20,8.2,9),
             (a-3*s,b,36,10.7,11), (x,y,46,11.3,11.8),(x,y,56,10,11)], 14)
        loft(armor, 'Greave', iron, [(x+s,y,44,14.7,14.8),(x,y,49,14.2,14.7),
             (x,y,56,12.6,13.4)], 12, .83, bevel=.55)
        loft(armor, 'Outsole', dark, [(a+2*s,b-5,0,11.5,17.5),(a+2*s,b-5,2,12.2,18.8),
             (a+2*s,b-5,4.4,12,18.7)], 16, .74, bevel=.45)
        loft(armor, 'Boot', hide, [(a+2*s,b-5,3,11.5,18.3), (a+2*s,b-5,7,11.4,17.8),
             (a+s,b-3,11,10.5,14),(a,b,17,8.5,9.5)], 14,.82)
        band(armor,'Ankle', oak, (a,b,15), Z, (10.3,10.2), 4.6)


def mantle():
    # The fluted shell rolls over the shoulder from front to back.
    def P(t, a, lift=0):
        return V((23 + t*41, 1 - sin(a)*(21+3*t+lift),
                  171-19*t+cos(a)*(18+5*t+lift)+1.3*cos(2*pi*t)))
    for k in range(2):
        grid = [[P(t,a*pi/16) + V((3,-.2,-9*k)) for a in range(-9,10)]
                for t in (.02,.34,.72,.92)]
        surface(armor,'Lames', dark if k else hide, grid, loop=False, depth=2.5, bevel=.35)
    surface(armor, 'Pauldron', paint,
            [[P(t, a*pi/16, 3) for a in range(-8,9)] for t in (0,.14,.4,.7,.9,1)],
            loop=False, depth=2.6, bevel=.55)
    for t in (0,1):
        surface(armor,'Arch',rim,[[P(v,a*pi/16, h) for a in range(-9,10)]
                for v,h in [(t-.05,1),(t-.05,6),(t+.05,6),(t+.05,1)]],
                loop=False, depth=1.1, bevel=.36)
    for s in (-1,1):
        surface(armor,'SculptedRim', iron, [[P(k/8,s*(pi/2+.16*sin(pi*k/8)),4) +
                V((0,0,j+3.3*sin(pi*k/4))) for k in range(9)] for j in (-3,3)],
                loop=False, depth=2.6, bevel=.5)
    if g.STAGE >= 2:
        import details
        details.mantle(P)


def costume():
    loft(armor,'Fauld', dark, [(0,0,120,23,18.5),(0,0,126,24,18.8),
         (0,0,135,26.5,19.4)], 20,.85)
    for s in (-1,1):
        for tier in range(3):
            grid = []
            for t in (0,.35,.85,1):
                r = tier+t
                row = []
                for i in range(15):
                    a = .32 + 2.5*i/14
                    rx, ry = 26+r*10-tier*2.7, 21+r*6-tier*1.8
                    row.append((s*rx*sin(a),-ry*cos(a)+s*r*2,119-14*r-4*cos(a)+3*sin(a)))
                grid.append(row)
            surface(armor,'Lamellar',hide if tier == 2 else ('Leather','624649'),grid,
                    loop=False,depth=2,bevel=.46)
            if g.STAGE >= 2:
                import details
                details.tasset(grid,s,tier)
    loft(cloth,'Sash',red,[(0,0,113,24.8,20),(0,0,118,26,20.8),
         (0,0,123,25.8,20.6),(0,0,127,24.9,20)], 24,.87,.017)
    oval(cloth,'Knot',red,(2,-22,120),(8,5.8,6.5),12,6)
    for side in (-1,1):
        grid = []
        for i in range(11):
            t = i/10
            row = []
            for k in range(17):
                u = k/8-1
                z = 117 - 62*t + (0 if i < 10 else 3*sin(k*2)-5*(k in (1,6,7,12,16))+4*cos(k*.49))
                row.append((u*(9+7*t) + 4*t,side*(21+16*min(1,t*1.8)+2.3*sin(8*u+t)+t*3),z))
            grid.append(row)
        surface(cloth,'TornStandard',red,grid,loop=False,depth=.72)
    strip(armor, 'Baldric', dark, [(25,0,177),(26,-13,171),(21,-22,162),
          (13,-24,154),(3,-21,145),(-9,-19,134),(-17,-14,126)], 14,
          V((.69,0,-.73)),depth=2.7,bevel=.45)
    for s in (-1,1):
        rows = []
        for x,z,inside,outside in [(28,174,2,5),(27,171,14,15),(21,165,18,18.5),
                                    (13,156,21.9,18.7),(0,147,19.9,18.3),
                                    (-9,139,16.9,16.7),(-14,134,13.6,15.6),(-19,125,9.6,14)]:
            w = 4.5 if s < 0 else 7
            offset = 1.85 if s > 0 and z == 147 else 0
            rows.append([(s*(x-.68*w),inside+offset,z+.73*w),
                         (s*x,(inside+outside)/2+offset+.47,z),
                         (s*(x+.68*w),outside+offset,z-.73*w)])
        surface(armor,'Harness',hide,rows,loop=False,depth=2.1,bevel=.34)
        if g.STAGE >= 2:
            for i in (0,2):
                strip(armor,'HarnessEdge',[oak,gold][int(i==2 and s>0)],
                      [V(p[i])+Y*.99 for p in rows],1.05,V((s*.68,0,-.73)),depth=.78)
    chain = [(-22,4,177),(-23,-5,176),(-24,-13,172),(-23,-20,166),
             (-19,-25,159),(-12,-27,153),(-4,-27,149),(5,-27,148),
             (13,-27,152),(19,-26,159),(22,-24,167),(21,-19,175),
             (18,-12,181),(14,-4,184),(11,5,184),(6,12,181),(-2,14,180),
             (-10,13,179),(-17,10,178)]
    for k,p in enumerate(chain):
        oval(armor,'PrayerBead',wood,p,4.55 if k%4 else 4.95,18,10,soft=True)
        q = V(chain[k-1])
        band(armor,'BeadSpacer',gold,(q+V(p))/2,V(p)-q,1.75,2.7,10,.17)


def sword():
    hand = joint[-1]['Hand']
    d = V((.13,-.66,-1)).normalized()
    start = hand + d*13
    normal = d.cross(V((1,-.36,.15))).normalized()
    edge = normal.cross(d).normalized()
    band(weapon,'Hilt',fold, hand-d*3, d, 2.8,31)
    band(weapon,'Pommel',gold, hand-d*19, d, 4.2,4,8)
    band(weapon,'Guard',gold, start-d*1.4, d, 9.3,3.2,10)
    band(weapon,'Habaki',gold, start+d*1.2, d, 5,4,8)
    def center(t):
        return start + d*(121*t) + edge*(38*t*t*t + 9*t*t)
    def section(t, u, v):
        w = (9.5+4.6*sin(pi*t*.82)) * (max(.004,1-t**7)**.8)
        axis = normal.cross(center(t+.001)-center(t-.001)).normalized()
        return center(t) + axis*(w*u) + normal*v*(1-t**7)
    rows = [[section(k/32,u,v) for u,v in ((.5,-.65),(.5,.65),(-.12,.85),(-.5,.05),
             (-.5,-.05),(-.12,-.85))] for k in range(33)]
    surface(weapon,'Dao',blade,rows,shades=[.58+.44*sin(pi*k/32)**2 for k in range(33) for _ in range(6)])
    if g.STAGE >= 2:
        import details
        details.dao(hand,d,start,edge,normal,section)
    print('SWORD', tuple(center(1)))


def make(stage):
    global body, head, armor, cloth, weapon
    body = g.group('Anatomy',g.ROOT)
    head = g.group('Portrait',g.ROOT)
    armor = g.group('Armour',g.ROOT)
    cloth = g.group('Dress',g.ROOT)
    weapon = g.group('Dao',g.ROOT)
    landmarks()
    anatomy()
    skull()
    leggings()
    mantle()
    costume()
    sword()
    if stage >= 2:
        import details
        details.finish()
