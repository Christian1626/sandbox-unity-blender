"""Astra's articulated costume and skeleton. World units: metres, forward: -Y."""
import math
from collections import defaultdict

import bpy
from mathutils import Vector as V


SIDES = {"L": 1, "R": -1}
FINGERS = ("index", "middle", "ring", "little", "thumb")
UP = V((0, 0, 1))
CHAINS = {}


def guide(name, side=None):
    key = name + ("_" + side if side else "")
    return bpy.data.objects["EMPTY_" + key].location.copy()


def fingers():
    hand = guide("Hand", "L")
    for i, name in enumerate(FINGERS[:4]):
        p = hand + V((.0614 - i*.0231, -.0564 + .0361*i, -.014 - .01*abs(i-1.5)))
        yield name, p, p + V((.054-i*.0132, -.029, -.09-.016*math.sin(i))), p + V((-.011-i*.0226, -.07, -.145+.02*abs(i-1.4)))
    p = hand + V((-.0361, -.06, .04))
    yield "thumb", p, p + V((-.065, -.04, -.04)), p + V((-.08, -.06, -.14))


def bone_chains():
    yield "mane", "head", [(0,-2,216), (-6,9,226), (-13,32,220), (-15,46,205), (-13,55,181), (-10,58,175)]
    yield "banner", "pelvis", [(0,-21,117), (1,-30,99), (2,-37,84), (3,-39,69), (4,-40,54)]
    yield "back", "pelvis", [(0,21,117), (1,30,99), (2,37,84), (3,39,69), (4,40,54)]
    yield "tassel", "R_hand", [(-69,-19,110), (-81,-19,95), (-84,-24,84), (-80,-32,66)]
    for side, s in SIDES.items():
        yield side+"_ribbon", "head", [(0,-2,212), (17*s,8,206), (35*s,24,211-s*5), (46*s,43,200-s*8)]
        yield side+"_sash", "pelvis", [(3,-27,119), (4+s*8,-32,106), (5+s*11,-37,98), (7+s*9,-41,79-3*s)]


def skeleton():
    scene = bpy.context.scene
    assert "ARM_Orc" not in bpy.data.objects
    col = bpy.data.collections.new("COL_Astra_Rig")
    scene.collection.children.link(col)
    data = bpy.data.armatures.new("ARM_Orc")
    rig = bpy.data.objects.new("ARM_Orc", data)
    col.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    groups = defaultdict(list)

    def bone(name, a, b, parent=None, group="Corps", control=False):
        eb = data.edit_bones.new(name)
        eb.head, eb.tail = a, b
        if parent:
            eb.parent = data.edit_bones[parent]
        eb.align_roll(UP if abs((V(b)-V(a)).normalized().z) < .98 else V((0,-1,0)))
        eb.use_deform = not control
        groups[group].append(name)

    bone("root", (0,0,0), (0,.35,0), group="Commandes", control=True)
    links = [("pelvis", guide("Pelvis")), ("spine_01", (0,.01,1.23)),
             ("spine_02", (0,.01,1.41)), ("spine_03", guide("Chest")),
             ("neck", guide("Neck")), ("head", guide("Skull")), ("end", (0,-.05,2.14))]
    parent = "root"
    for (name, a), (_, b) in zip(links, links[1:]):
        bone(name, a, b, parent)
        parent = name
    bone("jaw", (0,-.087,1.957), (.03,-.24,1.90), "head")
    for side, s in SIDES.items():
        p = side + "_"
        sh, el, wr, hand, hip, knee, ankle = [guide(n, side) for n in
            ("Shoulder", "Elbow", "Wrist", "Hand", "Hip", "Knee", "Ankle")]
        bone(p+"clavicle", (.045*s,0,1.736), sh, "spine_03")
        for limb, a, b, c, parent, target, pole in [
            ("arm", sh, el, wr, p+"clavicle", "hand", "elbow"),
            ("leg", hip, knee, ankle, "pelvis", "foot", "knee")]:
            upper, lower = p+limb+"_upper", p+limb+"_lower"
            bone(upper, a, b, parent)
            bone(lower, b, c, upper)
            bone(p+limb+"_twist", a, a.lerp(b, .58), upper, "Mécanismes")
            end = hand if limb == "arm" else ankle + V((.02*s,-.135,-.103))
            bone(p+target, c, end, lower)
            if limb == "leg":
                bone(p+"toe", end, end+V((0,-.105,-.014)), p+"foot")
            bone("CTRL_"+p+target, c, end, "root", "Commandes", True)
            axis = (c-a).normalized()
            pole_pos = b + ((b-a) - axis*(b-a).dot(axis)).normalized()*.62
            bone("CTRL_"+p+pole, pole_pos, pole_pos + UP*.105, "root", "Commandes", True)
            bone("MCH_"+p+pole, b, b+V((0,.06,0)), parent, "Mécanismes", True)
        for k in range(3):
            pt = V((s*(.18+.025*k), 0, 1.17))
            bone(f"{p}plate_{k+1:02}", pt, pt+V((0,.13,0)), "pelvis", "Armure")
    for name, a, b, c in fingers():
        bone("L_"+name+"_01", a, b, "L_hand", "Doigts")
        bone("L_"+name+"_02", b, c, "L_"+name+"_01", "Doigts")
    bone("L_pauldron", (.28,0,1.72), (.28,.19,1.72), "L_clavicle", "Armure")
    for name, parent, path in bone_chains():
        points = [V(p)*.01 for p in path]
        CHAINS[name] = points
        for i, (a, b) in enumerate(zip(points, points[1:]), 1):
            key = f"{name}_{i:02}"
            bone(key, a, b, parent, "Secondaires")
            parent = key
    bpy.ops.object.mode_set(mode="OBJECT")
    data.display_type = "STICK"
    rig.show_in_front = True
    for group, names in groups.items():
        collection = data.collections.new(group)
        collection.is_visible = group != "Mécanismes"
        for name in names:
            collection.assign(data.bones[name])
            data.bones[name].color.palette = {
                "Commandes":"THEME09", "Armure":"THEME03", "Secondaires":"THEME01"
            }.get(group, "THEME04")
    return rig


