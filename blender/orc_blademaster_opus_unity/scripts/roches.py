"""Broken pieces of the floor: thick slabs with chipped edges and rough broken sides. Writes them in Unity axes. Run: blender -b -P roches.py -- out.json"""
import bpy, bmesh, json, math, random, sys
from mathutils import Vector, noise, Matrix
sortie = sys.argv[sys.argv.index('--') + 1]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; formes = []; r5 = lambda l: [round(x, 5) for v in l for x in v]

def coupe(bm, co, no):
    g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True); e = [x for x in g['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
    if e: bmesh.ops.contextual_create(bm, geom=e)

def fini(bm, voxel, tris, relief, graine):
    me = bpy.data.meshes.new('r'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new('v', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier='v'); g = Vector((graine * 7.3, graine * 3.1, 0))
    for v in me.vertices:   # broken sides are rough and layered, the walked face stays nearly flat
        p, n = v.co.copy(), v.normal.copy(); plat = max(0, n.y) ** 4 * relief[2]; c = noise.fractal(p * 7 + g, .9, 2.1, 4) * relief[0]; s = noise.noise(Vector((p.x * 2.2, p.y * 24, p.z * 2.2)) + g) * relief[1]; v.co = p + n * (c * (1 - plat * .85) + s * (1 - plat))
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / max(1, sum(len(p.vertices) - 2 for p in me.polygons))); bpy.ops.object.modifier_apply(modifier='d')
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update(); bpy.data.objects.remove(o); return bm

def sortir(nom, bm):
    bm.verts.index_update(); L = [e.calc_length() for e in bm.edges]; moy = sum(L) / len(L); V, N, U = [], [], []
    for v in bm.verts:
        a = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges); V.append(v.co); N.append(v.normal); U.append((max(-1, min(1, (v.co - a).dot(v.normal) / moy * 3)), max(0, v.normal.y)))   # edge (+) or hollow (-), walked face
    formes.append(dict(nom=nom, sommets=r5(V), normales=r5(N), uv=r5(U), tris=[x.index for f in bm.faces for x in f.verts])); print('ROCHE', nom, len(V), 'v', len(bm.faces), 't')

# x right, y up out of the walked face, z along the slab. The slab is stood up in Unity
for i in range(8):
    r = random.Random(100 + i); bm = bmesh.new(); n = r.randint(5, 7); ep = r.uniform(.15, .24); lx, lz = r.uniform(.30, .48), r.uniform(.45, .68); a0 = r.uniform(0, 6)
    pts = [(math.cos(a0 + (k + r.uniform(-.3, .3)) * 6.2832 / n) * lx * r.uniform(.8, 1.1), math.sin(a0 + (k + r.uniform(-.3, .3)) * 6.2832 / n) * lz * r.uniform(.8, 1.1)) for k in range(n)]; pts.sort(key=lambda p: math.atan2(p[1], p[0]))
    h = [bm.verts.new((x, 0, z)) for x, z in pts]; b = [bm.verts.new((x * r.uniform(.72, .98), -ep * r.uniform(.8, 1.35), z * r.uniform(.72, .98))) for x, z in pts]; bmesh.ops.convex_hull(bm, input=h + b)
    for k in range(5): a = r.uniform(0, 6.2832); d = Vector((math.cos(a), r.uniform(-.9, .55), math.sin(a))).normalized(); coupe(bm, d * r.uniform(.36, .48) + Vector((0, -ep / 2, 0)), d)
    sortir(f'FX_Roche_{i}', fini(bm, .016, 1100, (.020, .011, 1), i))
for i in range(1):
    r = random.Random(31); bm = bmesh.new(); bmesh.ops.convex_hull(bm, input=[bm.verts.new(Vector((r.gauss(0, 1) * 1.15, r.gauss(0, 1) * .8, r.gauss(0, 1))).normalized() * r.uniform(.75, 1.1)) for _ in range(16)]); sortir('FX_Forme_Pierre', fini(bm, .09, 90, (.10, .02, 0), 50))
json.dump(dict(formes=formes), open(sortie, 'w'))
