"""Samples the blade in world space: base and tip, 16 sub-frames per action frame. Bone-driven, so no mesh evaluation is needed."""
import bpy, json, math
import numpy as np
N = 16; CACHE = '/Users/christian/Documents/repo/blender/orc_blademaster_opus_vfx/scripts/lame.json'
def echantillonner(action='AN_Orc_Attack_Combo_2M', n=65):
    import deux_mains as dm; dm.jouer(action); me = bpy.data.objects['WP_Sabre'].data; arm = bpy.data.objects['ARM_Orc']; pb = arm.pose.bones['R_hand']; ri = arm.data.bones['R_hand'].matrix_local.inverted()
    B, T = me.vertices[945].co.copy(), me.vertices[2939].co.copy(); out = []; sc = bpy.context.scene
    cachees = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_viewport]
    for o in cachees: o.hide_viewport = True
    for i in range(n*N+1):
        sc.frame_set(i//N, subframe=(i % N)/N); D = arm.matrix_world@pb.matrix@ri; out.append([i/N, *(D@B), *(D@T)])
    for o in cachees: o.hide_viewport = False
    json.dump(out, open(CACHE, 'w')); return np.array(out)
def lire(): return np.array(json.load(open(CACHE)))