def mechanism(rig):
    pb = rig.pose.bones
    pb["root"].rotation_mode = "XYZ"

    def follow(owner, kind, target):
        con = pb[owner].constraints.new(kind)
        con.target = rig
        con.subtarget = target
        return con

    def drive(bone, prop, axis, source, channel, expression, clearance=0):
        b = pb[bone]
        b.rotation_mode = "XYZ"
        driver = b.driver_add(prop, axis).driver
        v = driver.variables.new()
        v.name, v.type = "v", "TRANSFORMS"
        t = v.targets[0]
        t.id, t.bone_target, t.transform_type = rig, source, channel
        t.transform_space = "LOCAL_SPACE"
        if channel == "ROT_Y":
            t.rotation_mode = "SWING_TWIST_Y"
        if clearance:
            b["clearance"] = 0.
            b.id_properties_ui("clearance").update(min=0., max=.30, description="Dégagement supplémentaire (m)")
            extra = driver.variables.new()
            extra.name = "gap"
            extra.targets[0].id = rig
            extra.targets[0].data_path = f'pose.bones["{bone}"]["clearance"]'
            expression += f"+({clearance})*gap"
        driver.expression = expression
        return driver

    for side, s in SIDES.items():
        p = side + "_"
        switch = p+"arm_IK"
        pb["root"][switch] = 1.0
        pb["root"].id_properties_ui(switch).update(min=0., max=1., description="0 : FK | 1 : IK")
        for limb, end, pole in (("arm","hand","elbow"), ("leg","foot","knee")):
            base = p+limb+"_upper"
            lower = p+limb+"_lower"
            ctrl = "CTRL_"+p+end
            ik = follow(lower, "IK", ctrl)
            ik.chain_count, ik.use_stretch = 2, False
            ik.pole_target, ik.pole_subtarget = rig, "CTRL_"+p+pole
            rot = follow(p+end, "COPY_ROTATION", ctrl)
            if limb == "arm":
                for constraint in (ik, rot):
                    driver = constraint.driver_add("influence").driver
                    var = driver.variables.new()
                    var.name = "amount"
                    var.targets[0].id = rig
                    var.targets[0].data_path = f'pose.bones["root"]["{switch}"]'
                    driver.expression = "amount"
            # Solve the roll of each asymmetric limb against its actual rest frame.
            def error(angle):
                ik.pole_angle = angle
                bpy.context.view_layer.update()
                rest = rig.data.bones[base].matrix_local.to_quaternion()
                return 1-abs(rest.dot(pb[base].matrix.to_quaternion()))

            angle = min((math.radians(a) for a in range(-180,181,15)), key=error)
            for i in range(1,14):
                step = math.radians(15)/(2**i)
                angle = min([angle, angle-step, angle+step], key=error)
            assert error(angle) < .0001, (base, angle)
            follow("MCH_"+p+pole, "COPY_LOCATION", lower)
            drive(p+limb+"_twist", "rotation_euler", 1, base, "ROT_Y", "-0.45*v")
        # The rigid shells open at the waist; the probes read knee travel relative to the pelvis.
        for k in range(3):
            plate = f"{p}plate_{k+1:02}"
            probe = "MCH_"+p+"knee"
            hinge = drive(plate, "rotation_euler", 0, probe, "LOC_Y", f"v*{.78+.26*k}")
            # On a high step the knee rises faster than it advances. Fold instead of detaching.
            rise = hinge.variables.new()
            rise.name, rise.type = "rise", "TRANSFORMS"
            sensor = rise.targets[0]
            sensor.id, sensor.bone_target = rig, probe
            sensor.transform_space, sensor.transform_type = "LOCAL_SPACE", "LOC_Z"
            hinge.expression += "-min(.63, max(0, rise-.15)*2)"
            drive(plate, "location", 0, probe, "LOC_Y", f"{s}*abs(v)*{.09+.025*k}",s)
            drive(plate, "rotation_euler", 1, probe, "LOC_X", f"-{s}*max(0,{s}*v)*1.1")
    drive("L_pauldron", "rotation_euler", 1, "MCH_L_elbow", "LOC_Z", "-1.52*max(0,v)")
    drive("L_pauldron", "location", 0, "MCH_L_elbow", "LOC_Z", ".16*max(0,v)")
    drive("L_pauldron", "location", 2, "MCH_L_elbow", "LOC_Z", ".12*max(0,v)",1)
    bpy.context.view_layer.update()


