"""Spline the approved controls, solve contacts in world space, then bake corrections."""
from math import degrees, sin, pi

import bpy
from mathutils import Quaternion, Vector as V

import posing as p
from blocking import curves, record


def ease(t):
    t = max(0., min(1., t))
    return t*t*(3-2*t)


def arc(t, *keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t <= b:
            return x+(y-x)*ease((t-a)/(b-a))
    return keys[-1][1]


def blade_path(key, samples):
    # Break the ambiguous half turns of the wrist on the outside of the body.
    extra = {
        "light_02": {
            15: ((.34,-.66,1.30),(.95,-.31,-.08),(.3,.95,.45)),
            16: ((.02,-.83,1.21),(.10,-.98,-.13),(.94,.1,.5)),
            17: ((-.25,-.74,1.10),(-.62,-.74,-.18),(.74,-.62,.55)),
        },
        "combo": {
            15: ((.17,-.61,2.01),(.65,.15,.77),(-.6,.4,.6)),
            16: ((-.21,-.49,2.10),(-.22,.6,.8),(-.6,-.8,.5)),
            17: ((-.54,-.23,1.98),(-.73,.58,.42),(-.58,-.73,.32)),
            18: ((-.71,-.06,1.78),(-.84,.48,.2),(-.48,-.84,.32)),
            29: ((.23,-.68,1.21),(.84,-.55,-.11),(.55,.84,.48)),
            30: ((-.08,-.82,1.14),(.02,-1,-.22),(1,0,.55)),
            31: ((-.43,-.66,1.04),(-.76,-.63,-.25),(.6,-.7,.9)),
            32: ((-.71,-.30,.96),(-.97,-.1,-.26),(-.1,-.4,1)),
            33: ((-.78,.09,.89),(-.84,.5,-.2),(.05,.3,1)),
        },
    }
    poses = dict(samples)
    hand = p.rig().pose.bones["CTRL_R_hand"]
    path = hand.path_from_id()
    for f, args in extra.get(key,{}).items():
        p.sword(*args)
        poses.setdefault(f,{}).update({path+".location":tuple(hand.location),
                                      path+".rotation_quaternion":tuple(hand.rotation_quaternion)})
    previous = None
    for _, values in sorted(poses.items()):
        channel = path+".rotation_quaternion"
        q = Quaternion(values[channel])
        if previous is not None and previous.dot(q)<0:
            q.negate()
        values[channel] = tuple(q)
        previous = q
    return sorted(poses.items())


def soles():
    p.start()
    p.rig().update_tag()
    p.update()
    deps = bpy.context.evaluated_depsgraph_get()
    points = {}
    for side,suffix in (("L",".001"),("R","")):
        mesh = bpy.data.objects["SM_Outsole"+suffix].evaluated_get(deps).data
        ankle = p.guide("Ankle",side)
        points[side] = [v.co-ankle for v in mesh.vertices]
    return points


def stride(key, f, side, sole):
    s = p.SIDES[side]
    if key=="walk":
        t = (f+(16 if side=="R" else 0))%32
        y = -.30+.0375*t if t<=16 else arc(t,(16,.30),(20,.34),(24,.04),(28,-.245),(32,-.30))
        height = arc(t,(16,0),(20,.11),(24,.155),(28,.095),(32,0))
        pitch = arc(t,(0,10),(4,0),(8,0),(12,-6),(16,-23),(20,-39),(24,-15),(28,8),(32,10))
        p.foot(side,.235*s,y,height,pitch,8*s,sole_points=sole)
    else:
        t = (f+(10 if side=="R" else 0))%20
        y = -.26+.12*t if t<=5 else arc(t,(5,.34),(8,.55),(10,.45),(12,.14),(15,-.30),(18,-.45),(20,-.26))
        height = arc(t,(5,0),(8,.32),(10,.37),(12,.34),(15,.265),(18,.16),(20,0))
        pitch = arc(t,(0,6),(2,0),(5,-36),(8,-63),(10,-54),(12,-37),(15,-10),(18,12),(20,6))
        p.foot(side,.195*s,y,height,pitch,6*s,sole_points=sole)


def attacks(key, f, sole):
    root = p.rig().pose.bones["root"]
    angle = degrees(root.rotation_euler.z)
    offset = .36 if key=="combo" else 0
    pivot = V((.245,-.365,0))

    def plant(side, x, y, height=0, pitch=0, yaw=None, outward=.20):
        pos = p.rotation(z=-angle) @ (V((x,y,0))-root.location)
        if yaw is None:
            yaw = 8 if side=="L" else -37
        p.foot(side,pos.x,pos.y,height,pitch,yaw-angle,outward,sole[side])

    if key=="light_01" or (key=="combo" and f<=14):
        step = arc(f,(4,0),(7,.185),(8,.36))
        plant("L",.245,-.365-step,arc(f,(4,0),(6,.12),(7,.095),(8,0)),
              arc(f,(4,0),(7,10),(8,0)))
        follow = arc(f,(16,0),(20,.24),(24,.36))
        plant("R",-.30,.33-follow,arc(f,(16,0),(20,.10),(24,0)),
              arc(f,(0,0),(4,-8),(8,-44),(16,-44),(20,-8),(24,0)))
    elif key=="light_02" or (key=="combo" and f<=27):
        t = f-(14 if key=="combo" else 0)
        root.location = pivot-p.rotation(z=angle)@pivot-V((0,offset,0))
        plant("L",.245,-.365-offset,yaw=angle+8)
        if t>=11:
            plant("R",-.30,.33-offset)
        else:
            # Carry the trailing foot clear before rotating it around the front ankle.
            start_y = .33+offset
            lift = arc(t,(0,0),(3,.09),(6,.24),(9,.24),(10,.075),(11,0))
            pitch = arc(t,(0,-44 if offset else 0),(3,-39),(9,-39),(11,0))
            x = arc(t,(0,-.30),(3,-.24),(9,-.24),(11,-.30))
            y = arc(t,(0,start_y),(3,.27),(9,.27),(11,.33))
            yaw = arc(t,(0,-37),(3,-18),(9,-18),(11,-42))
            p.foot("R",x,y,lift,pitch,yaw,sole_points=sole["R"])
    else:
        t = f-(27 if key=="combo" else 0)
        travel = .88*ease((t-8)/16)
        if 8<t<24:
            travel = -root.location.y-offset
        front = arc(t,(8,.245),(16,.19),(22,.31),(28,.31),(33,.245))
        knee = arc(t,(16,.2),(22,.46),(28,.46),(34,.2))
        plant("L",front,-.365-offset-travel,
              arc(t,(8,0),(12,0),(16,.18),(20,0),(28,0),(31,.055),(33,0)),
              arc(t,(8,0),(12,-25),(16,-25),(20,8),(22,0)),outward=knee)
        plant("R",arc(t,(8,-.30),(12,-.26),(20,-.26),(22,-.30)),
              arc(t,(8,.33),(12,.40),(20,.40),(22,.33))-offset-travel,
              arc(t,(8,0),(12,.035),(16,.14),(20,.035),(22,0)),
              arc(t,(0,0),(8,-14),(12,-49),(20,-49),(24,-45),(28,-45),(40,0)))


def reach():
    bones = p.rig().pose.bones
    p.update()
    for side in ("L","R"):
        upper = bones[side+"_arm_upper"]
        ctrl = bones["CTRL_"+side+"_hand"]
        direction = ctrl.matrix.translation-upper.matrix.translation
        limit = upper.bone.length+bones[side+"_arm_lower"].bone.length-.002
        if direction.length>limit:
            local = bones["root"].matrix.inverted() @ (upper.matrix.translation+direction.normalized()*limit)
            p.target(side+"_hand",local)


def refine(key, samples, stage, loop):
    actor = p.rig()
    sole = soles()
    end = samples[-1][0]
    source = bpy.data.actions.new("Astra | interpolation")
    controls = curves(source,actor,blade_path(key,samples),True,loop)
    fields = [(actor.path_resolve(c.data_path),c) for c in controls
              if "clearance" not in c.data_path and "_plate_" not in c.data_path]
    result = []
    for f in range(end+1):
        p.start()
        for field,c in fields:
            field[c.array_index] = c.evaluate(f)
        for b in actor.pose.bones:
            if b.rotation_mode=="QUATERNION":
                b.rotation_quaternion.normalize()
        if loop:
            for side in ("L","R"):
                stride(key,f,side,sole[side])
        else:
            attacks(key,f,sole)
        reach()
        p.fit_armor()
        result.append((f,record(actor.pose.bones,result[-1][1] if result else {})))
    bpy.data.actions.remove(source)
    return result
