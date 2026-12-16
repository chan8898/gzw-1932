"""Measure facade skins independently. A normal shadow cannot create a second surface."""

from mathutils import Vector

# key, exposed planes, coordinate x/y, local probe height, substrate layer
CORNERS = (
    ("B01", "wallstone", "S", -16, 15, 1.67),
    ("B02", "walllime", "N", -16.2, -15.2, 2.1),
    ("B06", "walllime", "S", -253, 8, 6.4),
)


def check(scene, baseline=False):
    for key, layer, face, x, y, height in CORNERS:
        z = scene.objects[key]["ground_z"]
        sign = 1 if face == "N" else -1
        walls = [
            scene.objects[key + "." + layer + suffix]
            for suffix in ("" if face == "S" else ".N", ".E")
        ]

        def owners(pair, pt, n):
            origin = Vector(pt) + 2 * n
            intersections = []
            for o in pair:
                hit, q, normal, _ = o.ray_cast(origin, -n, distance=2.001)
                if hit and (q - Vector(pt)).length < 0.0001 and normal.dot(n) > 0.999:
                    intersections.append(o.name)
            return len(intersections)

        north = Vector((0, sign, 0))
        east = Vector((1, 0, 0))
        counts = []
        for i in range(40):
            delta = 0.005 + i * 0.01
            counts.extend(
                [
                    owners(walls, (x - delta, y, z + height), north),
                    owners(walls, (x, y - sign * delta, z + height), east),
                ]
            )
        if key != "B01":
            blocks = [
                scene.objects[key + ".quoins" + suffix]
                for suffix in ("" if face == "S" else ".N", ".E")
            ]
            for i in range(8):
                d = 0.005 + i * 0.01
                h = 2.45 if key == "B02" else 6.48
                counts.extend(
                    [
                        owners(blocks, (x + d, y + 0.085 * sign, z + h), north),
                        owners(blocks, (x + 0.085, y + d * sign, z + h), east),
                    ]
                )
        assert counts and all(c == (2 if baseline else 1) for c in counts), (key, counts)
        cornice = scene.objects[key + ".cornice"]
        assert all(p.area > 0 for p in cornice.data.polygons)
        print(
            "JOINT",
            key,
            len(counts),
            "samples",
            counts.count(2),
            "duplicate",
            counts.count(0),
            "missing",
        )
    print(
        "PASS joint inspection",
        "review baseline duplicates reproduced" if baseline else "single exterior surfaces",
    )
