"""Reusable low-poly construction. Local axes right, forward, up."""

from math import cos, sin, tau

from mathutils import Vector

from .materials import plain
from .units import Parts

PALETTE = {
    "bark": (0.13, (0.17, 0.094, 0.046)),
    "iron": (0.049, (0.04, 0.038, 0.032)),
    "teak": (0.21, (0.31, 0.14, 0.064)),
    "cane": (0.48, (0.62, 0.39, 0.16)),
    "indigo": (0.12, (0.065, 0.105, 0.14)),
    "linen": (0.56, (0.61, 0.54, 0.42)),
    "khaki": (0.34, (0.43, 0.35, 0.19)),
    "helmet": (0.8, (0.84, 0.81, 0.68)),
    "skin": (0.30, (0.49, 0.25, 0.13)),
    "sail": (0.51, (0.6, 0.46, 0.3)),
    "leaf": (0.16, (0.1, 0.23, 0.046)),
    "sunleaf": (0.25, (0.2, 0.34, 0.07)),
    "oldleaf": (0.16, (0.52, 0.08, 0.025)),
    "frond": (0.18, (0.12, 0.23, 0.055)),
}


def library():
    for key, (gray, rgb) in PALETTE.items():
        for mode, color in [
            ("gray", (gray,) * 3),
            ("trial", rgb),
            ("white", (0.62,) * 3),
        ]:
            plain(mode + "." + key, color)


class Shape(Parts):
    def tube(self, a, b, r, R=None, n=8):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        v = axis.orthogonal().normalized()
        w = axis.cross(v)
        self.rings(
            [
                [
                    p + s * (v * cos(i * tau / n) + w * sin(i * tau / n))
                    for i in range(n)
                ]
                for p, s in [(a, r), (b, r if R is None else R)]
            ]
        )

    def rings(self, rings):
        n = len(rings[0])
        faces = [tuple(reversed(range(n)))]
        for k in range(0, (len(rings) - 1) * n, n):
            for i in range(n):
                j = (i + 1) % n
                faces.append((k + i, k + j, k + n + j, k + n + i))
        faces.append(tuple(range(k + n, k + 2 * n)))
        if not hasattr(self, "silk"):
            self.silk = []
        self.silk.append((len(self.faces) + 1, len(self.faces) + len(faces) - 1))
        self.add([p for ring in rings for p in ring], faces)

    def sweep(self, path, radii, sides=16):
        """Transport the profile along a bent branch, keeping a continuous seam."""
        path = list(map(Vector, path))
        loops = []
        for i, (p, r) in enumerate(zip(path, radii, strict=True)):
            axis = (path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]).normalized()
            if not i:
                right = axis.orthogonal().normalized()
            right = (right - axis * right.dot(axis)).normalized()
            up = axis.cross(right)
            loops.append(
                [
                    p
                    + r
                    * (1 + 0.047 * sin(5 * a + i * 0.31))
                    * (right * cos(a) + up * sin(a))
                    for a in (j * tau / sides for j in range(sides))
                ]
            )
        self.rings(loops)

    def fabric(self, levels, count, folds, strength, phase=0):
        loops = []
        for z, x, y in levels:
            ring = []
            for j in range(count):
                a = j * tau / count
                d = 1 + strength * (
                    sin(folds * a + phase + z * 6)
                    + 0.47 * sin(a * 3 - z * 9)
                    + 0.22 * sin(a * 13 + z * 44)
                )
                ring.append(
                    (x * cos(a) * d, y * sin(a) * d, z + 0.002 * sin(a * 5 + phase))
                )
            loops.append(ring)
        self.rings(loops)

    def profile(self, x, y, levels, n=12):
        self.rings(
            [
                [
                    (x + rx * cos(i * tau / n), y + ry * sin(i * tau / n), z)
                    for i in range(n)
                ]
                for z, rx, ry in levels
            ]
        )

    def oval(self, x, y, z, a, b, c, n=10):
        self.profile(
            x,
            y,
            [
                (z + c * sin(t), a * cos(t), b * cos(t))
                for t in (-1.49, -0.94, -0.45, 0, 0.45, 0.94, 1.49)
            ],
            n,
        )

    def hoop(self, x, y, z, r, t, n=32, vertical=False):
        def point(i, a):
            u, v = cos(i * tau / n) * a, sin(i * tau / n) * a
            return Vector((x, y + u, z + v) if vertical else (x + u, y + v, z))

        for i in range(n):
            self.tube(point(i, r), point(i + 1, r), t, n=6)


class Model:
    def __init__(self, site, key, name):
        self.site, self.key, self.name = site, key, name
        self.parts = {}

    def __call__(self, mat):
        return self.parts.setdefault(mat, Shape())

    def emit(self, **tags):
        result = []
        for mat, shape in self.parts.items():
            o = self.site.put(self.key, self.name + "." + mat, shape, mat)
            for k, v in tags.items():
                o[k] = v
            result.append(o)
        return result


def linear(obj, repeat=False):
    for f in obj.animation_data.action.fcurves:
        for p in f.keyframe_points:
            p.interpolation = "LINEAR"
        if repeat:
            f.modifiers.new("CYCLES")


def linked(site, obj, name):
    new = obj.copy()
    new.name = name
    site.scene.collection.objects.link(new)
    assert new.name == name
    return new
