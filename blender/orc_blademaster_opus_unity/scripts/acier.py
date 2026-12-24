"""Spell clip, the giant steel: the sword goes behind him to the right, its weight pulls him down while it grows, then it passes over his head and comes down in front, edge first.
Reads the VFX file, writes travail/acier.blend. Test: -- pose key1,key2 folder [prefix] draws key poses with the giant blade; -- film folder step draws the clip."""
import bpy, sys, os, math, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import salve as Z, locomotion as L, pose, actions, curves, follow, tryndamere as T
from pose import *
from actions import body, clav, sword, left, wind, face, ft, begin, guard, FL, FR
R = '/Users/christian/Documents/repo/blender/'; NOM = 'AN_Orc_Acier'; FIN = -.95
def dirs(az, el, ro=0.):
    """Blade heading in degrees (0 in front, + to his left, 180 behind), height, roll. Roll 0: the edge looks down when the blade lies flat; 90: to his right when it points behind."""
    a, e = math.radians(az), math.radians(el); b = A(math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)); h = A(math.sin(a), -math.cos(a), 0); bas = unit(A(0, 0, -1)*math.cos(e)+h*math.sin(e)); return b, axang(b, ro)@bas
def main_gauche(c=(0, 0, 0)): left(np.array(c)+A(.30, -.40, 1.05), (.8, .3, -.6), c=55)       # a first guess: deux_mains puts this hand on the grip
def arme():
    begin(0, .02); body((-.05, .08, -.24), rx=10, rz=-44, sp=(14, -4, -20), head=(-12, 0, 58)); clav(l=(0, 0, -8), r=(0, -6, -8))
    ft('L', FL[0]+.07, FL[1]-.16, FL[2]); ft('R', FR[0]-.10, FR[1]+.12, FR[2]); sword((-.52, .26, .98), *dirs(-138, -5), (-.8, .5, -.2), 'arme '); main_gauche()
def charge(k=0.):
    """k: 0 light, 1 crushed by the weight."""
    begin(0, .03+.03*k); body((-.06-.03*k, .08+.03*k, -.30-.22*k), rx=12+10*k, rz=-46-8*k, sp=(16+16*k, -4-6*k, -20-6*k), head=(-15-14*k, 0, 60+10*k)); clav(l=(0, 0, -8), r=(0, -6-4*k, -8-2*k)); face(4+12*k)
    ft('L', FL[0]+.07, FL[1]-.16, FL[2]+2, knee=8*k); ft('R', FR[0]-.10, FR[1]+.12, FR[2]-2, knee=8*k); sword((-.50, .24-.02*k, .88-.22*k), *dirs(-138, -5), (-.8, .5, .0), 'charge ', 20); main_gauche(); wind(0, .04, 0)
def tire():
    """The legs push, the hips come round first, the blade has just left the floor."""
    begin(0, -.10); body((-.02, .0, -.26), rx=6, rz=-22, sp=(6, -4, -22), head=(-10, 0, 40)); clav(l=(0, 0, -6), r=(0, 0, -8)); face(18)
    ft('L', FL[0]+.04, -.62, FL[2], z=.10, pitch=10); ft('R', FR[0]-.10, FR[1]+.12, FR[2]+6, pitch=-16); sword((-.52, .10, 1.36), *dirs(-146, 24, 40), (-.9, .4, .1), 'tire ', 20); main_gauche((0, .1, .4)); wind(0, .06, 0)
def haut():
    begin(0, -.42); body((0, -.02, -.10), rx=-6, rz=-10, sp=(-14, 0, -8), head=(4, 0, 16)); clav(l=(0, -12, 0), r=(0, 16, 0)); face(24)
    ft('L', FL[0]+.04, -1.04, FL[2], z=.12, pitch=14); ft('R', FR[0]-.02, FR[1]-.10, FR[2]+22, pitch=-34); sword((-.20, -.04, 2.08), *dirs(-165, 76, 100), (-.9, -.2, .1), 'haut ', 10); left((.10, -.20, 2.0), (.9, -.1, .1), c=55); wind(0, .10, -.10)
