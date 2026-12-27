"""Bones and motion shared by the monsters. A pose is {bone: (position, rotation away from rest)} in the space of the creature, worked out by the monster's own rig.py, then written on the bones frame by frame: no constraint, ready for export.
A skeleton is {bone: (parent or None, head, tail)}, parents first."""
import bpy, math
from mathutils import Vector as V, Matrix, Quaternion
I3 = Matrix.Identity(3); IPS = 60; FOUET = 15      # radians per second, the fastest a strip swings
def Rx(a): return Matrix.Rotation(math.radians(a), 3, 'X')                      # > 0: what is in front goes down
def Ry(a): return Matrix.Rotation(math.radians(a), 3, 'Y')
def Rz(a): return Matrix.Rotation(math.radians(a), 3, 'Z')                      # > 0: turns to its left
def rot(p=0, r=0, l=0): return Rz(l) @ Rx(p) @ Ry(r)                            # pitch, roll, yaw
def cadre(d, axe): d = d.normalized(); x = (axe - d * axe.dot(d)).normalized(); return Matrix((x, d, x.cross(d))).transposed()
def ik(S, C, a, b, pole):
    """Two bones a and b from S to C, bent towards pole. Returns the joint in the middle and the end really reached."""
    d = C - S; l = min(max(d.length, abs(a - b) + 1e-3), (a + b) * .9985); d.normalize(); x = (a * a + l * l - b * b) / (2 * l); p = (pole - d * pole.dot(d)).normalized(); return S + d * x + p * math.sqrt(max(a * a - x * x, 0)), S + d * l
def membre(S, C, s0, e0, c0, pole, pole0):
    """A limb of two bones from S to C, bent towards pole; s0, e0, c0, pole0: the same at rest. Returns the joint in the middle, the end really reached and the rotation of each bone.
    Both bones roll with the hinge of the limb (whole limb x pole). Never with the pole seen from each bone: a bone that swings past the pole would then flip by 180 degrees in one image."""
    E, W = ik(S, C, (e0 - s0).length, (c0 - e0).length, pole); n, n0 = (C - S).cross(pole), (c0 - s0).cross(pole0); return E, W, *(cadre(d, n) @ cadre(r, n0).transposed() for d, r in ((E - S, e0 - s0), (W - E, c0 - e0)))

def pchip(T, Y, t, periode=None):
    """Monotone cubic through the keys: never overshoots."""
    if periode: t = T[0] + (t - T[0]) % periode; T = [T[-1] - periode] + list(T) + [T[0] + periode, T[1] + periode]; Y = [Y[-1]] + list(Y) + [Y[0], Y[1]]
    n = len(T)
    if t <= T[0]: return Y[0]
    if t >= T[-1]: return Y[-1]
    def pente(k):
        if k in (0, n - 1): return 0
        h0, h1 = T[k] - T[k - 1], T[k + 1] - T[k]; d0, d1 = (Y[k] - Y[k - 1]) / h0, (Y[k + 1] - Y[k]) / h1; return 0 if d0 * d1 <= 0 else 3 * (h0 + h1) / ((2 * h1 + h0) / d0 + (h1 + 2 * h0) / d1)
    i = max(k for k in range(n - 1) if T[k] <= t); h = T[i + 1] - T[i]; u = (t - T[i]) / h; return Y[i] * (2 * u ** 3 - 3 * u * u + 1) + pente(i) * h * (u ** 3 - 2 * u * u + u) + Y[i + 1] * (3 * u * u - 2 * u ** 3) + pente(i + 1) * h * (u ** 3 - u * u)
class Pistes:
    """{parameter: [(time, number or tuple)]}. With a period, do not repeat the first key at the end."""
    def __init__(s, d, periode=None): s.d, s.p = {k: v if isinstance(v, list) else [(0, v), (1e-3, v)] for k, v in d.items()}, periode
    def __call__(s, t):
        o = {}
        for n, K in s.d.items(): T = [k[0] for k in K]; Y = [k[1] for k in K]; o[n] = tuple(pchip(T, [y[i] for y in Y], t, s.p) for i in range(len(Y[0]))) if isinstance(Y[0], tuple) else pchip(T, Y, t, s.p)
        return o

def armature(o, OS, nom):
    a = bpy.data.armatures.new(nom); r = bpy.data.objects.new(nom, a); bpy.context.scene.collection.objects.link(r); bpy.context.view_layer.objects.active = r; bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, h, q) in OS.items(): b = a.edit_bones.new(n); b.head, b.tail = h, q; b.align_roll(V((0, -1, 0)) if abs((q - h).normalized().y) < .9 else V((0, 0, 1))); b.parent = a.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); m = o.modifiers.new('Os', 'ARMATURE'); m.object = r; o.parent = r
    for b in r.pose.bones: b.rotation_mode = 'QUATERNION'
    vides = [g.name for g in o.vertex_groups if g.name not in OS]; assert not vides, vides; return r
