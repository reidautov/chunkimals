from chunkimals import Creature


def build():
    c = Creature("Hedgehog", {
        "face": "#f6d3a2", "belly": "#ffe9c9", "spine": "#6d4a7f", "deep": "#4b3160", "tip": "#d7a6f0",
        "foot": "#d99b6a", "dark": "#1a1320", "white": "#ffffff", "blush": "#ff9a8a", "apple": "#ef3b3b", "leaf": "#59c24a", "stem": "#5b3a22"})
    c.box((2.5, 1.7, 2.7), (0, 1.5, -.1), "face")
    c.box((2, .5, 2.4), (0, .62, 0), "belly")
    # shell of spines, stepped so it reads as round
    c.box((2.9, 1.7, 2.6), (0, 2.1, -.65), "spine")
    c.box((2.3, .7, 2), (0, 3.15, -.75), "deep")
    c.box((2.4, 1.5, .5), (0, 1.95, -2.1), "deep")
    for x, z, h in ((.8, -.15, .8), (.45, -.8, 1.05), (0, -1.5, .9), (.9, -1.35, .8)):
        c.box((.42, h, .42), (x, 3.55, z), "spine", (-24, 0, -x * 26), both=x > 0)
        c.box((.26, .4, .26), (x + x * .17, 3.55 + h * .55, z - h * .24), "tip", (-24, 0, -x * 26), both=x > 0)
    for y, z in ((2.6, -.1), (2.5, -1.2), (1.75, -.6), (1.7, -1.6)):
        c.box((.9, .4, .4), (1.65, y, z), "spine", (0, 24, 22), both=True)
        c.box((.4, .25, .25), (2.13, y + .2, z - .22), "tip", (0, 24, 22), both=True)
    for x, y in ((.55, 2.4), (.65, 1.6)):
        c.box((.4, .4, .9), (x, y, -2.6), "spine", (24, 0, 0), both=True)
        c.box((.25, .25, .4), (x, y + .24, -3.06), "tip", (24, 0, 0), both=True)
    # an apple stuck on its back
    c.box((.95, .85, .95), (0, 3.95, -.65), "apple", (0, 30, 8))
    c.box((.14, .4, .14), (-.05, 4.5, -.65), "stem", smooth=True)
    c.box((.55, .12, .3), (.2, 4.55, -.65), "leaf", (0, 0, 18), smooth=True)
    # face
    c.joint("head", (0, 1.7, 1))
    c.box((2.2, 1.6, .8), (0, 1.65, 1.45), "face", joint="head")
    c.box((.95, .7, 1.1), (0, 1.25, 2.25), "belly", joint="head")
    c.box((.46, .4, .34), (0, 1.5, 2.86), "dark", joint="head", smooth=True)
    c.eyes((.68, 1.95, 1.9), .66, joint="head", glint="spine")
    c.box((.4, .22, .12), (.86, 1.35, 1.9), "blush", joint="head", both=True, smooth=True)
    c.box((.5, .55, .3), (1.05, 2.5, 1.15), "foot", (0, 0, -16), joint="head", both=True)
    for name, z in (("leg_fl", .8), ("leg_bl", -1)):
        c.joint(name, (.75, .75, z), both=True)
        c.box((.7, .7, .9), (.8, .35, z + .1), "foot", joint=name, both=True)
    c.box((.4, .4, .5), (0, 1.1, -2.35), "face")
    return c
