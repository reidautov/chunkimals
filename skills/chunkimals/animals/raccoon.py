from chunkimals import Creature


def build():
    c = Creature("Raccoon", {
        "fur": "#8791a3", "deep": "#5d6678", "pale": "#eef1f6", "mask": "#23262f", "dark": "#0f1116", "white": "#ffffff",
        "glint": "#ffcf4a", "scarf": "#e84545", "deepscarf": "#b52f35", "bag": "#d8a45c", "tie": "#7a5530", "coin": "#ffd23f"})
    # up on two feet, running off with a sack
    c.box((2, 2.1, 1.7), (0, 2.05, 0), "fur")
    c.box((1.4, 1.7, .3), (0, 1.95, .85), "pale")
    c.joint("leg_l", (.55, 1.2, 0), both=True)
    c.box((.8, .9, .9), (.58, .85, 0), "deep", joint="leg_l", both=True)
    c.box((.85, .42, 1.3), (.6, .21, .2), "mask", joint="leg_l", both=True)
    # scarf
    c.box((2.3, .5, 2), (0, 3.15, 0), "scarf")
    c.box((.55, 1.1, .25), (-.55, 2.55, 1.12), "deepscarf", (0, 0, 10))
    # arms
    c.joint("arm_l", (1.05, 2.85, 0), both=True)
    c.box((.62, 1.35, .7), (1.32, 2.3, .1), "deep", (-16, 0, 18), joint="arm_l", both=True)
    c.box((.6, .5, .62), (1.5, 1.65, .3), "mask", joint="arm_l", both=True)
    # sack over the shoulder
    c.box((2.1, 2, 1.5), (-.3, 2.55, -1.5), "bag", (10, 0, 8))
    c.box((1.5, .5, 1.1), (-.2, 3.72, -1.4), "bag", (10, 0, 8))
    c.box((.8, .3, .7), (-.12, 4.05, -1.35), "tie", (10, 0, 8))
    c.box((.7, .7, .16), (-.35, 2.6, -2.27), "coin", (10, 0, 8), smooth=True)
    # head
    c.joint("head", (0, 3.3, 0))
    c.box((2.8, 2, 2), (0, 4.35, .15), "fur", joint="head")
    c.box((.5, .5, 1.6), (0, 5.4, .1), "deep", joint="head")
    c.box((2.92, .8, 1.3), (0, 4.3, .6), "mask", joint="head")
    c.box((2.3, .34, .3), (0, 4.95, 1.1), "pale", joint="head")
    c.box((1.3, .8, .7), (0, 3.78, 1.4), "pale", joint="head")
    c.box((.5, .36, .3), (0, 4.08, 1.78), "dark", joint="head", smooth=True)
    c.box((.12, .26, .12), (0, 3.75, 1.76), "dark", joint="head", smooth=True)
    c.eyes((.84, 4.32, 1.27), .66, joint="head", glint="glint", mood="angry")
    c.joint("ear_l", (1, 5.25, .1), parent="head", both=True)
    c.box((.9, .85, .5), (1.1, 5.6, .1), "deep", (0, 0, -14), joint="ear_l", both=True)
    c.box((.48, .5, .2), (1.08, 5.55, .33), "pale", (0, 0, -14), joint="ear_l", both=True)
    # striped tail
    c.joint("tail", (0, 1.3, -.8))
    c.chain((.35, 1.25, -.7), [(.8, .8, .8, "fur", -8, 20), (.7, .95, .95, "mask", 14, 14), (.8, 1.05, 1.05, "fur", 18, 14),
                             (.7, 1.05, 1.05, "mask", 18, 10), (.8, 1, 1, "fur", 16, 6), (.6, .75, .75, "mask", 10, 0)], joint="tail")
    return c
