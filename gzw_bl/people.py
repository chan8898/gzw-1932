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
    cut = site.rng(name + "/cut")
    phase = cut.uniform(0, tau)
    width = cut.uniform(0.94, 1.026)
    # Short cotton overshirt for old-town residents. Keep a clear overlapping
    # waistband as the thigh swings; the trouser seam ends under the hem.
    short = key == "people_ck" and role == "resident"
    hem = cut.uniform(-0.035, -0.022)
    lower = (
        [
            (hem, 0.210, 0.179),
            (hem + 0.012, 0.212, 0.177),
            (0.006, 0.204, 0.158),
            (0.038, 0.198, 0.149),
            (0.065, 0.189, 0.132),
            (0.084, 0.180, 0.121),
        ]
        if short
        else [
            (-0.104, 0.19, 0.13),
            (-0.096, 0.19, 0.132),
            (-0.044, 0.182, 0.127),
            (0.042, 0.177, 0.117),
            (0.071, 0.174, 0.117),
        ]
    )
    torso(tone).fabric(
        [
            (z, x * (max(width, 1) if short and z < 0.09 else width), y)
            for z, x, y in [
                *lower,
                (0.105, 0.166, 0.109),
                (0.118, 0.173, 0.122),
                (0.148, 0.157, 0.11),
                (0.213, 0.164, 0.108),
                (0.33, 0.177, 0.123),
                (0.413, 0.19, 0.132),
                (0.457, 0.195, 0.114),
                (0.483, 0.2, 0.106),
                (0.51, 0.181, 0.096),
                (0.528, 0.12, 0.088),
                (0.54, 0.087, 0.077),
            ]
        ],
        40,
        9,
        0.041,
        phase,
    )
    if short:
        # Set a softly rounded rectangular cross-section below the natural waist.
        panel = torso(tone)
        from math import copysign

        for j, (x, y, z) in enumerate(panel.verts[: len(lower) * 40]):
            _, rx, ry = lower[j // 40]
            power = 0.47 + 0.5 * (j // 40) / len(lower)
            panel.verts[j] = (
                copysign((abs(x) / rx) ** power * rx, x),
                copysign((abs(y) / ry) ** power * ry, y),
                z,
            )
    torso(tone).fabric(
        [(0.507, 0.093, 0.085), (0.554, 0.088, 0.078), (0.57, 0.088, 0.078)],
        24,
        4,
        0.016,
    )
    for sign in (-1, 1):
        torso(tone).tube(
            (0.009 * sign, 0.126, 0.44), (0.066 * sign, 0.077, 0.567), 0.009, n=10
        )
    torso("skin").tube((0, 0, 0.54), (0, 0, 0.63), 0.064)
    trim = torso("iron")
    trim.tube((0, 0.12, 0.11) if short else (0, 0.13, -0.09), (0, 0.12, 0.51), 0.006)
    for i in range(4):
        z = 0.18 + 0.083 * i
        trim.box(-0.031, 0.031, 0.118, 0.134, z, z + 0.011)
    if role == "patrol":
        trim.profile(0, 0, [(0.085, 0.18, 0.13), (0.143, 0.18, 0.13)])
        trim.tube((-0.15, 0.089, 0.48), (0.147, 0.086, 0.126), 0.018)
    head = part("head")
    # Jaw, cheek and skull silhouette. No portrait or identity is inferred.
    head("skin").rings(
        [
            [
                (rx * cos(a), offset + ry * sin(a), z)
                for a in (i * tau / 24 for i in range(24))
            ]
            for z, rx, ry, offset in [
                (0.004, 0.036, 0.043, 0.058),
                (0.021, 0.062, 0.069, 0.039),
                (0.077, 0.081, 0.094, 0.017),
                (0.123, 0.089, 0.099, 0.012),
                (0.177, 0.091, 0.107, 0.002),
                (0.218, 0.079, 0.087, -0.005),
                (0.242, 0.056, 0.056, -0.011),
                (0.253, 0.018, 0.018, -0.014),
            ]
        ]
    )
    for sign in (-1, 1):
        head("skin").oval(sign * 0.088, 0.005, 0.104, 0.014, 0.017, 0.036, 12)
    # Shallow orbital rims and lids, tapered nose bridge and defined lip line.
    for sign in (-1, 1):
        head("skin").oval(sign * 0.033, 0.101, 0.124, 0.023, 0.007, 0.009, 16)
        head("iron").oval(sign * 0.033, 0.106, 0.12, 0.013, 0.003, 0.0023, 12)
        head("iron").tube(
            (sign * 0.012, 0.113, 0.137), (sign * 0.053, 0.095, 0.143), 0.0037, 0.0025
        )
    head("skin").tube((0, 0.107, 0.138), (0, 0.122, 0.083), 0.008, 0.013, 16)
    head("skin").oval(0, 0.108, 0.054, 0.023, 0.006, 0.005, 16)
    head("iron").profile(
        0,
        -0.014,
        [
            (0.103, 0.083, 0.099),
            (0.159, 0.093, 0.114),
            (0.181, 0.099, 0.124),
            (0.226, 0.085, 0.098),
            (0.251, 0.053, 0.07),
            (0.263, 0.014, 0.02),
        ],
        24,
    )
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
        head("teak").hoop(0, 0, 0.148, 0.283, 0.005)
        for j in range(28):
            a = j * tau / 28
            head("cane").tube(
                (0.28 * cos(a), 0.28 * sin(a), 0.157),
                (0.023 * cos(a), 0.023 * sin(a), 0.31),
                0.0022,
                n=5,
            )
        for sign in (-1, 1):
            head("teak").tube(
                (sign * 0.151, 0, 0.148), (sign * 0.022, 0.05, 0.002), 0.0026
            )
    for sign in (-1, 1):
        k = str(sign)
        trousers = "khaki" if role == "patrol" else "indigo"
        part("hip" + k)(trousers).fabric(
            [
                (-0.429, 0.076, 0.082),
                (-0.38, 0.084, 0.088),
                (-0.341, 0.079, 0.081),
                (-0.312, 0.087, 0.093),
                (-0.249, 0.085, 0.101),
                (-0.179, 0.087, 0.106),
                *(
                    [
                        (-0.114, 0.081, 0.081),
                        (-0.079, 0.069, 0.065),
                        (-0.041, 0.058, 0.049),
                        (0.017, 0.041, 0.036),
                    ]
                    if short
                    else [(-0.075, 0.089, 0.113), (0.032, 0.09, 0.116)]
                ),
            ],
            28,
            6,
            0.043,
            phase + sign,
        )
        calf = part("knee" + k)
        calf(trousers).fabric(
            [
                (-0.36, 0.063, 0.064),
                (-0.349, 0.065, 0.066),
                (-0.32, 0.07, 0.073),
                (-0.295, 0.065, 0.066),
                (-0.28, 0.074, 0.08),
                (-0.236, 0.071, 0.073),
                (-0.131, 0.084, 0.09),
                (-0.078, 0.082, 0.086),
                (-0.052, 0.074, 0.085),
                (-0.023, 0.086, 0.092),
                (0.024, 0.078, 0.084),
            ],
            28,
            6,
            0.05,
            phase + sign,
        )
        calf("skin").tube((0, 0, -0.34), (0, 0, -0.42), 0.046)
        shoe = part("foot" + k)
        shoe("iron" if role == "patrol" else "skin").oval(
            0, 0.045, -0.007, 0.055, 0.129, 0.036
        )
        sole = shoe("iron" if role == "patrol" else "cane")
        sole.profile(
            0,
            0.045,
            [(-0.05, 0.054, 0.128), (-0.042, 0.057, 0.132), (-0.032, 0.053, 0.128)],
            24,
        )
        for j in (-1, 1):
            sole.tube((j * 0.05, 0.083, -0.037), (0, 0.036, 0.032), 0.008, n=8)
        arm = part("arm" + k)
        if not short:
            arm(tone).oval(0, 0, -0.02, 0.077, 0.09, 0.094)
        cuff = cut.uniform(0.165, 0.24)
        arm(tone).fabric(
            [
                (-cuff, 0.068, 0.075),
                (-cuff + 0.012, 0.071, 0.074),
                (-cuff + 0.019, 0.069, 0.071),
                (-0.139, 0.061, 0.067),
                (-0.118, 0.068, 0.077),
                (-0.103, 0.065, 0.069),
                (-0.064, 0.071, 0.075),
                (-0.03, 0.070, 0.08),
                (0.004, 0.065, 0.075),
                (0.029, 0.054, 0.064),
                (0.044, 0.033, 0.045),
                (0.052, 0.018, 0.027),
            ]
            if short
            else [
                (-0.246, 0.073, 0.073),
                (-0.222, 0.081, 0.082),
                (-0.201, 0.072, 0.077),
                (-0.192, 0.076, 0.078),
                (-0.174, 0.07, 0.071),
                (-0.112, 0.08, 0.083),
                (-0.073, 0.084, 0.087),
                (-0.015, 0.084, 0.083),
                (0.036, 0.059, 0.067),
            ],
            24,
            7,
            0.04,
            phase,
        )
        if short:
            sleeve = arm(tone)
            sleeve.verts[:] = [
                (x - sign * max(0, z + 0.04) * 0.76, y, z) for x, y, z in sleeve.verts
            ]
            arm("skin").tube((0, 0, -0.152), (0, 0, -0.303), 0.046, 0.036, n=14)
        else:
            arm("skin").tube((0, 0, -0.226), (0, 0, -0.303), 0.056, 0.047)
        low = part("elbow" + k)
        if short:
            low("skin").profile(
                0,
                0,
                [
                    (-0.253, 0.027, 0.031),
                    (-0.204, 0.031, 0.033),
                    (-0.096, 0.043, 0.046),
                    (-0.044, 0.042, 0.047),
                    (0.01, 0.037, 0.039),
                ],
                16,
            )
            low("skin").oval(0, 0, -0.273, 0.024, 0.042, 0.052, 14)
            for j in range(4):
                y = (j - 1.5) * 0.018
                low("skin").tube(
                    (0, y, -0.29),
                    (-sign * 0.015, y, -0.356 + abs(j - 1) * 0.009),
                    0.010,
                    0.007,
                    n=9,
                )
            low("skin").tube(
                (0, 0.031, -0.265), (-sign * 0.026, 0.044, -0.302), 0.014, 0.011, n=10
            )
            continue
        low("skin").tube(
            (0, 0, 0.019), (0, 0, -0.226 if mode == "row" else -0.271), 0.05, 0.036
        )
        low("skin").oval(0, 0, -0.298, 0.041, 0.053, 0.077)
    if mode == "carry":
        from .props.shoulder_pole import build

        build(part("load"))
    return {k: p.emit() for k, p in pieces.items()}


def animate(rig, mode, hz, phase, speed):
    bones = rig.pose.bones
    moving = mode in ("walk", "carry", "pull")
    rig["phase"] = phase
    carriage = 0.034 * cos(phase) if mode == "walk" else 0
    for i in range(97):
        angle = tau * i / 96 + phase
        frame = i * 0.5 / hz
        # Pelvis follows the planted leg. Preserve almost-straight knees at midstance.
        stride = speed / hz if moving else 0
        support = (0.5 - 2 * ((angle / tau) % 0.5)) * stride
        drop = (0.794**2 - support**2) ** 0.5 if moving else 0.793 + 0.002 * sin(angle)
        crouch = mode == "squat"
        lean = {"pull": -0.25, "carry": -0.053, "squat": -0.33}.get(mode, -0.04)

        def rotate(label, x, frame=frame):
            bone = bones[label]
            bone.rotation_mode = "XYZ"
            bone.rotation_euler.x = x
            bone.keyframe_insert("rotation_euler", index=0, frame=frame)

        root = bones["pelvis"]
        root.location.y = -0.49 if crouch else drop - 0.8
        root.keyframe_insert("location", index=1, frame=frame)
        rotate("trunk", lean + carriage + 0.012 * sin(2 * angle))
        rotate("head", -lean * 0.85 + carriage * sin(angle))
        for sign in (-1, 1):
            k = str(sign)
            u = (angle / tau + (0.5 if sign == 1 else 0)) % 1
            swing = sin(tau * u)
            # Stance foot retreats at road speed, recovery rises above the surface.
            t = max(0, 2 * u - 1)
            reach = (
                0.5 - 2 * u if u < 0.5 else -0.5 + 3 * t * t - 2 * t * t * t
            ) * stride
            lift = max(0, -swing) ** 1.42 if moving else 0
            down = drop - 0.105 * lift
            if crouch:
                reach, down = 0.09, 0.31
            bend = acos(min(1, hypot(reach, down) / 0.8))
            thigh = atan2(reach, down) + bend
            rotate("hip" + k, thigh)
            rotate("knee" + k, -2 * bend)
            rotate("foot" + k, 2 * bend - thigh - 0.27 * lift * cos(pi * t))
            shoulder, elbow = (
                -(0.43 + carriage * 3) * cos(tau * u) - 0.15 if moving else -0.14,
                0.32 + carriage * 2,
            )
            if mode == "pull":
                # Two-link reach to the two timber grips in local body space.
                dy = 0.066 / rig.scale.x + 0.49 * sin(lean)
                dz = 0.05 + drop + 0.49 * cos(lean) - 0.79 / rig.scale.x
                elbow = acos(
                    min(
                        1, (dy * dy + dz * dz - 0.29**2 - 0.298**2) / (2 * 0.29 * 0.298)
                    )
                )
                shoulder = atan2(dy, dz) - atan2(
                    0.298 * sin(elbow), 0.29 + 0.298 * cos(elbow)
                )
            if mode == "carry" and sign == 1:
                # Grip the loaded pole at y=.46 in the shoulder frame.
                dy, dz = 0.46, -(0.56 - 0.093 * 0.46 / 0.96 - 0.49)
                elbow = acos(
                    (dy * dy + dz * dz - 0.29**2 - 0.298**2) / (2 * 0.29 * 0.298)
                )
                shoulder = (
                    atan2(dy, dz)
                    - atan2(0.298 * sin(elbow), 0.29 + 0.298 * cos(elbow))
                    + lean
                )
            if crouch:
                shoulder, elbow = 0.72, 1.0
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
    token = (
        role,
        tone,
        hat,
        mode == "carry",
        mode == "row",
        key,
        variant // 2 % 2 if key == "people_ck" and role == "resident" else 0,
    )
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
    # The stern scull solves both arms against its own transform.
    if mode != "row":
        animate(rig, mode, spec["gait_hz"], rng.uniform(0, tau), speed / rig.scale.x)
    bpy.context.view_layer.update()
    return rig
