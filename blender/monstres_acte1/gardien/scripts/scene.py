"""scene.py -- gardien <jeu6 | jeu16 | boss6 | boss16 | suivi | profil | contre> <clip> <output prefix> <first> <last> <step> [width] [samples; 0: EEVEE] : commun/scene.py for a giant. The orc stands in every shot, the ground and the mist are wider, the cameras further; jeu6 and jeu16: the player's camera with the boss 6 and 16 metres in front of the orc; boss6 and boss16: the same with the framing made for a giant, BOSS.
The shadow that hardens on the ground is the warning of the game: clips.SOL says where and when, effets.Signe draws it."""
import os, sys, math; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, '..', '..', 'commun')]
import clips as C, effets as E, herse as H, phare as F
BOSS = dict(recul=16., haut=5.5, champ=(58., 47.), leve=(7.5, 2.))                 # metres behind the orc, height of the lens; vertical field and how far it looks up, in degrees, with the boss 6 then 16 metres away, straight in between. Worked out from the clip: the raised block goes up to 18.2 m, three metres in front of the boss
CADRE = dict(Moulinet=dict(recul=16., haut=6.5, champ=54., leve=-1.), Fleau=dict(recul=15., haut=6.5, champ=56., leve=0.), Herse=dict(recul=16., haut=7.4, champ=46., leve=-13.5), Cage=dict(recul=16., haut=7.4, champ=46., leve=-13.), Chute=dict(recul=16., haut=7.4, champ=46., leve=-9.5))              # a spell may ask for its own: here nothing goes higher than his head, but the blocks go fourteen metres to each side and the ground tells the story
i = sys.argv.index('--') + 2; plan = sys.argv[i]; nom = sys.argv[i + 1]; sx, sy, sr, s0, s1 = C.SOL.get(nom, (0, 0, 0, 0, 0))
boss = plan.startswith('boss')
BUTEE = dict(Chute=-27.5)                                                         # the camera of the player does not follow him further than this: he runs between the legs, the giant falls towards the lens
SUIT = dict(Chute=[(5.25, 0.), (6.25, -7.5), (13.2, -7.5), (16.0, -1.5), (17.5, 0.)])                    # second, degrees: the camera of the boss tilts with his head when he falls, or half of the picture is sky
LARGE = dict(Chute=((-22.5, -18.5, 7.5), (0., -8.2, 4.3), 45.), Cage=((-18., -20., 8.5), (.6, -7.4, 3.6), 42.), Fleau=((-17., -19.5, 6.5), (-.6, -7.2, 4.0), 42.), Herse=((-18., -20., 8.5), (.4, -7.2, 3.4), 42.))                    # wide view of a spell that goes far: place of the camera, what it looks at (space of the giant), vertical field. VUE=x,y,z,x,y,z,field tries another one
if os.environ.get('VUE'): v = list(map(float, os.environ['VUE'].split(','))); LARGE[nom] = (v[:3], v[3:6], v[6])
if boss: k = min(max((float(plan[4:]) - 6) / 10, 0), 1); BOSS.update({n: BOSS[n][0] * (1 - k) + BOSS[n][1] * k for n in ('champ', 'leve')}); BOSS.update(zip(BOSS, map(float, os.environ['BOSS'].split(',')))) if os.environ.get('BOSS') else BOSS.update(CADRE.get(nom, {}))      # BOSS=16,5.5,58,7.5 tries another setting
if plan.startswith(('jeu', 'boss')): d = float(plan[4 if boss else 3:]); sys.argv[i] = 'jeu'; C.PLACE = {n: (C.SOL[n][0] if n in C.SOL and d < 9 else 0, -d, 0) for n in C.CLIPS}; C.PLACE.update({n: (*(q[0], q[1]), 0) for n, q in C.ABRI.items()}); C.PLACE.update({nom: tuple(map(float, os.environ['PLACE'].split(',')))} if os.environ.get('PLACE') else {})      # PLACE=x,y,angle: the orc has stepped aside
f = os.path.join(ICI, '..', '..', 'commun', 'scene.py'); s = open(f).read()
for a, b in (("if plan == 'jeu':\n", "if True:\n"), *((("camera(V((.45, 9 * math.cos(math.radians(16)), 1.25 + 9 * math.sin(math.radians(16)))), V((.45, 0, 1.25)), 50)", f"camera(V((.9, {BOSS['recul']}, {BOSS['haut']})), V((.9, 0, {BOSS['haut'] + BOSS['recul'] * math.tan(math.radians(BOSS['leve']))})), {BOSS['champ']})"),) if boss else ()), ("('AN_Orc_Attack_Combo',)", "('AN_Orc_Attack_Combo', 'AN_Orc_Run')"), ("*map(int, a[4:7])", "*map(int, a[4:7]); K = 2.7"), ("S.eevee.volumetric_end = 40", "S.eevee.volumetric_end = 95"), ("decor.monde(.55 if plan == 'contre' else .16 if plan == 'jeu' else .30, rond=True)", "decor.monde((.55 if plan == 'contre' else .16 if plan == 'jeu' else .30) / " + ('3.6' if nom == 'Moulinet' else '2.2') + ", rond=True); elargir(S)"),
    ("suivi=V((2.3, -2.9, .75))", "suivi=V((-1.2, -1.75, .46))" if nom == 'Moulinet' else "suivi=V((-1.35, -1.95, .10))"), ("dict(suivi=75, profil=-60)", "dict(suivi=-72, profil=-112)"), ("profil=V((4.2, 0, .25))", "profil=V((-2.6, -.25, .02))"), ("(1.2 if nom == 'Attaque' else .92)", "(1.58 if nom == 'Attaque' else 1.75 if nom == 'Moulinet' else .94)"), ("V((0, .15, h * .52))", "V((0, -1.5, h * (.90 if nom == 'Attaque' else .28 if nom == 'Moulinet' else .50)))"), ("1.6 * h * h", "1.1 * h * h"), ("suivi=.35", "suivi=.60, profil=.60"),
    ("range(f0, f1 + 1, pas)", "([int(x) for x in os.environ['IMAGES'].split(',')] if os.environ.get('IMAGES') else range(f0, f1 + 1, pas))"), ("S.render.filepath = f'{pre}", "avant(S, i, r, sens, depart, plan); S.render.filepath = f'{pre}")): assert a in s, a; s = s.replace(a, b)
