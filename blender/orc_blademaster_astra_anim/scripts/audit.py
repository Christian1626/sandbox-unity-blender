"""Measure the evaluated meshes of the saved NLA strips, in metres."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from blocking import ACTIONS
from finish import soles
from posing import guide, rig

scene = bpy.context.scene
actor = rig()
bones = actor.pose.bones
objects = bpy.data.objects
tracks = actor.animation_data.nla_tracks
deps = bpy.context.evaluated_depsgraph_get()
meshes = [o for o in scene.objects if o.type=="MESH"]
body = [o for o in meshes if o.users_collection[0].name!="COL_Dao"]
assert len(tracks)==6 and scene.render.fps==30 and scene.render.fps_base==1
assert [t.name for t in tracks if not t.mute]==[ACTIONS["combo"][0]]
for track in tracks:
    track.mute = True
rest = soles()


def tree(name):
    return BVHTree.FromObject(objects[name],deps)


def vertices(name):
    return objects[name].evaluated_get(deps).data.vertices


def pose():
    inv = bones["root"].matrix.inverted()
    return [inv @ b.matrix for b in bones if b.bone.use_deform]


def diff(a,b):
    return max(abs(x-y) for u,v in zip(a,b) for r,s in zip(u,v) for x,y in zip(r,s))


def contact(key, f, side):
    if key in ("walk","run"):
        half,last,speed = (16,16,.0375) if key=="walk" else (10,5,.12)
        phase = (f+(half if side=="R" else 0))%(2*half)
        return speed if phase<=last else None
    if key=="combo":
        if f<=14:
            key = "light_01"
        elif f<=27:
            key,f = "light_02",f-14
        else:
            key,f = "heavy",f-27
    if key=="light_01":
        planted = not (4<f<8) if side=="L" else not (16<f<24)
    elif key=="light_02":
        planted = side=="L" or f==0 or f>=11
    else:
        planted = not (8<f<24 or (side=="L" and 28<f<33))
    return 0 if planted else None


def footprint(side):
    # Compare the same material point on the bevel before and after the heel/toe roll.
    sole = vertices("SM_Outsole"+(".001" if side=="L" else ""))
    ankle = guide("Ankle",side)
    bone = bones[side+"_foot"]
    transform = bone.matrix @ bone.bone.matrix_local.inverted()
    flat = [i for i,v in enumerate(rest[side]) if v.z < -.1599]
    pivot = min(flat,key=lambda i:sole[i].co.z)
    x = transform.to_3x3().col[0].normalized()
    y = V((-x.y,x.x,0)).normalized()
    offset = rest[side][pivot]
    point = sole[pivot].co-x*offset.x-y*offset.y
    return point.xy, min(v.co.z for v in sole)


def measure(key,name,end):
    track = tracks[name]
    action = track.strips[0].action
    curves = action.layers[0].strips[0].channelbags[0].fcurves
    assert tuple(action.frame_range)==(0,end) and action.name==name
    assert all(not c.data_path.endswith(".scale") and
               all(k.interpolation=="BEZIER" for k in c.keyframe_points) for c in curves)
    track.mute = False
    scene.frame_set(0)
    start = pose()
    grip = [bones["R_hand"].matrix.inverted() @ v.co for v in vertices("SM_Hilt")]
    previous = {}
    issues = {}
    stats = dict(minBlade=10.,gripDrift=0.,slip=0.,penetration=0.,lift=0.,ik=0.)
    for f in range(end+1):
        scene.frame_set(f)
        hits = []
        if key in ("walk","run"):
            assert bones["root"].matrix.is_identity
        for side in ("L","R"):
            for joint in ("_hand","_foot"):
                b = side+joint
                gap = (bones[b].matrix.translation-bones["CTRL_"+b].matrix.translation).length
                stats["ik"] = max(stats["ik"],gap)
                if gap>.001:
                    hits.append(f"{b} IK {gap*1000:.1f}mm")
            point,z = footprint(side)
            stats["penetration"] = max(stats["penetration"],-z)
            speed = contact(key,f,side)
            if speed is None:
                previous.pop(side,None)
            else:
                stats["lift"] = max(stats["lift"],z)
                if side in previous:
                    slip = (point-previous[side]-V((0,speed))).length
                    stats["slip"] = max(stats["slip"],slip)
                    if slip>.001:
                        hits.append(f"{side} slip {slip*1000:.1f}mm")
                previous[side] = point
        blade = tree("SM_Dao")
        hits += [o.name for o in body if blade.overlap(BVHTree.FromObject(o,deps))]
        stats["minBlade"] = min(stats["minBlade"],min(v.co.z for v in vertices("SM_Dao")))
        hand = bones["R_hand"].matrix.inverted()
        stats["gripDrift"] = max(stats["gripDrift"],max(
            (hand @ v.co-ref).length for v,ref in zip(vertices("SM_Hilt"),grip)))
        thighs = [tree("SM_Breeches"+s) for s in ("",".001")]
        for i in range(6):
            plate = tree("SM_Lamellar"+(f".{i:03}" if i else ""))
            if any(plate.overlap(thigh) for thigh in thighs):
                hits.append(f"plate {i}")
        shoulder = tree("SM_Pauldron")
        for part in ("Bracer.001","UpperArm.001","Deltoid.001","Mandible","Core","Scalp"):
            if shoulder.overlap(tree("SM_"+part)):
                hits.append("pad/"+part)
        neck = tree("SM_Core")
        if not all(neck.overlap(tree(n)) for n in ("SM_Mandible","SM_Scalp")):
            hits.append("open neck")
        if neck.overlap(neck):
            hits.append("core self-intersection")
        hits += ["floor/"+o.name for o in meshes if o.evaluated_get(deps).bound_box[0][2]<-.001]
        if hits:
            issues[f] = hits
        if key in ("heavy","combo"):
            impact = 24 if key=="heavy" else 51
            if f==impact:
                frozen = pose()
            if impact<f<=impact+4:
                assert diff(frozen,pose())<1e-5
    stats["seam"] = diff(start,pose())
    stats["travel"] = round(-bones["root"].matrix.translation.y,4)
    track.mute = True
    print(key, {k:round(v,7) for k,v in stats.items()}, "issues",issues)
    return dict(frames=end+1,**stats,issues=issues)


weights = [v.groups for o in meshes for v in o.data.vertices]
report = {"bones":len(bones),"meshes":len(meshes),"vertices":len(weights),
          "maxInfluences":max(map(len,weights)),
          "weightError":max(abs(sum(g.weight for g in gs)-1) for gs in weights)}
assert report["maxInfluences"]<=4 and report["weightError"]<1e-5
report["actions"] = {k:measure(k,n,seq[-1][0]) for k,(n,seq) in ACTIONS.items()}
if "--" in sys.argv:
    Path(sys.argv[-1]).write_text(json.dumps(report,indent=2)+"\n")
