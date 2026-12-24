"""Spell clip, the salvo: three flat cuts while he walks into the horde. Right to left, back again, then a long coil and a lunge: the last one carries the giant crescent.
Reads the VFX file, writes travail/salve.blend. Test: -- pose key1,key2 folder  draws key poses only."""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locomotion as L, pose, actions, curves, follow, tryndamere as T
from pose import *
from actions import body, clav, sword, left, wind, face, ft, begin, guard, FL, FR
R = '/Users/christian/Documents/repo/blender/'; NOM = 'AN_Orc_Salve'; FIN = -1.30     # how far he has walked at the end, -Y is forward
def tenir(c=(.0, 0, 0)): left(np.array(c)+A(.30, -.50, 1.20), (.8, .3, -.6), c=55)     # only a first guess: deux_mains puts this hand on the grip
def viser(z=1.44): left((.02, -.95, z), (.7, .1, -.7), c=16)                                 # the free hand points at the horde while the sabre is held back
def lame(az, el, sens, ro=0):
    """Blade heading in degrees (0 in front, + to his left), height, side the edge leads to (+1 his left), roll of the edge."""
    a, e = math.radians(az), math.radians(el); b = A(math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)); return b, axang(b, ro)@(unit(np.cross(A(0, 0, 1), b))*sens)
def arme1():
    begin(0, -.04); body((-.05, .08, -.22), rx=10, rz=-46, sp=(14, -4, -22), head=(-12, 0, 62)); clav(l=(0, 0, -8), r=(0, -6, -8))
    ft('L', FL[0], FL[1]-.04, FL[2], pitch=6, z=.03); ft('R', *FR); sword((-.56, .40, 1.06), (-.22, .97, .06), (-.97, -.22, 0), (-.8, .5, -.2), 'arme1 '); viser()
def coupe1():
    begin(0, -.30); body((.02, -.06, -.25), rx=13, rz=0, sp=(12, 2, 4), head=(-14, 0, -4)); clav(r=(0, 0, 10)); face(8)
    ft('L', FL[0], FL[1]-.36, FL[2]); ft('R', FR[0], FR[1], FR[2]+6, pitch=-20); sword((-.22, -.62, 1.14), (-.36, -.93, .0), (.93, -.36, 0), (-.7, .2, -.7), 'coupe1 '); tenir(); wind(-.14, .16, 0)
def fin1():
    begin(0, -.36); body((.05, -.04, -.20), rx=6, rz=26, sp=(4, -2, 22), head=(-6, 2, -40)); clav(r=(0, -8, 14)); face(4)
    ft('L', FL[0], FL[1]-.36, FL[2]+4); ft('R', FR[0], FR[1]-.06, FR[2]+24, pitch=-34); sword((.34, -.52, 1.26), (.90, .06, .30), (-.06, .97, 0), (-.4, -.4, -.9), 'fin1 '); tenir(); wind(-.20, .06, 0)
def arme2():
    begin(0, -.46); body((.05, -.02, -.22), rx=10, rz=34, sp=(10, -2, 24), head=(-10, 0, -50)); clav(r=(0, -10, 16))
    ft('L', FL[0], FL[1]-.36, FL[2]+8); ft('R', -.20, -.02, -20, pitch=-26, z=.07); sword((.02, -.72, 1.10), *lame(100, -4, -1, 30), (-.8, 0, -.5), 'arme2 '); tenir(); wind(-.06, .10, 0)
def coupe2():
    begin(0, -.72); body((-.02, -.06, -.25), rx=13, rz=6, sp=(12, 0, 0), head=(-14, 0, -4)); clav(r=(0, -4, 8)); face(10)
    ft('L', FL[0], FL[1]-.36, FL[2]+14, pitch=-22); ft('R', -.22, -.74, -14); sword((-.42, -.80, 1.10), *lame(25, 12, -1, 48), (-.6, -.3, -.7), 'coupe2 '); tenir(); wind(.18, .18, 0)
def fin2():
    begin(0, -.80); body((-.06, -.02, -.20), rx=6, rz=-26, sp=(4, 2, -22), head=(-6, -2, 42)); clav(r=(0, -4, -6)); face(5)
    ft('L', FL[0], FL[1]-.38, FL[2]+10, pitch=-26); ft('R', -.22, -.74, -26); sword((-.88, -.30, 1.42), *lame(-22, 22, -1, 40), (-.5, -.5, -.7), 'fin2 '); left((.62, .02, 1.14), (.7, .6, -.3), c=50); wind(.22, .04, 0)
def arme3(k=0.):
    """k: 0 when he gets there, 1 at the bottom of the coil."""
    begin(0, -.84+.05*k); body((-.07, .10+.05*k, -.30-.10*k), rx=16+4*k, rz=-50-14*k, sp=(18+4*k, -4, -22-8*k), head=(-18, 0, 64+14*k)); clav(l=(0, 0, -8), r=(0, -8, -10)); face(4+10*k)
    ft('L', FL[0]+.02, -1.06, FL[2]+4, pitch=-10*k); ft('R', -.26, -.62, -56); sword((-.52, .46-.02*k, .94-.10*k), (-.10-.10*k, .95, -.26-.06*k), (-.99, -.12, 0), (-.8, .5, .1), 'arme3 ', 20); viser(1.40-.06*k); wind(0, .04, 0)
