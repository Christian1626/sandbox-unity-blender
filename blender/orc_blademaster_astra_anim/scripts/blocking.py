"""Astra, 30 fps. Only stepped poses at this review milestone."""
from functools import partial

import bpy
from mathutils import Vector as V

from posing import body, fit_armor, foot, guard, left, relative, rig, rotation, start, sword


def stride(frame, running=False):
    half = 10 if running else 16
    k = frame % half
    s = 1 if frame % (half*2) < half else -1
    stance, swing = ("L","R") if s==1 else ("R","L")
    start()
    if running:
        # Load, push-off and flight. The pelvis rises, never the root.
        drop, tilt, reach, lean = {
            0:(.123,-3,1.,25), 2:(.195,-5,.57,30), 5:(.06,2,-.66,24), 8:(-.015,3,-1,20)
        }[k]
        planted = {0:(-.26,0,6), 2:(-.02,0,0), 5:(.34,0,-36), 8:(.55,.32,-63)}[k]
        free = {0:(.45,.37,-54), 2:(.14,.34,-37), 5:(-.30,.265,-10), 8:(-.45,.16,12)}[k]
        body(drop,lean,16*reach*s,-14*reach*s,.044*s,tilt*s,hips=-13*reach*s)
        foot(stance,.195*s,*planted,yaw=6*s)
        foot(swing,-.195*s,*free,yaw=-6*s)
        a = reach*s
        sword((-.65,.07-.18*a,1.16+.065*a),(-.33,.92,-.27+.13*a),(.06,.35,1))
        left((.41,-.36+.41*a,1.19-.19*a+.08*max(0,a)),(-57,5,0),(.28,.16,-.65),31)
        relative("mane_02",(12,0,0))
        relative("mane_03",(19,0,0))
        for side in ("L","R"):
            relative(side+"_ribbon_01",(12,0,0))
            relative(side+"_ribbon_02",(8,0,0))
    else:
        drop, tilt, reach, lean = {
            0:(.085,0,1.,10), 4:(.145,-5,.68,13), 8:(.071,-3,0.,9), 12:(.054,3,-.62,7)
        }[k]
        body(drop,lean,11*reach*s,-10*reach*s,.049*s if k else 0,tilt*s,hips=-11*reach*s)
        foot(stance,.235*s,-.30+.0375*k,pitch={0:10,4:0,8:0,12:-6}[k],yaw=8*s)
        free = {0:(.30,0,-23), 4:(.34,.11,-39), 8:(.04,.155,-15), 12:(-.245,.095,8)}[k]
        foot(swing,-.235*s,*free,yaw=-8*s)
        a = reach*s
        sword((-.70,-.035-.31*a,1.01-.025*a),(-.45,.64-.23*a,-.59-.16*a),(.2,.60,1))
        left((.61,-.17+.34*a,1.135-.065*a),(-21+20*a,0,0),(.34,.48,-.4),16)


def rising(f, distance=0):
    if f in (0,24):
        guard(distance+(.36 if f else 0))
        return
    travel, drop, lean, twist = {
        4:(.0,.24,25,-57), 7:(.13,.21,24,-38), 8:(.255,.255,25,-14),
        9:(.33,.215,19,9), 10:(.36,.122,5,38), 14:(.36,.106,3,59),
        16:(.36,.126,5,62), 20:(.36,.215,14,8)
    }[f]
    start((0,-distance-travel,0))
    body(drop,lean,twist,-.82*twist,roll=-4 if f<9 else 5,jaw=10 if 8<=f<=10 else 0)
    step = 0 if f<7 else .185 if f==7 else .36
    foot("L",.245,-.365+travel-step,.095 if f==7 else 0,10 if f==7 else 0,8)
    foot("R",-.30,.33+travel-(.24 if f==20 else 0),.08 if f==20 else 0,
         -44 if 8<=f<20 else -8,-22)
    grip, vector, arc = {
        4: ((-.52,.57,.92),(-.16,1,-.34),(.2,.4,1)),
        7: ((-.70,.29,.80),(-.56,.72,-.48),(.35,.65,1)),
        8: ((-.66,-.34,.76),(-.83,-.39,-.49),(-.36,-.1,1)),
        9: ((-.28,-.78,1.17),(-.44,-.88,.04),(-.1,-.2,1)),
        10:((.11,-.78,1.76),(.63,-.51,.71),(-.55,.14,.96)),
        14:((.37,-.63,1.88),(.94,.14,.47),(-.43,-.3,1)),
        16:((.43,-.53,1.72),(.97,.24,.31),(-.2,-.24,1)),
        20:((-.33,-.74,1.20),(-.76,-.61,-.32),(-.2,-.06,1))
    }[f]
    sword(grip,vector,arc,(-.58,.34 if f<9 else -.46,-.4))
    left((.26,-.74,1.21) if f<8 else (.64,.20 if f>=10 else -.14,1.14),(-40,0,0))


