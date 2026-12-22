"""Orc Blademaster ("Maître des Lames") — procedural build script.
Run: Blender -b -P build.py -- [outdir]
Character faces -Y, Z up, 1 unit = 1 m, height ~2.3 m.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, Quaternion

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGV[0] if ARGV else os.path.join(os.path.dirname(__file__), "renders")
RENDER = "norender" not in ARGV
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
MB_K = 1.0 / 0.574  # metaball radius -> isolated surface radius factor


# ---------------------------------------------------------------- helpers
def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c


def link(ob, c):
    for uc in ob.users_collection:
        uc.objects.unlink(ob)
    c.objects.link(ob)
    return ob


def hexcol(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in srgb) + (1.0,)


MATS = {}


def mat(name, col, rough=0.6, metal=0.0, col2=None, nscale=8.0, sss=0.0, spec=0.5, coat=0.0, emit=None):
    m = bpy.data.materials.new("MAT_" + name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexcol(col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.4, 0.25, 0.1)
        b.inputs["Subsurface Scale"].default_value = 0.03
    if emit:
        b.inputs["Emission Color"].default_value = hexcol(emit[0])
        b.inputs["Emission Strength"].default_value = emit[1]
    if col2:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = nscale
        n.inputs["Detail"].default_value = 4
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position = 0.35
        r.color_ramp.elements[1].position = 0.7
        r.color_ramp.elements[0].color = hexcol(col2)
        r.color_ramp.elements[1].color = hexcol(col)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    MATS[name] = m
    return m


def set_mat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


def smooth(ob):
    if ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def active(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def quat_to(direction, axis="X"):
    return Vector(direction).normalized().to_track_quat(axis, "Y" if axis == "Z" else "Z")


def metaballs(name, elems, c, m, res=0.012, thresh=0.6, smooth_iter=6):
    """elems: dicts {t:BALL|ELLIPSOID|CAPSULE, co, R (surface radius), size, a/b for capsule, s}"""
    mb = bpy.data.metaballs.new(name)
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = thresh
    ob = bpy.data.objects.new(name, mb)
    c.objects.link(ob)
    for e in elems:
        t = e.get("t", "BALL")
        el = mb.elements.new(type=t)
        el.radius = e["R"] * MB_K
        el.stiffness = e.get("s", 2.0)
        if t == "CAPSULE":
            a, b = Vector(e["a"]), Vector(e["b"])
            el.co = (a + b) / 2
            el.size_x = (b - a).length / 2
            el.rotation = quat_to(b - a)
        else:
            el.co = e["co"]
        if t == "ELLIPSOID":
            sx, sy, sz = e["size"]
            el.size_x, el.size_y, el.size_z = sx, sy, sz
            if "rot" in e:
                el.rotation = e["rot"]
    bpy.context.view_layer.update()
    active(ob)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    smooth(ob)
    set_mat(ob, m)
    if smooth_iter:
        sm = ob.modifiers.new("Smooth", "CORRECTIVE_SMOOTH")
        sm.iterations = smooth_iter
        sm.smooth_type = "SIMPLE"
        sm.use_only_smooth = True
    return ob


def prim(kind, name, c, m, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), **kw):
    fn = {"sphere": bpy.ops.mesh.primitive_uv_sphere_add,
          "cyl": bpy.ops.mesh.primitive_cylinder_add,
          "cone": bpy.ops.mesh.primitive_cone_add,
          "cube": bpy.ops.mesh.primitive_cube_add,
          "torus": bpy.ops.mesh.primitive_torus_add,
          "ico": bpy.ops.mesh.primitive_ico_sphere_add}[kind]
    fn(location=loc, rotation=rot, **kw)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    link(ob, c)
    set_mat(ob, m)
    if kind in ("sphere", "torus", "ico"):
        smooth(ob)
    return ob


def mesh_from(name, verts, faces, c, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    set_mat(ob, m)
    return ob


def ribbon(name, pts, widths, normal, c, m, thick=0.008, subd=1, flare=None):
    """Flat strip along pts; width direction = tangent x normal."""
    pts = [Vector(p) for p in pts]
    nrm = [Vector(normal)] * len(pts) if not isinstance(normal[0], (tuple, list, Vector)) else [Vector(n) for n in normal]
    verts, faces = [], []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(nrm[i]).normalized()
        w = widths[i] if isinstance(widths, (list, tuple)) else widths
        verts += [p - side * w / 2, p + side * w / 2]
        if i:
            k = 2 * i
            faces.append((k - 2, k - 1, k + 1, k))
    ob = mesh_from(name, verts, faces, c, m)
    s = ob.modifiers.new("Solid", "SOLIDIFY")
    s.thickness = thick
    if subd:
        sd = ob.modifiers.new("Subd", "SUBSURF")
        sd.levels = subd
        sd.render_levels = subd
    smooth(ob)
    return ob


def tube(name, pts, radii, c, m, res=10, flat=1.0):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 4
    cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p, r in zip(sp.bezier_points, pts, radii):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = r
    ob = bpy.data.objects.new(name, cu)
    c.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def curved_panel(name, c, m, rx, ry, z0, z1, a0, a1, flare=1.15, thick=0.02, segs=10, cy=0.0, cx=0.0, bevel=True):
    """Elliptical-cylinder band section. a in degrees, 0 = front (-Y)."""
    verts, faces = [], []
    rows = 3
    for j in range(rows + 1):
        f = j / rows
        z = z0 + (z1 - z0) * f
        s = 1 + (flare - 1) * f
        for i in range(segs + 1):
            a = math.radians(a0 + (a1 - a0) * i / segs)
            verts.append((cx + math.sin(a) * rx * s, cy - math.cos(a) * ry * s, z))
    W = segs + 1
    for j in range(rows):
        for i in range(segs):
            faces.append((j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i))
    ob = mesh_from(name, verts, faces, c, m)
    so = ob.modifiers.new("Solid", "SOLIDIFY")
    so.thickness = thick
    so.offset = 1
    if bevel:
        bv = ob.modifiers.new("Bevel", "BEVEL")
        bv.width = thick * 0.4
        bv.segments = 2
    smooth(ob)
    return ob


def dome(name, c, m, loc, scale, rot=(0, 0, 0), thick=0.02, cut=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=(0, 0, 0))
    ob = bpy.context.active_object
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut - 1e-4], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.name = name
    ob.location, ob.scale, ob.rotation_euler = loc, scale, rot
    link(ob, c)
    set_mat(ob, m)
    so = ob.modifiers.new("Solid", "SOLIDIFY")
    so.thickness = thick / max(scale)
    smooth(ob)
    return ob


def mirror_x(fn):
    """Call fn(side) for side in (-1, +1)."""
    return [fn(s) for s in (-1, 1)]


# ---------------------------------------------------------------- materials
M = dict(
    skin=mat("Skin", "#748620", 0.5, col2="#5C6A18", nscale=6, spec=0.35),
    skin_dark=mat("SkinDark", "#5F7A22", 0.6),
    hair=mat("Hair", "#2A2030", 0.4, col2="#151018", nscale=20, spec=0.6),
    red=mat("ClothRed", "#B2262A", 0.75, col2="#861A1F", nscale=5, spec=0.3),
    red_dark=mat("ClothRedDark", "#7E1A1E", 0.8),
    redpaint=mat("ArmorRed", "#B5282B", 0.45, col2="#8A1C20", nscale=4, spec=0.5),
    steel=mat("Steel", "#C3BFB6", 0.32, 0.85, col2="#8E8A83", nscale=10),
    gold=mat("Gold", "#D4A03A", 0.3, 1.0, col2="#9C6B1E", nscale=12),
    navy=mat("Pants", "#2C2A3C", 0.85, col2="#1E1C2C", nscale=4, spec=0.25),
    leather=mat("Leather", "#4D3425", 0.7, col2="#33231A", nscale=7),
    leather_dark=mat("LeatherDark", "#2F2620", 0.75),
    bead=mat("Bead", "#5E2C1C", 0.35),
    wrap=mat("Wrap", "#D2C3A2", 0.9, col2="#AFA081", nscale=9),
    tusk=mat("Tusk", "#EEE4C9", 0.35, col2="#CDBE98", nscale=6),
    eye=mat("Eye", "#F3C02A", 0.2, emit=("#F3C02A", 0.6)),
    pupil=mat("Pupil", "#120C08", 0.2),
    mouth=mat("Mouth", "#2A1410", 0.8),
    claw=mat("Claw", "#3B4A1A", 0.4),
    emblem=mat("Emblem", "#EFE6D6", 0.8),
    blade=mat("Blade", "#DCDDE0", 0.12, 1.0, col2="#A9ABB2", nscale=3),
)

ROOT = coll("COL_OrcBlademaster")
C_BODY = coll("COL_Body", ROOT)
C_HEAD = coll("COL_Head", ROOT)
C_ARMOR = coll("COL_Armor", ROOT)
C_CLOTH = coll("COL_Cloth", ROOT)
C_WEAPON = coll("COL_Weapon", ROOT)
C_ENV = coll("COL_Env")

# ---------------------------------------------------------------- body + head (skin metaballs)
SH = Vector((0.43, 0.0, 1.60))   # shoulder (side +)
EL = Vector((0.59, 0.03, 1.27))  # elbow
WR = Vector((0.66, -0.02, 0.98))  # wrist
HEAD = Vector((0.0, -0.03, 1.97))


def S(v, s):
    return Vector((v.x * s, v.y, v.z))


skin = []
# torso
skin += [
    dict(t="ELLIPSOID", co=(0, 0.01, 1.08), R=0.2, size=(1.1, 0.85, 1.0)),
    dict(t="ELLIPSOID", co=(0, -0.01, 1.24), R=0.21, size=(1.08, 0.92, 1.0)),
    dict(t="ELLIPSOID", co=(0, 0.02, 1.45), R=0.28, size=(1.3, 0.85, 1.0)),
    dict(t="ELLIPSOID", co=(0, 0.06, 1.64), R=0.21, size=(1.5, 0.85, 0.6)),  # traps/upper back
    dict(t="CAPSULE", a=(0, 0.04, 1.70), b=(0, -0.01, 1.85), R=0.105),  # neck
]
for s in (-1, 1):
    skin += [
        dict(t="ELLIPSOID", co=(0.13 * s, -0.15, 1.50), R=0.135, size=(1.25, 0.6, 0.85)),  # pec
        dict(t="ELLIPSOID", co=(0.27 * s, 0.06, 1.42), R=0.14, size=(0.8, 1.0, 1.3)),  # lat
        dict(t="BALL", co=S(SH, s), R=0.16),  # delt
        dict(t="CAPSULE", a=S(SH, s), b=S(EL, s), R=0.105),
        dict(t="ELLIPSOID", co=S(SH.lerp(EL, 0.5) + Vector((0, -0.05, 0)), s), R=0.115, size=(0.95, 1.0, 1.3)),  # biceps
        dict(t="ELLIPSOID", co=S(SH.lerp(EL, 0.45) + Vector((0, 0.06, 0)), s), R=0.1, size=(0.9, 1.0, 1.3)),  # triceps
        dict(t="CAPSULE", a=S(EL, s), b=S(WR, s), R=0.08),
        dict(t="ELLIPSOID", co=S(EL.lerp(WR, 0.25), s), R=0.105, size=(1.0, 1.0, 1.3)),  # forearm bulk
        dict(t="ELLIPSOID", co=S(WR + Vector((0.01, -0.02, -0.1)), s), R=0.085, size=(0.65, 1.05, 1.1)),  # hand
    ]
    for k in range(3):  # abs
        skin.append(dict(t="ELLIPSOID", co=(0.055 * s, -0.215, 1.31 - k * 0.075), R=0.05, size=(1.0, 0.5, 0.8)))
# head
H = HEAD
skin += [
    dict(t="ELLIPSOID", co=H + Vector((0, 0.03, 0.04)), R=0.12, size=(0.95, 1.05, 1.0)),  # cranium
    dict(t="ELLIPSOID", co=H + Vector((0, -0.06, -0.075)), R=0.112, size=(1.12, 1.05, 0.78)),  # jaw
    dict(t="ELLIPSOID", co=H + Vector((0, -0.12, -0.105)), R=0.07, size=(1.5, 0.9, 0.75)),  # underbite chin
    dict(t="ELLIPSOID", co=H + Vector((0, -0.125, 0.035)), R=0.055, size=(2.3, 0.8, 0.6)),  # brow ridge
    dict(t="ELLIPSOID", co=H + Vector((0, -0.165, -0.02)), R=0.045, size=(1.45, 1.0, 0.9)),  # nose
]
for s in (-1, 1):
    skin += [
        dict(t="ELLIPSOID", co=H + Vector((0.075 * s, -0.11, -0.025)), R=0.048, size=(1.0, 0.9, 0.8)),  # cheekbones
        dict(t="ELLIPSOID", co=H + Vector((0.085 * s, -0.06, -0.11)), R=0.045, size=(0.9, 1.1, 0.8)),  # jaw corners
        dict(t="ELLIPSOID", co=H + Vector((0.05 * s, -0.135, 0.035)), R=0.032, size=(1.4, 0.8, 0.7),
             rot=Quaternion((0, 1, 0), math.radians(20 * s))),  # angry brow knot
    ]
SKIN = metaballs("SM_Orc_Body", skin, C_BODY, M["skin"], res=0.01)
bpy.context.view_layer.update()
_dg = bpy.context.evaluated_depsgraph_get()


_SKIN_EVAL = SKIN.evaluated_get(_dg)


def surf_y(x, z, y0=-2.0):
    hit, loc, *_ = _SKIN_EVAL.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))
    assert hit, (x, z)
    return loc.y


def surf_x(side, y, z):
    hit, loc, *_ = _SKIN_EVAL.ray_cast(Vector((side * 2.0, y, z)), Vector((-side, 0, 0)))
    assert hit, (side, y, z)
    return loc.x


def on_face(x, dz, inset=0.0):
    z = H.z + dz
    return Vector((x, surf_y(x, z) + inset, z))


# ---------------------------------------------------------------- face details (raycast-placed)
for s in (-1, 1):
    e = on_face(0.047 * s, -0.002, 0.007)
    ob = prim("sphere", f"SM_Eye_{s}", C_HEAD, M["eye"], loc=e, scale=(0.026, 0.013, 0.015), rot=(0, math.radians(-12 * s), 0), segments=20, ring_count=10)
    prim("sphere", f"SM_Pupil_{s}", C_HEAD, M["pupil"], loc=e + Vector((-0.004 * s, -0.009, 0.0)), scale=(0.006, 0.004, 0.007), segments=12, ring_count=6)
    tube(f"SM_EyeLid_{s}", [on_face(0.024 * s, 0.006, -0.002), on_face(0.047 * s, 0.012, -0.003), on_face(0.072 * s, 0.004, -0.001)],
         [0.004, 0.005, 0.003], C_HEAD, M["pupil"])
    # eyebrows: thick dark hair on brow ridge, angled down to the nose (angry)
    tube(f"SM_Brow_{s}", [on_face(0.012 * s, 0.022, -0.002), on_face(0.05 * s, 0.038, -0.004), on_face(0.1 * s, 0.06, 0.0)],
         [0.01, 0.012, 0.004], C_HEAD, M["hair"])
    # nostrils
    prim("sphere", f"SM_Nostril_{s}", C_HEAD, M["mouth"], loc=on_face(0.02 * s, -0.035, 0.004), scale=(0.008, 0.006, 0.005), segments=10, ring_count=6)
    # tusks from the lower jaw
    t0 = on_face(0.052 * s, -0.085, 0.01)
    tube(f"SM_Tusk_{s}", [t0, t0 + Vector((0.012 * s, -0.014, 0.035)), t0 + Vector((0.02 * s, -0.006, 0.075))],
         [0.019, 0.014, 0.001], C_HEAD, M["tusk"])
    # ears: large, pointed, sweeping out/back/up
    ex = surf_x(s, H.y - 0.005, H.z + 0.0)
    d = Vector((0.85 * s, 0.4, 0.35)).normalized()
    ear = prim("cone", f"SM_Ear_{s}", C_HEAD, M["skin"], loc=Vector((ex - 0.01 * s, H.y - 0.005, H.z)) + d * 0.08,
               scale=(0.014, 0.055, 0.16), vertices=12, radius1=1, depth=1)
    ear.rotation_mode = "QUATERNION"
    ear.rotation_quaternion = d.to_track_quat("Z", "Y")
    smooth(ear)
    sd = ear.modifiers.new("Subd", "SUBSURF")
    sd.levels = 2
    prim("torus", f"SM_Earring_{s}", C_HEAD, M["gold"], loc=Vector((ex + 0.01 * s, H.y + 0.03, H.z - 0.035)),
         rot=(0, math.radians(90), 0), major_radius=0.02, minor_radius=0.005)
# mouth: grim line under the nose
tube("SM_Mouth", [on_face(-0.065, -0.07, 0.003), on_face(-0.03, -0.065, 0.003), on_face(0, -0.066, 0.003),
                  on_face(0.03, -0.065, 0.003), on_face(0.065, -0.07, 0.003)], [0.003, 0.005, 0.005, 0.005, 0.003], C_HEAD, M["mouth"])

# hair cap (scalp, pulled back)
hairb = [
    dict(t="ELLIPSOID", co=H + Vector((0, 0.045, 0.06)), R=0.128, size=(0.97, 1.05, 0.95)),
    dict(t="ELLIPSOID", co=H + Vector((0, 0.03, 0.17)), R=0.055, size=(1.0, 1.0, 1.0)),
]
HAIR = metaballs("SM_Orc_HairCap", hairb, C_HEAD, M["hair"], res=0.01)
bm = bmesh.new()
bm.from_mesh(HAIR.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.y < H.y + 0.04 and v.co.z < H.z + 0.14) or (v.co.y < H.y + 0.1 and v.co.z < H.z + 0.06) or (v.co.z < H.z - 0.0 and v.co.y < H.y + 0.07)], context="VERTS")
bm.to_mesh(HAIR.data)
bm.free()

# beard: chin-strap along the jaw + long goatee with red tie
beard = [
    dict(t="CAPSULE", a=H + Vector((0, -0.14, -0.13)), b=H + Vector((0, -0.165, -0.25)), R=0.058),
    dict(t="CAPSULE", a=H + Vector((0, -0.165, -0.25)), b=H + Vector((0, -0.16, -0.37)), R=0.035),
    dict(t="BALL", co=H + Vector((0, -0.16, -0.40)), R=0.022),
]
for s in (-1, 1):
    beard += [dict(t="CAPSULE", a=H + Vector((0.112 * s, -0.01, -0.03)), b=H + Vector((0.065 * s, -0.12, -0.125)), R=0.03),
              dict(t="CAPSULE", a=H + Vector((0.065 * s, -0.12, -0.125)), b=H + Vector((0.02 * s, -0.15, -0.14)), R=0.032)]
metaballs("SM_Orc_Beard", beard, C_HEAD, M["hair"], res=0.008)
prim("cyl", "SM_BeardTie", C_HEAD, M["red"], loc=H + Vector((0, -0.165, -0.3)), scale=(0.032, 0.032, 0.025), vertices=16)
prim("cyl", "SM_BeardRing", C_HEAD, M["gold"], loc=H + Vector((0, -0.165, -0.33)), scale=(0.026, 0.026, 0.008), vertices=16)
for s in (-1, 1):  # mustache flowing into the beard
    tube(f"SM_Mustache_{s}", [on_face(0.01 * s, -0.05, -0.004), on_face(0.045 * s, -0.058, -0.006), on_face(0.075 * s, -0.1, -0.004)],
         [0.007, 0.011, 0.008], C_HEAD, M["hair"])

# topknot ring + plume
TK = H + Vector((0, 0.03, 0.2))
prim("cyl", "SM_TopknotRing", C_HEAD, M["gold"], loc=TK, scale=(0.05, 0.05, 0.035), vertices=24)
prim("cyl", "SM_TopknotBand", C_HEAD, M["red"], loc=TK + Vector((0, 0, -0.04)), scale=(0.055, 0.055, 0.018), vertices=24)
# plume volume (metaballs) + strand tubes on top for definition
pv = [
    dict(t="CAPSULE", a=TK, b=TK + Vector((0, 0.0, 0.1)), R=0.05),
    dict(t="ELLIPSOID", co=TK + Vector((-0.02, 0.08, 0.13)), R=0.08, size=(1.35, 1.1, 0.8)),
    dict(t="ELLIPSOID", co=TK + Vector((-0.03, 0.22, 0.12)), R=0.08, size=(1.4, 1.1, 0.75)),
    dict(t="ELLIPSOID", co=TK + Vector((-0.02, 0.33, 0.08)), R=0.065, size=(1.3, 1.0, 1.0)),
    dict(t="ELLIPSOID", co=TK + Vector((0.0, 0.41, -0.08)), R=0.05, size=(1.2, 1.0, 1.2)),
    dict(t="BALL", co=TK + Vector((0.0, 0.45, -0.22)), R=0.03),
]
metaballs("SM_Orc_HairPlume", pv, C_HEAD, M["hair"], res=0.012)
import random
random.seed(7)
for i in range(16):
    ox = random.uniform(-0.12, 0.1)
    oy = random.uniform(-0.03, 0.06)
    up = random.uniform(0.08, 0.16)
    back = random.uniform(0.3, 0.55)
    drop = random.uniform(-0.1, -0.42)
    pts = [TK + Vector((ox * 0.2, 0, 0.02)), TK + Vector((ox * 0.5, -0.03 + oy * 0.3, up * 0.7)),
           TK + Vector((ox * 0.9, 0.08 + oy, up)), TK + Vector((ox * 1.2, back * 0.65, up * 0.7)),
           TK + Vector((ox * 1.4, back, drop * 0.5)), TK + Vector((ox * 1.6, back * 1.05, drop))]
    tube(f"SM_HairStrand_{i:02d}", pts, [0.025, 0.035, 0.035, 0.028, 0.015, 0.001], C_HEAD, M["hair"])
# red head ribbons streaming back from the topknot band
for s, (dx, dz) in zip((-1, 1), ((0.04, 0.03), (0.07, -0.06))):
    pts = [TK + Vector((0.05 * s, 0.03, -0.04))]
    for k in range(1, 7):
        pts.append(TK + Vector((dx * s * (1 + k * 0.6), 0.1 * k, dz + 0.04 * math.sin(k * 1.4) - 0.015 * k)))
    ribbon(f"SM_HeadRibbon_{s}", pts, [0.03, 0.045, 0.05, 0.05, 0.045, 0.04, 0.02], (s, 0, 0), C_CLOTH, M["red"], thick=0.004)

# hands: fingers + claws (relaxed, slightly curled)
for s in (-1, 1):
    hand = S(WR + Vector((0.01, -0.02, -0.1)), s)
    for i, dx in enumerate((-0.04, -0.014, 0.014, 0.04)):
        base = hand + Vector((0, -0.05 + abs(dx) * 0.3, -0.03 + 0.012 * abs(i - 1.5)))
        base.x += dx * 0.4 * s
        base.y += dx
        p1 = base + Vector((0.005 * s, -0.035, -0.055))
        p2 = p1 + Vector((0.0, 0.018, -0.05))
        tube(f"SM_Finger_{s}_{i}", [base, p1, p2], [0.026, 0.023, 0.018], C_BODY, M["skin"])
        prim("cone", f"SM_Claw_{s}_{i}", C_BODY, M["claw"], loc=p2 + Vector((0, 0.008, -0.02)),
             scale=(0.013, 0.013, 0.022), rot=(math.radians(160), 0, 0), vertices=8)
    thumb0 = hand + Vector((-0.045 * s, -0.04, 0.02))
    tube(f"SM_Thumb_{s}", [thumb0, thumb0 + Vector((-0.02 * s, -0.04, -0.04)), thumb0 + Vector((-0.005 * s, -0.065, -0.08))],
         [0.028, 0.023, 0.018], C_BODY, M["skin"])

# ---------------------------------------------------------------- bead necklace (diagonal)
N = 20
for i in range(N):
    a = 2 * math.pi * i / N
    p = Vector((math.cos(a) * 0.24, math.sin(a) * 0.2, 0))
    p.z = -0.16 * (1 - math.sin(a)) * (0.55 + 0.45 * math.cos(a))
    p += Vector((0.0, -0.01, 1.72))
    if p.y < 0:
        p.y -= 0.05 + 0.08 * max(0, -p.z) 
    r = 0.05 if i % 5 else 0.058
    prim("sphere", f"SM_Bead_{i:02d}", C_ARMOR, M["bead"], loc=p, scale=(r, r, r), segments=24, ring_count=12)
    if i % 5 == 0:
        prim("sphere", f"SM_BeadGold_{i:02d}", C_ARMOR, M["gold"], loc=p + (p - Vector((0, 0, p.z))).normalized() * 0.01, scale=(0.032,) * 3, segments=16, ring_count=8)


# ---------------------------------------------------------------- chest straps (X harness) + sash + belly guard
def strap_loop(name, tilt, zc, rx, ry, w, m, c, yoff=0.0, thick=0.012):
    pts, nrm = [], []
    for i in range(41):
        a = 2 * math.pi * i / 40
        p = Vector((math.cos(a) * rx, math.sin(a) * ry + yoff, 0))
        p.z = p.x * math.tan(tilt)
        pts.append(p + Vector((0, 0, zc)))
        nrm.append(Vector((math.cos(a) / rx, math.sin(a) / ry, 0)).normalized())
    return ribbon(name, pts, w, nrm, c, m, thick=thick, subd=0)


strap_loop("SM_Strap_A", math.radians(40), 1.44, 0.335, 0.255, 0.075, M["leather"], C_ARMOR)
strap_loop("SM_Strap_B", math.radians(-40), 1.44, 0.34, 0.26, 0.075, M["leather"], C_ARMOR)
prim("cyl", "SM_StrapBuckle", C_ARMOR, M["steel"], loc=(0, -0.275, 1.44), rot=(math.radians(90), 0, 0), scale=(0.055, 0.055, 0.015), vertices=8)
# belly guard: leather band with steel trim above the sash
curved_panel("SM_BellyGuard", C_ARMOR, M["leather"], 0.285, 0.255, 1.2, 1.34, -170, 170, flare=0.96, thick=0.02, segs=40)
curved_panel("SM_BellyTrim", C_ARMOR, M["steel"], 0.289, 0.259, 1.315, 1.345, -170, 170, flare=0.97, thick=0.022, segs=40)

# waist sash (red, thick)
strap_loop("SM_Sash", 0, 1.16, 0.3, 0.275, 0.14, M["red"], C_CLOTH, thick=0.03)
strap_loop("SM_SashTop", math.radians(5), 1.22, 0.305, 0.28, 0.035, M["red_dark"], C_CLOTH, thick=0.03)
KN = Vector((-0.05, -0.305, 1.15))
prim("sphere", "SM_SashKnot", C_CLOTH, M["red"], loc=KN, scale=(0.08, 0.05, 0.07), segments=24, ring_count=12)
for s in (-1, 1):
    prim("sphere", f"SM_SashKnotLoop_{s}", C_CLOTH, M["red"], loc=KN + Vector((0.075 * s, 0.015, 0.015)), scale=(0.07, 0.04, 0.05),
         rot=(0, math.radians(25 * s), 0), segments=20, ring_count=10)

# ---------------------------------------------------------------- pants, wraps, boots
pants = [dict(t="ELLIPSOID", co=(0, 0.01, 1.0), R=0.24, size=(1.12, 0.9, 0.7))]
for s in (-1, 1):
    pants += [
        dict(t="CAPSULE", a=(0.15 * s, 0.0, 0.98), b=(0.23 * s, -0.02, 0.62), R=0.17),
        dict(t="ELLIPSOID", co=(0.25 * s, -0.02, 0.58), R=0.19, size=(1.0, 1.0, 1.0)),  # baggy blouse
        dict(t="ELLIPSOID", co=(0.26 * s, -0.01, 0.45), R=0.15, size=(1.0, 1.0, 0.65)),
    ]
metaballs("SM_Orc_Pants", pants, C_CLOTH, M["navy"], res=0.014)

for s in (-1, 1):
    x = 0.26 * s
    metaballs(f"SM_ShinWrap_{s}", [dict(t="CAPSULE", a=(x, 0, 0.42), b=(x, 0, 0.13), R=0.088),
                                   dict(t="ELLIPSOID", co=(x, -0.01, 0.31), R=0.093, size=(1, 1, 1.4))],
              C_CLOTH, M["wrap"], res=0.01)
    for k, z in enumerate((0.34, 0.2)):
        for d in (-1, 1):
            ob = prim("torus", f"SM_ShinX_{s}_{k}_{d}", C_CLOTH, M["red"], loc=(x, 0, z),
                      rot=(math.radians(32 * d), 0, 0), major_radius=0.1, minor_radius=0.016,
                      major_segments=32, minor_segments=8)
            ob.scale = (1, 1.05, 0.6)
    metaballs(f"SM_Boot_{s}", [dict(t="ELLIPSOID", co=(x, -0.06, 0.065), R=0.09, size=(1.1, 1.75, 0.75)),
                               dict(t="CAPSULE", a=(x, 0.0, 0.08), b=(x, 0, 0.15), R=0.09)],
              C_ARMOR, M["leather_dark"], res=0.01)
    prim("cyl", f"SM_BootCuff_{s}", C_ARMOR, M["leather"], loc=(x, 0, 0.15), scale=(0.105, 0.105, 0.035), vertices=24)
    prim("torus", f"SM_BootStrap_{s}", C_ARMOR, M["leather"], loc=(x, -0.09, 0.07), rot=(math.radians(70), 0, 0), major_radius=0.08, minor_radius=0.012)
    dome(f"SM_KneeGuard_{s}", C_ARMOR, M["steel"], loc=(x, -0.11, 0.5), scale=(0.11, 0.08, 0.12), rot=(math.radians(-90), 0, 0), thick=0.018)
    prim("cyl", f"SM_KneeRivet_{s}", C_ARMOR, M["gold"], loc=(x, -0.195, 0.5), rot=(math.radians(90), 0, 0), scale=(0.018, 0.018, 0.01), vertices=12)
    prim("torus", f"SM_PantsBand_{s}", C_CLOTH, M["leather"], loc=(x, -0.005, 0.42), major_radius=0.11, minor_radius=0.02)

# ---------------------------------------------------------------- waist armor skirt (2 tiers of tassets)
TASSETS = [(-80, -16), (16, 80), (84, 140), (144, 216), (220, 276)]
for tier, (z0, z1, rx, ry, fl) in enumerate([(1.1, 0.84, 0.31, 0.28, 1.28), (0.92, 0.56, 0.4, 0.355, 1.2)]):
    for i, (a0, a1) in enumerate(TASSETS):
        if tier == 1 and i == 3:
            continue  # back is covered by the red cloth panel
        curved_panel(f"SM_Tasset_{tier}_{i}", C_ARMOR, M["leather"], rx, ry, z0, z1, a0, a1, flare=fl, thick=0.025)
        curved_panel(f"SM_TassetTrim_{tier}_{i}", C_ARMOR, M["steel"], rx * fl + 0.005, ry * fl + 0.005, z1 + 0.05, z1 - 0.005,
                     a0 + 1, a1 - 1, flare=1.02, thick=0.03)
        curved_panel(f"SM_TassetGold_{tier}_{i}", C_ARMOR, M["gold"], rx + 0.004, ry + 0.004, z0, z0 - 0.025, a0, a1, flare=1.01, thick=0.028)
        for k in range(3):
            a = math.radians(a0 + (a1 - a0) * (k + 0.5) / 3)
            f = 1 + (fl - 1) * 0.8
            prim("sphere", f"SM_TassetRivet_{tier}_{i}_{k}", C_ARMOR, M["gold"],
                 loc=(math.sin(a) * (rx * f + 0.03), -math.cos(a) * (ry * f + 0.03), z1 + 0.025), scale=(0.014,) * 3, segments=10, ring_count=6)


def cloth_panel(name, y_sign, z_top, z_bot, w, y0=0.33):
    pts = [Vector((0.02, y_sign * (y0 + 0.01 * k), z_top - (z_top - z_bot) * k / 6)) for k in range(7)]
    ribbon(name, pts, [w * (1 + 0.1 * k) for k in range(7)], (0, y_sign, 0), C_CLOTH, M["red"], thick=0.01, subd=1)


cloth_panel("SM_LoinFront", -1, 1.12, 0.48, 0.2, y0=0.37)
cloth_panel("SM_LoinBack", 1, 1.12, 0.52, 0.3, y0=0.3)
sp = []
for k in range(26):
    t = k / 25
    a = math.radians(60 + 320 * t)
    r = 0.07 * (1 - 0.7 * t)
    sp.append(Vector((0.02 + math.cos(a) * r, -0.428, 0.66 + math.sin(a) * r)))
ribbon("SM_Emblem", sp, [0.032 * (1 - 0.6 * k / 25) for k in range(26)], (0, -1, 0), C_CLOTH, M["emblem"], thick=0.004)
for s, (dx, L) in zip((-1, 1), ((-0.06, 0.55), (0.05, 0.45))):
    pts = [KN + Vector((dx, -0.03, -0.03 - L * k / 5)) + Vector((0.02 * math.sin(k) * s, -0.012 * k, 0)) for k in range(6)]
    ribbon(f"SM_SashTail_{s}", pts, [0.08, 0.09, 0.095, 0.09, 0.085, 0.08], (0, -1, 0), C_CLOTH, M["red"], thick=0.008)

# ---------------------------------------------------------------- shoulders: layered pauldrons
for s in (-1, 1):
    base = S(SH, s) + Vector((0.05 * s, 0.0, 0.1))
    tilt = (0, math.radians(-28 * s), 0)
    red = dome(f"SM_PauldronRed_{s}", C_ARMOR, M["redpaint"], loc=base + Vector((0.005 * s, 0, 0.03)), scale=(0.28, 0.265, 0.175), rot=tilt, thick=0.025, cut=0.0)
    rim = prim("torus", f"SM_PauldronRim_{s}", C_ARMOR, M["steel"], major_radius=1.0, minor_radius=0.09, major_segments=48, minor_segments=12)
    rim.parent = red
    rim.scale = (1, 1, 1.4)
    smooth(rim)
    rim2 = prim("torus", f"SM_PauldronRidge_{s}", C_ARMOR, M["steel"], loc=(0, 0, 0.62), major_radius=0.78, minor_radius=0.06, major_segments=48, minor_segments=10)
    rim2.parent = red
    smooth(rim2)
    for k in range(2):
        dome(f"SM_PauldronLame_{s}_{k}", C_ARMOR, M["steel"] if k else M["redpaint"],
             loc=base + Vector((0.1 * s * (k + 1), 0, -0.09 * (k + 1))), scale=(0.21 - 0.03 * k, 0.25 - 0.02 * k, 0.12),
             rot=(0, math.radians(-(50 + 12 * k) * s), 0), thick=0.02, cut=-0.05)
    prim("cone", f"SM_PauldronSpike_{s}", C_ARMOR, M["steel"], loc=base + Vector((0.05 * s, -0.03, 0.2)),
         scale=(0.045, 0.045, 0.055), rot=tilt, vertices=4)
    for k in range(5):
        a = math.radians(-80 + 40 * k)
        p = base + Vector((math.sin(a) * 0.08 * s, -math.cos(a) * 0.235, 0.1 - 0.03 * abs(math.sin(a))))
        prim("sphere", f"SM_PauldronRivet_{s}_{k}", C_ARMOR, M["gold"], loc=p, scale=(0.015,) * 3, segments=10, ring_count=6)

    mid = S(SH.lerp(EL, 0.65), s)
    d = S(EL, s) - S(SH, s)
    q = quat_to(d, "Z")
    ob = prim("cyl", f"SM_ArmBand_{s}", C_ARMOR, M["leather"], loc=mid, scale=(0.135, 0.135, 0.05), vertices=24)
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = q
    ob = prim("torus", f"SM_ArmBandRed_{s}", C_CLOTH, M["red"], loc=mid + d.normalized() * 0.06, major_radius=0.125, minor_radius=0.022)
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = q
    d2 = S(WR, s) - S(EL, s)
    q2 = quat_to(d2, "Z")
    bm_c = S(EL, s).lerp(S(WR, s), 0.5)
    ob = prim("cone", f"SM_Bracer_{s}", C_ARMOR, M["redpaint"], loc=bm_c, vertices=24, radius1=0.125, radius2=0.095, depth=0.26)
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = q2 @ Quaternion((1, 0, 0), math.pi)
    smooth(ob)
    for k, f in enumerate((0.1, 0.9)):
        ob = prim("torus", f"SM_BracerRim_{s}_{k}", C_ARMOR, M["steel"], loc=S(EL, s).lerp(S(WR, s), f),
                  major_radius=0.122 - 0.03 * f, minor_radius=0.02)
        ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = q2
    ob = prim("cube", f"SM_BracerPlate_{s}", C_ARMOR, M["steel"], loc=bm_c + Vector((0.09 * s, -0.02, 0)), scale=(0.02, 0.06, 0.1))
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = q2
    for k in range(3):
        f = 0.3 + 0.2 * k
        ob = prim("torus", f"SM_BracerWrap_{s}_{k}", C_CLOTH, M["red"], loc=S(EL, s).lerp(S(WR, s), f),
                  major_radius=0.118 - 0.03 * f, minor_radius=0.012)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = q2 @ Quaternion((1, 0, 0), math.radians(18 * (1 if k % 2 else -1)))


# ---------------------------------------------------------------- weapon: curved dao/scimitar
def build_sword():
    L = 0.95
    n = 24
    verts, faces = [], []
    for i in range(n + 1):
        t = i / n
        x = t * L
        bend = 0.18 * t ** 2
        w = 0.07 + 0.045 * math.sin(math.pi * min(t * 1.1, 1.0) * 0.9)
        if t > 0.88:
            w *= max(0.05, (1 - t) / 0.12)
        spine = Vector((x, 0, bend))
        edge = Vector((x, 0, bend - w))
        verts += [spine + Vector((0, 0.006, 0)), spine + Vector((0, -0.006, 0)), edge]
        if i:
            k = 3 * i
            faces += [(k - 3, k, k + 2, k - 1), (k - 2, k - 1, k + 2, k + 1), (k - 3, k - 2, k + 1, k)]
    ob = mesh_from("SM_Sword_Blade", verts, faces, C_WEAPON, M["blade"])
    ob.data.transform(Matrix.Translation((0.06, 0, 0.035)))
    return ob


blade = build_sword()
guard = prim("cyl", "SM_Sword_Guard", C_WEAPON, M["gold"], rot=(0, math.radians(90), 0), scale=(0.07, 0.06, 0.025), vertices=8, loc=(0.05, 0, 0))
collar = prim("cyl", "SM_Sword_Collar", C_WEAPON, M["gold"], rot=(0, math.radians(90), 0), scale=(0.03, 0.025, 0.03), vertices=8, loc=(0.09, 0, 0.005))
grip = prim("cyl", "SM_Sword_Grip", C_WEAPON, M["red"], rot=(0, math.radians(90), 0), scale=(0.022, 0.02, 0.13), vertices=16, loc=(-0.09, 0, 0))
pommel = prim("cyl", "SM_Sword_Pommel", C_WEAPON, M["gold"], rot=(0, math.radians(90), 0), scale=(0.03, 0.028, 0.02), vertices=8, loc=(-0.22, 0, 0))
for k in range(6):
    prim("torus", f"SM_Sword_Wrap_{k}", C_WEAPON, M["red_dark"], loc=(-0.19 + 0.04 * k, 0, 0), rot=(0, math.radians(90 + 20 * (-1) ** k), 0),
         major_radius=0.022, minor_radius=0.005)
for s in (-1, 1):
    ribbon(f"SM_Sword_Tassel_{s}", [(-0.23, 0, 0), (-0.26, 0.01 * s, -0.08), (-0.25 + 0.03 * s, 0.02 * s, -0.2), (-0.27 + 0.05 * s, 0.03 * s, -0.32)],
           [0.02, 0.025, 0.03, 0.02], (0, 1, 0), C_WEAPON, M["red"], thick=0.004)
SW = bpy.data.objects.new("EMPTY_Sword", None)
C_WEAPON.objects.link(SW)
for ob in list(C_WEAPON.objects):
    if ob is not SW:
        ob.parent = SW
# held in right hand (-X), blade pointing forward-down
_dir = Vector((-0.12, -0.5, -0.86)).normalized()
_z = (Vector((0.85, -0.5, 0)) - _dir * _dir.dot(Vector((0.85, -0.5, 0)))).normalized()
_y = _z.cross(_dir)
SW.rotation_mode = "QUATERNION"
SW.rotation_quaternion = Matrix((_dir, _y, _z)).transposed().to_quaternion()
SW.location = S(WR + Vector((0.01, -0.07, -0.11)), -1) + _dir * 0.09

# ---------------------------------------------------------------- lighting / world / camera
world = bpy.data.worlds.new("WRL_Parchment")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = hexcol("#E8E0D2")
bg.inputs["Strength"].default_value = 0.45


def light(name, kind, loc, rot, energy, color="#FFFFFF", size=1.0):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = hexcol(color)[:3]
    if kind == "AREA":
        ld.size = size
    if kind == "SUN":
        ld.angle = math.radians(8)
    ob = bpy.data.objects.new(name, ld)
    C_ENV.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


light("LGT_Key_Sun", "SUN", (0, 0, 5), (50, 0, -35), 4.0, "#FFF1DC")
light("LGT_Rim_Area", "AREA", (1.5, 2.5, 3.0), (-50, 0, 150), 400, "#FFE7C8", 2.0)
light("LGT_Fill_Area", "AREA", (-2.5, -2.0, 1.5), (70, 0, -50), 70, "#DDE6FF", 3.0)

ground = None and prim("cyl", "SM_Ground", C_ENV, mat("Ground", "#D9CFBD", 0.9), loc=(0, 0, -0.01), scale=(1.2, 1.2, 0.01), vertices=48)

scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.45
scene.render.film_transparent = True

target = bpy.data.objects.new("EMPTY_CamTarget_Orc", None)
C_ENV.objects.link(target)
cam_d = bpy.data.cameras.new("CAM_Orc")
cam = bpy.data.objects.new("CAM_Orc", cam_d)
C_ENV.objects.link(cam)
scene.camera = cam
tt = cam.constraints.new("TRACK_TO")
tt.target = target
tt.track_axis = "TRACK_NEGATIVE_Z"
tt.up_axis = "UP_Y"

SHOTS = {
    "front": dict(loc=(0, -8, 1.2), tgt=(0, 0, 1.2), ortho=2.7, res=(700, 900), sword=False),
    "side": dict(loc=(-8, 0, 1.2), tgt=(0, 0, 1.2), ortho=2.7, res=(700, 900), sword=False),
    "back": dict(loc=(0, 8, 1.2), tgt=(0, 0, 1.2), ortho=2.7, res=(700, 900), sword=False),
    "hero": dict(loc=(-0.8, -1.6, 0.45), tgt=(0.12, 0, 1.2), lens=20, res=(900, 1100), sword=True),
    "face": dict(loc=(-0.55, -0.75, 1.96), tgt=(0.05, -0.03, 1.86), lens=40, res=(700, 800), sword=False),
}


def render_all():
    for name, sh in SHOTS.items():
        cam.location = sh["loc"]
        target.location = sh["tgt"]
        if "ortho" in sh:
            cam_d.type = "ORTHO"
            cam_d.ortho_scale = sh["ortho"]
        else:
            cam_d.type = "PERSP"
            cam_d.lens = sh["lens"]
        C_WEAPON.hide_render = not sh["sword"]
        for ob in C_WEAPON.objects:
            ob.hide_render = not sh["sword"]
        scene.render.resolution_x, scene.render.resolution_y = sh["res"]
        scene.render.filepath = os.path.join(OUT, f"{name}.png")
        bpy.ops.render.render(write_still=True)


bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(OUT.rstrip("/")), "orc_blademaster.blend"))
if RENDER:
    render_all()
tris = 0
dg = bpy.context.evaluated_depsgraph_get()
for ob in ROOT.all_objects:
    if ob.type in ("MESH", "CURVE"):
        me = ob.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
print("TRIS", tris)