def chute():
    begin(0, -.72); body((0, -.06, -.18), rx=12, rz=-2, sp=(12, 0, 0), head=(-14, 0, 2)); clav(l=(0, -6, 0), r=(0, 12, 2)); face(28)
    ft('L', FL[0]+.04, -1.22, FL[2], z=.02, pitch=8); ft('R', FR[0], FR[1]-.26, FR[2]+34, pitch=-40); sword((-.18, -.72, 1.72), *dirs(0, 42), (-.8, -.3, -.3), 'chute ', 12); left((.10, -.62, 1.7), (.9, 0, -.2), c=55); wind(0, .12, .30)
def choc():
    begin(0, -.92); body((0, .02, -.48), rx=15, rz=2, sp=(46, 0, 4), head=(-42, 0, -4)); clav(r=(0, -2, 8)); face(20)
    ft('L', FL[0]+.04, -1.24, FL[2], knee=8); ft('R', FR[0], FR[1]-.34, FR[2]+38, pitch=-48); sword((-.12, -.80, .70), *dirs(0, -3), (-.7, .3, -.6), 'choc ', 0); main_gauche((-.1, -.2, -.3)); wind(0, .02, .34)
def tenu():
    begin(0, -.93); body((0, .02, -.51), rx=16, rz=2, sp=(49, 0, 4), head=(-46, 0, -4)); clav(r=(0, -2, 8)); face(6)
    ft('L', FL[0]+.04, -1.24, FL[2], knee=8); ft('R', FR[0], FR[1]-.34, FR[2]+38, pitch=-50); sword((-.12, -.79, .67), *dirs(0, -3.6), (-.7, .3, -.6), 'tenu ', 0); main_gauche((-.1, -.2, -.3))
def arrache():
    begin(0, -.94); body((-.02, .06, -.28), rx=10, rz=-14, sp=(16, 0, -6), head=(-18, 0, 18)); clav(r=(0, -4, 0))
    ft('L', FL[0]+.03, -1.26, FL[2]); ft('R', FR[0], FR[1]-.62, FR[2]+14, pitch=-14, z=.05); sword((-.44, -.42, .94), *dirs(-40, -14), (-.8, .4, -.4), 'arrache '); left((.44, -.30, 1.16), (.8, .4, -.4), c=45)
CLES = dict(garde=guard, arme=arme, charge=charge, fond=lambda: charge(1.), tire=tire, haut=haut, chute=chute, choc=choc, tenu=tenu, arrache=arrache, fin=lambda: guard(FIN))
DUREE = 100; TEMPS = ((0, 'garde'), (6, 'arme'), (10, 'charge'), (50, 'fond'), (56, 'tire'), (61, 'haut'), (65, 'chute'), (68, 'choc'), (78, 'tenu'), (87, 'arrache'), (100, 'fin')); PRISES = ((6, 80),)
CHOC = 68
def deux_mains():
    src = open(R+'orc_blademaster_opus_vfx/scripts/deux_mains.py').read(); a = 'F = np.arange(0, 65+PAS/2, PAS)'; assert a in src
    g = {'__name__': 'deux_mains_acier'}; exec(compile(src.replace(a, f'F = np.arange(0, {DUREE}+PAS/2, PAS)'), 'deux_mains', 'exec'), g); g['SRC'], g['DST'], g['PRISES'] = NOM, NOM+'_2M', PRISES; g['construire']()
def axes():
    """Blade and edge directions, armature axes, for the pose on screen."""
    D = delta('R_hand')[:3, :3]; return D@B0, D@E0
