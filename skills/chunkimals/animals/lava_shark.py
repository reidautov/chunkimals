from chunkimals import Creature


def build():
    c = Creature("Lava Shark", {
        "rock": "#453a48", "deep": "#2b2431", "belly": "#6b5968", "lava": "#ff6a1a", "hot": "#ffc53a", "tooth": "#fff3df",
        "dark": "#100c12", "mouth": "#8f1d22"})
    c.bob = .35
    y = 2.6
    # body in steps from nose to tail
    c.box((2.5, 2.3, 2.6), (0, y, .3), "rock")
    c.box((2, .6, 3.9), (0, y - 1.2, .4), "belly")
    c.box((2.06, 1.9, 1.5), (0, y, -1.6), "rock")
    c.box((1.7, .5, 3.4), (0, y + 1.25, -.2), "deep")
    # glowing cracks
    for z, h in ((1, 1.2), (.35, 1.5), (-.3, 1.2)):
        c.box((2.62, h, .16), (0, y + .05, z), "lava", (18, 0, 0), glow=True)
    c.box((2.2, .16, 1.1), (0, y + .1, -1.6), "lava", (-14, 0, 0), glow=True)
    # fin on top, like a chimney
    c.box((.55, 1.2, 1.5), (0, y + 1.9, -.2), "deep", (-22, 0, 0))
    c.box((.5, .9, .95), (0, y + 2.7, -.65), "rock", (-22, 0, 0))
    c.box((.42, .55, .6), (0, y + 3.25, -.95), "lava", (-22, 0, 0), glow=True)
    # side fins
    c.joint("fin_l", (1.15, y - .6, .4), both=True)
    c.box((1.7, .4, 1.3), (1.9, y - .95, .1), "deep", (0, 22, -26), joint="fin_l", both=True)
    c.box((.8, .32, .8), (2.85, y - 1.45, -.35), "lava", (0, 22, -26), joint="fin_l", both=True, glow=True)
    # head: upper jaw, then a jaw that opens
    c.joint("head", (0, y, 1.5))
    c.box((2.3, 1.35, 1.9), (0, y + .5, 2.35), "rock", joint="head")
    c.box((1.8, .9, .9), (0, y + .45, 3.55), "rock", joint="head")
    c.box((1.5, .35, 2.2), (0, y + 1.25, 2.3), "deep", joint="head")
    c.box((2.1, .3, 2.3), (0, y - .25, 2.45), "mouth", joint="head", smooth=True)
    c.box((.5, .5, .16), (1.12, y + .72, 2.75), "hot", (0, 90, 14), joint="head", both=True, glow=True)
    c.box((.2, .42, .2), (1.18, y + .7, 2.82), "dark", joint="head", both=True, smooth=True)
    c.box((.3, .3, 1), (1.12, y + 1.15, 2.7), "deep", (-14, 0, 0), joint="head", both=True)
    for x, z in ((.8, 3.75), (.3, 3.88), (.98, 3.1), (1, 2.5)):
        c.box((.28, .46, .24), (x, y - .22, z), "tooth", (0, 0, 0), joint="head", both=True, smooth=True)
    c.joint("jaw", (0, y - .7, 1.6), parent="head")
    c.box((2, .55, 2.2), (0, y - 1.12, 2.45), "belly", (14, 0, 0), joint="jaw")
    c.box((1.6, .2, 1.9), (0, y - .82, 2.5), "lava", (14, 0, 0), joint="jaw", glow=True)
    for x, z in ((.55, 3.42), (.88, 2.9), (.9, 2.3)):
        c.box((.26, .42, .24), (x, y - .78 - (z - 2.5) * .25, z), "tooth", (14, 0, 0), joint="jaw", both=True, smooth=True)
    # tail
    c.joint("tail", (0, y, -2.2))
    c.box((1.4, 1.35, 1.2), (0, y, -2.7), "rock", joint="tail")
    c.joint("tail2", (0, y, -3.2), parent="tail")
    c.box((.9, .9, 1), (0, y, -3.6), "deep", joint="tail2")
    c.box((.45, 1.9, .9), (0, y + 1, -4.4), "deep", (-32, 0, 0), joint="tail2")
    c.box((.36, .7, .6), (0, y + 2, -5.05), "lava", (-32, 0, 0), joint="tail2", glow=True)
    c.box((.45, 1.3, .8), (0, y - .7, -4.25), "deep", (34, 0, 0), joint="tail2")
    return c
