"""Plain courtyard walls and the square-post rail fence. No conjectural ornament."""

from .architecture import Building


def build(params, rng):
    b = Building(params)
    f = b.face()
    h = b.p["height"]
    if b.key == "B05f":
        w = 10
        half = b.p["area"] / w / 2
        for a, end, v in [(-5, -1.6, -half), (1.6, 5, -half), (-5, 5, half)]:
            f.part("posts").box(a, end, v - 0.11, v + 0.11, -0.03, 0.22)
            for x in (a, end):
                f.part("posts").box(x - 0.15, x + 0.15, v - 0.15, v + 0.15, -0.03, h)
            bars(f, a, end, v, h)
        for a, end in [(-5, -1.6), (1.6, 5)]:
            bars(b.face("E"), a, end, -half, h)
        for a in [-5, -1.6, 1.6, 5]:
            b.face("E").part("posts").box(a - 0.16, a + 0.16, -half - 0.16, -half + 0.16, 0, h)
    else:
        front = b.key == "B01w"
        a, end, gate = (-17, 19, 4) if front else (-13, 13, 3)
        sign = 1 if front else -1
        for l, r in [(a, -gate), (gate, end)]:
            f.part("wall").box(l, r, -0.12, 0.12, -0.06, h - 0.09)
            f.part("course").box(l, r, -0.16, 0.16, h - 0.09, h)
        l, r = sorted([0, sign * (30 if front else 23)])
        f.part("wall").box(end - 0.12, end + 0.12, l, r, -0.05, h - 0.09)
        f.part("course").box(end - 0.16, end + 0.16, l, r, h - 0.09, h)
        for x in [-gate, gate, end, a]:
            f.part("post").box(x - 0.22, x + 0.22, -0.22, 0.22, -0.05, h)
    return b.finish()


def bars(f, a, end, v, h):
    metal = f.part("iron", "shadow")
    for z in (0.26, h - 0.19):
        metal.box(a, end, v - 0.032, v + 0.032, z, z + 0.055)
    for i in range(int((end - a) / 0.18)):
        x = a + 0.1 + i * 0.18
        metal.box(x - 0.017, x + 0.017, v - 0.017, v + 0.017, 0.21, h - 0.06)