def coupe3():
    begin(0, -1.26); body((.02, -.10, -.40), rx=20, rz=4, sp=(18, 2, 8), head=(-22, 0, -8)); clav(r=(0, 0, 14)); face(24)
    ft('L', FL[0]+.03, -1.78, FL[2]); ft('R', -.28, -.66, -48, pitch=-30); sword((-.20, -.72, 1.06), (-.40, -.92, .02), (.92, -.40, 0), (-.7, .2, -.7), 'coupe3 '); tenir(); wind(-.34, .34, 0)
def fin3():
    begin(0, -1.38); body((.07, -.08, -.36), rx=12, rz=38, sp=(10, -2, 30), head=(-12, 2, -56)); clav(r=(0, -10, 16)); face(20)
    ft('L', FL[0]+.03, -1.78, FL[2]+4); ft('R', -.28, -.72, -30, pitch=-42); sword((.46, -.44, 1.20), (.90, .34, .22), (-.34, .92, 0), (-.4, -.5, -.9), 'fin3 '); tenir(); wind(-.36, .10, 0)
def suite3():
    begin(0, -1.40); body((.07, -.05, -.32), rx=9, rz=44, sp=(7, -2, 34), head=(-8, 2, -62)); clav(r=(0, -12, 16)); face(8)
    ft('L', FL[0]+.03, -1.78, FL[2]+6); ft('R', -.28, -.74, -26, pitch=-42); sword((.50, -.30, 1.22), (.72, .64, .24), (-.64, .74, 0), (-.3, -.6, -.8), 'suite3 '); tenir(); wind(-.10, .02, 0)
def cote(f, w, hu): return lambda: (pose.PREV.update(R=(w, hu)), f())
CLES = dict(garde=guard, arme1=arme1, coupe1=coupe1, fin1=fin1, arme2=cote(arme2, -56, 45), coupe2=coupe2, fin2=fin2, arme3=cote(arme3, 74, 59), fond3=lambda: arme3(1.), coupe3=coupe3, fin3=fin3, suite3=suite3, fin=lambda: guard(FIN))
DUREE = 68; TEMPS = ((0, 'garde'), (4, 'arme1'), (7, 'coupe1'), (10, 'fin1'), (15, 'arme2'), (19, 'coupe2'), (22, 'fin2'), (29, 'arme3'), (36, 'fond3'), (40, 'coupe3'), (43, 'fin3'), (51, 'suite3'), (68, 'fin'))
PRISES = ((7, 12), (15, 19.5), (40, 54))
def deux_mains():
    src = open(R+'orc_blademaster_opus_vfx/scripts/deux_mains.py').read(); a = 'F = np.arange(0, 65+PAS/2, PAS)'; assert a in src
    g = {'__name__': 'deux_mains_salve'}; exec(compile(src.replace(a, f'F = np.arange(0, {DUREE}+PAS/2, PAS)'), 'deux_mains', 'exec'), g); g['SRC'], g['DST'], g['PRISES'] = NOM, NOM+'_2M', PRISES; g['construire']()
def faire():
    import boards, json
    actions.ACT[NOM] = actions.ACT[NOM+'_2M'] = (DUREE, [(f, n, CLES[n]) for f, n in TEMPS])
    for l in curves.make(NOM): print('CLE', l)
    deux_mains(); boards.use(NOM+'_2M'); X = T.points(); bas = []
    for f in range(DUREE+1): boards.frame(f); bas.append(1000*T.bas(delta('R_hand'), X))
    print('SALVE bas de lame mm', ' '.join('%.0f' % x for x in bas)); av = [-float(r[1]) for r in curves.roots(NOM)]; json.dump(dict(avance=av), open(R+'orc_blademaster_opus_unity/travail/salve.json', 'w')); print('AVANCE', ' '.join('%.2f' % x for x in av))
    bpy.data.libraries.write(R+'orc_blademaster_opus_unity/travail/salve.blend', {bpy.data.actions[NOM+'_2M']}, fake_user=True)
def cacher():
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
    for o in list(bpy.data.objects):                                         # the stage of the video would hide him; nothing is saved
        if o.type in ('MESH', 'CURVE') and (o.name.startswith('FX') or not any(m.type == 'ARMATURE' and m.object == ob() for m in o.modifiers)): bpy.data.objects.remove(o)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for t in ob().animation_data.nla_tracks: t.mute = True
    ob().animation_data.action = None; T.forger(); pose.reset(); follow.calibrate(); curves.room()
    from shoot import shot
    if a and a[0] == 'pose':
        cacher(); actions.TURN[0] = 0; pose.PREV['R'] = (80, 50)
        for n in (CLES if a[1] == 'tout' else a[1].split(',')):
            LOG.clear(); CLES[n](); actions.finish(); upd(); y = pose.REC['root'][1]; m = actions.measure(); print('LOG', n, dict(LOG).get(next(k for k in LOG if k.endswith('R'))), 'lame/corps', m)
            for az, el, v in ((180, 16, 'dos'), (0, 10, 'face')): shot(f'{a[2]}/{n}_{v}.png', az, (0, y-.1, 1.15), 4.8, (720, 560), el=el)
    else:
        faire()
        if a and a[0] == 'film':
            import boards; cacher(); boards.use(NOM+'_2M')
            F = [int(x) for x in a[2].split(',')] if ',' in a[2] else range(0, DUREE+1, int(a[2])); h, V = (2.7, ((25, 8, 'face'), (-60, 8, 'droite'))) if len(a) > 3 else (4.8, ((180, 16, 'dos'), (-90, 6, 'cote')))
            for f in F:
                boards.frame(f); y = float(ob().pose.bones['root'].matrix.translation.y)
                for az, el, v in V: shot(f'{a[1]}/f{f:02d}_{v}.png', az, (0, y-.1, 1.25), h, (720, 560), el=el)
