"""Spell clip, surf: the orc rides his own blade. Right foot in front, right hand on the grip like the nose of a board: he never lets go, and the first blow starts from a blade that is already behind him.
Reads the VFX file, writes travail/surf.blend. Test: -- pose key1,key2 folder  draws key poses only."""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locomotion as L, pose, actions, curves, follow, tryndamere as T
from pose import *
from actions import body, clav, sword, left, wind, face, ft, begin
R = '/Users/christian/Documents/repo/blender/'; NOM = 'AN_Orc_Surf'
LONG = 1.95                                                                  # from the grip to the point that rides on the floor
def pose_surf(bas=-.33, av=.01, rx=34, tw=45, sp=(20.7, -25, 21.7), tete=(-52, 26, -46), prise=(-.02, -.60, .23), sol=.0, roulis=-9, coude=(-1, -.04, -.49), bras=((.42, .62, 1.42), (.6, .5, -.6)), main=20, vent=.75, R=(-.02, -.26, 52), L=(.02, .42, 78), leve=0., R_z=None, L_z=None, clr=28, gueule=10):
    """bas: how low the hips go. prise: centre of the grip. sol: height of the lowest point of the blade. roulis: the blade carves. The grip comes from a search: wrist bent by 34 degrees, forearm twisted by 23."""
    X = T.points(); p = math.radians(4); q = math.radians(roulis); e = (-math.cos(q), 0, math.sin(q))
    begin(0, 0); body((.02, .06+av, bas), rx=rx, rz=tw, sp=sp, head=tete); clav(r=(0, -6, clr))
    for _ in range(5):                                                       # slope of the blade: its lowest point rides on the floor
        sword(prise, (0, math.cos(p), -math.sin(p)), e, coude, 'surf ', slack=6); b = T.bas(delta('R_hand'), X); p += (b-sol)/LONG
    h = delta('R_hand'); V = (h@X.T).T[:, :3]
    def dessus(y): return max(0., float(V[np.argsort(np.abs(V[:, 1]-y))[:300], 2].max())-.01+leve)   # the sole stands on the top of the blade
    ft('R', *R, z=dessus(R[1]) if R_z is None else R_z); ft('L', *L, z=dessus(L[1]) if L_z is None else L_z)
    left(*bras, c=main); wind(0, vent, .10); face(gueule); print('PENTE %.1f bas %.3f pieds %.3f %.3f' % (math.degrees(p), b, dessus(R[1]), dessus(L[1])))
# jumps on: knees up, the blade swings under him; lands and sinks; glides; then rises with the blade already behind, ready for the first blow
CLES = {
    'glisse': lambda: pose_surf(),
    'saute': lambda: pose_surf(bas=-.06, rx=26, tw=30, sp=(14, -14, 18), tete=(-34, 14, -34), prise=(-.10, -.46, .50), sol=.16, roulis=-20, bras=((.62, .30, 1.62), (.6, .6, -.2)), leve=.05, vent=.35, clr=16),
    'tasse': lambda: pose_surf(bas=-.40, rx=38, tw=47, tete=(-56, 26, -47), prise=(-.02, -.58, .20), bras=((.50, .50, 1.18), (.7, .5, -.4)), vent=.9, gueule=20),
    'carre': lambda: pose_surf(bas=-.31, rx=32, tw=44, roulis=-15, bras=((.40, .66, 1.50), (.6, .5, -.6)), vent=.85),
}
DUREE = 24; TEMPS = ((0, 'saute'), (4, 'tasse'), (8, 'glisse'), (13, 'carre'), (18, 'glisse'), (24, 'glisse'))   # the game plays the first 18 frames: the last ones only let the cloths settle
def faire():
    actions.ACT[NOM] = (DUREE, [(f, n, CLES[n]) for f, n in TEMPS]); curves.make(NOM); X = T.points(); import boards; boards.use(NOM); L = []
    for f in range(DUREE+1): boards.frame(f); L.append(1000*T.bas(delta('R_hand'), X))
    print('SURF bas de lame mm', ' '.join('%.0f' % x for x in L)); bpy.data.libraries.write(R+'orc_blademaster_opus_unity/travail/surf.blend', {bpy.data.actions[NOM]}, fake_user=True)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for t in ob().animation_data.nla_tracks: t.mute = True
    ob().animation_data.action = None; T.forger(); pose.reset(); follow.calibrate(); curves.room()
    if a and a[0] == 'pose':
        sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; from shoot import shot
        for o in bpy.data.objects: o.hide_render = o.name.startswith('FX') or not any(m.type == 'ARMATURE' and m.object == ob() for m in o.modifiers)
        for n in a[1].split(','):
            LOG.clear(); CLES[n](); actions.finish(); upd(); print('LOG', n, dict(LOG))
            for az, el, v in ((180, 14, 'dos'), (90, 4, 'cote'), (-90, 4, 'autre'), (20, 8, 'face')): shot(f'{a[2]}/{n}_{v}.png', az, (0, .25, .85), 3.4, (560, 560), el=el)
    else: faire()
