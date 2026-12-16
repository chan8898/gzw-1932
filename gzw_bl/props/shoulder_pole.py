from math import cos, sin, tau


def build(m):
    cane = m("cane")
    for s in (-1, 1):
        cane.tube((0.195, 0, 0.56), (0.195, s * 0.96, 0.467), 0.025, 0.018)
        for j in range(4):
            a = j * tau / 4
            x, y = 0.195 + 0.217 * cos(a), s * 0.93 + 0.217 * sin(a)
            cane.tube((0.195, s * 0.93, 0.47), (x, y, -0.16), 0.006)
        cane.profile(
            0.195,
            s * 0.93,
            [
                (-0.48, 0.154, 0.154),
                (-0.16, 0.217, 0.217),
                (-0.15, 0.202, 0.202),
                (-0.45, 0.141, 0.141),
            ],
        )
        for j in range(7):
            m("teak").hoop(0.195, s * 0.93, -0.47 + j * 0.051, 0.158 + j * 0.01, 0.007, 16)
