"""Architectural solids in metres. Each facade uses a right-handed u, inward, up frame."""

from math import ceil, cos, pi, sin

import bpy

from ..terrain import elevation
from ..units import Parts


def prism(mesh, outline, front, back):
    """Extrude a counterclockwise x,z profile through the wall."""
    n = len(outline)
    mesh.add(
        [(x, y, z) for y in (front, back) for x, z in outline],
        [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)],
    )


def turn(mesh, x, y, profile, n=12):
    """Solid of revolution, profile ordered from bottom to top."""
    n = max(24, n)
    rings = [
        (x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z)
        for z, r in profile
        for i in range(n)
    ]
    if not hasattr(mesh, "silk"):
        mesh.silk = []
    # Keep horizontal fillets sharp at each change of shaft radius.
    mesh.silk.append((len(mesh.faces) + 2, len(mesh.faces) + 2 + len(rings) - n))
    mesh.add(
        rings,
        [tuple(reversed(range(n))), tuple(range(len(rings) - n, len(rings)))]
        + [
            (j + i, j + (i + 1) % n, j + n + (i + 1) % n, j + n + i)
            for j in range(0, len(rings) - n, n)
            for i in range(n)
        ],
    )


class Building:
    def __init__(self, params):
        self.site, self.key = params["site"], params["key"]
        self.p = self.site.params(self.key)
        self.x, self.y = self.site.xy(self.key)
        self.z = elevation(self.site, self.x)
        self.items = {}
        self.instances = []
        self.collection = bpy.data.collections.new(self.key + ".architecture")
        self.site.scene.collection.children.link(self.collection)

    def face(self, side="S"):
        return Face(self, side)

    def finish(self):
        templates = {}
        for (name, material, side, uncertain), mesh in self.items.items():
            mesh.verts = [self.face(side).world(x, y, z) for x, y, z in mesh.verts]
            obj = self.site.put(
                self.key, self.key + name, mesh, material, approx=uncertain
            )
            self.tag(obj)
        for name, side, mesh, material, origin, count, offset in self.instances:
            cache = (side, material, tuple(mesh.verts))
            if cache not in templates:
                data = bpy.data.meshes.new(name)
                data.from_pydata(mesh.verts, [], mesh.faces)
                assert not data.validate()
                data.update()
                data.materials.append(bpy.data.materials["white." + material])
                templates[cache] = data
            obj = bpy.data.objects.new(name, templates[cache])
            self.site.scene.collection.objects.link(obj)
            obj.location = self.face(side).world(*origin)
            obj.rotation_euler.z = "SENW".index(side) * pi / 2
            obj["source_id"] = self.key
            record = self.site.records[self.key]
            obj["form"] = record["evidence"]["form"]
            obj["location_grade"] = record["evidence"]["location"]
            obj["surface"] = material
            array = obj.modifiers.new("Repeat", "ARRAY")
            array.count = count
            array.use_relative_offset = False
            array.use_constant_offset = True
            array.constant_offset_displace = offset
            self.tag(obj)
        return self.collection

    def tag(self, obj):
        self.collection.objects.link(obj)
        self.site.scene.collection.objects.unlink(obj)
        obj["ground_z"] = self.z
        obj["sources"] = ",".join(self.site.records[self.key]["sources"])
        obj["detail"] = 3 if obj.modifiers or ".balusters" in obj.name else 2

    def cornice(self, w, d, z, over=0.32):
        f = self.face()
        for h, hh, r in [
            (-0.42, -0.32, 0.085),
            (-0.32, -0.16, 0.16),
            (-0.16, -0.055, over),
            (-0.055, 0, over - 0.045),
        ]:
            f.part("cornice").box(
                -w / 2 - r, w / 2 + r, -d / 2 - r, d / 2 + r, z + h, z + hh
            )

    def hip(self, w, d, eave, top, unknown=True):
        f = self.face()
        r = f.part("roof", "tile", unknown)
        a, b = w / 2 + 0.23, d / 2 + 0.23
        r.roof(-a, a, -b, b, eave, top, min(0.48, min(a, b) / (2 * max(a, b))), b > a)
        r.box(-a, a, -b, b, eave - 0.048, eave + 0.018)


