"""Les racines pales qui ferment la sortie du lac, le sceau de lune qu'elles serrent, et l'anneau brise de l'elite. Blender 5.2, sans fenetre :
  Blender -b --python barrage.py -- [voir] [fbx]      (ORC_DEPOT : dossier du jeu)
Le bois pousse comme dans la gorge (bois.py). Tout est deja tranche par le plan de la lame : ferme, on ne voit rien ; au coup, chaque morceau tombe ou se couche dans le shader (Acte1_Coupe.hlsl).
Metres ; x a droite, y vers la sortie, z haut ; origine au sol, au milieu du passage. L'orc fait .9 m a ce moment.
UV3 : pivot x, y du morceau. UV4 : pivot z ; au-dessus de 0 il tombe, au-dessous il se couche autour de son pied (hasard de .1 a 1)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bois import *
from lieux import cuire
import bpy
RS, ZS = 1.02, 2.25                                                                   # the seal: radius, height of its middle
PENTE = np.radians(17); NC = np.array([-np.sin(PENTE), 0, np.cos(PENTE)]); KC = NC@np.array([0, 0, 1.95])      # the plane of the blade; same numbers in Acte1_Coupe.hlsl

def ecarte(P, r):
    """No strand goes through the seal: those that would are pushed to its rim and hug it."""
    P = np.array(P, float); q = P[:, [0, 2]]-[0, ZS]; d = np.linalg.norm(q, axis=1); lim = RS+r*.80; f = np.where(d < lim, lim/np.maximum(d, .05), 1); P[:, 0], P[:, 2] = q[:, 0]*f, q[:, 1]*f+ZS; return P
def tige(S, A, r, y, n=22, embrasse=True, **k):
    """A strand through these (x, z), woven in front of and behind the others."""
    h = S.h; A = np.array(A, float); t = np.linspace(0, 1, len(A)); T = np.linspace(0, 1, n); g = h.random()*50; X = np.interp(T, t, A[:, 0]); Zz = np.interp(T, t, A[:, 1])
    for _ in range(2): X[1:-1] = (X[:-2]+X[1:-1]*2+X[2:])/4; Zz[1:-1] = (Zz[:-2]+Zz[1:-1]*2+Zz[2:])/4
    b = lambda s, f: np.array([bruit(np.array([[x*f, g, s]]))[0] for x in T]); X = X+(b(1., 4.)*.55+b(2., 9)*.20)*np.sin(np.pi*np.clip(T*1.15, 0, 1))**.5; Zz = Zz+b(3., 4.)*.30*np.sin(np.pi*T); Y = y*np.sin(T*np.pi*h.uniform(1.6, 3.2)+h.random()*6.3)*.8+y*.35+b(4., 5)*.16
    P = np.stack([X, Y, Zz], 1); R = np.interp(T, np.linspace(0, 1, len(r)), r); P = ecarte(P, R) if embrasse else P; return S.brin(P, R, tors=h.normal()*.45, amp=.23, noeuds=int(h.random() < .9), **k)
def mur():
    S = Piece('Barrage', g=23, detail=.86); h = S.h
    def pied(X, r, nb, devant=True):                                                  # their feet run out over the ground, most of them towards the player
        for k in range(nb):
            a = h.uniform(-2.8, -.35) if devant and k < nb-1 else h.uniform(.4, 2.7); d_ = np.array([np.cos(a), np.sin(a), 0]); P, Q = ramper(h, X[2]+d_*r*.4+Z*h.uniform(.05, .45), d_*.35-Z*.6, r*h.uniform(.36, .66), h.uniform(1.1, 2.9), boucle=h.uniform(0, .25)*(h.random() < .4), evase=True); S.brin(P, Q, tors=h.normal()*.5, bout='pointe')
    for i, x in enumerate((-6.6, -5.7, -4.9, -4.1, 4.2, 5.0, 5.9, 6.7)):              # the thick ones, on both sides, that lean over the way
        r = h.uniform(.34, .50); s = -np.sign(x); haut = h.uniform(7, 8.8); o = h.uniform(.5, 1.0); X, R = tige(S, [(x+s*.25, -.4), (x, .9), (x-s*o*.55, 2.6), (x+s*o*.4, 4.5), (x+s*o*2.0, 6.2), (x+s*o*3.6, haut)], [r*1.55, r*1.1, r*.85, r*.72, r*.55, r*.12], (.32 if i % 2 else -.28), 30); pied(X, r, 3)
    for i, (x0, s, rho, x1, z1, r) in enumerate(((-3.2, -1, 1.45, 3.4, 6.6, .31), (3.4, 1, 1.40, -3.0, 6.9, .33), (-1.5, -1, 1.12, 1.9, 5.4, .22), (1.3, 1, 1.12, -2.2, 5.6, .24), (-4.6, -1, 2.15, 4.8, 5.8, .27), (4.4, 1, 2.05, -4.9, 6.2, .25), (.55, -1, 1.28, 2.6, 7.4, .20), (-.45, 1, 1.24, -3.8, 7.6, .21), (-2.4, -1, 1.85, .7, 7.9, .24), (2.5, 1, 1.75, -.4, 8.2, .23), (-3.7, -1, 2.75, 1.4, 6.0, .19), (3.9, 1, 2.70, -1.2, 5.7, .20))):      # they rise from the ground, swell round the seal and cross above it: lozenges
        b = s*rho; X, R = tige(S, [(x0, -.35), (x0*.8+b*.2, .75), (b, ZS-.35), (b*.92, ZS+.75), (b*.25+x1*.12, ZS+1.75+rho*.35), (x1*.62, (ZS+1.9+z1)/2+.2), (x1, z1)], [r*1.45, r*1.08, r, r*.92, r*.8, r*.55, r*.07], (-.42, .30, -.12, .44)[i % 4], 34); pied(X, r, 2 if i < 8 else 1)
    for i, (x0, x1, creux, z1, r) in enumerate(((-4.4, 2.2, .75, 2.6, .20), (4.6, -2.0, .60, 2.9, .19), (-2.9, 3.6, .38, 1.9, .15), (3.2, -3.4, .95, 2.3, .16), (-6.6, -1.2, 1.7, 4.2, .21), (6.6, 1.3, 1.9, 4.4, .22), (-6.9, -2.2, 3.2, 5.6, .18), (6.9, 2.0, 3.0, 5.9, .19))):      # those that sag under the seal and climb again
        X, R = tige(S, [(x0+np.sign(x0)*1.9, creux+2.3), (x0, creux+1.3), (x0*.62+x1*.38, creux+.25), (x0*.35+x1*.65, creux), (x1*.92, creux+.6), (x1*1.05, z1), (x1*.8, z1+.9)], [r*1.3, r*1.2, r, r*.92, r*.8, r*.5, r*.08], (-.55, .42, -.40, .30)[i % 4], 28)
    for a0, a1, r, c in ((2.75, 4.35, .15, .90), (-.95, .75, .165, .88), (.75, 2.15, .13, .93), (4.35, 5.55, .14, .90), (1.75, 3.05, .085, .80), (-.2, .95, .075, .78), (3.7, 4.9, .08, .82)):      # the fingers: they go round the seal and bite on its rim
        a = np.linspace(a0-.55, a1+.55, 16); q = np.linspace(0, 1, 16); ra = RS*c+.62*np.abs(q*2-1)**3.2+r*.2; y = -.27-r*.35+.42*np.abs(q*2-1)**2.4; g = h.random()*30; w = np.array([bruit(np.array([[x*3, g, 0]]))[0] for x in q])*.10
        S.brin(np.stack([np.cos(a)*(ra+w), y, ZS+np.sin(a)*(ra+w)], 1), np.interp(q, [0, .25, .75, 1], [r*1.25, r, r*.85, r*.35]), tors=.6, amp=.14, bout='pointe')
    for i in range(16):                                                               # twigs that hang or stick out
        x = h.uniform(-5.6, 5.6); z = h.uniform(1.2, 6.4)
        if np.hypot(x, z-ZS) < RS+.35: continue
        branche(S, (x, h.uniform(-.55, .1), z), nrm([h.normal()*.8, -h.uniform(.2, 1.), h.normal()*.8]), h.uniform(.035, .075), h.uniform(.7, 1.7), h, 1, casse=.3, monte=-.02, coude=.8)
    return S.fini()
def sceau():
    """A lens of moonstone, chipped at the rim."""
    h = np.random.default_rng(3); na, r = 128, np.r_[0, np.linspace(.06, .90, 20), .94, .97, .99, 1.0]; a = np.linspace(0, 2*np.pi, na+1); cr = np.array([[np.cos(x), np.sin(x)] for x in a]); f = fbm(np.c_[cr*2.2, 0*a], 1., 4, 3); f = np.where(np.arange(na+1) == na, f[0], f); eb = 1-.030*np.maximum(0, f*2.2-.2)-.012*np.abs(fbm(np.c_[cr*7, 0*a], 1., 9, 2)); eb[-1] = eb[0]
    V, U, W = [], [], []
    for face, prof in ((1, .22), (0, .10)):
        for q in r:
            y = prof*np.sqrt(max(0, 1-(q*.985)**2))+.055*(1-max(0, (q-.94)/.06)**2); R = RS*q*np.where(q > .5, 1-(1-eb)*((q-.5)/.5), 1); V.append(np.stack([cr[:, 0]*R, np.full(na+1, -y if face else y), cr[:, 1]*R+ZS], 1)); U.append(cr*q*.5+.5); W.append(np.full(na+1, float(face)))
    n = na+1; m = len(r); i = (np.arange(m-1)[:, None]*n+np.arange(na)).ravel(); F = np.concatenate([np.stack([i, i+n, i+n+1], 1), np.stack([i, i+n+1, i+1], 1)]); G = F[:, ::-1]+m*n; j = np.arange(na)+(m-1)*n; T = np.concatenate([np.stack([j, j+m*n, j+m*n+1], 1), np.stack([j, j+m*n+1, j+1], 1)]); F = np.concatenate([F, G, T]); P = np.concatenate(V); F = F[np.linalg.norm(np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]), axis=1) > 1e-9]
    N = normales(P, F); N = -N if (N*(P-[0, 0, ZS]))[:, 1].sum() < 0 else N; F = F if ((np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]])*N[F[:, 0]]).sum(1)).sum() > 0 else F[:, ::-1]
    for k in range(2*m): N[k*n] = N[k*n+na] = nrm(N[k*n]+N[k*n+na])
    k = len(P); return [P, N, np.tile([.5, 1, .5, 1.], (k, 1)), np.concatenate(U), np.stack([np.concatenate(W), np.ones(k)], 1), F]
def anneau():
    """What is left of a ring of moonstone: uneven pieces, a wide gap low on the right. Origin at its middle, for a monster 2.3 m tall."""
    h = np.random.default_rng(12); L = []; a = -.9
    for l, trou in ((.36, .16), (.50, .12), (.24, .22), (.44, .10), (.30, .13), (.56, .15), (.20, .12), (.42, .26), (.27, .12), (.38, .14), (.16, .5)):
        v, f = boule(3); p = v/((np.abs(v)**7).sum(1)**(1/7))[:, None]; c = a+l/2
        for _ in range(5): d = nrm(h.normal(size=3)*[1, 1, .35]); e = p@d-h.uniform(.92, 1.15); p = p-np.outer(np.maximum(e, 0), d)
        g = h.random()*40; p = p*(1+.10*fbm(v, 1.6, g, 3))[:, None]; e0, e1 = h.normal()*.09, h.normal()*.09; an = c+p[:, 0]*l/2+p[:, 1]*np.where(p[:, 0] > 0, e1, e0); ra = .66+h.normal()*.020+p[:, 1]*h.uniform(.044, .068); q = np.stack([np.cos(an)*ra, p[:, 2]*.024, np.sin(an)*ra], 1); N = normales(q, f)
        if (N*(q-q.mean(0))).sum() < 0: f = f[:, ::-1]; N = -N
        k = len(q); o = q.mean(0); L.append((q, N, np.tile([.5, 1, h.random(), 1.], (k, 1)), np.stack([an/6.2832, p[:, 1]*.5+.5], 1), np.tile([1., 1.], (k, 1)), f, np.tile([o[0], o[1]], (k, 1)), np.stack([np.full(k, o[2]), np.full(k, h.uniform(.1, 1))], 1))); a += l+trou
    n = np.cumsum([0]+[len(x[0]) for x in L]); return [np.concatenate([x[i]+(n[j] if i == 5 else 0) for j, x in enumerate(L)]) for i in range(8)]

# ------------------------------------------------------------------ the cut
def trancher(R, plus=None):
    """Every triangle on one side or the other, the faces of the cut closed with pale heart wood; then each separate piece gets its pivot. plus: more columns, never blended across the cut."""
    P, N, C, U, W, F = R[:6]; X = np.c_[P, N, C, U, W]; X = X if plus is None else np.c_[X, plus]; D = P@NC-KC; out = []; morceaux = 0
    for s in (1, -1):
        d = D*s; pos = d[F] > 0; nb = pos.sum(1); V = [X]; T = [F[nb == 3]]; n = len(X); seg = []
        for k in (1, 2):
            f = F[nb == k]; q = pos[nb == k]; seul = np.argmax(q if k == 1 else ~q, 1); i = np.arange(len(f)); a, b, c = f[i, seul], f[i, (seul+1) % 3], f[i, (seul+2) % 3]; tb, tc = d[a]/(d[a]-d[b]), d[a]/(d[a]-d[c]); B_ = X[a]+(X[b]-X[a])*tb[:, None]; C_ = X[a]+(X[c]-X[a])*tc[:, None]; B_[:, 14:] = np.where(tb[:, None] < .5, X[a, 14:], X[b, 14:]); C_[:, 14:] = np.where(tc[:, None] < .5, X[a, 14:], X[c, 14:]); V += [B_, C_]; ib, ic = n+i, n+len(f)+i; n += 2*len(f)
            T += [np.stack([a, ib, ic], 1)] if k == 1 else [np.stack([ib, b, c], 1), np.stack([ib, c, ic], 1)]; seg.append(np.stack([ib, ic] if k == 1 else [ic, ib], 1))
        V = np.concatenate(V); T = np.concatenate(T); seg = np.concatenate(seg)
        cle = np.unique(np.round(V[:, :3], 4), axis=0, return_inverse=True)[1].ravel(); lab = np.arange(cle.max()+1)
        def unir(E):
            while True:
                m = lab[E].min(1); av = lab.copy(); [np.minimum.at(lab, E[:, j], m) for j in range(E.shape[1])]; lab[:] = lab[lab]
                if (av == lab).all(): break
        unir(cle[seg]); grp = lab[cle[seg[:, 0]]]; caps, ct = [], []                    # one cap for each closed line
        for g in np.unique(grp):
            e = seg[grp == g]; pts = V[e.ravel()]; m = pts.mean(0); base = V[np.r_[e[:, 0], e[:, 1]]].copy(); k = len(e); o = n+sum(len(c) for c in caps); bloc = np.r_[base, m[None]]; bloc[:, 3:6] = -s*NC; bloc[:, 6] = .93; bloc[-1, 6] = .86; bloc[:, 7] = 1; u = bloc[:, :3]@np.array([[np.cos(PENTE), 0, np.sin(PENTE)], [0, 1, 0]]).T; bloc[:, 10:12] = u*.6; bloc[:, 12] = 0 if W[:, 0].max() < .5 else -1; caps.append(bloc); t = np.stack([np.arange(k), np.arange(k)+k, np.full(k, 2*k)], 1)
            x = np.cross(bloc[t[:, 1], :3]-bloc[t[:, 0], :3], bloc[t[:, 2], :3]-bloc[t[:, 0], :3])@(-s*NC); t[x < 0] = t[x < 0][:, ::-1]; ct.append(t+o)
        V = np.concatenate([V]+caps); T = np.concatenate([T]+ct); ut = np.unique(T); inv = np.zeros(len(V), int); inv[ut] = np.arange(len(ut)); V, T = V[ut], inv[T]
        cle = np.unique(np.round(V[:, :3], 4), axis=0, return_inverse=True)[1].ravel(); lab = np.arange(cle.max()+1); unir(cle[T]); grp = lab[cle]; piv = np.zeros((len(V), 4)); h = np.random.default_rng(7+s)
        for g in np.unique(grp):
            w = grp == g; q = V[w, :3]; bas = q[:, 2].min(); tombe = s > 0 or bas > .5; o = q.mean(0) if tombe else np.r_[q[q[:, 2] < bas+.35][:, :2].mean(0), 0.]; piv[w] = np.r_[o, (1 if tombe else -1)*h.uniform(.1, 1)]; morceaux += 1
        out.append((V, T, piv))
    n0 = trancher.n0 = len(out[0][0]); V = np.concatenate([o[0] for o in out]); T = np.concatenate([out[0][1], out[1][1]+n0]); Q = np.concatenate([o[2] for o in out]); print('tranche', len(T), 'triangles', morceaux, 'morceaux'); return [V[:, :3], nrm(V[:, 3:6]), V[:, 6:10], V[:, 10:12], V[:, 12:14], T, Q[:, :2], Q[:, 2:]]+([] if plus is None else [V[:, 14:]])
def objet(nom, R):
    P, N, C, U, W, F, U3, U4 = R[:8]; a = P[F]; env = ((np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0])*N[F].mean(1)).sum(1) < 0).mean(); me = bpy.data.meshes.new(nom); me.from_pydata(P.tolist(), [], F.tolist()); me.validate(); me.update(); co = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
    co.data.foreach_set('color_srgb', np.clip(C[li], 0, 1).ravel()); [me.uv_layers.new(name=n).data.foreach_set('uv', x[li].ravel()) for n, x in (('UV', U), ('UV2', W), ('UV3', U3), ('UV4', U4), *[('UV5', x) for x in R[8:]])]; me.normals_split_custom_set_from_vertices(N.tolist()); me.materials.append(bpy.data.materials.get(nom) or bpy.data.materials.new(nom)); o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o); print(f'{nom:10s} {len(F)} triangles {len(P)} points {np.round(P.min(0), 2)} a {np.round(P.max(0), 2)} a l envers {env:.3f}', flush=True); return o
if __name__ == '__main__':
    quoi = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
    M = mur(); cuire([M], False); L = [('Barrage', trancher(M.R)), ('Sceau', trancher(sceau())), ('Anneau', anneau())]; [objet(n, r) for n, r in L]; os.makedirs(TR, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=TR+'/barrage.blend')
    if 'fbx' in quoi:
        f = DEPOT+'/Assets/Orc/Modele/Acte1_Barrage.fbx'; bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='OFF', use_tspace=False, colors_type='SRGB', prioritize_active_color=True, bake_anim=False, path_mode='STRIP')
        b = open(f, 'rb').read()
        for x in {os.path.abspath(TR+'/barrage.blend').encode(), os.path.expanduser('~').encode()}: b = b.replace(x, b'/'+b'_'*(len(x)-1))
        open(f, 'wb').write(b); assert os.path.expanduser('~').encode() not in b; print('FBX', len(b)//1024, 'Ko')
    if 'voir' in quoi:
        sc = bpy.context.scene; bpy.data.objects['Anneau'].location = (0, -1.2, 5.2); sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'MATCAP'; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = 'BOTH'; sc.display.shading.color_type = 'SINGLE'; cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, -11, 2.9); cam.rotation_euler = (np.radians(90), 0, 0); cam.data.lens = 30; sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.render.filepath = TR+'/barrage.png'; bpy.ops.render.render(write_still=True)