def turning(f, distance=0):
    if f in (0,22):
        guard(distance,360 if f else 0)
        return
    angle = {3:45,6:171,8:274,9:322,10:357,11:365,13:373,14:378,18:368}[f]
    pivot = V((.245,-.365,0))
    start(pivot-rotation(z=angle)@pivot+V((0,-distance,0)),angle)
    body(.205 if f<10 else .255,17,13 if f<10 else 43,31 if f<9 else -30,
         shift=.105,roll=5,jaw=11 if 8<=f<=10 else 0)
    foot("L",pivot.x,pivot.y,yaw=8)
    if f<11:
        foot("R",-.24,.27,.24 if 6<=f<=9 else .045,-39 if f<10 else -15,-18)
    else:
        rear = pivot+rotation(z=-angle)@(V((-.30,.33,0))-pivot)
        foot("R",rear.x,rear.y,yaw=360-angle-37)
    grip, vector = {
        3: ((-.65,.34,1.08),(-.76,.68,-.24)),
        6: ((-.67,.18,1.30),(-.78,.64,-.08)),
        8: ((-.84,-.16,1.36),(-1,-.22,0)),
        9: ((-.51,-.62,1.36),(-.66,-.76,0)),
        10:((.04,-.79,1.33),(.49,-.90,0)),
        11:((.21,-.71,1.34),(.93,-.36,0)),
        13:((.36,-.57,1.34),(.96,.30,0)),
        14:((.41,-.50,1.32),(.88,.48,0)),
        18:((-.47,-.49,1.05),(-.96,-.26,-.21))
    }[f]
    sword(grip,vector,(-vector[1],vector[0],.42),(-.7,.39 if f<9 else -.34,-.4))
    left((.51,-.41,1.38) if f<9 else (.68,.18,1.26),(-41,0,0),curl=26)


def heavy(f, distance=0, turn=0):
    if f in (0,40):
        guard(distance+(.88 if f else 0),turn)
        return
    if f==28:
        f = 24
    travel, height, drop, lean, twist = {
        8:(0,0,.405,40,-27), 12:(.16,.14,.09,4,-24), 16:(.44,.54,.09,-19,-12),
        20:(.70,.26,.10,10,-5), 22:(.83,.03,.22,32,0), 24:(.88,0,.44,48,6),
        34:(.88,0,.26,23,-15)
    }[f]
    start((0,-distance-travel,height),turn)
    body(drop,lean,twist,-twist,jaw=15 if 16<=f<=24 else 0)
    if 12<=f<=20:
        foot("L",.19,-.34,.18 if f==16 else 0,8 if f==20 else -25,9)
        foot("R",-.26,.40,.14 if f==16 else .035,-49,-18)
        relative("R_clavicle",(0,17,0))
    else:
        if f in (22,24):
            foot("L",.31,-.365,yaw=8,outward=.46)
        else:
            foot("L",.245,-.365,yaw=8)
        foot("R",-.30,.33,.09 if f==34 else 0,-45 if f in (22,24) else -14,-23)
    if f in (8,24):
        fold = -18 if f==8 else -24
        relative("banner_01",(fold,0,0))
        relative("banner_03",(fold*.6,0,0))
    grip, vector, arc = {
        8: ((-.61,.50,.81),(-.43,.91,-.09),(0,.15,1)),
        12:((-.65,-.06,1.97),(-.39,.68,.68),(.24,-.58,1)),
        16:((-.32,.07,2.22),(-.04,.97,.17),(0,-.17,1)),
        20:((-.24,-.39,2.27),(.06,.11,1),(0,-1,.1)),
        22:((-.17,-.92,1.48),(.01,-.98,.26),(0,.26,1)),
        24:((-.19,-.89,.67),(.04,-.74,-.72),(0,-.72,.74)),
        34:((-.63,-.54,.90),(-.58,-.69,-.50),(-.15,-.33,1))
    }[f]
    sword(grip,vector,arc,(-.67,-.27,.34) if 12<=f<=20 else (-.59,.35,-.1))
    left((.69,-.51,1.48) if 12<=f<=20 else (.65,.08,1.07),(-37,0,0))


def sequence(func, labels, *args):
    return [(f,label,partial(func,f,*args)) for f,label in labels]


WALK = sequence(stride, zip(range(0,33,4),("Contact G","Descente","Passage","Montée","Contact D",
                                           "Descente","Passage","Montée","Contact G")))
RUN = sequence(stride, zip((0,2,5,8,10,12,15,18,20),
               ("Contact G","Réception","Poussée","Suspension","Contact D","Réception","Poussée","Suspension","Contact G")),True)
LIGHT = [(0,"Garde"),(4,"Armé"),(7,"Pas"),(8,"Départ"),(9,"Taille"),(10,"Montée"),
         (14,"Extension"),(16,"Prolongement"),(20,"Retour"),(24,"Garde")]
SPIN = [(0,"Garde"),(3,"Élan"),(6,"Dos"),(8,"Pivot"),(9,"Balayage"),(10,"Taille"),
        (11,"Extension"),(14,"Prolongement"),(18,"Retour"),(22,"Garde")]
JUMP = [(0,"Garde"),(8,"Appui"),(12,"Envol"),(16,"Sommet"),(20,"Armé"),(22,"Frappe"),
        (24,"Impact"),(28,"Arrêt"),(34,"Relevé"),(40,"Garde")]
