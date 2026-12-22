"""Short node-graph helpers, palette, and the shared FX materials and geometry groups."""
import bpy

PALETTE = [(0, '1A070C'), (.25, 'B0102A'), (.5, 'FF4A14'), (.75, 'FFB52E'), (1, 'FFF6DC')]
def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)

class Graphe:
    def __init__(s, t): s.t = t
    def n(s, type, entrees=None, **p):
        x = s.t.nodes.new(type)
        for k, v in p.items(): setattr(x, k, v)
        for k, v in (entrees or {}).items():
            i = x.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
            elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], i)
            else: i.default_value = v
        return x
    def m(s, op, a, b=None, c=None): return s.n('ShaderNodeMath', {i: v for i, v in enumerate((a, b, c)) if v is not None}, operation=op).outputs[0]
    def v(s, op, a, b=None, k=None):
        e = {0: a}
        if b is not None: e[1] = b
        if k is not None: e['Scale'] = k
        x = s.n('ShaderNodeVectorMath', e, operation=op); return x.outputs['Value' if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else 'Vector']
    def rampe(s, x, a, b, c=0., d=1., lisse=True): return s.n('ShaderNodeMapRange', {'Value': x, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}, interpolation_type='SMOOTHSTEP' if lisse else 'LINEAR').outputs[0]
    def prop(s, nom, type='OBJECT'): return s.n('ShaderNodeAttribute', attribute_type=type, attribute_name=nom).outputs['Fac']

def palette():
    g = bpy.data.node_groups.get('NG_FX_Palette')
    if g: return g
    g = bpy.data.node_groups.new('NG_FX_Palette', 'ShaderNodeTree'); g.interface.new_socket('Valeur', in_out='INPUT', socket_type='NodeSocketFloat'); g.interface.new_socket('Couleur', in_out='OUTPUT', socket_type='NodeSocketColor')
    G = Graphe(g); i = G.n('NodeGroupInput'); r = G.n('ShaderNodeValToRGB', {0: i.outputs[0]}); e = r.color_ramp.elements
    while len(e) < len(PALETTE): e.new(.5)
    for x, (p, h) in zip(e, PALETTE): x.position = p; x.color = lin(h)
    G.n('NodeGroupOutput', {0: r.outputs[0]}); return g

def matiere(nom, faire, additif=True, methode='BLENDED'):
    """faire(G) returns (palette value or colour socket, alpha, strength)."""
    m = bpy.data.materials.get(nom)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(nom); m.use_nodes = True; m.node_tree.nodes.clear(); m.surface_render_method = methode; m.use_backface_culling = False; m.use_transparent_shadow = True; G = Graphe(m.node_tree)
    val, alpha, force = faire(G); col = val if isinstance(val, bpy.types.NodeSocketColor) else G.n('ShaderNodeGroup', {0: val}, node_tree=palette()).outputs[0] if not isinstance(val, tuple) else val
    if additif: s = G.n('ShaderNodeAddShader', {0: G.n('ShaderNodeEmission', {'Color': col, 'Strength': G.m('MULTIPLY', alpha, force)}), 1: G.n('ShaderNodeBsdfTransparent')})
    else: s = G.n('ShaderNodeMixShader', {0: alpha, 1: G.n('ShaderNodeBsdfTransparent'), 2: G.n('ShaderNodeEmission', {'Color': col, 'Strength': force})})
    G.n('ShaderNodeOutputMaterial', {'Surface': s}); return m

