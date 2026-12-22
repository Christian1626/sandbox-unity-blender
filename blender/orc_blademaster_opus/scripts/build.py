"""Rebuild the whole model in the open Blender file. Run from Blender's text editor or through the MCP."""
import sys, importlib
P = '/Users/christian/Documents/repo/blender/orc_blademaster_opus/scripts'
if P not in sys.path: sys.path.insert(0, P)
sys.dont_write_bytecode = True
import lib, look, body, gear, hair, sword
for m in (lib, look, body, gear, hair, sword): importlib.reload(m)
STEPS = [look.materials, look.studio, body.build_body, body.build_face, body.build_hands, gear.build_pants, gear.build_legs, gear.build_waist, gear.build_cloth, gear.build_chest,
         gear.build_pauldron, gear.build_bracers, gear.build_beads, hair.build_hair, hair.build_face_hair, sword.build_sword]
if __name__ == '__main__':
    for f in STEPS: f()
