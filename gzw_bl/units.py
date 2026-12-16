"""Small mesh primitives in local east/north/up metres. No operator context needed."""

import bpy

from gzw.seeds import rng_for


class Parts:
    def __init__(self):
        self.verts = []
        self.faces = []

    def add(self, vertices, faces):
        offset = len(self.verts)
        self.verts.extend(vertices)
        self.faces.extend(tuple(i + offset for i in face) for face in faces)

    def quad(self, *points):
        self.add(points, [(0, 1, 2, 3)])

    def box(self, x0, x1, y0, y1, z0, z1):
        assert x1 > x0 and y1 > y0 and z1 > z0
        self.add(
            [
                (x, y, z)
                for z in (z0, z1)
                for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
            ],
            [
                (0, 3, 2, 1),
                (4, 5, 6, 7),
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
            ],
        )

    def roof(self, x0, x1, y0, y1, z, top, hip=0, across=False):
        # Longitudinal ridge, optionally hipped.
        v = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
        if across:
            v = v[1:] + v[:1]

        def mid(a, b):
            return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)

        a, b = mid(v[0], v[3]), mid(v[1], v[2])
        for start, end in [(a, b), (b, a)]:
            v.append(tuple(u + (w - u) * hip for u, w in zip(start, end)) + (top,))
        self.add(v, [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)])


class Site:
    def __init__(self, project, region):
        self.region = region
        self.common = project.common
        self.records = {o["id"]: o for o in project.scenes[region]["objects"]}
        self.scene = bpy.context.scene

    def params(self, key):
        return self.records[key]["params"]

    def xy(self, key):
        return self.records[key]["transform"]["loc"][:2]

    def rng(self, key):
        return rng_for(self.region + "/" + key, self.common["global_seed"])

    def put(self, key, name, parts, material, *, approx=False):
        """Separate the source form grade from unsubstantiated geometry."""
        if not parts.faces:
            raise ValueError(name)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(parts.verts, [], parts.faces)
        if mesh.validate():
            raise ValueError("Invalid mesh " + name)
        mesh.update()
        if hasattr(parts, "silk"):
            import numpy as np

            smooth = np.zeros(len(mesh.polygons), dtype=bool)
            for i, j in parts.silk:
                smooth[i:j] = True
            mesh.polygons.foreach_set("use_smooth", smooth)
        obj = bpy.data.objects.new(name, mesh)
        self.scene.collection.objects.link(obj)
        if obj.name != name:
            raise ValueError("Duplicate " + name)
        record = self.records[key]
        obj["source_id"] = key
        obj["form"] = "U" if approx else record["evidence"]["form"]
        obj["location_grade"] = record["evidence"]["location"]
        obj["surface"] = material
        obj["ground_z"] = min(v[2] for v in parts.verts)
        mesh.materials.append(bpy.data.materials["white." + material])
        return obj
