"""angles.py [-- clips] : smallest angle of the elbows and knees of every clip, from the gestures alone (no chain, no bake). Under SEUIL the forearm lies on the arm and the elbow looks sawn off."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'commun')]
import clips as C, rig as G
SEUIL = 60.; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; G.squelette(); rate = []
for n, (f, du, *_) in C.CLIPS.items():
    if a and n not in a: continue
    T = {}
    for i in range(0, round(du * 60) + 1, 2):
        G.poser(C.place(f(i / 60)))
        for k, x in G.poser.angle.items(): T.setdefault(k, []).append((x, i / 60))
    for k, l in T.items():
        b = [t for x, t in l if x < SEUIL]; m = min(l); print(f'{n:12s} {k:8s} {m[0]:4.0f} a {m[1]:5.2f} s' + (f'   SOUS {SEUIL:.0f} : {len(b) / 30:.2f} s, de {b[0]:.2f} a {b[-1]:.2f}' if b else ''))
        if b: rate.append((n, k))
print('ANGLES', 'bons' if not rate else f'sous {SEUIL:.0f} : {rate}'); sys.exit(bool(rate))
