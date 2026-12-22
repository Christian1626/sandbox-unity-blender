"""Blender -b --factory-startup --python-exit-code 1 -P build.py -- 1|2|3"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forge as g

if not bpy.app.background:
    raise RuntimeError("Build in an isolated Blender background process only")
stage = int(sys.argv[sys.argv.index('--') + 1])
assert stage in (1, 2, 3)
out = HERE / 'renders' / f'{stage:02}'
out.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'Astra - Maitre des Lames'
scene.unit_settings.system = 'METRIC'
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 96 if stage == 3 else 12
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = .06
scene.world = bpy.data.worlds.new('Astra_Parchment')
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (*g.linear('F1D3C5'), 1)
bg.inputs[1].default_value = .32
g.setup(stage)
cameras = g.group('Cameras')
lights = g.group('Lights')


def aim(obj, pos, target):
    obj.location = V(pos)
    obj.rotation_euler = (V(target) - V(pos)).to_track_quat('-Z', 'Y').to_euler()


def camera(name, pos, target, mm, size):
    data = bpy.data.cameras.new('CAM_' + name)
    o = g.link(cameras, data.name, data)
    t = g.link(cameras, 'EMPTY_CamTarget_' + name)
    t.location = V(target)
    t.empty_display_size = .045
    aim(o, pos, target)
    track = o.constraints.new('TRACK_TO')
    track.target = t
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'
    data.sensor_fit = 'VERTICAL'
    data.sensor_height = 36
    if mm:
        data.lens = mm
    else:
        data.type = 'ORTHO'
        data.ortho_scale = 2.55
    return o, size


shots = {
    'hero': camera('Hero', (-1.98, -4.05, .37), (.025, 0, 1.105), 63, (1350, 1800)),
    'front': camera('Front', (0, -8, 1.17), (0, 0, 1.17), 0, (1000, 1320)),
    'side': camera('Side', (-8, 0, 1.17), (0, 0, 1.17), 0, (1000, 1320)),
    'back': camera('Back', (0, 8, 1.17), (0, 0, 1.17), 0, (1000, 1320)),
    'face': camera('Face', (-.62, -1.29, 1.83), (.005, -.12, 1.91), 88, (1152, 1280)),
    'play': camera('Distance', (3.2, -5.2, 2.9), (0, 0, 1.17), 73, (640, 720)),
}


def light(name, pos, energy, width, color):
    data = bpy.data.lights.new('LGT_' + name, 'AREA')
    data.energy, data.shape, data.size = energy, 'DISK', width
    data.color = g.linear(color)
    aim(g.link(lights, data.name, data), pos, (0, 0, 1.35))


light('HighSun', (2.1, -3.6, 5.8), 735, 1.25, 'FFE6C1')
light('Skylight', (-3.4, -2.8, 2.7), 165, 3.8, 'E3E1FF')
light('Edge', (-.4, 2.2, 3.6), 680, 2.1, 'FFD6AF')
light('Blade', (-2.4, -.15, .56), 47, 1.42, 'FFD0A3')


def frame(name):
    scene.camera, (w, h) = shots[name]
    scale = 1 if stage == 3 or name == 'play' else .55
    scene.render.resolution_x, scene.render.resolution_y = round(w * scale), round(h * scale)
    scene.render.filepath = str(out / (name + '.png'))


frame('hero')
import model

model.make(stage)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
count = 0
for collection in g.ROOT.children:
    total = 0
    for ob in collection.all_objects:
        if ob.type == 'MESH':
            me = ob.evaluated_get(dg).data
            total += sum(len(p.vertices) - 2 for p in me.polygons)
    print('BUDGET', collection.name, total)
    count += total
print('ASTRA', stage, len(scene.objects), 'objects', count, 'triangles')
if stage == 3:
    assert count <= 150000, count
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.region_3d.view_perspective = 'CAMERA'
            space.overlay.show_overlays = False
            space.shading.color_type = 'VERTEX'
            space.shading.show_cavity = True
    scene.render.filepath = '//renders/03/hero.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'Maitre_des_Lames.blend'), compress=True)
for shot in shots:
    if stage == 1 and shot == 'face':
        continue
    model.weapon.hide_render = shot not in ('hero', 'play')
    frame(shot)
    bpy.ops.render.render(write_still=True)
