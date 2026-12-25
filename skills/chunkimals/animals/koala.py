from chunkimals import Creature


def build():
    c = Creature("Koala", {
        "fur": "#93a3b8", "deep": "#65758c", "pale": "#e4ebf3", "nose": "#2a2f3a", "pink": "#f7a8b8",
        "dark": "#171a21", "white": "#ffffff", "bark": "#8a5a3a", "wood": "#d3a06a", "leaf": "#6fcf5b", "deepleaf": "#3f9e4a"})
    # hugging a stump
    c.box((1.3, 2.7, 1.3), (0, 1.35, 1.5), "bark")
    c.box((1.7, .45, 1.7), (0, .22, 1.5), "bark", (0, 12, 0))
    c.box((1.05, .12, 1.05), (0, 2.73, 1.5), "wood", smooth=True)
    c.box((1.1, .3, .3), (.95, 2.15, 1.75), "bark", (0, 0, 24))
    c.box((.9, .16, .5), (1.7, 2.5, 1.75), "leaf", (0, 0, 10), smooth=True)
    c.box((.8, .16, .5), (1.4, 2.8, 1.75), "deepleaf", (0, 30, 40), smooth=True)
    # body leaning in
    c.box((2.1, 2.3, 1.7), (0, 1.75, -.15), "fur", (8, 0, 0))
    c.box((1.5, 1.7, .3), (0, 1.6, .74), "pale", (8, 0, 0))
    c.box((.8, .6, .4), (0, .95, -1.12), "pale")
    c.joint("arm_l", (1, 2.1, .1), both=True)
    c.box((.72, .72, 1.7), (1.05, 1.95, .8), "fur", (0, -14, 0), joint="arm_l", both=True)
    c.box((.7, .62, .55), (.78, 1.95, 1.72), "deep", joint="arm_l", both=True)
    c.joint("leg_l", (.9, .95, .1), both=True)
    c.box((.8, .85, 1.7), (1.02, .72, .7), "fur", (0, -8, 0), joint="leg_l", both=True)
    c.box((.78, .7, .5), (.9, .7, 1.6), "deep", joint="leg_l", both=True)
    # head, on a short neck
    c.joint("head", (0, 2.9, 0))
    c.box((1.5, .6, 1.2), (0, 2.95, .05), "deep", joint="head")
    c.box((2.7, 2.1, 1.9), (0, 4.1, .1), "fur", joint="head")
    c.box((2.1, .4, 1.5), (0, 5.2, .05), "deep", joint="head")
    c.box((1.5, .7, .4), (0, 3.44, 1.12), "pale", joint="head")
    c.box((.62, .95, .42), (0, 3.92, 1.3), "nose", joint="head", smooth=True)
    c.eyes((.88, 4.15, 1.1), .66, joint="head", glint="pink")
    c.joint("ear_l", (1.3, 4.7, 0), parent="head", both=True)
    c.box((1.25, 1.3, .6), (1.75, 4.95, -.05), "deep", (0, 0, -10), joint="ear_l", both=True)
    c.box((.75, .8, .2), (1.72, 4.9, .28), "pink", (0, 0, -10), joint="ear_l", both=True)
    c.box((.4, .4, .4), (2.15, 5.5, -.05), "pale", (0, 0, -10), joint="ear_l", both=True)
    c.move("arm_l", "x", 5, 3); c.move("arm_r", "x", 5, 3)
    c.move("leg_l", "x", 3, 0); c.move("leg_r", "x", 3, 0)
    return c
