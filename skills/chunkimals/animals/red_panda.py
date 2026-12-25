from chunkimals import Creature


def build():
    c = Creature("Red Panda", {
        "fur": "#e2652a", "deep": "#a83a17", "cream": "#fff0dc", "coal": "#3a2320", "dark": "#1b1210",
        "white": "#ffffff", "blush": "#ff9c7a", "leaf": "#7ed957", "cane": "#5fb84a"})
    # sitting up like it wants something
    c.box((2.2, 2.3, 1.9), (0, 1.75, -.2), "fur")
    c.box((1.5, 1.7, .4), (0, 1.6, .72), "coal")
    c.joint("leg_l", (.8, .75, .1), both=True)
    c.box((.95, .9, 1.5), (.85, .55, .35), "coal", joint="leg_l", both=True)
    c.box((.8, .5, .7), (.87, .3, 1.2), "deep", joint="leg_l", both=True)
    # arms, one holding bamboo
    c.joint("arm_l", (1.05, 2.45, .2), both=True)
    c.box((.7, 1.25, .75), (1.22, 1.98, .45), "coal", (-35, 0, 6), joint="arm_l", both=True)
    c.box((.66, .5, .66), (1.18, 1.62, 1), "deep", joint="arm_l", both=True)
    c.box((.3, 2.9, .3), (1.24, 1.75, 1.34), "cane", (0, 0, -10), joint="arm_l", smooth=True)
    c.box((.4, .14, .4), (1.26, 1.9, 1.34), "leaf", (0, 0, -10), joint="arm_l", smooth=True)
    c.box((.95, .14, .4), (1.95, 2.95, 1.34), "leaf", (0, 0, 24), joint="arm_l", smooth=True)
    c.box((.75, .14, .4), (1.2, 3, 1.5), "leaf", (0, 0, -30), joint="arm_l", smooth=True)
    # big round head
    c.joint("head", (0, 2.9, 0))
    c.box((2.9, 2.1, 2.1), (0, 3.85, .15), "fur", joint="head")
    c.box((2.4, .35, 1.7), (0, 4.95, .1), "deep", joint="head")
    c.box((1.25, .85, .6), (0, 3.3, 1.35), "cream", joint="head")
    c.box((.5, .34, .24), (0, 3.62, 1.66), "dark", joint="head", smooth=True)
    c.box((.13, .24, .12), (0, 3.3, 1.66), "dark", joint="head", smooth=True)
    c.eyes((.82, 3.88, 1.26), .74, joint="head", glint="fur")
    c.box((.62, .3, .16), (.84, 4.5, 1.22), "cream", (0, 0, -10), joint="head", both=True)
    c.box((.4, .95, .5), (1.42, 3.4, .75), "cream", (0, 0, 8), joint="head", both=True)
    c.box((.3, .6, .14), (.98, 3.25, 1.2), "deep", (0, 0, 14), joint="head", both=True)
    c.joint("ear_l", (1.15, 4.8, .1), parent="head", both=True)
    c.box((.95, .95, .5), (1.32, 5.1, .1), "cream", (0, 0, -20), joint="ear_l", both=True)
    c.box((.52, .55, .2), (1.3, 5.05, .34), "coal", (0, 0, -20), joint="ear_l", both=True)
    # the tail is the best part
    c.joint("tail", (0, .9, -1))
    c.chain((0, .8, -.95), [(.95, 1, 1, "fur", 0, 0), (.9, 1.2, 1.2, "cream", 18, 0), (.95, 1.35, 1.35, "deep", 22, 0),
                            (.9, 1.4, 1.4, "cream", 20, 0), (.95, 1.35, 1.35, "deep", 14, 0), (.8, 1.05, 1.05, "coal", 10, 0)], joint="tail")
    return c
