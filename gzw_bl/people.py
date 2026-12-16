"""Articulated rigid pieces on a linked armature, +Y forward. Two steps per stride."""

from math import acos, atan2, cos, hypot, pi, sin, tau

import bpy

from .craft import Model, linear, linked


def skeleton(site, name):
    data = bpy.data.armatures.get("StreetRig")
    fresh = data is None
    if fresh:
        data = bpy.data.armatures.new("StreetRig")
    rig = bpy.data.objects.new(name, data)
    site.scene.collection.objects.link(rig)
    if fresh:
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")

        def joint(label, x, z, length, parent=None):
            b = data.edit_bones.new(label)
            b.head = (x, 0, z)
            b.tail = (x, 0, z + length)
            if parent:
                b.parent = data.edit_bones[parent]

        joint("pelvis", 0, 0.85, 0.1)
        joint("trunk", 0, 0.85, 0.56, "pelvis")
        joint("head", 0, 1.41, 0.24, "trunk")
        for s in (-1, 1):
            k = str(s)
            joint("hip" + k, s * 0.095, 0.85, 0.4, "pelvis")
            joint("knee" + k, s * 0.095, 0.45, 0.4, "hip" + k)
            joint("foot" + k, s * 0.095, 0.05, 0.07, "knee" + k)
            joint("arm" + k, s * 0.21, 1.34, 0.29, "trunk")
            joint("elbow" + k, s * 0.21, 1.05, 0.31, "arm" + k)
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    return rig


def clothes(site, key, name, role, tone, hat, mode):
    pieces = {}

    def part(label):
        pieces[label] = Model(site, key, name + "." + label)
        return pieces[label]

    torso = part("trunk")
    torso(tone).profile(
        0,
        0,
        [
            (-0.104, 0.197, 0.132),
            (0.13, 0.163, 0.117),
            (0.4, 0.191, 0.127),
            (0.49, 0.198, 0.113),
            (0.54, 0.102, 0.088),
        ],
    )
    torso(tone).tube((0, 0, 0.505), (0, 0, 0.566), 0.092)
    torso("skin").tube((0, 0, 0.54), (0, 0, 0.63), 0.064)
    trim = torso("iron")
    trim.tube((0, 0.13, -0.09), (0, 0.12, 0.51), 0.006)
    for i in range(4):
        z = 0.18 + 0.083 * i
        trim.box(-0.031, 0.031, 0.118, 0.134, z, z + 0.011)
    if role == "patrol":
        trim.profile(0, 0, [(0.085, 0.18, 0.13), (0.143, 0.18, 0.13)])
        trim.tube((-0.15, 0.089, 0.48), (0.147, 0.086, 0.126), 0.018)
    head = part("head")
    head("skin").oval(0, 0.013, 0.123, 0.097, 0.107, 0.13)
    head("iron").oval(0, -0.013, 0.17, 0.103, 0.107, 0.092)
    if role == "patrol":
        head("helmet").profile(
            0,
            0,
            [
                (0.157, 0.149, 0.187),
                (0.18, 0.146, 0.169),
                (0.222, 0.117, 0.137),
                (0.287, 0.086, 0.09),
                (0.308, 0.018, 0.024),
            ],
        )
        head("khaki").profile(0, 0, [(0.188, 0.143, 0.16), (0.211, 0.133, 0.149)])
    elif hat:
        head("cane").profile(
            0, 0, [(0.145, 0.285, 0.285), (0.158, 0.28, 0.28), (0.311, 0.02, 0.02)], 20
        )
        head("teak").hoop(0, 0, 0.148, 0.283, 0.006)
    for sign in (-1, 1):
        k = str(sign)
        trousers = "khaki" if role == "patrol" else "indigo"
        part("hip" + k)(trousers).tube((0, 0, 0.032), (0, 0, -0.429), 0.103, 0.082, 10)
        calf = part("knee" + k)
        calf(trousers).profile(
            0, 0, [(-0.36, 0.064, 0.064), (-0.13, 0.087, 0.089), (0.024, 0.082, 0.082)]
        )
        calf("skin").tube((0, 0, -0.34), (0, 0, -0.42), 0.046)
        shoe = part("foot" + k)
        shoe("iron" if role == "patrol" else "skin").oval(0, 0.045, -0.007, 0.055, 0.129, 0.036)
        shoe("iron" if role == "patrol" else "cane").box(
            -0.055, 0.055, -0.073, 0.168, -0.05, -0.032
        )
        arm = part("arm" + k)
        arm(tone).oval(0, 0, -0.02, 0.077, 0.09, 0.094)
        arm(tone).tube((0, 0, 0), (0, 0, -0.246), 0.082, 0.072)
        arm("skin").tube((0, 0, -0.226), (0, 0, -0.303), 0.056, 0.047)
        low = part("elbow" + k)
        low("skin").tube((0, 0, 0.019), (0, 0, -0.271), 0.05, 0.036)
        low("skin").oval(0, 0, -0.298, 0.041, 0.053, 0.077)
    if mode == "carry":
        from .props.shoulder_pole import build

        build(part("load"))
    return {k: p.emit() for k, p in pieces.items()}