def matieres():
    def arc(G):
        x = G.n('ShaderNodeSeparateXYZ', {0: G.n('ShaderNodeTexCoord').outputs['UV']}); u, v = x.outputs[0], x.outputs[1]; q = G.prop('queue')
        a = G.m('MULTIPLY', G.m('LESS_THAN', u, G.prop('tete')), G.rampe(u, q, G.m('ADD', q, .22))); a = G.m('MULTIPLY', a, G.rampe(v, 0., .45)); return G.prop('teinte'), G.m('MULTIPLY', a, G.prop('opacite')), G.prop('force')
    matiere('MAT_FX_Arc', arc); matiere('MAT_FX_Arc_Sombre', arc, additif=False)
    matiere('MAT_FX_Plat', lambda G: (G.prop('teinte'), G.prop('opacite'), G.prop('force'))); matiere('MAT_FX_Plat_Sombre', lambda G: (G.prop('teinte'), G.prop('opacite'), G.prop('force')), additif=False)
    age = lambda G: G.prop('age', 'INSTANCER')
    matiere('MAT_FX_Etincelle', lambda G: (G.rampe(age(G), 0, 1, 1., .2, False), G.rampe(age(G), .6, 1, 1., 0.), 3.))
    matiere('MAT_FX_Fumee', lambda G: (lin('2A2026'), G.rampe(age(G), .1, 1, .5, 0.), 1.), additif=False)
    def fissure(G):
        x = G.n('ShaderNodeSeparateXYZ', {0: G.n('ShaderNodeTexCoord').outputs['UV']}); return G.prop('teinte'), G.m('LESS_THAN', x.outputs[0], G.prop('tete')), G.prop('force')
    matiere('MAT_FX_Fissure', fissure, additif=False)
    for nom, c, r in (('MAT_Sol', '26272D', .85), ('MAT_Dalle', '34353C', .85), ('MAT_Pierre', '3C3C44', .8)):
        m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin(c); b.inputs['Roughness'].default_value = r
        if nom == 'MAT_Sol':                                                                 # the floor fades into the dark away from the fight
            for x in [x for x in m.node_tree.nodes if x.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL')]: m.node_tree.nodes.remove(x)
            G = Graphe(m.node_tree); d = G.v('DISTANCE', G.n('ShaderNodeNewGeometry').outputs['Position'], (-.1, -2.2, 0.)); G.t.links.new(G.n('ShaderNodeMix', {0: G.rampe(d, 3.5, 10.), 6: lin(c), 7: (.0008, .001, .0018, 1)}, data_type='RGBA').outputs[2], b.inputs['Base Color']); G.t.links.new(G.rampe(d, 3.5, 9., .5, 0.), b.inputs['Specular IOR Level'])
    def brulant(nom, c, coupe=False):
        m = bpy.data.materials.get(nom)
        if m: bpy.data.materials.remove(m)
        m = bpy.data.materials.new(nom); m.use_nodes = True; m.surface_render_method = 'DITHERED'; G = Graphe(m.node_tree); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin(c); b.inputs['Roughness'].default_value = .8
        no = G.n('ShaderNodeTexNoise', {'Vector': G.n('ShaderNodeTexCoord').outputs['Object'], 'Scale': 7., 'Detail': 3.}).outputs[0]; d = G.m('SUBTRACT', G.rampe(no, .25, .75, .02, 1., False), G.prop('brulure')); G.t.links.new(G.m('GREATER_THAN', d, 0.), b.inputs['Alpha'])
        lis = G.m('MULTIPLY', G.rampe(d, 0., .12, 1., 0.), G.m('GREATER_THAN', G.prop('brulure'), .001)); ch = G.prop('chaleur') if coupe else 0.; G.t.links.new(G.n('ShaderNodeGroup', {0: G.m('ADD', .55, G.m('MULTIPLY', ch, .4))}, node_tree=palette()).outputs[0], b.inputs['Emission Color']); G.t.links.new(G.m('ADD', G.m('MULTIPLY', lis, 6.), G.m('MULTIPLY', G.m('GREATER_THAN', ch, .15), G.m('MULTIPLY', ch, 5.))), b.inputs['Emission Strength'])
    brulant('MAT_Paille', 'C9A15A'); brulant('MAT_Bois', '6B4A2E'); brulant('MAT_FX_Coupe', '6E4A26', True)

def balistique():
    """Points thrown with initial speed 'vit', born at frame 't0', living 'vie' seconds. Position is a function of time: no cache, same image every time."""
    nom = 'GN_FX_Balistique'; g = bpy.data.node_groups.get(nom)
    if g: return g
    g = bpy.data.node_groups.new(nom, 'GeometryNodeTree'); I = g.interface.new_socket; I('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I('Forme', in_out='INPUT', socket_type='NodeSocketObject')
    for n, d in (('Gravite', 9.81), ('Frein', 2.), ('Etirement', .06), ('Grossit', 0.), ('Sol', .01), ('Turbulence', 0.), ('Panneau', 0.)): I(n, in_out='INPUT', socket_type='NodeSocketFloat').default_value = d
    I('Camera', in_out='INPUT', socket_type='NodeSocketVector'); I('Matiere', in_out='INPUT', socket_type='NodeSocketMaterial'); G = Graphe(g); E = G.n('NodeGroupInput').outputs; at = lambda n, t='FLOAT': G.n('GeometryNodeInputNamedAttribute', {'Name': n}, data_type=t).outputs[0]
    t = G.m('DIVIDE', G.m('MAXIMUM', G.m('SUBTRACT', G.n('GeometryNodeInputSceneTime').outputs['Frame'], at('t0')), 0.), 30.); age = G.m('DIVIDE', t, at('vie')); ex = G.m('EXPONENT', G.m('MULTIPLY', G.m('MULTIPLY', t, E['Frein']), -1.)); f = G.m('DIVIDE', G.m('SUBTRACT', 1., ex), E['Frein']); vit = at('vit', 'FLOAT_VECTOR')
    z = lambda x: G.n('ShaderNodeCombineXYZ', {2: x}).outputs[0]; dep = G.v('ADD', G.v('SCALE', vit, k=f), z(G.m('MULTIPLY', G.m('MULTIPLY', t, t), G.m('MULTIPLY', E['Gravite'], -.5)))); p0 = G.v('ADD', G.n('GeometryNodeInputPosition').outputs[0], dep); tb = G.v('SCALE', G.v('SUBTRACT', G.n('ShaderNodeTexNoise', {'Vector': G.v('ADD', p0, G.v('SCALE', vit, k=.13)), 'Scale': 1.3, 'Detail': 2.}).outputs['Color'], (.5, .5, .5)), k=G.m('MULTIPLY', t, G.m('MULTIPLY', E['Turbulence'], 6.))); p = G.n('ShaderNodeSeparateXYZ', {0: G.v('ADD', p0, tb)}).outputs
    pos = G.n('ShaderNodeCombineXYZ', {0: p[0], 1: p[1], 2: G.m('MAXIMUM', p[2], E['Sol'])}).outputs[0]; v = G.v('ADD', G.v('SCALE', vit, k=ex), z(G.m('MULTIPLY', t, G.m('MULTIPLY', E['Gravite'], -1.))))
    ne = G.m('GREATER_THAN', G.n('GeometryNodeInputSceneTime').outputs['Frame'], G.m('SUBTRACT', at('t0'), .01)); vis = G.m('MULTIPLY', ne, G.m('LESS_THAN', age, 1.)); fin = G.m('POWER', G.m('MAXIMUM', G.m('SUBTRACT', 1., age), 0.), .6); taille = G.m('MULTIPLY', at('taille'), G.n('ShaderNodeMix', {0: E['Grossit'], 2: fin, 3: G.m('POWER', G.m('MAXIMUM', age, .0001), .4)}, data_type='FLOAT').outputs[0])
    st = G.n('GeometryNodeStoreNamedAttribute', {'Geometry': E['Geometry'], 'Name': 'age', 'Value': age}, data_type='FLOAT', domain='POINT'); st = G.n('GeometryNodeStoreNamedAttribute', {'Geometry': st, 'Name': 'ech', 'Value': G.n('ShaderNodeCombineXYZ', {0: taille, 1: taille, 2: G.m('MULTIPLY', taille, G.m('ADD', 1., G.m('MULTIPLY', G.v('LENGTH', v), E['Etirement'])))}).outputs[0]}, data_type='FLOAT_VECTOR', domain='POINT')
    st = G.n('GeometryNodeStoreNamedAttribute', {'Geometry': st, 'Name': 'dir', 'Value': G.v('ADD', v, G.v('SCALE', at('axe', 'FLOAT_VECTOR'), k=G.m('MULTIPLY', t, 6.)))}, data_type='FLOAT_VECTOR', domain='POINT'); sp = G.n('GeometryNodeSetPosition', {'Geometry': st, 'Position': pos})
    # sprites face the camera, turned by 'tour' plus axe.z radians per second
    tour = G.m('ADD', at('tour'), G.m('MULTIPLY', t, G.n('ShaderNodeSeparateXYZ', {0: at('axe', 'FLOAT_VECTOR')}).outputs[2])); face = G.n('FunctionNodeRotateRotation', {0: G.n('FunctionNodeEulerToRotation', {0: E['Camera']}), 1: G.n('FunctionNodeEulerToRotation', {0: z(tour)})}, rotation_space='LOCAL').outputs[0]
    rot = G.n('GeometryNodeSwitch', {'Switch': G.n('FunctionNodeCompare', {0: E['Panneau'], 1: .5}, data_type='FLOAT', operation='GREATER_THAN'), 'False': G.n('FunctionNodeAlignRotationToVector', {'Vector': at('dir', 'FLOAT_VECTOR')}, axis='Z'), 'True': face}, input_type='ROTATION').outputs[0]
    ins = G.n('GeometryNodeInstanceOnPoints', {'Points': sp, 'Selection': vis, 'Instance': G.n('GeometryNodeObjectInfo', {'Object': E['Forme']}).outputs['Geometry'], 'Rotation': rot, 'Scale': at('ech', 'FLOAT_VECTOR')})
    G.n('NodeGroupOutput', {0: G.n('GeometryNodeSetMaterial', {'Geometry': ins, 'Material': E['Matiere']})}); return g
