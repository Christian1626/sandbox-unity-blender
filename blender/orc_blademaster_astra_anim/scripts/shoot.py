"""Off-screen stills of the saved armature. Nothing here is saved to the .blend."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posing

scene = bpy.context.scene
rig = posing.rig()
mode, output = sys.argv[-2:]
folder = Path(output)
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.render_aa = "8"
shade = scene.display.shading
shade.light, shade.color_type = "STUDIO", "VERTEX"
shade.studio_light = "paint.sl"
shade.show_specular_highlight = False
shade.show_cavity, shade.cavity_type = True, "WORLD"
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0
cam = bpy.data.objects.new("CAM_Sheet", bpy.data.cameras.new("CAM_Sheet"))
cam.data.type, cam.data.sensor_fit = "ORTHO", "VERTICAL"
scene.collection.objects.link(cam)
scene.camera = cam


def shot(name, direction, center, height, aspect):
    direction = V(direction).normalized()
    cam.location = V(center)+direction*9
    cam.rotation_euler = (-direction).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale = height
    scene.render.resolution_x, scene.render.resolution_y = int(420*aspect), 420
    scene.render.filepath = str(folder / (name+".png"))
    bpy.ops.render.render(write_still=True)


def tests():
    for track in rig.animation_data.nla_tracks:
        track.mute = True
    posing.update()
    for i, label in enumerate(posing.TESTS):
        posing.test_pose(i)
        center = rig.pose.bones["head"].head if 4 <= i <= 6 else (0,0,1.8 if i==1 else 1.14)
        height = .94 if 4 <= i <= 6 else (4.35 if i==1 else 2.65)
        if i in (0,2):
            center, height = (-.54,0,1.1), 3.22
        shot("rig_"+str(i), ((-.6,-1,.08) if i in (0,5,6) else (0,-1,.02)), center, height, 1)
    return {"rig":list(enumerate(posing.TESTS))}


def actions():
    from blocking import ACTIONS
    result = {}
    regular = mode in ("curves","secondary","final")
    for track in rig.animation_data.nla_tracks:
        track.mute = True
    for key, (name, poses) in ACTIONS.items():
        if not regular and mode not in ("all","blocking",key):
            continue
        track = rig.animation_data.nla_tracks[name]
        track.mute = False
        frames = [(f,label) for f,label,_ in poses]
        if regular:
            end = poses[-1][0]
            frames = [(round(i*end/8),"") for i in range(9)]
        result[key] = frames
        height, y = {"walk":(2.65,.2), "run":(2.70,.2), "light_01":(3.35,0),
                     "light_02":(3.65,0), "heavy":(4.4,-.68), "combo":(4.4,-.80)}[key]
        center = (0,y,height*.45)
        for f,_ in frames:
            scene.frame_set(f)
            for suffix, direction in (("F",(0,-1,0)), ("P",(-1,0,0))):
                shot(f"{key}_{f}_{suffix}",direction,center,height,1.48)
        track.mute = True
    return result


result = tests() if mode == "rig" else actions()
if not result:
    raise ValueError(f"No poses selected for {mode}")
(folder / "poses.json").write_text(json.dumps(result))
