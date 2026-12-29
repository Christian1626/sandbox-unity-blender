"""scene.py -- gardien <jeu6 | jeu16 | suivi | profil | contre> <clip> <output prefix> <first> <last> <step> [width] [samples; 0: EEVEE] : commun/scene.py for a giant. The orc stands in every shot, the ground and the mist are wider, the cameras further; jeu6 and jeu16: the player's camera with the boss 6 and 16 metres in front of the orc.
The dark patch that grows on the ground is only a stand-in for the warning drawn by the game: clips.SOL says where and when."""
import os, sys, math; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, '..', '..', 'commun')]
import clips as C
i = sys.argv.index('--') + 2; plan = sys.argv[i]; nom = sys.argv[i + 1]; sx, sy, sr, s0, s1 = C.SOL.get(nom, (0, 0, 0, 0, 0))
if plan.startswith('jeu'): d = float(plan[3:]); sys.argv[i] = 'jeu'; C.PLACE = {n: (C.SOL[n][0] if n in C.SOL and d < 9 else 0, -d, 0) for n in C.CLIPS}
f = os.path.join(ICI, '..', '..', 'commun', 'scene.py'); s = open(f).read()
for a, b in (("if plan == 'jeu':\n", "if True:\n"), ("*map(int, a[4:7])", "*map(int, a[4:7]); K = 2.7"), ("S.eevee.volumetric_end = 40", "S.eevee.volumetric_end = 95"), ("decor.monde(.55 if plan == 'contre' else .16 if plan == 'jeu' else .30, rond=True)", "decor.monde((.55 if plan == 'contre' else .16 if plan == 'jeu' else .30) / 2.2, rond=True); elargir(S)"),
    ("suivi=V((2.3, -2.9, .75))", "suivi=V((-1.35, -1.95, .10))"), ("dict(suivi=75, profil=-60)", "dict(suivi=-72, profil=-112)"), ("profil=V((4.2, 0, .25))", "profil=V((-2.6, -.25, .02))"), ("(1.2 if nom == 'Attaque' else .92)", "(1.46 if nom == 'Attaque' else .94)"), ("V((0, .15, h * .52))", "V((0, -1.5, h * (.80 if nom == 'Attaque' else .50)))"), ("1.6 * h * h", "1.1 * h * h"), ("suivi=.35", "suivi=.60, profil=.60"),
    ("S.render.filepath = f'{pre}", "avant(S, i, r, sens, depart, plan); S.render.filepath = f'{pre}")): assert a in s, a; s = s.replace(a, b)
def elargir(S):
    import bpy
    for v in S.objects['Sol'].data.vertices: v.co.x *= 3; v.co.y *= 3
    b = S.objects['Brume']; b.scale = (2.6,) * 3
    if sr:
        me = bpy.data.meshes.new('signe'); n = 64; me.from_pydata([(0, 0, 0)] + [(math.sin(math.tau * k / n), math.cos(math.tau * k / n), 0) for k in range(n)], [], [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]); o = bpy.data.objects.new('signe', me); S.collection.objects.link(o); m = bpy.data.materials.new('signe'); m.use_nodes = True; m.surface_render_method = 'BLENDED'; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); q = lambda t: N.new('ShaderNode' + t)
        t = q('TexCoord'); l = q('VectorMath'); l.operation = 'LENGTH'; L.new(t.outputs['Object'], l.inputs[0]); r = q('ValToRGB'); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[0].color = (.92,) * 3 + (1,); r.color_ramp.elements[1].position = 1.; r.color_ramp.elements[1].color = (0, 0, 0, 1); e = r.color_ramp.elements.new(.80); e.color = (.80,) * 3 + (1,); L.new(l.outputs['Value'], r.inputs[0]); tr = q('BsdfTransparent'); em = q('Emission'); em.inputs[0].default_value = (.001, .0015, .002, 1); mi = q('MixShader'); ou = q('OutputMaterial'); L.new(r.outputs[0], mi.inputs[0]); L.new(tr.outputs[0], mi.inputs[1]); L.new(em.outputs[0], mi.inputs[2]); L.new(mi.outputs[0], ou.inputs[0]); o.data.materials.append(m); o.visible_shadow = False
def avant(S, i, r, sens, depart, plan):
    """The orc faces the giant in the shots that follow it; the mark grows until the blow lands."""
    from mathutils import Vector as V, Matrix
    q = S.objects['ARM_Orc']; base = avant.__dict__.setdefault('base', q.matrix_world.copy())
    if plan != 'jeu': p = depart + sens @ V((3.6, -7.4 if nom != 'Marche' else -11.5, 0)); q.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(sens.to_euler().z + math.pi, 4, 'Z') @ base
    if sr: o = S.objects['signe']; w = min(max((i / 60 - s0) / (s1 - s0), 0), 1); k = sr * (.30 + .70 * w); o.scale = (k, k, 1); o.location = depart + sens @ V((sx, sy, .02)); o.hide_render = not 0 < w < 1
exec(compile(s, f, 'exec'), {'__file__': f, '__name__': '__main__', 'elargir': elargir, 'avant': avant})