def animate(rig, mode, hz, phase, speed):
    bones = rig.pose.bones
    moving = mode in ("walk", "carry", "pull")
    for i in range(25):
        angle = tau * i / 24 + phase
        frame = i * 2 / hz
        # Pelvis follows the planted leg. Preserve almost-straight knees at midstance.
        stride = speed / hz if moving else 0
        support = (0.5 - 2 * ((angle / tau) % 0.5)) * stride
        drop = (0.794**2 - support**2) ** 0.5 if moving else 0.793 + 0.002 * sin(angle)
        crouch = mode == "squat"
        lean = {"pull": -0.25, "carry": -0.053, "squat": -0.33, "row": 0.28 * sin(angle)}.get(
            mode, -0.04
        )

        def rotate(label, x, frame=frame):
            bone = bones[label]
            bone.rotation_mode = "XYZ"
            bone.rotation_euler.x = x
            bone.keyframe_insert("rotation_euler", index=0, frame=frame)

        root = bones["pelvis"]
        root.location.y = -0.49 if crouch else -0.52 if mode == "row" else drop - 0.8
        root.keyframe_insert("location", index=1, frame=frame)
        rotate("trunk", lean + 0.012 * sin(2 * angle))
        rotate("head", -lean * 0.85)
        for sign in (-1, 1):
            k = str(sign)
            u = (angle / tau + (0.5 if sign == 1 else 0)) % 1
            swing = sin(tau * u)
            # Stance foot retreats at road speed, recovery rises above the surface.
            reach = (0.5 - 2 * u if u < 0.5 else 2 * u - 1.5) * stride
            down = drop - (max(0, -swing) * 0.117 if moving else 0)
            if crouch:
                reach, down = 0.09, 0.31
            if mode == "row":
                reach, down = 0.54, 0.28
            bend = acos(min(1, hypot(reach, down) / 0.8))
            thigh = atan2(reach, down) + bend
            rotate("hip" + k, thigh)
            rotate("knee" + k, -2 * bend)
            rotate("foot" + k, 2 * bend - thigh)
            shoulder, elbow = (-0.49 * cos(tau * u) - 0.15 if moving else -0.14, 0.32)
            if mode == "pull":
                # Two-link reach to the two timber grips in local body space.
                dy = 0.066 / rig.scale.x + 0.49 * sin(lean)
                dz = 0.05 + drop + 0.49 * cos(lean) - 0.79 / rig.scale.x
                elbow = acos(min(1, (dy * dy + dz * dz - 0.29**2 - 0.298**2) / (2 * 0.29 * 0.298)))
                shoulder = atan2(dy, dz) - atan2(0.298 * sin(elbow), 0.29 + 0.298 * cos(elbow))
            if mode == "carry" and sign == 1:
                shoulder, elbow = 0.7, 1.93
            if crouch:
                shoulder, elbow = 0.72, 1.0
            if mode == "row":
                shoulder, elbow = 1.1 + 0.22 * sin(angle), 0.6
            rotate("arm" + k, shoulder - lean)
            rotate("elbow" + k, elbow)
    linear(rig, True)


def build(site, key, name, role, mode, shot, speed=0, variant=0):
    spec = site.common["people"]
    if role not in spec["wardrobe"] or mode not in spec["modes"] + ["row"]:
        raise ValueError((role, mode))
    if role == "patrol" and site.region != "xiying":
        raise ValueError(role)
    rng = site.rng(name)
    rig = skeleton(site, name)
    tone = {"patrol": "khaki", "puller": "linen", "porter": "linen"}.get(
        role, ("linen", "indigo")[variant % 2]
    )
    hat = role in ("porter", "puller") or (role == "resident" and variant % 3 != 0)
    token = (role, tone, hat, mode == "carry", key)
    if not hasattr(site, "wardrobe"):
        site.wardrobe = {}
    if token not in site.wardrobe:
        pieces = clothes(site, key, name, role, tone, hat, mode)
        site.wardrobe[token] = pieces
    else:
        pieces = {
            k: [linked(site, o, name + "." + k + "." + o["surface"]) for o in obs]
            for k, obs in site.wardrobe[token].items()
        }
    for label, pieceset in pieces.items():
        bone = "trunk" if label == "load" else label
        for obj in pieceset:
            obj.parent = rig
            obj.parent_type = "BONE"
            obj.parent_bone = bone
            obj.location = (0, -rig.data.bones[bone].length, 0)
            obj.rotation_euler.x = -pi / 2
            obj["shot"] = shot
            obj["actor"] = name
    h = rng.uniform(*spec["height"])
    rig.scale = (h / 1.665,) * 3
    for k, v in {
        "mode": mode,
        "role": role,
        "shot": shot,
        "person_h": h,
        "source_id": key,
        "hz": spec["gait_hz"],
    }.items():
        rig[k] = v
    animate(rig, mode, spec["gait_hz"], rng.uniform(0, tau), speed / rig.scale.x)
    bpy.context.view_layer.update()
    return rig