class Face:
    def __init__(self, b, side):
        self.b = b
        self.side = side

    def world(self, u, v, z):
        x, y = {"S": (u, v), "E": (-v, u), "N": (-u, -v), "W": (v, -u)}[self.side]
        return (x + self.b.x, y + self.b.y, z + self.b.z)

    def part(self, name, material="lime", unknown=False):
        tag = ("." + name if name else "") + (
            "." + self.side if self.side != "S" else ""
        )
        return self.b.items.setdefault((tag, material, self.side, unknown), Parts())

    def repeat(self, label, mesh, mat, origin, n, offset):
        key = f"{self.b.key}.{label}.{len(self.b.instances):03}"
        self.b.instances.append((key, self.side, mesh, mat, origin, n, offset))

    def balustrade(self, a, b, y, z):
        rail = self.part("rails")
        rail.box(a, b, y - 0.105, y + 0.105, z, z + 0.14)
        rail.box(a, b, y - 0.12, y + 0.12, z + 0.88, z + 1)
        rail.box(a, b, y - 0.085, y + 0.085, z + 0.81, z + 0.88)
        n = ceil((b - a) / 0.235)
        for i in range(n):
            vase(self.part("balusters"), a + (i + 0.5) * (b - a) / n, y, z + 0.14)

    def arch(
        self,
        name,
        c,
        y,
        z,
        w,
        h,
        depth,
        stone="lime",
        ring=0.18,
        blocks=15,
        point=False,
    ):
        """Open barrel with a separate recessed spandrel and projecting voussoirs."""
        r = w / 2
        rise = r * 1.65 if point else min(r, h - ring - 1.45)
        spring = z + h - ring - rise
        assert spring > z
        frame = self.part(name, stone)
        infill = self.part("spandrels")
        for left, (a, b) in enumerate([(c - r - ring, c - r), (c + r, c + r + ring)]):
            frame.box(a, b, y - 0.08, y + depth, z + 0.23, spring - 0.15)
            frame.box(
                a - left * 0.065,
                b + (1 - left) * 0.065,
                y - 0.15,
                y + depth,
                spring - 0.15,
                spring,
            )
            frame.box(
                a - left * 0.055,
                b + (1 - left) * 0.055,
                y - 0.12,
                y + depth,
                z,
                z + 0.23,
            )

        def xy(t, outer):
            radius = r + outer
            if point:
                return c + radius * sin(t), spring + (rise + outer) * (
                    1 - abs(sin(t))
                ) ** 0.61
            return c + radius * sin(t), spring + (rise + outer) * cos(t)

        for i in range(blocks):
            start = -pi / 2 + i * pi / blocks
            end = start + pi / blocks
            s = 0.004 if stone == "granite" else 0.0002
            # Keep the number of stones. Curve the intrados and dress the outer lip.
            curve = [start + s + (end - start - 2 * s) * j / 4 for j in range(5)]
            face = y - (0.13 if i == blocks // 2 else 0.082)
            for inner, outer, lo, hi in (
                (0, ring, face, y + depth),
                (ring * 0.67, ring * 0.90, face - 0.022, face),
            ):
                prism(
                    frame,
                    [xy(t, inner) for t in curve]
                    + [xy(t, outer) for t in reversed(curve)],
                    lo,
                    hi,
                )
            # Oversail by a few mm to close the crown without a degenerate face.
            a, b = xy(start, ring), xy(end, ring)
            prism(
                infill,
                [a, b, (b[0], z + h + 0.01), (a[0], z + h + 0.01)],
                y,
                y + depth - 0.01,
            )
        return spring

    def windows(
        self,
        a,
        b,
        y,
        z,
        top,
        n,
        *,
        depth=0.34,
        door=-1,
        mat="lime",
        width=1.46,
        sill=0.76,
        end_cuts=(0, 0),
    ):
        """Build wall around each hole, leaving a measurable reveal before the timber."""
        wall = self.part("wall" + mat, mat)
        trim = self.part("trim")
        wood = self.part("frames", "wood")
        step = (b - a) / n
        for j in range(n):
            c = a + (j + 0.5) * step
            r = (width + 0.38 * (j == door)) * 0.5
            l, u = c - r, c + r
            bot = z + (0.025 if j == door else sill)
            head = top - 0.70
            # Return walls stop at the inside of the through wall. Never
            # stack two exterior skins on the same corner plane.
            start = c - step / 2 + (end_cuts[0] if j == 0 else 0)
            end = c + step / 2 - (end_cuts[1] if j == n - 1 else 0)
            for left, right in [(start, l), (u, end)]:
                wall.box(left, right, y, y + depth + 0.18, z, top)
            wall.box(l, u, y, y + depth + 0.18, z, bot)
            wall.box(l, u, y, y + depth + 0.18, head, top)
            trim.box(l - 0.18, u + 0.18, y - 0.16, y + 0.01, head, head + 0.16)
            trim.box(l - 0.11, u + 0.11, y - 0.165, y + depth, bot - 0.09, bot)
            for x in (l - 0.095, u):
                trim.box(x, x + 0.095, y - 0.07, y + 0.01, bot, head)
            trim.box(l - 0.15, u + 0.15, y - 0.125, y - 0.071, head - 0.047, head)
            trim.box(
                l - 0.085, u + 0.085, y - 0.147, y - 0.052, bot - 0.132, bot - 0.09
            )
            v = y + depth
            for x in (l + 0.08, u - 0.108):
                wood.box(x, x + 0.028, v - 0.019, v + 0.034, bot + 0.09, head - 0.09)
            for jx in range(1, 5):
                x = l + jx * (u - l) / 5
                wood.box(x - 0.014, x + 0.014, v, v + 0.08, head - 0.37, head - 0.09)
            for x in (l, c - 0.036, u - 0.08):
                wood.box(x, x + 0.08, v, v + 0.12, bot, head)
            for h in (bot, head - 0.09, head - 0.46):
                wood.box(l, u, v - 0.008, v + 0.115, h, h + 0.09)
            self.part("recess", "shadow").box(l, u, v + 0.13, v + 0.155, bot, head)
            if j == door:
                for x in (l + 0.10, c + 0.065):
                    wood.box(
                        x, x + r - 0.164, v + 0.045, v + 0.09, bot + 0.1, head - 0.46
                    )
                    for t in (bot + 0.2, bot + 1.04):
                        wood.box(
                            x + 0.085, x + r - 0.25, v + 0.01, v + 0.045, t, t + 0.68
                        )
            else:
                slat = Parts()
                for x in (-r + 0.08, 0.04):
                    slat.box(x, x + r - 0.12, -0.041, 0.041, -0.024, 0.024)
                slat.verts = [(x, d, h + d * 0.58) for x, d, h in slat.verts]
                self.repeat(
                    "louvre",
                    slat,
                    "wood",
                    (c, v + 0.04, bot + 0.125),
                    int((head - 0.56 - bot) / 0.081),
                    (0, 0, 0.081),
                )


def vase(mesh, x, y, z):
    turn(
        mesh,
        x,
        y,
        [
            (z + h, r)
            for h, r in [
                (0, 0.074),
                (0.055, 0.074),
                (0.10, 0.046),
                (0.19, 0.09),
                (0.29, 0.083),
                (0.5, 0.037),
                (0.57, 0.052),
                (0.62, 0.08),
                (0.67, 0.08),
            ]
        ],
        10,
    )


def quoins(face, a, b, y, z, top, stone="granite"):
    mesh = face.part("quoins", stone)
    for i in range(int((top - z) / 0.42)):
        w = 0.43 if i % 2 else 0.64
        # The front/back quoins own the whole outside corner.
        overhang = -0.012 if face.side in ("E", "W") else 0.085
        for left, right in ((a - overhang, a + w), (b - w, b + overhang)):
            mesh.box(
                left, right, y - 0.085, y + 0.012, z + i * 0.42, z + i * 0.42 + 0.397
            )
