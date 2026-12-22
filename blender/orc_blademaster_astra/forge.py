"""Sections and swept surfaces for the Astra maquette. Dimensions in cm."""
from math import cos, sin, pi, tau, sqrt, copysign

import bmesh
import bpy
from mathutils import Vector as V

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def linear(hexcode):
    return tuple(((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 3294.6
                 for v in bytes.fromhex(hexcode))


def group(name, parent=None):
    c = bpy.data.collections.new('COL_' + name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def link(c, name, data=None):
    o = bpy.data.objects.new(name, data)
    c.objects.link(o)
    return o


def material(name, roughness, metal, spec):
    m = bpy.data.materials.new('MAT_' + name)
    m.use_nodes = True
    nodes, wire = m.node_tree.nodes, m.node_tree.links.new
    b = nodes['Principled BSDF']
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = roughness
    b.inputs['Specular IOR Level'].default_value = spec
    color = nodes.new('ShaderNodeVertexColor')
    color.layer_name = 'Pigment'
    color.location = (-660, 320)
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-900, -60)
    noise.inputs['Scale'].default_value = 31
    noise.inputs['Detail'].default_value = 3
    noise.inputs['Roughness'].default_value = .67
    geom = nodes.new('ShaderNodeNewGeometry')
    geom.location = (-1120, -60)
    wire(geom.outputs['Position'], noise.inputs['Vector'])
    wash = nodes.new('ShaderNodeValToRGB')
    wash.location = (-650, -60)
    for point, pos, value in zip(wash.color_ramp.elements, (.29, .7), (.73, 1.16)):
        point.position = pos
        point.color = (value, value, value, 1)
    wire(noise.outputs['Fac'], wash.inputs[0])
    mix = nodes.new('ShaderNodeMixRGB')
    mix.location = (-305, 200)
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = .77
    wire(color.outputs[0], mix.inputs[1])
    wire(wash.outputs[0], mix.inputs[2])
    wire(mix.outputs[0], b.inputs['Base Color'])
    if name == 'Amber':
        wire(color.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = .65
    return m


def setup(stage):
    global ROOT, PIVOT, MATERIALS, STAGE, GUIDES
    STAGE = stage
    ROOT = group('Astra')
    PIVOT = link(ROOT, 'EMPTY_Astra_Floor')
    PIVOT.empty_display_size = .12
    GUIDES = group('Reference')
    GUIDES.hide_render = GUIDES.hide_viewport = True
    MATERIALS = {name: material(name, rough, metal, spec)
                 for name, rough, metal, spec in (
                     ('Skin', .63, 0, .24), ('Silk', .82, 0, .23),
                     ('Locks', .54, 0, .27), ('Leather', .51, 0, .32),
                     ('Enamel', .36, .22, .45), ('Metal', .34, .79, .52),
                     ('Ivory', .41, 0, .32), ('Amber', .3, .05, .3))}


def guide(name, p, size=2):
    o = link(GUIDES, 'EMPTY_' + name)
    o.location = V(p) * .01
    o.empty_display_type = 'SPHERE'
    o.empty_display_size = size * .01


def mesh(c, name, paint, verts, faces, *, soft=False, bevel=0, depth=0, shades=None):
    kind, hexcode = paint
    if STAGE == 1:
        hexcode = dict(Locks='534543', Silk='8F7670', Metal='BAA68F',
                       Leather='695554', Enamel='876762').get(kind, 'C4A98E')
        kind = 'Skin'
    elif STAGE == 2:
        rgb = linear(hexcode)
        grey = sum(rgb) / 3
        rgb = tuple(.37 * col + .63 * grey * tint for col, tint in zip(rgb, (1.12, .94, .82)))
    if STAGE != 2:
        rgb = linear(hexcode)
    data = bpy.data.meshes.new('SM_' + name)
    data.from_pydata([V(p) * .01 for p in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    data.materials.append(MATERIALS[kind])
    pigment = data.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='CORNER')
    for f in data.polygons:
        f.use_smooth = soft
        variation = 1 if soft else 1 + .045 * sin(8.1 * f.center.x + f.index * 43.37)
        for index in f.loop_indices:
            k = data.loops[index].vertex_index
            light = variation * (shades[k] if shades is not None else 1)
            pigment.data[index].color = (*(val * light for val in rgb), 1)
    o = link(c, 'SM_' + name, data)
    o.color = (*rgb, 1)
    o.parent = PIVOT
    if depth:
        mod = o.modifiers.new('Thickness', 'SOLIDIFY')
        mod.thickness = .01 * depth
        mod.offset = 0
    if bevel:
        mod = o.modifiers.new('Edge lights', 'BEVEL')
        mod.width = bevel * .01
        mod.segments = 1
        mod.angle_limit = .44
        mod.harden_normals = True
    return o


def surface(c, name, paint, grid, *, loop=True, close=True, **opts):
    n, m = len(grid[0]), len(grid)
    assert all(len(r) == n for r in grid) and m > 1
    faces = []
    for j in range(m - 1):
        for i in range(n if loop else n - 1):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    if loop and close:
        faces.extend([tuple(reversed(range(n))), tuple(range(n * (m - 1), n * m))])
    return mesh(c, name, paint, [v for row in grid for v in row], faces, **opts)


def power(value, e):
    return copysign(abs(value) ** e, value)


def loft(c, name, paint, rows, n=16, square=1., folds=0., **opts):
    grid, shades = [], []
    for j, (x, y, z, w, d) in enumerate(rows):
        ring = []
        for i in range(n):
            a = i * tau / n
            crease = folds * (sin(7 * a + .8 * j) + .44 * sin(4 * a - 1.2 * j))
            ring.append((x + w * (1 + crease) * power(sin(a), square),
                         y - d * (1 + crease) * power(cos(a), square),
                         z + crease * 12))
            shades.append(.8 + .25 * j / (len(rows) - 1) + crease)
        grid.append(ring)
    return surface(c, name, paint, grid, shades=shades, **opts)


def sweep(c, name, paint, path, sizes, n=10, axis=X, curve=False, **opts):
    """Project a fixed width axis into each section normal to the centre line."""
    path = list(map(V, path))
    if isinstance(sizes, (float, int)):
        sizes = [sizes] * len(path)
    assert len(sizes) == len(path)
    if curve:
        # Catmull-Rom at the segment midpoints; keep the hand-placed knots.
        midpoints, widths = [], []
        for i in range(len(path)-1):
            p, q = path[i:i+2]
            l, r = path[max(0,i-1)], path[min(len(path)-1,i+2)]
            midpoints.extend((p, (9*(p+q)-l-r)/16))
            u,v = (a if isinstance(a,tuple) else (a,a) for a in sizes[i:i+2])
            widths.extend((u, ((u[0]+v[0])/2, (u[1]+v[1])/2)))
        path, sizes = midpoints+[path[-1]], widths+[sizes[-1]]
    grid, shades = [], []
    for i, (p, size) in enumerate(zip(path, sizes)):
        w, d = size if isinstance(size, tuple) else (size, size)
        t = (path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]).normalized()
        b = t.cross(axis)
        if b.length < .001:
            b = t.cross(Y if abs(t.y) < .9 else Z)
        b.normalize()
        a = b.cross(t)
        grid.append([p + a * (w * cos(tau * k / n)) + b * (d * sin(tau * k / n)) for k in range(n)])
        shades.extend([.94 + .09 * cos(k * tau / n) for k in range(n)])
    return surface(c, name, paint, grid, shades=shades, **opts)


def oval(c, name, paint, p, r, n=14, rings=8, **opts):
    x, y, z = V(p)
    w, d, h = r if isinstance(r, tuple) else (r, r, r)
    angles = [(i / rings - .5) * 3.02 for i in range(rings + 1)]
    return loft(c, name, paint, [(x, y, z + h * sin(a), w * cos(a), d * cos(a))
                                  for a in angles], n, **opts)


def band(c, name, paint, p, direction, r, length, n=16, bevel=.32):
    d = V(direction).normalized() * length / 2
    radii = r if isinstance(r, list) else [r, r]
    return sweep(c, name, paint, [V(p) - d, V(p) + d], radii, n, Y, bevel=bevel)


def strip(c, name, paint, points, widths, across=Z, depth=.45, **opts):
    if isinstance(widths, (int, float)):
        widths = [widths] * len(points)
    grid = []
    for i, (p, w) in enumerate(zip(points, widths)):
        d = across[i] if isinstance(across, list) else across
        grid.append([V(p) + V(d) * w * k for k in (-.5, .5)])
    return surface(c, name, paint, grid, loop=False, depth=depth, **opts)