def mix(a, b, t):
    t = max(0., min(1., t))
    s = t*t*(3-2*t)
    return {a:1-s, b:s}


def along(name, co):
    path = CHAINS[name]
    candidates = []
    for i, (a, b) in enumerate(zip(path, path[1:])):
        v = b-a
        t = min(1., max(0., (co-a).dot(v)/v.length_squared))
        candidates.append(((co-a-v*t).length_squared, i+t))
    u = min(candidates)[1] + .5
    i = max(1, min(len(path)-2, int(u)))
    return mix(f"{name}_{i:02}", f"{name}_{i+1:02}", u-i)


def trunk(co):
    names = ["pelvis","spine_01","spine_02","spine_03","neck","head"]
    for i, (height, radius) in enumerate(((1.23,.07),(1.41,.10),(1.58,.07),(1.81,.09),(1.93,.03))):
        if co.z <= height+radius:
            return mix(names[i], names[i+1], (co.z-height+radius)/(2*radius))
    return {"head":1}


def binding(obj):
    """Each hard mesh gets a single joint, including its inlays, edges and studs."""
    base, _, suffix = obj.name[3:].partition(".")
    i = int(suffix or 0)
    c = sum((V(v) for v in obj.bound_box), V())/8
    p = "L_" if c.x > 0 else "R_"
    group = obj.users_collection[0].name
    if group == "COL_Dao":
        if base in ("SwordSilk","SwordSilkFold"):
            return lambda v: along("tassel", v)
        return "R_hand"
    if group == "COL_Portrait":
        if base in ("Mane","Crest","Flyaway","Windblade"):
            return lambda v: along("mane", v)
        if base == "Streamer":
            return lambda v: along(p+"ribbon", v)
        if base == "Mandible":
            return lambda v: mix("jaw", "head", (v.z-1.906)/.052)
        if base in ("ChinLocks","Goatee","GoateeKnot","BeardBrush","BeardTie","Whisker","LowerLip","Tooth","Fang"):
            return "jaw"
        return "head"
    if base == "Rivet":
        if i < 7:
            return "L_pauldron"
        if i < 43:
            return f"{p}plate_{(i-7)//6%3+1:02}"
        if i < 51:
            return p+("arm_lower" if c.z > .8 else "leg_lower")
        return trunk(c)
    if base in ("Pauldron","Lames","Arch","SculptedRim","Underplate","Boss","Pyramid",
                "LacquerLame","LameGold","GoldLeaf","RolledEdge","Inset"):
        return "L_pauldron"
    if base in ("Lamellar","SkirtEdge","Splint"):
        tier = (i//4 if base == "Splint" else i)%3
        return f"{p}plate_{tier+1:02}"
    if base in ("Fauld","Sash","SashPleat","SashCross","SilkKnot","Knot","SashLoop"):
        return "pelvis"
    if base in ("Baldric","Harness","HarnessEdge","Seam","WaistRail","Core","Oblique","Sternomastoid"):
        return trunk
    if base in ("Buckle","Pectoral","PrayerBead","BeadSpacer"):
        return "spine_03"
    if base == "Trapezius":
        return lambda v: mix("spine_03", p+"clavicle", (abs(v.x)-.075)/.245)
    if base in ("Deltoid","Scar","ScarLip"):
        return lambda v: mix(p+"clavicle", p+"arm_twist", (abs(v.x)-.255)/.18)
    if base in ("Biceps","Triceps","UpperArm"):
        def upper(v):
            if v.z < 1.46:
                return mix(p+"arm_lower",p+"arm_upper",(v.z-1.30)/.16)
            return mix(p+"arm_upper", p+"arm_twist", (v.z-1.46)/.20)
        return upper
    if base == "Forearm":
        return lambda v: mix(p+"hand", p+"arm_lower", (v.z-1.018)/.095)
    if base in ("Bracer","ArmBinding","Cuff","VambraceRim","Lining","HideCuff","CuffEdge","ArmFillet","ArmShield"):
        return p+"arm_lower"
    if base in ("Palm","Metacarpals","Grasp","GraspThumb"):
        return p+"hand"
    if base in ("Finger","Nail","Thumb","Thumbnail"):
        finger = "thumb" if base.startswith("Thumb") else FINGERS[i]
        a = "L_"+finger
        if base in ("Nail","Thumbnail"):
            return a+"_02"
        joint = list(fingers())[FINGERS.index(finger)][2]
        return lambda v: mix(a+"_02", a+"_01", (v.z-joint.z+.025)/.05)
    if base in ("TornStandard","BannerSelvedge","DragonTail","WhiteDragon"):
        chain = "back" if base == "TornStandard" and i else "banner"
        return lambda v: along(chain,v)
    if base in ("BeltTail","SilkCrease"):
        return lambda v: along(("L_" if i else "R_")+"sash",v)
    if base == "Hakama":
        return lambda v: mix("pelvis", ("L_" if v.x>0 else "R_")+"leg_twist", (1.05-v.z)/.47)
    if base == "Breeches":
        def thigh(v):
            if v.z > .99:
                return mix(p+"leg_twist","pelvis",(v.z-.99)/.16)
            if v.z < .68:
                return mix(p+"leg_lower",p+"leg_upper",(v.z-.46)/.22)
            return mix(p+"leg_upper",p+"leg_twist",(v.z-.68)/.31)
        return thigh
    if base in ("Greave","KneeCap","KneeLip","Gaiters","CalfBinding"):
        return p+"leg_lower"
    if base == "ToeCap":
        return p+"toe"
    if base in ("Outsole","Boot","Ankle","Sandal"):
        return p+"foot"
    raise ValueError(f"Unbound part: {obj.name}")


def bind(rig):
    count = 0
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        assert obj.matrix_world.is_identity and not obj.vertex_groups, obj.name
        rule = binding(obj)
        assignments = defaultdict(list)
        if isinstance(rule, str):
            assignments[rule, 1.] = list(range(len(obj.data.vertices)))
        else:
            for v in obj.data.vertices:
                weights = rule(v.co) if callable(rule) else rule
                for bone, w in weights.items():
                    if w > 0:
                        assignments[bone, w].append(v.index)
        for (name, weight), indices in assignments.items():
            assert rig.data.bones[name].use_deform
            vg = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
            vg.add(indices, weight, "REPLACE")
        arm = obj.modifiers.new("ARM_Orc", "ARMATURE")
        arm.object = rig
        arm.use_deform_preserve_volume = True
        obj.parent = rig
        count += 1
    assert count == 488, count
    bpy.context.view_layer.update()
