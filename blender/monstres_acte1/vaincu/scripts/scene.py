"""scene.py : commun/scene.py seen from the other side. The shield hides the creature from its left, where the common cameras stand: `suivi` and `profil` move to its right, a little closer, and the light with them. Same arguments, monster included."""
import os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'commun', 'scene.py'); s = open(f).read()
for a, b in (('dict(suivi=75, profil=-60)', 'dict(suivi=-60, profil=-60)'), ('suivi=V((2.3, -2.9, .75))', 'suivi=V((-2.3, -2.9, .75))'), ('profil=V((4.2, 0, .25))', 'profil=V((-4.2, 0, .25))'), ("(1.2 if nom == 'Attaque' else .92)", "(.90 if nom == 'Attaque' else .74)")): assert a in s, a; s = s.replace(a, b)
exec(compile(s, f, 'exec'), {'__file__': f, '__name__': '__main__'})