def ecrire(r, OS, pose, f, echelle={}):
    """Writes a pose as keys at frame f. echelle: {bone: scale}, for a heart that beats."""
    A = r.data.bones; monde = {}
    for n, (par, _, _) in OS.items():
        p, q = pose[n]; B = A[n].matrix_local; m = Matrix.Translation(p) @ (q @ B.to_3x3()).to_4x4(); monde[n] = m; pb = r.pose.bones[n]; b = B.inverted() @ m if not par else (A[par].matrix_local.inverted() @ B).inverted() @ monde[par].inverted() @ m; k = b.to_quaternion(); avant = pb.get('q')
        if avant and Quaternion(avant).dot(k) < 0: k.negate()
        pb['q'] = tuple(k); pb.rotation_quaternion = k; pb.location = b.to_translation(); pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
        if n in echelle: pb.scale = (echelle[n],) * 3; pb.keyframe_insert('scale', frame=f)

class Chaines:
    """Tail, tufts, hanging strips: points on springs that follow the bone they start from. L = [(bones, rest points, parent bone, stiffness 1/s2, damping 1/s, weight m/s2)]. A stiff chain comes back to its shape, a strip (stiffness 0) only hangs."""
    def __init__(s, L, OS, heurte=None): s.L, s.OS, s.p, s.v, s.q, s.heurte = L, OS, None, None, {}, heurte      # heurte(pose): [(a, b, radius)], thighs and shins that a cloth does not go through
    def but(s, pose, monde, noms, P, par, forme):
        """Where the chain would be if it were rigid; forme: extra rotations of each bone (pitch, yaw)."""
        q, r = pose[par]; h = s.OS[par][1]; a = monde + q + r @ (P[0] - h); o = [a]; R = r
        for k in range(len(P) - 1):
            if forme: R = R @ rot(forme[k][0], 0, forme[k][1])
            o.append(o[-1] + R @ (P[k + 1] - P[k]))
        return o
    def pas(s, pose, monde, dt, formes={}, sol=.012):
        """Moves everything by dt and adds the bones of the chains to the pose. monde: where the creature is, for a cycle that runs on the spot."""
        B = [s.but(pose, monde, n, P, par, formes.get(n[0])) for n, P, par, *_ in s.L]
        if s.p is None: s.p = [[x.copy() for x in b] for b in B]; s.v = [[V() for _ in b] for b in B]; s.monde = monde.copy(); s.B = B
        h = dt / 4; durs = [(a + monde, b + monde, r) for a, b, r in s.heurte(pose)] if s.heurte else ()
        for i, (noms, P, par, raide, amorti, poids) in enumerate(s.L):
            p, v = s.p[i], s.v[i]; lon = [(P[k + 1] - P[k]).length for k in range(len(P) - 1)]
            for j in range(4):
                u = (j + 1) / 4; b = [x.lerp(y, u) for x, y in zip(s.B[i], B[i])]; vb = (B[i][0] - s.B[i][0]) / dt; av = [x.copy() for x in p]; p[0] = b[0]
                for k in range(1, len(p)):
                    v[k] += ((b[k] - p[k]) * raide * (1 - .55 * k / len(p)) + V((0, 0, -poids)) - (v[k] - vb) * amorti) * h
                    if not raide: w = v[k] - vb; v[k] = vb + w * min(1, FOUET * sum(lon[:k]) / max(w.length, 1e-6))      # the air holds a strip back: without it, 7 cm of bark crack like a whip, 140 degrees in one image
                    p[k] = p[k] + v[k] * h
                for _ in range(8):
                    for k in range(len(lon)): d = p[k + 1] - p[k]; e = d * (1 - lon[k] / max(d.length, 1e-6)); (p.__setitem__(k + 1, p[k + 1] - e) if k == 0 else (p.__setitem__(k, p[k] + e * .3), p.__setitem__(k + 1, p[k + 1] - e * .7)))
                    p[0] = b[0]
                    for k in range(1, len(p)): p[k].z = max(p[k].z, sol)
                if durs and not raide:
                    for k in range(1, len(p)):
                        for a, c, r in durs:
                            e = c - a; q = a + e * min(max((p[k] - a).dot(e) / e.length_squared, 0), 1); w = p[k] - q
                            if 1e-6 < w.length < r: p[k] = q + w * (r / w.length)
                for k in range(1, len(p)): v[k] = (p[k] - av[k]) / h
        s.B = B
        for i, (noms, P, par, raide, *_) in enumerate(s.L):
            q = pose[par][1]
            for k, n in enumerate(noms):
                a, b = (x - monde for x in s.p[i][k:k + 2]); d = P[k + 1] - P[k]; q = (q @ d).rotation_difference(b - a).to_matrix() @ q
                if not raide and n in s.q: u = s.q[n]; q = ((u @ d).rotation_difference(b - a) @ u.to_quaternion()).slerp(q.to_quaternion(), .1).to_matrix()      # a strip swings everywhere, even opposite to its parent, where the shortest turn flips: it turns from where it was, and comes back to its parent little by little
                s.q[n] = q; pose[n] = (a, q)
        return pose

