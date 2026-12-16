from ..craft import Model


def build(site, key, name):
    m = Model(site, key, name)
    m("teak").box(-0.047, 0.047, -1, 1, -0.31, 0.31)
    m("iron").box(-0.05, 0.05, -0.946, 0.946, -0.26, 0.26)
    return m.emit()