def controle():
    """The edge must lead: angle between the way the blade moves at 6 m from the guard and the way the edge looks."""
    import boards; boards.use(NOM+'_2M'); sc = bpy.context.scene; W = (delta('R_hand')@np.r_[G0, 1])[:3]; P = []
    def lire(f): sc.frame_set(int(f), subframe=f % 1); upd(); b, e = axes(); g = (delta('R_hand')@np.r_[G0, 1])[:3]; return g+6*b, b, e
    print('TRANCHANT image: hauteur de lame, cap, angle entre tranchant et mouvement')
    for f in np.arange(50, 70.1, 1.):
        p0, _, _ = lire(max(f-.5, 0)); p1, b, e = lire(f); v = p1-p0; n = np.linalg.norm(v); v = v-(v@b)*b; a = math.degrees(math.acos(np.clip(unit(v)@e, -1, 1))) if n > .02 else -1; print('  %3d  %4.0f  %5.0f  %4.0f deg, %.1f m/image' % (f, math.degrees(math.asin(b[2])), math.degrees(math.atan2(b[0], -b[1])), a, 2*n))
def faire():
    import boards
    actions.ACT[NOM] = actions.ACT[NOM+'_2M'] = (DUREE, [(f, n, CLES[n]) for f, n in TEMPS])
    for l in curves.make(NOM): print('CLE', l)
    deux_mains(); av = [-float(r[1]) for r in curves.roots(NOM)]; json.dump(dict(avance=av), open(R+'orc_blademaster_opus_unity/travail/acier.json', 'w')); print('AVANCE', ' '.join('%.2f' % x for x in av)); controle()
    bpy.data.libraries.write(R+'orc_blademaster_opus_unity/travail/acier.blend', {bpy.data.actions[NOM+'_2M']}, fake_user=True)
def geante(json_):
    """The big blade, held like the real one, for the previews."""
    d = json.load(open(json_)); V = np.array(d['sommets']).reshape(-1, 3); N = np.cross(B0, E0); inv = lambda p: A(-p[0], -p[2], p[1]); o = inv(d['origine']); W = o+V[:, 2:3]*B0-V[:, 1:2]*E0+V[:, :1]*N; m = bpy.data.meshes.new('Geante'); m.from_pydata([tuple(p) for p in W], [], [tuple(f) for f in np.array(d['tris']).reshape(-1, 3)[::1].tolist()]); g = bpy.data.objects.new('Geante', m); bpy.context.scene.collection.objects.link(g); return g
def tenir(g): g.matrix_world = Matrix(delta('R_hand').tolist())
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for t in ob().animation_data.nla_tracks: t.mute = True
    ob().animation_data.action = None; T.forger(); pose.reset(); follow.calibrate(); curves.room()
    from shoot import shot
    LAMES = os.environ.get('LAME', R+'orc_blademaster_opus_unity/travail/acier_lame.json'); VUES = ((180, 25, 'dos', 13), (-90, 6, 'cote', 13), (30, 10, 'pres', 3.6))
    if a and a[0] == 'pose':
        Z.cacher(); actions.TURN[0] = 0; pose.PREV['R'] = (80, 50); g = geante(LAMES)
        for n in (CLES if a[1] == 'tout' else a[1].split(',')):
            LOG.clear(); CLES[n](); actions.finish(); upd(); tenir(g); y = pose.REC['root'][1]; b, e = axes(); print('LOG', n, dict(LOG).get(next(k for k in LOG if k.endswith('R'))), 'lame', b.round(2), 'fil', e.round(2), 'corps', actions.measure())
            for az, el, v, h in VUES: shot(f'{a[2]}/{n}_{v}.png', az, (0, y-.1, 1.15), h, (640, 480), el=el)
    else:
        faire()
        if a and a[0] == 'film':
            import boards; Z.cacher(); boards.use(NOM+'_2M'); g = geante(LAMES)
            for f in ([int(x) for x in a[2].split(',')] if ',' in a[2] else range(0, DUREE+1, int(a[2]))):
                boards.frame(f); tenir(g); y = float(ob().pose.bones['root'].matrix.translation.y)
                for az, el, v, h in VUES: shot(f'{a[1]}/f{f:03d}_{v}.png', az, (0, y-.1, 1.25), h, (560, 420), el=el)
