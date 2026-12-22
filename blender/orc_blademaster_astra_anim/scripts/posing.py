"""Pose controls in the actor's space, independent of the authored bone rolls."""
from math import radians

import bpy
from mathutils import Euler, Matrix, Vector as V
from mathutils.bvhtree import BVHTree

from astra_rig import FINGERS, SIDES, UP, guide


def rig():
    return bpy.data.objects["ARM_Orc"]


def update():
    bpy.context.view_layer.update()


def rotation(x=0, y=0, z=0):
    return Euler(tuple(map(radians, (x,y,z))), "XYZ").to_matrix()


def basis(axis, edge):
    a = V(axis).normalized()
    n = a.cross(V(edge)).normalized()
    assert n.length > .99
    return Matrix((a,n.cross(a),n)).transposed()


BLADE = basis((.13,-.66,-1), (1,-.36,.15))


def relative(name, angles=(0,0,0), offset=(0,0,0)):
    pb = rig().pose.bones[name]
    rest = pb.bone.matrix_local.to_3x3()
    pb.rotation_quaternion = (rest.transposed() @ rotation(*angles) @ rest).to_quaternion()
    pb.location = rest.transposed() @ V(offset)


def start(position=(0,0,0), turn=0):
    for b in rig().pose.bones:
        if "clearance" in b:
            b["clearance"] = 0.
            if "_plate_" in b.name:
                b.location.y = b.location.z = 0.
        if b.rotation_mode == "QUATERNION":
            b.rotation_quaternion = (1,0,0,0)
            b.location = (0,0,0)
    root = rig().pose.bones["root"]
    root.location = position
    root.rotation_euler = (0,0,radians(turn))


def body(drop=.12, lean=12, twist=-25, look=20, shift=0, roll=0, jaw=0, pitch=None, hips=None):
    hip_yaw = twist*.55 if hips is None else hips
    relative("pelvis", (lean*.28,roll,hip_yaw), (shift,0,-drop))
    for i in range(1,4):
        relative(f"spine_{i:02}", (lean*.24, -roll*.38, (twist-hip_yaw)/3))
    tilt = -.72*lean if pitch is None else pitch
    relative("neck", (tilt*.4,0,look*.4))
    relative("head", (tilt*.6,0,look*.6))
    relative("jaw", (jaw,0,0))


def target(name, point, rot=None):
    pb = rig().pose.bones["CTRL_"+name]
    rest = pb.bone.matrix_local
    pb.location = rest.to_3x3().transposed() @ (V(point)-rest.translation)
    if rot is not None:
        r = rest.to_3x3()
        pb.rotation_quaternion = (r.transposed() @ rot @ r).to_quaternion()


def foot(side, x, y, height=0, pitch=0, yaw=0, outward=.20, sole_points=None):
    # Pivot about the actual lowest point of the sole, not the ankle.
    s = SIDES[side]
    rot = rotation(-pitch, 0, yaw)
    if sole_points is None:
        ankle = guide("Ankle",side)
        sole = bpy.data.objects["SM_Outsole" + (".001" if side == "L" else "")]
        sole_points = [v.co-ankle for v in sole.data.vertices]
    z = min((rot @ v).z for v in sole_points)
    floor = min(q.z for q in sole_points)
    flat = [v for v in sole_points if v.z < floor+.0001]
    pivot = (max if pitch>0 else min)(flat, key=lambda v:v.y)
    roll = rotation(z=yaw) @ pivot - rot @ pivot
    target(side+"_foot", (x+roll.x,y+roll.y,height-z), rot)
    target(side+"_knee", (x+outward*s, min(-.6,y-.66), .5))


def arm(side, wrist, rot, pole):
    s = SIDES[side]
    target(side+"_hand", wrist, rot)
    target(side+"_elbow", V((.46*s,0,1.37))+V(pole))


def sword(grip, direction, curve, pole=(-.48,.48,-.28)):
    r = basis(direction,curve) @ BLADE.transposed()
    wrist = V(grip) + r @ (guide("Wrist","R")-guide("Hand","R"))
    arm("R",wrist,r,pole)


