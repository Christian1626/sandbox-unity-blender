"""Final effects. Keeps the retiming, camera and dummies of blocage.py and replaces every flat effect by detailed layers. No simulation: same image every time."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view
import noeuds, shaders, mesure, blocage as B
from blocage import SC, IMP, COUPS, MANNEQUINS, FIN, V_de, A_de, unit, objet, cles, cone, gerbe, plan, trace, polyligne, collection
I = np.array(IMP); Z3 = (0, 0, 0); el = lambda h: np.array([math.cos(h), math.sin(h), 0.])
VIE = {'C1': 9., 'C2': 13., 'C3': 17.}
def props(o, **k):
    for n, v in k.items(): o[n] = float(v)
    return o
def visible(o, a, b): cles(o, 'hide_render', [(0, a > 0), (a, False), (b, True)]); return o
def camera_rot(): return SC().camera.rotation_euler
def vers(p, d): c = SC().camera.location; return Vector(p)+(c-Vector(p)).normalized()*d
def attribut(o, nom, val): o.data.attributes.new(nom, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(val, np.float32))
def ordre(o, d):
    """Blended objects are sorted by origin: move the origin d metres towards the camera, geometry unchanged."""
    p = vers((0, 0, 1), d); o.data.transform(Matrix.Translation(-p)); o.location = p; return o

def scene():
    sc = SC()
    for nom, cl in (('temps', [(0, 0), (FIN, FIN)]), ('lueur', [(0, 0), (56, 0), (57, 1), (60, .85), (64, .9), (72, .5), (84, .22), (FIN, .12)])): cles(sc, nom, cl)
def sprites(nom, col, pts, mat, **reg):
    """pts: (position, speed, birth, life in s, radius, angle, spin)."""
    r = random.Random(nom); o = gerbe(nom, col, [(*p[:5], (0, 0, p[6])) for p in pts], 'FX_Forme_Panneau', mat, **{**dict(Gravite=0., Frein=2.5, Etirement=0., Grossit=1., Sol=-5., Panneau=1.), **reg}); attribut(o, 'tour', [p[5] for p in pts]); attribut(o, 'graine', [r.uniform(0, 9) for _ in pts])
    m = o.modifiers[0]; ids = {s.name: s.identifier for s in m.node_group.interface.items_tree if s.in_out == 'INPUT'}; getattr(m.properties.inputs, ids['Camera']).value = tuple(camera_rot()); return o
def carte(nom, col, mat, p, avance, **k):
    """Camera-facing quad of radius 1."""
    o = props(objet(nom, [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], col, [mat]), **k); o.location = vers(p, avance); o.rotation_euler = camera_rot(); return o
def disque(nom, col, mat, p, R, **k):
    o = props(objet(nom, [(-R, -R, 0), (R, -R, 0), (R, R, 0), (-R, R, 0)], [(0, 1, 2, 3)], col, [mat]), **k); o.location = p; return o

# ------------------------------------------------------------------ blade arcs
def arcs():
    S = mesure.lire(); r = random.Random(21)
    for c, p in COUPS.items():
        a0, a1 = p['a']; t, R = trace(a0, a1, S); e = p['ext']; f = {'C1': .8, 'C2': 1., 'C3': 1.2}[c]; col = f'FX_{c}'; vie = VIE[c]; tv = np.array([V_de(a) for a in t]); L = float(np.linalg.norm(np.diff(R[:,3:], axis=0), axis=1).sum()); v0, v1 = int(tv[0]), int(tv[-1]+vie*1.5)+2; g = lambda u: min(1., .15+1.25*u)
        K = 9
        for nom, s0, s1, mat, o_, k in (('Sombre', lambda u: .80-.35*u, lambda u: 1.03+e*g(u)*1.6, 'MAT_FX_Arc_Sombre', .25, dict(opacite=.85, vie=vie*1.45, trou=0, trait=0)), ('Echo', lambda u: .62-.42*u, lambda u: .86+.1*u, 'MAT_FX_Arc', -.2, dict(force=f*.55, vie=vie*.8, trou=.16, trait=0)), ('Corps', lambda u: .93-.55*u**.7, lambda u: 1.+e*g(u), 'MAT_FX_Arc', 0., dict(force=f, vie=vie, trou=.02, trait=1.)), ('Lisiere', lambda u: .97+.35*e*g(u), lambda u: 1.02+e*g(u)*1.7, 'MAT_FX_Arc', .2, dict(force=f*.8, vie=vie*1.25, trou=.24, trait=0))):
            o = props(B.nappe(f'FX_{c}_Arc_{nom}', col, t, R, s0, s1, mat, K), graine=r.uniform(0, 50), longueur=L, **k); attribut(o, 'tv', np.repeat(tv, K)); ordre(o, o_); visible(o, v0, v1)
        # loose filaments around the edge
        n = {'C1': 7, 'C2': 16, 'C3': 26}[c]
        for i in range(n):
            u0 = r.uniform(0, .6); u1 = min(1, u0+r.uniform(.2, .5)); m = [j for j in range(len(t)) if u0 <= j/(len(t)-1) <= u1]
            if len(m) < 4: continue
            b = r.uniform(.62, 1.08+e*1.5); am = r.uniform(.01, .05)*(1+e); ph = r.uniform(0, 6); w = r.uniform(.006, .020)*(.7+e); V, uv = [], []
            for q, j in enumerate(m):
                x = q/(len(m)-1); A, T = R[j,:3], R[j,3:]; d = T-A; ln = np.linalg.norm(d); rr = b+am*math.sin(ph+x*5)+.10*e*x*x; h = w*math.sin(math.pi*min(1, x*1.02))**.7+.0008
                for s in (-1, 1): V.append(A+d*rr+d/ln*h*s); uv.append((x, (s+1)/2))
            F = [(2*j, 2*j+1, 2*j+3, 2*j+2) for j in range(len(m)-1)]; o = props(objet(f'FX_{c}_Fil_{i:02d}', V, F, col, ['MAT_FX_Fil'], uv, True), graine=r.uniform(0, 50), force=f*r.uniform(.7, 1.6), vie=vie*r.uniform(.8, 1.7)); attribut(o, 'tv', np.repeat(tv[m], 2)); ordre(o, .3); visible(o, v0, v1+8)

def sillage():
    """Sparks and fire shed by the blade while it cuts."""
    r = random.Random(31); S = mesure.lire()
    def pt(a, k): i = min(int(round(a*16)), len(S)-2); q = lambda j: S[j,1:4]+(S[j,4:7]-S[j,1:4])*k; return q(i), unit(q(i+1)-q(i-1))
    M = SC().camera.rotation_euler.to_matrix().transposed(); angle = lambda p, d: (lambda s: math.atan2(-s.x, s.y))(M@Vector([float(-x) for x in d]))      # tongues trail behind the blade
    for c, (a0, a1), ne, nf, tf, vm in (('C1', (7.6, 10), 45, 0, 0, 5), ('C2', (21, 25), 130, 26, .20, 7), ('C3', (45.6, 48.8), 220, 74, .40, 9)):
        E = []
        for _ in range(ne): a = r.uniform(a0, a1); p, d = pt(a, r.uniform(.55, 1.15)); E.append((p, cone(r, d, .35)*r.uniform(.2, 1)*vm, V_de(a), r.uniform(.2, .7), r.choice((.006, .008, .010, .016)), Z3))
        gerbe(f'FX_{c}_Sillage', f'FX_{c}', E, 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Gravite=3., Frein=2.6, Etirement=.9, Turbulence=.5)
        P = []
        for _ in range(nf): a = r.uniform(a0, a1); u = (a-a0)/(a1-a0); p, d = pt(a, r.uniform(.62, 1.02+.25*u)); P.append((p, d*r.uniform(.6, 2.4)+np.array([0, 0, .4]), V_de(a)-1, r.uniform(.28, .55), tf*r.uniform(1.1, 2.3)*(.5+.6*u), angle(p, d)+r.gauss(0, .25), 0.))
        if P: sprites(f'FX_{c}_Flammes', f'FX_{c}', P, 'MAT_FX_Feu')
    P = [(q[0]+np.array([0, 0, .02]), np.array([r.gauss(0, .2), r.gauss(0, .2), r.uniform(.4, 1.1)]), b, r.uniform(.2, .4), r.uniform(.06, .17), r.uniform(-.5, .5), 0.) for b in (r.uniform(43, 54) for _ in range(60)) for q in (pt(A_de(b), r.uniform(.15, 1)),)]; visible(sprites('FX_C3_Lame_Feu', 'FX_C3', P, 'MAT_FX_Feu'), 43, 66)

# ------------------------------------------------------------------ hit 3: burst, fire, smoke, crater
def impact():
    r = random.Random(41); rad = lambda: r.uniform(0, 2*math.pi); c = 'FX_C3'
    # the two flash cards sit near the camera so that they never cut the floor
    h = carte('FX_C3_Halo', c, 'MAT_FX_Halo', IMP+Vector((0, 0, .5)), 4.9, force=0.); cles(h, 'scale', [(v, (s*.64,)*3) for v, s in ((57, 4.7), (58, 4.3), (59, 3.4), (61, 2.6), (66, 1.9), (74, 1.4))]); cles(h, 'force', [(57, 3.6), (58, 1.9), (59, .75), (61, .3), (66, .14), (74, 0)]); visible(h, 57, 74)
    s = carte('FX_C3_Etoile', c, 'MAT_FX_Etoile', IMP+Vector((0, 0, .45)), 5., force=5.); cles(s, 'scale', [(v, (x*.64,)*3) for v, x in ((57, 5.), (58, 4.2), (59, 2.6), (60, 1.4), (61, .5))]); visible(s, 57, 62)
    for nom, mat, z, k in (('Suie', 'MAT_FX_Suie', .006, dict(t0=56, vie=5)), ('Couronne_Sombre', 'MAT_FX_Couronne_Sombre', .03, dict(t0=56.4, vie=28, rayon=3.7)), ('Couronne', 'MAT_FX_Couronne', .04, dict(t0=56.2, vie=15, rayon=3., force=1.6)), ('Onde', 'MAT_FX_Onde', .05, dict(t0=56.3, vie=10, rayon=4.2, force=.9))): visible(disque(f'FX_C3_{nom}', c, mat, IMP+Vector((0, 0, z)), 5.5, graine=r.uniform(0, 30), **k), 57, FIN+1 if nom == 'Suie' else 84)
    P = []
    for _ in range(85): q = rad(); u = r.random(); P.append((I+el(q)*r.uniform(0, .5)+np.array([0, 0, .15]), unit(el(q)*r.uniform(.3, 1)+np.array([0, 0, r.uniform(.1, 1.3)]))*(1.2+4.8*u), r.uniform(54.5, 57.5), r.uniform(.42, .9), r.uniform(.45, 1.05), r.uniform(-.7, .7), r.uniform(-.8, .8)))
    for _ in range(34): q = rad(); P.append((I+el(q)*.4+np.array([0, 0, .12]), el(q)*r.uniform(5, 8.5)+np.array([0, 0, .5]), r.uniform(55, 56.5), r.uniform(.35, .6), r.uniform(.42, .75), q, 0.))
    visible(sprites('FX_C3_Feu', c, P, 'MAT_FX_Feu', Gravite=-1.6, Frein=3.2, Turbulence=.5), 57, FIN+1)
    P = [(I+el(q)*r.uniform(0, 1.1)+np.array([0, 0, r.uniform(.2, .8)]), el(q)*r.uniform(.2, .9)+np.array([.15, .1, r.uniform(1., 2.6)]), r.uniform(57, 69), r.uniform(.9, 1.4), r.uniform(.6, 1.25), r.uniform(0, 6.3), r.uniform(-.5, .5)) for q in (rad() for _ in range(56))]; visible(sprites('FX_C3_Fumee', c, P, 'MAT_FX_Fumee', Gravite=-.3, Frein=1.4, Turbulence=.25), 57, FIN+1)
    P = [(I+el(q)*r.uniform(.5, 1.2)+np.array([0, 0, .15]), el(q)*r.uniform(3.5, 8)+np.array([0, 0, r.uniform(.1, .7)]), r.uniform(55.5, 58), r.uniform(.8, 1.3), r.uniform(.35, .85), r.uniform(0, 6.3), r.uniform(-.6, .6)) for q in (rad() for _ in range(64))]; visible(sprites('FX_C3_Poussiere', c, P, 'MAT_FX_Poussiere', Frein=2.8), 57, FIN+1)
    T = lambda: r.choice((.007, .009, .011, .012, .014, .017, .022, .036))
    visible(gerbe('FX_C3_Etincelles', c, [(I+np.array([0, 0, .1]), unit(el(rad())+np.array([0, -.1, r.uniform(.1, 2.)]))*r.uniform(3, 19), 56+r.choice((0, 0, 0, .5, 1, 2, 4)), r.uniform(.25, 1.15), T(), Z3) for _ in range(420)], 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Frein=2.2, Etirement=.7, Turbulence=.6), 57, FIN+1)
    gerbe('FX_C3_Braises', c, [(I+el(q)*r.uniform(.1, 2.6)+np.array([0, 0, r.uniform(0, .6)]), el(q)*r.uniform(0, .8)+np.array([.1, 0, r.uniform(.4, 1.8)]), r.uniform(58, 84), r.uniform(.6, 1.3), r.choice((.006, .008, .010, .014)), Z3) for q in (rad() for _ in range(190))], 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Gravite=-.9, Frein=.8, Etirement=.3, Turbulence=.7)
    for nom, n, t0, t1, vm in (('Eclats', 46, .035, .12, 8), ('Gravillons', 130, .008, .03, 11)): gerbe(f'FX_C3_{nom}', c, [(I+el(q)*r.uniform(.1, 1.), unit(el(q)*r.uniform(.4, 1)+np.array([0, 0, r.uniform(.6, 1.9)]))*r.uniform(2.5, vm), 57, r.uniform(.9, 1.6), r.uniform(t0, t1), (r.gauss(0, 4), r.gauss(0, 4), r.gauss(0, 4))) for q in (rad() for _ in range(n))], 'FX_Forme_Pierre', 'MAT_Pierre', Frein=.6, Etirement=0., Sol=.02)
def foudre(nom, col, mat, segs, v0, v1, **k):
    """Camera-facing ribbons along jagged lines. segs: list of (points, half-width)."""
    V, F = [], []; vue = np.array((SC().camera.location-IMP).normalized())
    for P, w in segs:
        P = np.array(P); T = np.gradient(P, axis=0); N = np.cross(T, vue); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:,None]; b = len(V); n = len(P)
        for i in range(n): h = w*(1-.85*i/(n-1)); V += [P[i]+N[i]*h, P[i]-N[i]*h]
        F += [(b+2*i, b+2*i+1, b+2*i+3, b+2*i+2) for i in range(n-1)]
    return visible(props(objet(nom, V, F, col, [mat]), **k), v0, v1)
def branche(r, p, q, n, amp):
    p, q = np.array(p, float), np.array(q, float); x = np.linspace(0, 1, n+1)[:,None]; J = np.array([[r.gauss(0, 1) for _ in range(3)] for _ in range(n+1)])*amp*np.linalg.norm(q-p)*np.sin(np.pi*np.clip(x, .02, .9)); P = p+(q-p)*x+J; P[:,2] = np.maximum(P[:,2], .03); return P
def cratere():
    r = random.Random(43); c = 'FX_C3'
    for k, v0 in enumerate(range(57, 79, 2)):                                               # filament web, redrawn every other frame
        s = []; fin = (v0-57)/22; R = 2.3-1.2*fin
        for i in range(int(15-9*fin)):
            a = r.uniform(0, 6.28); d = r.uniform(.6, 1)*R; q = I+el(a)*d+np.array([0, 0, r.choice((.04, .06, .35, .7))*(1-fin)]); P = branche(r, I+el(a+r.gauss(0, .4))*.2+np.array([0, 0, .08]), q, 11, .07); w = r.uniform(.007, .017)*(1-.5*fin); s.append((P, w))
            for j in (4, 6, 8):
                if r.random() < .6: s.append((branche(r, P[j], P[j]+el(a+r.choice((-1, 1))*r.uniform(.5, 1.2))*d*.35, 6, .10), w*.6))
        foudre(f'FX_C3_Filaments_{k:02d}', c, 'MAT_FX_Eclair', s, v0, v0+2, teinte=.86-.32*fin, force=2.6-1.2*fin)
        if k < 3: foudre(f'FX_C3_Froid_{k}', c, 'MAT_FX_Eclair_Froid', [(branche(r, I+el(a)*.5, I+el(a)*2.7+np.array([0, 0, r.uniform(.2, .9)]), 12, .06), .008) for a in (r.uniform(0, 6.28) for _ in range(4))], v0, v0+2, force=1.6)
    visible(disque('FX_C3_Lave', c, 'MAT_FX_Lave', IMP+Vector((0, 0, .012)), 1.7, chaleur=1.), 57, FIN+1); cles(bpy.data.objects['FX_C3_Lave'], 'chaleur', [(57, 1.2), (62, 1.), (70, .72), (84, .42), (FIN, .30)])
    for i in range(17):                                                                      # jagged rim pushed up around the crater
        a = i*2*math.pi/17+r.uniform(-.14, .14)
        if abs(math.atan2(math.sin(a-math.pi/2), math.cos(a-math.pi/2))) < .45: continue    # gap where the blade lies
        d = r.uniform(1.15, 1.65); h = r.uniform(.22, .62); w = h*r.uniform(.28, .45); n = 5; V = [(w*math.cos(6.283*k/n)*r.uniform(.6, 1.2), w*math.sin(6.283*k/n)*r.uniform(.6, 1.2), z) for z in (-.15, h*.35) for k in range(n)]; V = [(x*(1 if z < 0 else .72), y*(1 if z < 0 else .72), z) for x, y, z in V]+[(r.uniform(-.3, .3)*w, r.uniform(-.3, .3)*w, h)]
        o = objet(f'FX_C3_Pic_{i:02d}', V, [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]+[(n+k, n+(k+1) % n, 2*n) for k in range(n)], c, ['MAT_Rocher']); o.location = (I[0]+math.cos(a)*d, I[1]+math.sin(a)*d, .06); o.rotation_euler = Matrix.Rotation(r.uniform(.45, .85), 3, Vector((-math.sin(a), math.cos(a), 0))).to_euler(); cles(o, 'scale', [(56, (1, 1, .05)), (57, (1, 1, .8)), (58, (1.05, 1.05, 1.2)), (61, (1, 1, 1))]); visible(o, 57, FIN+1)
def geysers():
    r = random.Random(47); c = 'FX_C3'
    for i, (v0, d, h) in enumerate(((60, .7, 1.7), (62, 1.35, 2.4), (64, 2.0, 3.3))):
        p = Vector((I[0]+.06*(-1)**i, I[1]-d, 0)); n, K = 24, 10
        for j, (ra, fo, g) in enumerate(((1.35, .7, 3.), (.75, 1.1, 17.))):
            V, uv = [], []
            for k in range(K+1):
                for q in range(n+1): a = 2*math.pi*(q % n)/n; x = k/K; w = ra*.34*(1+.5*(1-x)**4)*(1-.25*x); V.append((w*math.cos(a), w*math.sin(a), x)); uv.append((q/n, x))
            o = props(objet(f'FX_C3_Geyser_{i+1}_{"ab"[j]}', V, [(k*(n+1)+q, k*(n+1)+q+1, (k+1)*(n+1)+q+1, (k+1)*(n+1)+q) for k in range(K) for q in range(n)], c, ['MAT_FX_Colonne'], uv, True), graine=g+i*5, t0=v0-1, vie=13, force=fo*(1+.2*i)); o.location = p; cles(o, 'scale', [(v0, (1.3, 1.3, h*.75)), (v0+1, (1, 1, h*1.05)), (v0+5, (1.05, 1.05, h)), (v0+12, (1.3, 1.3, h*.6))]); visible(o, v0, v0+12)
        P = [(np.array(p)+np.array([r.gauss(0, .10), r.gauss(0, .10), .05]), np.array([r.gauss(0, .5), r.gauss(0, .5), r.uniform(1, 1.9)*h*1.6]), v0-1+r.uniform(-.5, 3), r.uniform(.3, .6), r.uniform(.28, .62), r.uniform(-.5, .5), r.uniform(-.6, .6)) for _ in range(20)]; visible(sprites(f'FX_C3_Geyser_{i+1}_Feu', c, P, 'MAT_FX_Feu', Frein=2.4), v0, v0+22)
        P = [(np.array(p)+np.array([r.gauss(0, .15), r.gauss(0, .15), .3]), np.array([r.gauss(0, .3), r.gauss(0, .3), r.uniform(1, 2.4)]), v0+r.uniform(2, 7), r.uniform(.6, .95), r.uniform(.28, .55), r.uniform(0, 6.3), r.uniform(-.6, .6)) for _ in range(9)]; sprites(f'FX_C3_Geyser_{i+1}_Fumee', c, P, 'MAT_FX_Fumee', Frein=1.2)
        gerbe(f'FX_C3_Geyser_{i+1}_Etincelles', c, [(np.array(p), unit(np.array([r.gauss(0, .3), r.gauss(0, .3), 1.]))*r.uniform(3, 7+2.5*h), v0+r.choice((0, 0, 1, 2)), r.uniform(.3, .9), r.choice((.007, .010, .014, .022)), Z3) for _ in range(60)], 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Frein=1.8, Etirement=.6, Turbulence=.5)
        visible(disque(f'FX_C3_Geyser_{i+1}_Onde', c, 'MAT_FX_Onde', p+Vector((0, 0, .06)), 1.6, graine=i*7., t0=v0-.7, vie=9, rayon=1.2+.2*i, force=.8), v0, v0+10)

# ------------------------------------------------------------------ hits 1 and 2, dust, energy
def contacts(info):
    r = random.Random(53); S = mesure.lire()
    for c, k, v, n, vm, R in (('C1', '01', 9, 70, 13, 1.3), ('C2', '02', 26, 150, 16, 2.1)):
        _, p, _, d = plan(MANNEQUINS[k], info[k]['A']-.05, info[k]['A']+.05); col = f'FX_{c}'
        gerbe(f'FX_{c}_Etincelles', col, [(p, cone(r, d+np.array([0, 0, .25]), .5)*r.uniform(.2, 1)*vm, v+r.choice((0, 0, 0, 1, 2)), r.uniform(.2, .6), r.choice((.007, .010, .014, .020)), Z3) for _ in range(n)], 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Frein=3., Etirement=.9, Turbulence=.4)
        gerbe(f'FX_{c}_Paille', col, [(p+np.array([r.gauss(0, .08) for _ in range(3)]), cone(r, d+np.array([0, 0, .4]), .8)*r.uniform(1, 6), v, r.uniform(.4, 1.), r.uniform(.006, .02), (r.gauss(0, 3), r.gauss(0, 3), r.gauss(0, 3))) for _ in range(60)], 'FX_Forme_Eclat', 'MAT_Paille', Frein=2.5, Etirement=.9, Turbulence=.6)
        s = carte(f'FX_{c}_Etoile', col, 'MAT_FX_Etoile', p, .6, force=1.8); cles(s, 'scale', [(v, (R,)*3), (v+1, (R*1.15,)*3), (v+2, (R*.7,)*3), (v+4, (.1,)*3)]); visible(s, v, v+4)
        h = carte(f'FX_{c}_Halo', col, 'MAT_FX_Halo', p, .4, force=0.); cles(h, 'scale', [(v, (R*.55,)*3), (v+6, (R*.4,)*3)]); cles(h, 'force', [(v, .9), (v+2, .5), (v+6, 0)]); visible(h, v, v+6)
    _, p, _, d = plan(MANNEQUINS['02'], info['02']['A']-.05, info['02']['A']+.05); sprites('FX_C2_Feu', 'FX_C2', [(p, cone(r, d, .6)*r.uniform(1, 5), r.uniform(24.5, 27), r.uniform(.3, .55), r.uniform(.12, .30), r.uniform(0, 6), r.uniform(-1, 1)) for _ in range(22)], 'MAT_FX_Feu')
    visible(disque('FX_C2_Onde', 'FX_C2', 'MAT_FX_Onde', Vector((0, -.55, .03)), 3., graine=4, t0=23, vie=10, rayon=2.4, force=.35), 23, 33)
    rad = lambda: r.uniform(0, 6.28)
    for nom, v0, ctr, n, ray in (('FX_C2_Poussiere', 23, (0, -.55, .12), 34, .7), ('FX_C3_Envol', 42, (0, -.6, .12), 24, .35)): sprites(nom, nom[:5], [(np.array(ctr)+el(q)*ray, el(q+.5)*r.uniform(2, 4.5)+np.array([0, 0, .2]), v0+r.uniform(0, 3), r.uniform(.45, .8), r.uniform(.22, .5), rad(), r.uniform(-1, 1)) for q in (rad() for _ in range(n))], 'MAT_FX_Poussiere', Frein=3.)
    def aspire(nom, v0, v1, n, ray, taille):
        P = []
        for _ in range(n): b = r.uniform(v0, v1); vie = r.uniform(.18, .34); arr = min(b+vie*30, v1+1); x = S[int(round(A_de(arr)*16))]; q = x[1:4]+(x[4:7]-x[1:4])*r.uniform(.1, 1); w = unit(np.array([r.gauss(0, 1) for _ in range(3)]))*r.uniform(.5, 1)*ray; w[2] = -abs(w[2])*.6; f = 1-math.exp(-vie); P.append((q+w, -w/f, b, vie, r.uniform(.5, 1)*taille, Z3))
        gerbe(nom, nom[:5], P, 'FX_Forme_Eclat', 'MAT_FX_Etincelle', Gravite=0., Frein=1., Etirement=.9)
    aspire('FX_C1_Armement', 0, 5, 40, .8, .009); aspire('FX_C3_Charge', 38, 48, 300, 2.2, .015)
    for o in bpy.data.collections['FX_Mannequins'].objects: o['flash'] = 0.; k = o.name[9:11]; cles(o, 'flash', {'01': [(8, 0), (9, 1), (11, .8), (15, 0)], '02': [(25, 0), (26, 1), (29, .8), (34, 0)], '03': [(53, 0), (54, .7), (57, 1), (60, .45), (66, 0)]}[k])

# ------------------------------------------------------------------ set, lights, blade, compositor
def decor():
    r = random.Random(61)
    for i, (x, y, s) in enumerate(((-4.6, 2.2, .75), (-3.7, 3.1, .5), (-5.6, .4, .45), (2.2, 4.4, .9), (.7, 4.9, .55), (-1.8, 4.6, .7), (4.4, 2.2, .5), (-4.9, -3.4, .32), (-3.9, -5.4, .22), (2.9, -5.2, .18), (3.8, .6, .25), (-2.9, 2.6, .2))):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); q = [Vector([r.gauss(0, 1) for _ in range(3)]).normalized() for _ in range(9)]
        for v in bm.verts:
            for n in q: d = v.co.dot(n)-.72; v.co -= n*max(0, d)*.9
        me = bpy.data.meshes.new(f'FX_Rocher_{i}'); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials['MAT_Rocher']); o = bpy.data.objects.new(me.name, me); collection('FX_Decor').objects.link(o); o.location = (x, y, s*.18); o.scale = (s*r.uniform(.9, 1.4), s*r.uniform(.8, 1.2), s*r.uniform(.5, .8)); o.rotation_euler = (0, 0, r.uniform(0, 6))
    sprites('FX_Brume', 'FX_Decor', [(np.array([r.uniform(-6, 5), r.uniform(-5, 5), .35]), np.array([r.uniform(.05, .2), 0, 0]), -60-r.uniform(0, 60), 9., r.uniform(1.3, 2.3), r.uniform(0, 6), r.uniform(-.06, .06)) for _ in range(20)], 'MAT_FX_Brume', Frein=.05)
def lumieres(info):
    S = mesure.lire(); r = random.Random(67)
    def L(nom, col, p, coul, seq, rayon=.3): d = bpy.data.lights.new(nom, 'POINT'); d.color = noeuds.lin(coul)[:3]; d.shadow_soft_size = rayon; o = bpy.data.objects.new(nom, d); collection(col).objects.link(o); o.location = p; cles(d, 'energy', seq); return o
    o = L('FX_Lame_Lumiere', 'FX_Lame', (0, 0, 0), 'FF7A30', [(0, 0), (6, 40), (9, 140), (12, 70), (18, 12), (21, 60), (26, 220), (30, 100), (36, 12), (44, 70), (50, 150), (55, 300), (56, 0)]); P = lambda v: S[int(round(A_de(v)*16)),1:4]*.35+S[int(round(A_de(v)*16)),4:7]*.65; cles(o, 'location', [(v, tuple(P(v)+np.array([0, 0, .25]))) for v in range(0, 57)])
    for c, k, seq in (('C1', '01', [(8, 0), (9, 150), (11, 90), (17, 0)]), ('C2', '02', [(25, 0), (26, 280), (29, 160), (37, 0)])): L(f'FX_{c}_Lumiere', f'FX_{c}', Vector(plan(MANNEQUINS[k], info[k]['A']-.05, info[k]['A']+.05)[1])+Vector((-.1, -.3, .25)), 'FF8A3C', seq)
    E = [(57, 1900), (58, 1500), (59, 1000), (60, 750), (64, 620), (72, 300), (84, 120), (FIN, 60)]; f = lambda v: float(np.interp(v, [e[0] for e in E], [e[1] for e in E])); L('FX_C3_Lumiere', 'FX_C3', IMP+Vector((0, -.1, .8)), 'FF7A30', [(56, 0)]+[(v, f(v)*r.uniform(.82, 1.12)) for v in range(57, FIN+1)], .5); L('FX_C3_Lumiere_Coeur', 'FX_C3', IMP+Vector((0, 0, 1.8)), 'FFD9A0', [(56, 0), (57, 1300), (58, 600), (60, 0)], .8)
    for i, (v0, d, h) in enumerate(((60, .7, 1.7), (62, 1.35, 2.4), (64, 2.0, 3.3))): L(f'FX_C3_Geyser_{i+1}_Lumiere', 'FX_C3', (I[0], I[1]-d, h*.5), 'FF6A24', [(v0-1, 0), (v0, 340+110*i), (v0+4, 200+70*i), (v0+12, 0)])
def lame():
    B.lame(); o = bpy.data.objects['FX_Lame_Aura']; o.data.materials.clear(); o.data.materials.append(bpy.data.materials['MAT_FX_Aura'])
def compositeur():
    B.compositeur(); sc = SC(); g = sc.compositing_node_group; G = noeuds.Graphe(g); sc.frame_set(57); u = world_to_camera_view(sc, sc.camera, IMP+Vector((0, 0, .4))); d = g.nodes['Aberration']; src = d.inputs[0].links[0].from_socket
    b = G.n('CompositorNodeDBlur', {'Image': src, 'Samples': 5, 'Center': (u.x, u.y)}, name='Flou radial'); g.links.new(b.outputs[0], d.inputs[0]); s = b.inputs['Scale']
    for f, v in ((56, 1.), (57, 1.07), (58, 1.05), (59, 1.025), (61, 1.)): s.default_value = v; s.keyframe_insert('default_value', frame=f)

def construire():
    sc = SC(); B.nettoyer(); g = bpy.data.node_groups.get('GN_FX_Balistique')
    if g: bpy.data.node_groups.remove(g)
    noeuds.matieres(); shaders.tout(); sc.frame_set(0); B.temps(); B.decor(); B.camera(); B.formes(); objet('FX_Forme_Panneau', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], 'FX_Formes', uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o = bpy.data.objects['FX_Forme_Panneau']; o.hide_render = True; o.location.z = -20
    scene(); decor(); arcs(); sillage(); info = B.mannequins(); contacts(info); impact(); cratere(); geysers(); fissures(); lumieres(info); lame(); compositeur()
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = False; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 50; sc.eevee.taa_render_samples = 16; sc.render.use_motion_blur = False; sc.view_settings.view_transform = 'Standard'; sc.frame_set(0); print('objets', len(bpy.data.collections['COL_FX_Combo'].all_objects))
def fissures():
    """Slabs and crack geometry come from the blocking; the flat parts are replaced."""
    B.sol()
    for o in list(bpy.data.collections['FX_C3'].objects)+list(bpy.data.collections['FX_C2'].objects):
        if o.name.startswith('FX_C3_Cratere') or (o.name.startswith('FX_C3_Geyser') and o.name[-1] in 'abc' and 'MAT_FX_Plat' in [m.name for m in o.data.materials]) or (o.name.split('.')[0] in ('FX_C2_Onde', 'FX_C3_Onde') and 'MAT_FX_Plat' in [m.name for m in o.data.materials]): bpy.data.objects.remove(o)
    o = bpy.data.objects['FX_C3_Fissures']; props(o, chaleur=1.); cles(o, 'chaleur', [(57, 1.25), (64, 1.), (74, .62), (84, .38), (FIN, .22)])
    choc()
def choc():
    r = random.Random(3); V, F = [], []
    for i in range(90): a = r.uniform(0, 6.283); w = r.uniform(.003, .028); r0 = r.uniform(1.3, 3.4); b = len(V); V += [(r0*math.cos(a), r0*math.sin(a), 0), (12*math.cos(a-w), 12*math.sin(a-w), 0), (12*math.cos(a+w), 12*math.sin(a+w), 0)]; F.append((b, b+1, b+2))
    o = B.fx(objet('FX_C3_Choc', V, F, 'FX_C3', ['MAT_FX_Plat_Sombre']), 0., 1., 1.); o.location = vers(IMP+Vector((0, 0, .4)), -7); o.rotation_euler = camera_rot(); visible(o, 56, 57)
