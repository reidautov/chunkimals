from chunkimals import Creature


def build():
    c = Creature("Mushroom Snail", {
        "skin": "#f3d9b1", "deep": "#d9b07c", "cap": "#e8413c", "deepcap": "#b62a33", "spot": "#fff4e2", "gill": "#f7c9a0",
        "stem": "#ffeed3", "dark": "#231713", "white": "#ffffff", "blush": "#ff9d86", "moss": "#79c950", "glow": "#7dfcd2"})
    # slug foot
    c.box((1.9, .7, 4.4), (0, .35, -.1), "skin")
    c.box((1.5, .35, .9), (0, .18, -2.6), "deep")
    c.box((2.1, .24, 3.6), (0, .14, -.1), "deep")
    # the mushroom it lives in
    c.box((1.7, 1.5, 1.8), (0, 1.35, -.75), "stem")
    c.box((3.1, .3, 3.1), (0, 2.15, -.75), "gill")
    c.box((3.7, .9, 3.7), (0, 2.7, -.75), "cap")
    c.box((2.9, .8, 2.9), (0, 3.5, -.75), "cap")
    c.box((1.8, .6, 1.8), (0, 4.15, -.75), "deepcap")
    c.box((3.9, .32, 3.9), (0, 2.42, -.75), "deepcap")
    for size, at in (((.95, .2, .95), (.2, 4.46, -.6)), ((.8, .2, .7), (1.08, 3.93, -.27)), ((.7, .2, .8), (-1.05, 3.92, -1.2)),
                     ((.9, .62, .2), (-.75, 2.85, 1.12)), ((.7, .5, .2), (.95, 2.8, 1.12)), ((.2, .62, .9), (1.87, 2.85, -1.1)),
                     ((.2, .55, .8), (-1.87, 2.8, -.3)), ((.9, .6, .2), (.4, 2.78, -2.66))):
        c.box(size, at, "spot")
    # a door, a window and little helpers growing off the side
    c.box((.6, .85, .16), (.9, 1.15, -.75), "dark", (0, 90, 0), smooth=True)
    c.box((.4, .5, .4), (-1.05, .95, .3), "stem")
    c.box((.75, .34, .75), (-1.05, 1.3, .3), "glow", glow=True)
    c.box((.3, .4, .3), (1.05, .9, -1.8), "stem")
    c.box((.6, .3, .6), (1.05, 1.2, -1.8), "glow", glow=True)
    c.box((.9, .2, .7), (.55, .76, -2), "moss")
    # head and eye stalks
    c.joint("head", (0, .7, 1.5))
    c.box((1.6, 1.5, 1.2), (0, 1.15, 1.85), "skin", joint="head")
    c.box((.6, .12, .12), (0, .9, 2.46), "dark", joint="head", smooth=True)
    c.box((.36, .22, .12), (.55, 1.02, 2.46), "blush", joint="head", both=True, smooth=True)
    c.joint("ear_l", (.5, 1.75, 1.8), parent="head", both=True)
    c.box((.32, 1.1, .32), (.62, 2.1, 1.95), "deep", (10, 0, -12), joint="ear_l", both=True)
    c.box((.85, .85, .6), (.76, 2.75, 2.1), "skin", joint="ear_l", both=True)
    c.eyes((.76, 2.75, 2.42), .66, joint="ear_l", glint="glow")
    return c
