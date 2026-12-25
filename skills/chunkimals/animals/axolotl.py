from chunkimals import Creature


def build():
    c = Creature("Axolotl", {
        "skin": "#ff9ec4", "belly": "#ffd6e4", "gill": "#f0447e", "tip": "#ff7aa8", "fin": "#ffb8d2",
        "dark": "#26151e", "white": "#ffffff", "blush": "#ff6f9c", "spot": "#f583ae"})
    # low, long body
    c.box((2, 1.3, 2.9), (0, 1.15, -.5), "skin")
    c.box((1.6, .4, 2.6), (0, .46, -.5), "belly")
    c.box((.34, .55, 2.4), (0, 2, -.7), "fin")
    for x, z in ((.55, -.2), (-.6, -.9), (.3, -1.5)):
        c.box((.4, .1, .4), (x, 1.82, z), "spot", smooth=True)
    # tail: a tall paddle that whips side to side
    c.joint("tail", (0, 1.2, -1.8))
    c.box((1.2, 1, 1), (0, 1.2, -2.25), "skin", joint="tail")
    c.box((.36, 1.7, 1.5), (0, 1.45, -2.9), "fin", joint="tail")
    c.joint("tail2", (0, 1.2, -3.3), parent="tail")
    c.box((.7, .7, 1.1), (0, 1.2, -3.2), "skin", joint="tail2")
    c.box((.3, 1.25, 1.3), (0, 1.4, -4), "fin", joint="tail2")
    # stubby legs, toes out
    for name, z in (("leg_fl", .5), ("leg_bl", -1.45)):
        c.joint(name, (.95, .85, z), both=True)
        c.box((.85, .5, .6), (1.25, .62, z), "skin", (0, 0, -28), joint=name, both=True)
        c.box((.72, .3, .8), (1.6, .16, z + .08), "tip", joint=name, both=True)
    # wide head
    c.joint("head", (0, 1.5, 1))
    c.box((2.9, 1.9, 2), (0, 1.75, 1.85), "skin", joint="head")
    c.box((2.5, .7, 1.9), (0, 1.1, 2.05), "belly", joint="head")
    c.eyes((.98, 1.95, 2.9), .7, joint="head", glint="gill")
    c.box((.8, .13, .12), (0, 1.55, 2.92), "dark", joint="head", smooth=True)
    c.box((.13, .2, .12), (.42, 1.62, 2.92), "dark", joint="head", both=True, smooth=True)
    c.box((.42, .22, .12), (1.02, 1.42, 3.05), "blush", joint="head", both=True, smooth=True)
    # three feathery gills a side
    for i, (y, up) in enumerate(((2.5, 48), (2, 16), (1.45, -14)), 1):
        c.joint(f"ear_l{i}", (1.35, y, 1.35), parent="head", both=True)
        c.box((1.5, .36, .36), (1.95, y + up * .012, 1.2), "gill", (0, 12, up), joint=f"ear_l{i}", both=True)
        c.box((.5, .62, .5), (2.55, y + up * .023, 1.05), "tip", (0, 12, up), joint=f"ear_l{i}", both=True)
        c.box((.4, .6, .42), (1.95, y + up * .012 + .1, 1.16), "tip", (0, 12, up), joint=f"ear_l{i}", both=True)
    return c
