"""The place as it will stand, in clay and moonlight, seen by the player: Blender -b --python voir_lieu.py -- Vaincus|Allee <out prefix> [view ...]. plan.txt says where. No mist volume, only the air between."""
import bpy, os, sys, math, numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); TR = ICI+'/../travail'; import jeu; a = sys.argv[sys.argv.index('--')+1:]; LIEU, S = a[:2]; CAP = {'Vaincus': -20, 'Allee': 0}[LIEU]
VUES = {'Vaincus': {'entree': (0, -21, 0, 16, 9), 'maquette': (0, -20, 0, 7, 10), 'epee': (6, -4, 38, 10, 9), 'belier': (-4, -4, -48, 12, 9), 'centre': (0, 2, 0, 12, 9), 'fin': (1, 14, 8, 16, 9)}, 'Allee': {'entree': (0, -34, 0, 16, 9), 'maquette': (0, -14, 0, 4, 9), 'jeu': (0, -8, 0, 16, 9), 'cote': (2, 6, 60, 8, 9), 'socle': (3, 1, 20, 14, 9), 'fin': (0, 24, 0, 10, 9), 'traces': (3, 5, 40, 20, 9), 'dessus': (4.6, 9, 0, 70, 13), 'arrivee': (2, -34, -4, 12, 9), 'gauche': (-6, 2, -90, 16, 9), 'droite': (6, -4, 90, 16, 9), 'biais': (-5, -12, -40, 14, 9), 'flanc': (-30, 0, 70, 6, 14), 'loin': (-36, -6, 40, 10, 30), 'retour': (0, 8, 180, 16, 9), 'eperon': (-6, 44, -110, 16, 9), 'bord': (-9.6, 5.6, -75, 16, 9), 'falaise': (-9.5, -10, -155, 14, 9), 'pied': (13, 52, 160, 14, 12)}}[LIEU]
bpy.ops.wm.open_mainfile(filepath=TR+('/siege.blend' if LIEU == 'Vaincus' else '/allee.blend')); D = bpy.data; sc = bpy.context.scene; K = Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0))); 
if LIEU == 'Allee':
    with D.libraries.load(TR+'/pont.blend') as (x, y): y.objects = x.objects
M = {o.name: o.data for o in D.objects if o.type == 'MESH'}
for o in list(D.objects): D.objects.remove(o)
def R(ax, d): return Matrix.Rotation(math.radians(d), 3, ax)
tri = 0
for l in open(ICI+'/plan.txt'):
    p = l.split()
    if p[0] != 'pose' or p[1] != LIEU: continue
    x, y, z, rx, ry, rz, sx, sy, sz = map(float, p[3:12]); m = K@(R('Y', ry)@R('X', rx)@R('Z', rz)@Matrix.Diagonal((sx, sy, sz)))@K.inverted(); o = D.objects.new(p[2], M[p[2]]); o.matrix_world = Matrix.Translation(K@Vector((x, y, z)))@m.to_4x4(); sc.collection.objects.link(o); M[p[2]].calc_loop_triangles(); tri += len(M[p[2]].loop_triangles)
print('triangles', LIEU, tri)
C = {'Bois': (.075, .060, .050), 'Fer': (.085, .070, .064), 'Toile': (.14, .14, .14), 'Pierre': (.13, .135, .145), 'Sol': (.05, .055, .065), 'Orc': (.10, .16, .05)}
for m in list(D.materials)+[D.materials.new('Sol'), D.materials.new('Orc')]:
    c = C.get(m.name.split('_')[0], C['Pierre']); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; k = t.links.new; o = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .45 if m.name in ('Fer', 'Sol') else .75; v = N('ShaderNodeVertexColor'); v.layer_name = 'Col'; s = N('ShaderNodeSeparateColor'); k(v.outputs[0], s.inputs[0]); f = N('ShaderNodeMath'); f.operation = 'MULTIPLY_ADD'; f.inputs[1].default_value = 2.2; f.inputs[2].default_value = -.1; k(s.outputs[0], f.inputs[0]); g = N('ShaderNodeVectorMath'); g.operation = 'SCALE'; g.inputs[0].default_value = c; (k(f.outputs[0], g.inputs['Scale']) if m.name not in ('Sol', 'Orc') else None); g.inputs['Scale'].default_value = 1; k(g.outputs[0], b.inputs['Base Color'])
    if m.name.startswith('Pierre'): u = N('ShaderNodeUVMap'); u.uv_map = 'UV'; j = N('ShaderNodeSeparateXYZ'); q = N('ShaderNodeMix'); q.data_type = 'RGBA'; q.inputs[7].default_value = (.030, .019, .013, 1); k(u.outputs[0], j.inputs[0]); k(j.outputs[1], q.inputs[0]); k(g.outputs[0], q.inputs[6]); k(q.outputs[2], b.inputs['Base Color'])        # earth
    e = N('ShaderNodeEmission'); e.inputs[0].default_value = (.045, .063, .10, 1); x = N('ShaderNodeMixShader'); d = N('ShaderNodeCameraData'); h = N('ShaderNodeMapRange'); h.inputs[1].default_value = 10; h.inputs[2].default_value = 62; h.interpolation_type = 'SMOOTHSTEP'; k(d.outputs['View Distance'], h.inputs[0]); k(h.outputs[0], x.inputs[0]); k(b.outputs[0], x.inputs[1]); k(e.outputs[0], x.inputs[2]); k(x.outputs[0], o.inputs[0])
if 'Pont_Sol' in M: o = D.objects.new('sol', M['Pont_Sol']); o.data.materials.clear(); o.data.materials.append(D.materials['Sol']); sc.collection.objects.link(o)
else: bpy.ops.mesh.primitive_plane_add(size=300); bpy.context.object.data.materials.append(D.materials['Sol'])
w = sc.world or D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.045, .063, .10, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.
def soleil(vers, e, c): l = D.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .02; o = D.objects.new('s', l); o.rotation_euler = Vector(-vers).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); return l
soleil(jeu.LUNE(CAP), 2.4, (.72, .85, 1)); soleil(jeu.APPOINT(CAP), .55, (.62, .80, 1)).use_shadow = False
if os.path.exists(TR+'/corps.npz'): d = np.load(TR+'/corps.npz'); me = D.meshes.new('orc'); P = d['V']*2.1/1.69; me.from_pydata(P.tolist(), [], d['F'][:].tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(d['F']), bool)); me.materials.append(D.materials['Orc']); orc = D.objects.new('orc', me); sc.collection.objects.link(orc)
c = D.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(50); c.clip_end = 400; o = D.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; r.resolution_x, r.resolution_y = 1280, 720; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 2.1
for n, (x, z, cap, inc, dist) in VUES.items():
    if len(a) > 2 and n not in a[2:]: continue
    orc.location = K@Vector((x, 0, z)); orc.rotation_euler = (0, 0, math.radians(-cap)); f = R('Y', cap)@R('X', inc)@Vector((0, 0, 1)); q = Vector((x, 1.75, z))-f*dist; o.location = K@q; o.rotation_euler = (K@f).to_track_quat('-Z', 'Y').to_euler(); r.filepath = f'{S}_{n}.png'; bpy.ops.render.render(write_still=True)
