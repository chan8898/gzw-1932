from itertools import pairwise
from math import acos, pi, sqrt

from mathutils import Matrix, Vector

from gzw.sculling import BLADE, GRIPS, PERIOD, STAND, fulcrum, stroke

from ..craft import Model, linear
from ..people import build as person


def stations(length, beam, depth):
    # Flat run amidships, finer entry at bow, transom and rising sheer.
    n = 64 if length > 10 else 28
    for j in range(n + 1):
        v = j / n
        f = v - 0.5
        w = 1 - (0.52 * (-2 * f) ** 3.5 if f < 0 else 0.972 * (2 * f) ** 3.1)
        yield f * length, w * beam * 0.5, depth * (0.46 + 1.24 * f * f)


def hull(mesh, length, beam, depth):
    samples = list(stations(length, beam, depth))
    rings = []
    for y, r, z in samples:
        rings.append(
            [
                (x * r, y, h)
                for x, h in [
                    (-1, z),
                    (-0.975, z * 0.61),
                    (-0.92, 0),
                    (-0.88, -depth * 0.15),
                    (-0.79, -depth * 0.275),
                    (-0.68, -depth * 0.36),
                    (-0.58, -depth * 0.38),
                    (0.58, -depth * 0.38),
                    (0.68, -depth * 0.36),
                    (0.79, -depth * 0.275),
                    (0.88, -depth * 0.15),
                    (0.92, 0),
                    (0.975, z * 0.61),
                    (1, z),
                    (0.86, z),
                    (0.66, 0.073),
                    (-0.66, 0.073),
                    (-0.86, z),
                ]
            ]
        )
    mesh.rings(rings[::-1])
    for sign in (-1, 1):
        for t in [0.36, 0.68, 0.99] if length < 20 else [0.05, 0.46, 0.96]:
            for (a, r, z), (b, s, h) in pairwise(samples):
                # Longitudinal strakes, flush at the stem.
                rad = 0.011 if length < 10 else 0.024 if length < 20 else 0.046
                mesh.tube(
                    (sign * r * (0.92 + 0.08 * t), max(a, -length / 2 + rad), z * t),
                    (sign * s * (0.92 + 0.08 * t), min(b, length / 2 - rad), h * t),
                    rad,
                    n=7,
                )


def arm_rotations(shoulder, grip, side):
    """Two rigid links measured to the centre of the low-poly palm."""
    a, b = 0.29, 0.298
    delta = grip - shoulder
    d = delta.length
    if not abs(a - b) < d < a + b:
        raise ValueError(f"Scull grip unreachable: {d:.5f}")
    axis = delta / d
    along = (a * a - b * b + d * d) / (2 * d)
    pole = Vector((1.3 * side, 0.1, -0.72))
    outward = (pole - axis * axis.dot(pole)).normalized()
    elbow = shoulder + along * axis + sqrt(a * a - along * along) * outward
    down = Vector((0, 0, -1))
    return tuple(
        down.rotation_difference(direction).to_matrix()
        for direction in (elbow - shoulder, grip - elbow)
    )


def animate(rig, oar):
    """Solve shoulder sway, forearms and feet in the rower's local rest frame."""
    bones = rig.pose.bones
    bend = acos(0.775 / 0.8)
    for side in (-1, 1):
        for joint, angle in (("hip", bend), ("knee", -2 * bend), ("foot", bend)):
            b = bones[joint + str(side)]
            b.rotation_mode = "XYZ"
            b.rotation_euler.x = angle
    bones["pelvis"].location.y = -0.025
    rig["hz"] = 24 / PERIOD
    oar.rotation_mode = "YXZ"
    to_rig = rig.rotation_euler.to_matrix().transposed()
    previous = {}

    def key(label, rotation, frame):
        bone = bones[label]
        rest = bone.bone.matrix_local.to_3x3()
        q = (rest.transposed() @ rotation @ rest).to_quaternion()
        if label in previous and previous[label].dot(q) < 0:
            q.negate()
        previous[label] = q
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = q
        bone.keyframe_insert("rotation_quaternion", frame=frame)

    for frame in range(PERIOD + 1):
        oar.rotation_euler = stroke(frame)
        oar.keyframe_insert("rotation_euler", frame=frame)
        direction = oar.rotation_euler.to_matrix().col[1]
        # Follow the handle across the stern while keeping both feet planted.
        torso = Matrix.Rotation(-1.39 * direction.x, 3, "Y") @ Matrix.Rotation(
            -0.254, 3, "X"
        )
        key("trunk", torso, frame)
        key("head", torso.transposed() @ Matrix.Rotation(-0.19, 3, "X"), frame)
        for side, offset in zip((-1, 1), GRIPS):
            target = (
                to_rig
                @ (oar.location + offset * direction - rig.location)
                / rig.scale.x
            )
            shoulder = Vector((0, 0, 0.825)) + torso @ Vector((side * 0.21, 0, 0.49))
            upper, lower = arm_rotations(shoulder, target, side)
            key("arm" + str(side), torso.transposed() @ upper, frame)
            key("elbow" + str(side), upper.transposed() @ lower, frame)
    linear(oar, True)
    linear(rig, True)


def build(site, key, name, shot, length=6):
    pivot = fulcrum(length)
    m = Model(site, key, name)
    hull(m("teak"), length, 1.46, 0.66)
    # Leave a clear stern well. Keep the thwarts inside the tapered sides.
    for f in (0, 0.19, 0.32):
        y = length * f
        width = 0.49 if f < 0.3 else 0.39
        m("cane").box(-width, width, y - 0.115, y + 0.115, 0.255, 0.31)
        for x in (-0.28, 0.28):
            m("cane").box(x - 0.026, x + 0.026, y - 0.09, y + 0.09, 0.073, 0.255)
    boat, benches = m.emit(shot=shot)
    benches.parent = boat
    pin = Model(site, key, name + ".pin")
    seat = pin("teak")
    x, y, z = pivot
    seat.box(-0.40, 0.40, y - 0.05, y + 0.064, 0.5, 0.537)
    seat.tube((x, y, 0.536), (x, y, z - 0.017), 0.047, 0.028)
    seat.oval(x, y, z, 0.049, 0.049, 0.049)
    pin.emit(shot=shot)[0].parent = boat

    m = Model(site, key, name + ".scull")
    wood = m("teak")
    wood.tube((0, -1.24, 0), (0, 1.435, 0), 0.039, 0.025, 12)
    # A single flared blade; its pitch reverses at each end of a sweep.
    wood.rings(
        [
            [
                (sx * w, -station, sz * thickness)
                for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
            for station, w, thickness in [
                (1.20, 0.035, 0.031),
                (1.54, 0.095, 0.021),
                (BLADE, 0.129, 0.015),
            ]
        ]
    )
    for grip in GRIPS:
        wood.tube((0, grip - 0.057, 0), (0, grip + 0.057, 0), 0.031, n=12)
    oar = m.emit(shot=shot)[0]
    oar.parent = boat
    oar.location = pivot
    rower = person(site, key, name + ".rower", "resident", "row", shot, variant=1)
    rower.parent = boat
    rower.location = (0, y + STAND, 0.073)
    rower.rotation_euler.z = pi
    animate(rower, oar)
    return boat
