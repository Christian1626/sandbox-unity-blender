"""Quick look, windowless: Blender -b travail/x.blend --python voir.py -- <out dir> <prefix> <yaw of the place> name:x,z,yaw,pitch,distance[,lens height]...    Same camera as the game, moon and fill where they are in the act, orc for scale."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
a = sys.argv[sys.argv.index('--')+1:]; S, pre, cap, vues = a[0], a[1], float(a[2]), a[3:]; os.makedirs(S, exist_ok=True); sc = bpy.context.scene; D = bpy.data
f = TR+'/orc.npz'
if not os.path.exists(f):
    av = set(D.objects); bpy.ops.import_scene.fbx(filepath=DEPOT+'/Assets/Orc/Modele/Orc.fbx'); P, F, n = [], [], 0
    for o in set(D.objects)-av:
        if o.type == 'MESH':
            w = o.modifiers.new('d', 'DECIMATE'); w.ratio = .12; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); P.append(np.array([o.matrix_world@v.co for v in e.vertices])); F.append(np.array([t.vertices for t in e.loop_triangles]).reshape(-1, 3)+n); n += len(P[-1])
    for o in set(D.objects)-av: D.objects.remove(o)
    np.savez(f, P=np.concatenate(P), F=np.concatenate(F)); print('orc', np.concatenate(P).min(0), np.concatenate(P).max(0))
d = np.load(f); me = D.meshes.new('orc'); me.from_pydata((d['P']*[-1, -1, 1]).tolist(), [], d['F'].tolist()); orc = D.objects.new('orc', me); sc.collection.objects.link(orc)
img = D.images.load(DEPOT+'/Assets/Orc/Textures/T_Acte1_Os.png'); img.colorspace_settings.name = 'Non-Color'
def matiere(n, c1, c2, rug=.7, tex=0, mousse=0., terre=.0, img=img):
    m = D.materials.get(n) or D.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k, **q: [x := t.nodes.new('ShaderNode'+k), [setattr(x, a, b) for a, b in q.items()]][0]; l = t.links.new
    def M(op, a, b=0., c=0.): x = N('Math', operation=op, use_clamp=False); [l(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b, c))]; return x.outputs[0]
    def Mx(fa, a, b): x = N('Mix', data_type='RGBA'); [l(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v if i == 0 else (*v, 1)) for i, v in ((0, fa), (6, a), (7, b))]; return x.outputs[2]
    out = N('OutputMaterial'); b = N('BsdfPrincipled'); co = N('VertexColor', layer_name='Col'); s = N('SeparateColor'); l(co.outputs[0], s.inputs[0]); g = N('NewGeometry'); po = N('SeparateXYZ'); l(g.outputs['Position'], po.inputs[0]); no = N('SeparateXYZ'); l(g.outputs['Normal'], no.inputs[0]); no3 = N('TexNoise'); no3.inputs['Scale'].default_value = .9; no3.inputs['Detail'].default_value = 5; l(g.outputs['Position'], no3.inputs[0]); br = no3.outputs[0]
    val = M('MULTIPLY_ADD', s.outputs[0], .9, -.45)
    if tex:
        im = N('TexImage', image=img); 
        if tex == 1: uv = N('UVMap', uv_map='UV'); l(uv.outputs[0], im.inputs[0])
        else: im.projection = 'BOX'; im.projection_blend = .3; q = N('TexCoord'); mp = N('Mapping'); mp.inputs['Scale'].default_value = (.30,)*3; l(q.outputs['Object'], mp.inputs[0]); l(mp.outputs[0], im.inputs[0])
        si = N('SeparateColor'); l(im.outputs[0], si.inputs[0]); val = M('ADD', val, M('MULTIPLY_ADD', si.outputs[2], 1.5, -.20)); val = M('MULTIPLY', val, M('MULTIPLY_ADD', im.outputs[1], .75, .25)); bp = N('Bump'); bp.inputs['Distance'].default_value = .06; bp.inputs['Strength'].default_value = .9; l(M('ADD', si.outputs[2], M('MULTIPLY', im.outputs[1], .7)), bp.inputs['Height']); l(bp.outputs[0], b.inputs['Normal'])
    else: val = M('ADD', val, br)
    val = M('ADD', val, M('MULTIPLY_ADD', s.outputs[2], .5, -.25)); c = Mx(M('MINIMUM', M('MAXIMUM', val, 0.), 1.), c1, c2)
    if mousse: uv = N('UVMap', uv_map='UV2'); w = N('SeparateXYZ'); l(uv.outputs[0], w.inputs[0]); k = M('ADD', M('ADD', M('MULTIPLY', no.outputs[2], .35), M('MULTIPLY', w.outputs[1], .55)), M('MULTIPLY_ADD', br, 2.4, -1.2)); k = M('MINIMUM', M('MAXIMUM', M('MULTIPLY_ADD', k, 3., -1.3), 0.), mousse); c = Mx(k, c, (.035, .045, .018))
    ao = N('VectorMath', operation='SCALE'); l(c, ao.inputs[0]); l(M('MULTIPLY_ADD', s.outputs[1], .85, .15), ao.inputs['Scale']); l(ao.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rug
    cam = N('CameraData'); air = M('SUBTRACT', 1., M('EXPONENT', M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', cam.outputs['View Distance'], 10.), 0.), -.022))); em = N('Emission'); em.inputs[0].default_value = (.017, .026, .046, 1); mi = N('MixShader'); l(air, mi.inputs[0]); l(b.outputs[0], mi.inputs[1]); l(em.outputs[0], mi.inputs[2]); l(mi.outputs[0], out.inputs[0]); return m
matiere('Os', (.075, .062, .050), (.60, .55, .46), .62, 1, .85); matiere('Lit', (.03, .025, .02), (.50, .46, .40), .6, 1, 0, 0, D.images.load(DEPOT+'/Assets/Orc/Textures/T_Acte1_Lit.png')); matiere('Bois', (.085, .070, .058), (.66, .61, .52), .55, 1, 0); matiere('Bloc', (.075, .062, .050), (.60, .55, .46), .62, 2, .85); matiere('Terre', (.010, .011, .011), (.060, .058, .050), .9, 0, .6); matiere('Peau', (.020, .013, .010), (.12, .078, .055), .8, 0); orc.data.materials.append(matiere('orc', (.05, .06, .03), (.16, .10, .06), .5))
bpy.ops.mesh.primitive_plane_add(size=300); bpy.context.object.data.materials.append(matiere('sol', (.012, .014, .018), (.045, .050, .060), .6))
w = sc.world or D.worlds.new('n'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputWorld'); b1 = t.nodes.new('ShaderNodeBackground'); b1.inputs[0].default_value = (.20, .28, .42, 1); b1.inputs[1].default_value = .22; b2 = t.nodes.new('ShaderNodeBackground'); lp = t.nodes.new('ShaderNodeLightPath'); mx = t.nodes.new('ShaderNodeMixShader'); L = lumieres(cap)
g = t.nodes.new('ShaderNodeTexCoord'); dt = t.nodes.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = tuple(unit(L['lune'])); r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .3; e[0].color = (.007, .011, .021, 1); e[1].position = .9977; e[1].color = (.040, .062, .105, 1); x = e.new(.9981); x.color = (.8, .87, .95, 1); t.links.new(g.outputs['Generated'], dt.inputs[0]); t.links.new(dt.outputs['Value'], r.inputs[0]); t.links.new(r.outputs[0], b2.inputs[0]); t.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); t.links.new(b1.outputs[0], mx.inputs[1]); t.links.new(b2.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
def soleil(e, vers, c, ombre=True): l = D.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .03; l.use_shadow = ombre; q = D.objects.new('s', l); q.rotation_euler = Vector(-np.asarray(vers)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(q)
soleil(3.2, L['lune'], (.72, .84, 1)); soleil(.55, L['appoint'], (.62, .80, 1))
c = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.sensor_fit = 'VERTICAL'; c.data.clip_end = 400; sc.render.engine = 'CYCLES'; sc.cycles.samples = 28; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.device = 'GPU'
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d_, 'use', True) for d_ in p.devices]
except Exception as ex: print(ex)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = 1.35; sc.render.resolution_x, sc.render.resolution_y = 1536, 1024
for v in vues:
    n, q = v.split(':'); q = [float(k) for k in q.split(',')]; x, z, y, pi, di = q[:5]; vise = q[5] if len(q) > 5 else 1.7; c.data.angle_y = np.radians(q[6] if len(q) > 6 else 50); ya, pi = np.radians(y), np.radians(pi); av = np.array([np.sin(ya), np.cos(ya), 0]); orc.location = (x, z, 0); orc.rotation_euler = (0, 0, -ya); orc.hide_render = di <= 0; T_ = np.array([x, z, vise]); C = T_-av*di*np.cos(pi)+np.array([0, 0, di*np.sin(pi)]); c.location = C; dirv = T_-C if di > 0 else av*np.cos(pi)-np.array([0, 0, np.sin(pi)]); c.rotation_euler = Vector(dirv).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{S}/{pre}_{n}.png'; bpy.ops.render.render(write_still=True); print('vue', n)