# First whole frame nearest each 60% cancel window. Only the last blow recovers.
COMBO = sequence(rising, LIGHT[:7])
COMBO += [(14+f,label,pose) for f,label,pose in sequence(turning, SPIN[1:7]+[(13,"Relais")],.36)]
COMBO += [(27+f,label,pose) for f,label,pose in sequence(heavy, JUMP[1:],.36,360)]
ACTIONS = {
    "walk": ("AN_Orc_Walk", WALK),
    "run": ("AN_Orc_Run", RUN),
    "light_01": ("AN_Orc_Attack_Light_01", sequence(rising,LIGHT)),
    "light_02": ("AN_Orc_Attack_Light_02", sequence(turning,SPIN)),
    "heavy": ("AN_Orc_Attack_Heavy", sequence(heavy,JUMP)),
    "combo": ("AN_Orc_Attack_Combo", COMBO),
}


def record(bones, previous):
    values = {}
    for b in bones:
        n = b.name
        path = b.path_from_id()
        if n=="root":
            values[path+".location"] = tuple(b.location)
            values[path+".rotation_euler"] = tuple(b.rotation_euler)
        if n.startswith("CTRL_") or n=="pelvis" or "_plate_" in n:
            values[path+".location"] = tuple(b.location)
        if "clearance" in b:
            values[path+'["clearance"]'] = (b["clearance"],)
        if n.startswith(("MCH_", "root")) or n.endswith(("_elbow","_knee")):
            continue
        if b.rotation_mode=="QUATERNION" and (n.startswith(("CTRL_", "spine_", "mane_", "banner_", "back_", "tassel_")) or
                "_ribbon_" in n or "_sash_" in n or
                n in ("pelvis","neck","head","jaw","L_clavicle","R_clavicle") or
                n.startswith("L_") and n.endswith(("_01","_02"))):
            field = path+".rotation_quaternion"
            q = b.rotation_quaternion.copy()
            if field in previous and sum(x*y for x,y in zip(previous[field],q)) < 0:
                q.negate()
            values[field] = tuple(q)
    return values


def curves(action, actor, samples, smooth=False, loop=False):
    slot = action.slots.new("OBJECT",actor.name)
    strip = action.layers.new("Poses").strips.new(type="KEYFRAME")
    bag = strip.channelbag(slot,ensure=True)
    for path,values in samples[0][1].items():
        keys = [(frame,pose[path]) for frame,pose in samples if path in pose]
        for i in range(len(values)):
            if path.endswith(".location") and "_plate_" in path and i==0:
                continue  # Driven axis, not an animator channel.
            curve = bag.fcurves.new(data_path=path,index=i)
            if loop:
                curve.modifiers.new("CYCLES")
            curve.keyframe_points.add(len(keys))
            for point,(frame,values_at_key) in zip(curve.keyframe_points,keys):
                point.co = (frame,values_at_key[i])
                point.interpolation = "BEZIER" if smooth else "CONSTANT"
                if smooth:
                    point.handle_left_type = point.handle_right_type = "AUTO_CLAMPED"
            curve.update()
    return bag.fcurves


def build(stage="blocking"):
    actor = rig()
    animation = actor.animation_data
    smooth = stage != "blocking"
    for key, (name,poses) in ACTIONS.items():
        samples = []
        for frame,label,pose in poses:
            pose()
            if not smooth:
                fit_armor()
            samples.append((frame,record(actor.pose.bones,samples[-1][1] if samples else {})))
        loop = key in ("walk","run")
        if smooth:
            from finish import refine
            samples = refine(key, samples, stage, loop)
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        curves(action,actor,samples,smooth,loop and smooth)
        action.use_frame_range = True
        action.frame_start, action.frame_end = 0, poses[-1][0]
        action.use_cyclic = loop
        for frame,label,_ in poses:
            action.pose_markers.new(label).frame = frame
        action["root_motion"] = key not in ("walk","run")
        track = animation.nla_tracks.new()
        track.name = name
        clip = track.strips.new(name,0,action)
        clip.extrapolation = "NOTHING"
        track.mute = True
        print(stage.upper(),name,action.frame_range[:],len(samples))
    animation.nla_tracks[ACTIONS["combo"][0]].mute = False
    scene = bpy.context.scene
    scene.frame_end = COMBO[-1][0]
    scene.frame_set(0)
    scene.render.resolution_x,scene.render.resolution_y = 1600,1000
    scene.render.filepath = "//previews/"
    cam = bpy.data.objects.new("CAM_Blocking",bpy.data.cameras.new("CAM_Blocking"))
    bpy.data.collections["COL_Cameras"].objects.link(cam)
    cam.data.type,cam.data.sensor_fit,cam.data.ortho_scale = "ORTHO","VERTICAL",4.55
    cam.location = (-5.2,-9.6,2.60)
    cam.rotation_euler = (V((0,-.67,1.95))-cam.location).to_track_quat("-Z","Y").to_euler()
    scene.camera = cam