def left(wrist, angles=(-30,0,0), pole=(.48,.35,-.38), curl=18):
    arm("L",wrist,rotation(*angles),pole)
    for name in FINGERS:
        for i in (1,2):
            relative(f"L_{name}_{i:02}", (0, curl*(.35 if name == "thumb" else 1), 0))


def fit_armor():
    """Keep the authored thigh response; add only the travel needed at this pose."""
    armature = rig()
    armature.update_tag()
    update()
    deps = bpy.context.evaluated_depsgraph_get()
    objects = bpy.data.objects

    def separate(name, mesh, obstacles, axis):
        b = armature.pose.bones[name]
        parent = b.parent
        frame = (parent.matrix @ parent.bone.matrix_local.inverted()).to_3x3()
        data = objects[mesh].evaluated_get(deps).data
        points = [v.co.copy() for v in data.vertices]
        # Keep Blender's diagonals on non-planar quads, as in BVHTree.FromObject.
        faces = [tuple(t.vertices) for t in data.loop_triangles]
        directions = [V(axis)]
        if "_plate_" in name:
            directions.extend(V((axis[0]*x,y,z)).normalized() for x,y,z in (
                (1,.6,0),(1,-.6,0),(1,0,1),(.3,1,.45),(.3,-1,.45),(.15,0,1),
                (.3,1,0),(.3,-1,0),(0,1,1),(0,-1,1)))
        for step in range(31):
            for direction in directions if step else directions[:1]:
                offset = direction*(step*.01)
                move = frame @ offset
                probe = BVHTree.FromPolygons([v+move for v in points],faces,all_triangles=True)
                if not any(probe.overlap(tree) for tree in obstacles):
                    if "_plate_" in name:
                        b.location.y, b.location.z = offset.y, offset.z
                    b["clearance"] = offset.dot(V(axis))
                    return
        raise ValueError(f"Insufficient clearance for {name}")

    legs = [BVHTree.FromObject(objects[name],deps) for name in ("SM_Breeches","SM_Breeches.001")]
    for i in range(6):
        side = "R" if i<3 else "L"
        name = f"{side}_plate_{i%3+1:02}"
        separate(name,"SM_Lamellar"+(f".{i:03}" if i else ""),legs,(SIDES[side],0,0))
    targets = [BVHTree.FromObject(objects["SM_"+n],deps) for n in
               ("Bracer.001","UpperArm.001","Deltoid.001","Mandible")]
    separate("L_pauldron","SM_Pauldron",targets,(0,0,1))
    armature.update_tag()
    update()


def guard(distance=0, turn=0):
    start((0,-distance,0),turn)
    body(.16,16,-32,32)
    foot("L",.245,-.365,yaw=8)
    foot("R",-.30,.33,yaw=-37)
    sword((-.68,.29,.92),(-.43,.85,-.50),(.3,.48,1))
    left((.37,-.63,1.28),(-60,0,-20),(.53,.12,-.61))
    update()


TESTS = ("Garde", "Bras levés", "Accroupi", "Torsion", "Cou gauche", "Cou droit", "Mâchoire", "Repos")


def test_pose(index):
    guard()
    if index == 1:
        body(.05,0,0,0)
        relative("L_clavicle",(0,-15,0))
        relative("R_clavicle",(0,15,0))
        left((.57,-.05,2.32),(0,-155,0),(.58,.3,.38),0)
        sword((-.58,-.06,2.42),(-.26,0,1),(1,0,.26),(-.58,.3,.38))
    elif index == 2:
        body(.49,38,-6,8)
        foot("L",.38,-.13,yaw=20,outward=.38)
        foot("R",-.38,.09,yaw=-23,outward=.38)
        left((.70,-.48,1.25))
        sword((-.74,-.47,1.12),(-.74,-.65,-.09),(0,0,1))
    elif index == 3:
        body(.16,9,52,-45,hips=-4)
        left((.57,.48,1.46))
        sword((.02,-.77,1.44),(.76,-.56,.28),(-.2,.22,.94))
    elif index in (4,5):
        sign = 1 if index==4 else -1
        body(.12,5,0,sign*64,pitch=sign*24)
    elif index == 6:
        body(.11,4,-12,12,jaw=19)
    elif index == 7:
        start()
    fit_armor()
