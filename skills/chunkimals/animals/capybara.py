from chunkimals import Creature


def build():
    c = Creature("Capybara", {
        "fur": "#c98a45", "deep": "#96602c", "belly": "#e8bd7c", "snout": "#7a4b26", "foot": "#5a3820",
        "dark": "#1c1612", "white": "#ffffff", "blush": "#ef8f6b", "orange": "#ff9f1c", "leaf": "#4caf50"})
    # body: a loaf
    c.box((2.7, 2.3, 3.5), (0, 2.1, -.5), "fur")
    c.box((2.3, .5, 2.9), (0, 3.3, -.6), "deep")
    c.box((2.2, .5, 2.8), (0, .95, -.4), "belly")
    c.box((2.4, 1.9, .5), (0, 2.1, -2.3), "deep")
    # legs
    for name, z in (("leg_fl", .75), ("leg_bl", -1.65)):
        c.joint(name, (.85, 1.3, z), both=True)
        c.box((.8, 1.1, .85), (.86, .85, z), "deep", joint=name, both=True)
        c.box((.92, .36, 1.08), (.86, .18, z + .08), "foot", joint=name, both=True)
    # head: long and square, held high
    c.joint("head", (0, 3, 1))
    c.box((2.1, 1.9, 2), (0, 3.55, 1.7), "fur", joint="head")
    c.box((1.8, 1.05, 1), (0, 3.15, 2.95), "belly", joint="head")
    c.box((1.3, .5, .5), (0, 3.5, 3.36), "snout", joint="head")
    c.box((.24, .2, .12), (.34, 3.54, 3.62), "dark", joint="head", both=True, smooth=True)
    c.box((.7, .12, .12), (0, 2.95, 3.46), "dark", joint="head", smooth=True)
    c.eyes((.68, 4.04, 2.74), .74, joint="head", glint="orange")
    c.box((.34, .2, .12), (.86, 3.48, 2.74), "blush", joint="head", both=True, smooth=True)
    c.joint("ear_l", (.85, 4.4, 1.05), parent="head", both=True)
    c.box((.5, .55, .34), (.92, 4.68, 1.05), "deep", (0, 0, -14), joint="ear_l", both=True)
    # the orange it never drops
    c.box((.95, .85, .95), (0, 4.88, 1.75), "orange", (0, 20, 0), joint="head")
    c.box((.18, .3, .18), (0, 5.4, 1.75), "foot", joint="head", smooth=True)
    c.box((.6, .12, .32), (.28, 5.44, 1.75), "leaf", (0, 25, 14), joint="head", smooth=True)
    return c