def clip(r, OS, chaines, nom, f, duree, boucle, vitesse=0., avance=lambda t: 0., coeur=lambda t: 1., formes=lambda t: {}, amorce=4, fondu=.4, repos=None, part=True, sol=.012, heurte=None):
    """One action at 60 images per second. f(t) gives the pose, vitesse is how fast the creature walks in the game, avance(t) how far a leap has carried it (root stays in place, the code of the game moves it).
    A loop is simulated `amorce` times before being written, then the end of the chains melts into what came before the start: no jump. repos: the pose that a clip played once leaves from and comes back to; part=False: it only comes back to it (a creature that appears). sol: height that the strips do not go through, far below for a creature that comes out of the ground. Returns the poses."""
    ac = bpy.data.actions.new(nom); r.animation_data_create(); r.animation_data.action = ac; n = round(duree * IPS); assert abs(n / IPS - duree) < 1e-6, nom; d = 1 / IPS; C = Chaines(chaines, OS, heurte); libres = [x for c in chaines for x in c[0]]; avant, out = {}, []
    sens = {}
    def fondre(p, k, c, w):
        """Strip k, share w of the way from p[k] to c. The turn between the two keeps its side from one image to the next: the shortest one jumps when a strip swings through half a turn."""
        if not w: sens.pop(k, None); return
        q = p[k][1].to_quaternion(); e = q.inverted() @ c[1].to_quaternion()
        if e.dot(sens.get(k, Quaternion())) < 0: e.negate()
        sens[k] = e.copy(); a = math.acos(max(-1, min(1, e.w))); e = Quaternion((math.cos(a * w), *(V(e[1:]) * (math.sin(a * w) / math.sin(a))))) if math.sin(a) > 1e-6 else Quaternion()
        p[k] = (p[k][0].lerp(c[0], w), (q @ e).to_matrix())
    for pb in r.pose.bones: pb.pop('q', None)
    for i in range(-amorce * n if boucle else -60, n + 1):
        t = (i % n) * d if boucle else max(i, 0) * d; p = C.pas(f(t), V((0, -vitesse * i * d - (0 if boucle else avance(t)), 0)), d, formes(t), sol)
        if boucle:
            avant[i] = {k: p[k] for k in libres}; w = max(0, (i - n * (1 - fondu)) / (n * fondu)); w = w * w * (3 - 2 * w)
            if i > 0 and w: p.update({k: (p[k][0].lerp(avant[i - n][k][0], w), p[k][1].to_quaternion().slerp(avant[i - n][k][1].to_quaternion(), w).to_matrix()) for k in libres})
        if repos and i >= 0:
            for k in p:      # the chains take their time, the body does not: its feet are on the ground
                w = max(1 - lisse(t, 0, .2) if part else 0, lisse(t, duree - (.7 if k in libres else .2), duree))
                if k in libres: fondre(p, k, repos[k], w)
                elif w: p[k] = (p[k][0].lerp(repos[k][0], w), p[k][1].to_quaternion().slerp(repos[k][1].to_quaternion(), w).to_matrix())
        if i >= 0: ecrire(r, OS, p, i, {'coeur': coeur(t)} if 'coeur' in OS else {}); out.append(p)
    ac.use_fake_user = True; ac.use_frame_range = True; ac.frame_start, ac.frame_end = 0, n
    print('CLIP', nom, n, 'images, ecart entre la premiere et la derniere %.2f mm' % (1000 * max((out[0][k][0] - out[-1][k][0]).length for k in OS))); return out

def lisse(x, a=0., b=1.): x = min(max((x - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)
def foulee(p, d, av, ar, haut, roule, plie, doigts, long=.19):
    """One foot over one stride. p: phase since it touched the ground; d: share of the stride spent on the ground, where it slides back from av to ar at a steady speed, so it never skates.
    roule: tilt when it leaves the ground; plie: tilt when folded in the air; doigts: fingers trailing, long: their length, so that they do not scrape. Returns (y, z, tilt, fingers)."""
    p %= 1
    if p < d: u = p / d; return av + (ar - av) * u, 0., roule * lisse(u, .5) - 7 * (1 - lisse(u, 0, .16)), 0.
    s = (p - d) / (1 - d); v = (ar - av) / d * (1 - d) * .55; y = ar * (2 * s ** 3 - 3 * s * s + 1) + v * (s ** 3 - 2 * s * s + s) + av * (3 * s * s - 2 * s ** 3) + v * (s ** 3 - s * s)
    f = pchip((0, .28, .80, 1), (0, doigts, -14, 0), s); return y, haut * math.sin(math.pi * s ** .85) + long * math.sin(math.radians(max(f, 0))) + .055 * math.sin(math.radians(max(-f, 0))), pchip((0, .32, .82, 1), (roule, plie, -7, -7), s), f
