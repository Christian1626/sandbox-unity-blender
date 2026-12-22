"""Run in a disposable Blender process on an unmodified copy of Astra."""
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import astra_rig
import posing


def inspect(rig):
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    weights = [v.groups for o in meshes for v in o.data.vertices]
    error = max(abs(1-sum(g.weight for g in links)) for links in weights)
    limit = max(map(len,weights))
    assert error < 1e-5 and limit <= 4
    assert all(len(o.vertex_groups) == 1 for o in meshes if o.name.startswith(
        ("SM_Pauldron","SM_Lamellar","SM_Bracer","SM_KneeCap","SM_PrayerBead","SM_Dao")))
    print("AUDIT", len(rig.pose.bones), "bones,", len(meshes), "meshes,", len(weights),
          "vertices, max influences",limit,"normalization error",error)
    for side in "LR":
        prop = side+"_arm_IK"
        for value in (0.,1.):
            rig.pose.bones["root"][prop] = value
            rig.update_tag()
            posing.update()
            assert rig.pose.bones[side+"_arm_lower"].constraints[0].influence == value
    for i, label in enumerate(posing.TESTS):
        posing.test_pose(i)
        assert all(c.is_valid for b in rig.pose.bones for c in b.constraints)
        print("TEST", label, "shoulder lift", round(rig.pose.bones["L_pauldron"].rotation_euler.y,3))
    assert all(d.driver.is_valid for d in rig.animation_data.drivers)


def build(stage):
    assert bpy.app.background
    scene = bpy.context.scene
    assert scene.name.startswith("Astra")
    scene.render.fps, scene.render.fps_base = 30, 1.0
    scene.frame_start = 0
    scene.name = "Astra | Maître des Lames | 30 ips"
    rig = astra_rig.skeleton()
    astra_rig.mechanism(rig)
    astra_rig.bind(rig)
    inspect(rig)
    posing.guard()
    posing.fit_armor()
    scene.camera = bpy.data.objects["CAM_Front"]
    if stage != "rig":
        import blocking
        blocking.build(stage)
    bpy.context.preferences.filepaths.save_version = 0
    output = "Maitre_des_Lames_anim" if stage in ("rig","blocking","final") else stage
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE.parent / (output+".blend")), compress=True)


if __name__ == "__main__":
    build(sys.argv[-1])
