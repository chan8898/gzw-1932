"""S05 P1 only. Read pinned, data-only MakeHuman assets and fit the StreetRig rest pose."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

UPSTREAM = "a8bc2d54ff0ac92e78ff71431b1023eda42bf482"
REPO = "makehumancommunity/makehuman"
INPUTS = {
    "LICENSE.md": (
        3598,
        "edd99571ca62698f78c943fd4fffb159a413c315fa0d4819d3cec5cadaf8b4f1",
    ),
    "LICENSE.ASSETS.md": (
        6962,
        "f6089cba01cb570a24712b41ab8a586ccd3cc5ef53dc266ca50b95c288956d2c",
    ),
    "makehuman/data/3dobjs/base.obj": (
        1749303,
        "8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c",
    ),
    "makehuman/data/rigs/default.mhskel": (
        117790,
        "99f179bce0aa850b45d4191a1d0d234c5851f881c057439470ded3bddf729a24",
    ),
    "makehuman/data/rigs/default_weights.mhw": (
        897521,
        "0f3641d651ae3d00ad6b4ccee43142edb109d3bd909d27d9e4139ef1beed8625",
    ),
}
COUNT = 13380
DERIVATIVE = "3915c13a01e304e0a09f12f5b32f90aa99b30d24018187f460061d00cc5dbf53"


def verify(name, raw):
    size, digest = INPUTS[name]
    if len(raw) != size or sha256(raw).hexdigest() != digest:
        raise ValueError("Unverified MakeHuman input: " + name)
    return raw.decode("utf-8")


def inputs(cache):
    data = {}
    for key, (size, digest) in INPUTS.items():
        file = cache / digest
        if file.is_symlink() or not file.is_file() or file.stat().st_size != size:
            raise ValueError("Unavailable input: " + key)
        data[Path(key).name] = verify(key, file.read_bytes())
    return data


def parse(obj):
    vertices, texcoords, faces, uv = [], [], [], []
    group = None
    for line in obj.splitlines():
        tag, *fields = line.split()
        if tag == "v":
            vertices.append(tuple(map(float, fields)))
        elif tag == "vt":
            texcoords.append(tuple(map(float, fields)))
        elif tag == "g":
            group = fields[0]
        elif tag == "f" and group == "body":
            pairs = [tuple(int(k) - 1 for k in f.split("/")) for f in fields]
            vi, ti = zip(*pairs, strict=True)
            if len(set(vi)) != len(vi) or min(ti) < 0 or max(ti) >= len(texcoords):
                raise ValueError("invalid face")
            faces.append(vi)
            uv.extend(texcoords[i] for i in ti)
        elif tag not in ("#", "f", "s"):
            raise ValueError("unknown OBJ record")
    v = np.asarray(vertices, dtype=float)
    if (
        v.shape != (19158, 3)
        or not np.isfinite(v).all()
        or len(faces) != 13378
        or set().union(*faces) != set(range(COUNT))
        or not np.isfinite(uv).all()
    ):
        raise ValueError("invalid body topology")
    # Right handed Y up, facing +Z -> Z up, facing +Y.
    return v[:, [0, 2, 1]] * [-0.1, 0.1, 0.1], faces, uv


def bone(name):
    family, _, side = name.partition(".")
    suffix = {"L": "-1", "R": "1"}.get(side, "")
    for prefix, label in (
        ("upperleg", "hip"),
        ("lowerleg", "knee"),
        ("foot", "foot"),
        ("toe", "foot"),
        ("upperarm", "arm"),
        ("lowerarm", "elbow"),
        ("wrist", "elbow"),
        ("metacarpal", "elbow"),
        ("finger", "elbow"),
    ):
        if family.startswith(prefix):
            if not suffix:
                raise ValueError("unknown side")
            return label + suffix
    if family in ("root", "pelvis", "spine05"):
        return "pelvis"
    if family.startswith(("spine", "breast", "clavicle", "shoulder", "neck")):
        return "trunk"
    # Face, eye, jaw and tongue follow head. No facial animation in this probe.
    return "head"


def weights(source):
    result = {}
    for name, pairs in source.items():
        column = result.setdefault(bone(name), np.zeros(COUNT))
        for idx, w in pairs:
            if idx < 0 or not np.isfinite(w) or not 0 <= w <= 1:
                raise ValueError("bad weight")
            if idx < COUNT:
                column[idx] += w
    total = sum(result.values())
    if not np.all(total > 0):
        raise ValueError("unweighted body")
    return {k: v / total for k, v in result.items()}


def align(vertices, start, end, dst, tip):
    """Minimal swing between axes, with axial length correction and fixed cross-section."""
    src = end - start
    target = np.subtract(tip, dst)
    u = src / np.linalg.norm(src)
    v = target / np.linalg.norm(target)
    x, y, z = np.cross(u, v)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    rotation = np.eye(3) + k + (k @ k) / (1 + u @ v)
    p = vertices - start
    delta = np.linalg.norm(target) / np.linalg.norm(src) - 1
    return dst + p @ rotation.T + np.outer(p @ u, v) * delta


def fit(data):
    verts, faces, uv = parse(data["base.obj"])
    rig = json.loads(data["default.mhskel"])
    table = json.loads(data["default_weights.mhw"])
    if (
        rig["license"] != table["license"]
        or rig["license"] != "CC0"
        or rig["weights_file"] != "default_weights.mhw"
        or rig["version"] != table["version"]
        or table["version"] != 110
        or "explicitly released as CC0" not in data["base.obj"]
    ):
        raise ValueError("license or version drift")
    weights_by_bone = weights(table["weights"])
    v = verts[:COUNT]

    def joint(key):
        indices = rig["joints"][rig["bones"][key]["head"]]
        return verts[indices].mean(axis=0)

    # Piecewise fit from source joint centres to the frozen R1 pivot positions.
    z0 = v[:, 2].min()
    trunk = v.copy()
    trunk[:, 2] = np.interp(
        v[:, 2],
        [z0, joint("upperleg01.L")[2], joint("upperarm01.L")[2], v[:, 2].max()],
        [0, 0.85, 1.34, 1.665],
    )
    trunk[:, 1] -= joint("upperleg01.L")[1]
    mapped = dict.fromkeys(["pelvis", "trunk", "head"], trunk)
    for side, s in [("L", -1), ("R", 1)]:

        def at(key, side=side):
            return joint(key + "." + side)

        hip, knee, ankle = [at(k) for k in ("upperleg01", "lowerleg01", "foot")]
        shoulder, elbow, wrist = [at(k) for k in ("upperarm01", "lowerarm01", "wrist")]
        a, b, c = [(s * 0.095, 0, z) for z in (0.85, 0.45, 0.05)]
        d, e, f = [(s * 0.21, 0, 1.34), (s * 0.220, 0, 1.05), (s * 0.240, 0.035, 0.81)]
        mapped["hip" + str(s)] = align(v, hip, knee, a, b)
        mapped["knee" + str(s)] = align(v, knee, ankle, b, c)
        foot = v - ankle + c
        foot[:, 2] = (v[:, 2] - z0) * 0.05 / (ankle[2] - z0)
        mapped["foot" + str(s)] = foot
        mapped["arm" + str(s)] = align(v, shoulder, elbow, d, e)
        # Resting forearm pronation, distributed between elbow and wrist.
        # Keep the thumb anterior rather than buried in the ipsilateral thigh.
        forearm = align(v, elbow, wrist, e, f)
        amount = np.clip((e[2] - forearm[:, 2]) / (e[2] - f[2]), 0, 1)
        theta = -s * 0.55 * amount
        center = np.asarray(e) + amount[:, None] * np.subtract(f, e)
        x, y = (forearm - center)[:, :2].T
        forearm[:, 0] = center[:, 0] + x * np.cos(theta) - y * np.sin(theta)
        forearm[:, 1] = center[:, 1] + x * np.sin(theta) + y * np.cos(theta)
        mapped["elbow" + str(s)] = forearm
    if mapped.keys() != weights_by_bone.keys():
        raise ValueError("bone coverage")
    xyz = sum(mapped[k] * w[:, None] for k, w in weights_by_bone.items())
    if not np.isfinite(xyz).all() or abs(np.ptp(xyz[:, 2]) - 1.665) > 0.001:
        raise ValueError("rest bounds")
    # The simplified StreetRig concentrates hip flexion in one bone. Spread
    # the anterior crease over a longer section of the same continuous skin.
    x, y, z = xyz.T

    def ramp(u):
        u = np.clip(u, 0, 1)
        return u * u * (3 - 2 * u)

    blend = (
        ramp((y + 0.02) / 0.06)
        * ramp((0.18 - abs(x)) / 0.08)
        * ramp((z - 0.61) / 0.05)
        * ramp((0.93 - z) / 0.07)
    )
    for sign in (-1, 1):
        thigh = weights_by_bone["hip" + str(sign)]
        affected = (thigh > 0) | (np.abs(x) < 0.055)
        mix = blend * affected * ramp((sign * x + 0.015) / 0.03)
        # Retain trunk and opposite-hip assignments.
        total = thigh + weights_by_bone["pelvis"]
        shift = mix * (total * ramp((0.865 - z) / 0.195) - thigh)
        thigh += shift
        weights_by_bone["pelvis"] -= shift
    return {
        "vertices": xyz.round(7).tolist(),
        "faces": faces,
        "uv": uv,
        "weights": {
            k: [[int(i), round(float(w[i]), 8)] for i in np.nonzero(w)[0]]
            for k, w in weights_by_bone.items()
        },
    }


def encode(mesh):
    return json.dumps(
        mesh, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()