def elargir(S):
    for v in S.objects['Sol'].data.vertices: v.co.x *= 3; v.co.y *= 3
    b = S.objects['Brume']; b.scale = (2.6,) * 3
def avant(S, i, r, sens, depart, plan):
    """The orc faces the giant in the shots that follow it, and runs in to the shelter when the clip has a way for him (TRAJET); the mark grows until the blow lands."""
    import bpy; from mathutils import Vector as V, Matrix
    q = S.objects['ARM_Orc']; base = avant.__dict__.setdefault('base', q.matrix_world.copy()); cam = S.camera; c0 = avant.__dict__.setdefault('cam', cam.location.copy()); K = C.TRAJET.get(nom) if not os.environ.get('PLACE') else None; t = i / 60; ref = V((*C.ABRI.get(nom, (3.6, -7.4 if nom != 'Marche' else -11.5)), 0))
    if K:
        def ou(t):
            """Place of the player at t, share of the run (0 still .. 1), way he looks (0: towards +y, the giant is there)."""
            k = max([j for j in range(len(K)) if K[j][0] <= t] or [0]); a_, b_ = K[k], K[min(k + 1, len(K) - 1)]; p, q_ = V((*a_[1:], 0)), V((*b_[1:], 0)); regard = lambda p: math.atan2(p.x - 0., -1. - p.y)
            if (q_ - p).length < .1 or t <= a_[0]: return p, 0., regard(p)
            u = (t - a_[0]) / (b_[0] - a_[0]); d = q_ - p; w = min(max((t - a_[0]) / .14, 0), 1) * min(max((b_[0] - t) / .14, 0), 1); h = math.atan2(-d.x, d.y); g = regard(p.lerp(q_, u)); e = (h - g + math.pi) % math.tau - math.pi; v = .12; return p.lerp(q_, (u * u / (2 * v) if u < v else u - v / 2 if u < 1 - v else 1 - v - (1 - u) ** 2 / (2 * v)) / (1 - v)), w, g + e * w
        if not hasattr(avant, 'course'):
            f = S.frame_current; avant.garde = [b.matrix_basis.copy() for b in q.pose.bones]; q.animation_data_create().action = bpy.data.actions['AN_Orc_Run']; avant.course = [(S.frame_set(k), [b.matrix_basis.copy() for b in q.pose.bones])[1] for k in range(21)]; q.animation_data_clear(); S.frame_set(f)
        p, w, cap = ou(t); k = t * 30 % 20; a_, b_ = avant.course[int(k)], avant.course[int(k) + 1]
        for b, m, x, y in zip(q.pose.bones, avant.garde, a_, b_): b.matrix_basis = m.lerp(x.lerp(y, k % 1), w)
        o = base.translation.copy(); recul = sens @ (p - ref); suite = sens @ (sum((ou(t - .06 * j)[0] for j in range(9)), V()) / 9 - ref)      # the camera comes a little late
        if plan == 'jeu': q.matrix_world = Matrix.Translation(o + recul) @ Matrix.Rotation(cap, 4, 'Z') @ Matrix.Translation(-o) @ base; cam.location = c0 + suite; y = (sens.transposed() @ (cam.location - depart)).y; cam.location += sens @ V((0, min(BUTEE.get(nom, 99.) - y, 0.), 0)); r0 = avant.__dict__.setdefault('camr', cam.matrix_world.to_3x3().normalized()); cam.rotation_euler = (r0 @ Matrix.Rotation(math.radians(C.pchip([a for a, _ in SUIT[nom]], [b for _, b in SUIT[nom]], t, None)), 3, 'X')).to_euler() if nom in SUIT else cam.rotation_euler
        else: q.matrix_world = Matrix.Translation(depart + sens @ p) @ Matrix.Rotation(sens.to_euler().z + math.pi + cap, 4, 'Z') @ base
    elif plan != 'jeu': q.matrix_world = Matrix.Translation(depart + sens @ ref) @ Matrix.Rotation(sens.to_euler().z + math.pi, 4, 'Z') @ base
    if plan == 'suivi' and nom in LARGE: p, v, champ = LARGE[nom]; p, v = (depart + sens @ V(x) for x in (p, v)); cam.matrix_world = Matrix.Translation(p) @ (v - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.angle = math.radians(champ)
    if nom in E.CRATERES or nom in E.SILLONS: avant.__dict__.get('sol') or setattr(avant, 'sol', E.Effets(S, nom, sens, depart)); avant.sol.image(i / 60)
    if nom == 'Herse': avant.__dict__.get('herse') or setattr(avant, 'herse', H.Herse(S, sens, depart)); avant.herse.image(i / 60)
    if nom == 'Cage': avant.__dict__.get('phare') or setattr(avant, 'phare', F.Phare(S, sens, depart)); avant.phare.image(i / 60)
    if nom in E.SIGNE: avant.__dict__.get('signe') or setattr(avant, 'signe', [E.Signe(S, nom, sens, depart, k) for k in range(len(E.SIGNE[nom]))]); [s_.image(i / 60) for s_ in avant.signe]
    if nom in E.OMBRE: avant.__dict__.get('ombre') or setattr(avant, 'ombre', E.Ombre(S, nom, sens, depart)); avant.ombre.image(i / 60)
exec(compile(s, f, 'exec'), {'__file__': f, '__name__': '__main__', 'elargir': elargir, 'avant': avant})
