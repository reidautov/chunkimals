from chunkimals import Creature


def build():
    c = Creature("Frost Dragon", {
        "ice": "#5cb8f2", "deep": "#2d6fc4", "pale": "#d9f3ff", "crystal": "#a8f0ff", "navy": "#1d3f86", "claw": "#f4fbff",
        "dark": "#0d1a35", "white": "#ffffff", "glint": "#7ff5ff"})
    # sturdy chest and hips
    c.box((2.3, 2.2, 2.2), (0, 2.6, .3), "ice")
    c.box((2, 1.8, 1.7), (0, 2.4, -1.35), "ice")
    c.box((1.5, .5, 3.2), (0, 1.5, -.35), "pale")
    c.box((1.5, 1.7, .4), (0, 2.6, 1.42), "pale")
    c.box((1.6, .4, 3.1), (0, 3.6, -.4), "deep", (3, 0, 0))
    # legs
    for name, z in (("leg_fl", .75), ("leg_bl", -1.6)):
        c.joint(name, (1, 1.9, z), both=True)
        c.box((.95, 1.35, 1.1), (1.1, 1.5, z), "deep", joint=name, both=True)
        c.box((.8, .9, .8), (1.12, .6, z + .05), "ice", joint=name, both=True)
        c.box((1, .4, 1.15), (1.12, .2, z + .18), "navy", joint=name, both=True)
        for dx in (-.3, .3):
            c.box((.2, .22, .28), (1.12 + dx, .11, z + .86), "claw", joint=name, both=True, smooth=True)
    # neck and head
    c.joint("head", (0, 3.4, 1))
    c.box((1.3, 1.5, 1.2), (0, 3.95, 1.25), "ice", (22, 0, 0), joint="head")
    c.box((1, 1.3, .3), (0, 3.84, 1.9), "pale", (22, 0, 0), joint="head")
    c.box((2.2, 1.7, 1.8), (0, 5.2, 1.7), "ice", joint="head")
    c.box((1.6, .75, 1.1), (0, 4.72, 2.95), "pale", joint="head")
    c.box((1.3, .32, 1), (0, 5.18, 2.85), "deep", joint="head")
    c.box((.2, .16, .12), (.36, 5.18, 3.38), "dark", joint="head", both=True, smooth=True)
    c.box((1, .12, .12), (0, 4.6, 3.46), "dark", joint="head", smooth=True)
    c.box((.2, .32, .14), (.55, 4.48, 3.5), "claw", joint="head", both=True, smooth=True)
    c.eyes((.72, 5.52, 2.62), .74, joint="head", mood="angry", dark="dark", glint="glint")
    # crystal horns and cheek spikes
    c.box((.5, 1, .5), (.75, 6.3, 1.2), "crystal", (-30, 0, -16), joint="head", both=True, glow=True)
    c.box((.34, .8, .34), (.98, 7, .72), "pale", (-42, 0, -16), joint="head", both=True)
    c.box((.4, .7, .4), (0, 6.25, 1.9), "crystal", (-24, 0, 0), joint="head", glow=True)
    c.box((.7, .34, .34), (1.3, 4.75, 1.4), "crystal", (0, 30, -14), joint="head", both=True, glow=True)
    # back crystals
    for z, h in ((.65, .8), (-.2, 1.1), (-1.1, .85), (-1.8, .6)):
        c.box((.42, h, .5), (0, 3.85 + h * .3, z), "crystal", (-26, 0, 0), glow=True)
    # wings: an arm bone and three stepped feathers of ice
    c.joint("wing_l", (.9, 3.5, .1), both=True)
    c.box((2.5, .4, .5), (2, 4.2, .1), "navy", (0, 10, 34), joint="wing_l", both=True)
    c.box((1.9, .4, .45), (3.75, 5.3, -.25), "navy", (0, 14, 26), joint="wing_l", both=True)
    for x, yy, l, col in ((1.7, 3.2, 2, "deep"), (2.55, 3.55, 2.7, "ice"), (3.4, 4, 2.9, "pale"), (4.2, 4.65, 2.3, "crystal")):
        c.box((.95, l, .24), (x, yy + .1, -.18), col, (0, 12, 14), joint="wing_l", both=True, glow=col == "crystal")
    c.box((.36, .7, .36), (4.65, 6, -.45), "claw", (0, 0, -20), joint="wing_l", both=True)
    # tail with a crystal club
    c.joint("tail", (0, 2.3, -2))
    c.chain((0, 2.3, -2), [(1.1, 1.4, 1.3, "ice", -14, 0), (1.1, 1.15, 1.05, "deep", -6, 0)], joint="tail")
    c.joint("tail2", (0, 1.9, -3.6), parent="tail")
    c.chain((0, 1.95, -3.6), [(1.1, .9, .85, "ice", 10, 0), (1, .7, .65, "deep", 16, 0)], joint="tail2")
    c.box((.9, .9, .9), (0, 2.75, -5.4), "crystal", (45, 0, 45), joint="tail2", glow=True)
    c.box((.4, .9, .4), (0, 3.35, -5.75), "pale", (-40, 0, 0), joint="tail2")
    return c
