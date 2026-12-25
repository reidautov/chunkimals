from chunkimals import Creature


def build():
    c = Creature("Chameleon", {
        "skin": "#57cf4e", "deep": "#2b9a4b", "belly": "#c9f26b", "band": "#23c4b5", "hot": "#ff8a3c", "sun": "#ffd23f",
        "dark": "#12211a", "white": "#ffffff", "tongue": "#ff5c8a"})
    # tall thin body with a stepped back
    c.box((1.5, 2, 3), (0, 2, -.4), "skin")
    c.box((1.15, .55, 2.5), (0, .95, -.35), "belly")
    c.box((1, .6, 2.3), (0, 3.2, -.45), "deep")
    for i, z in enumerate((.6, 0, -.6, -1.2)):
        c.box((.4, .5, .42), (0, 3.62 - i * .03, z), "sun" if i % 2 else "hot", (-18, 0, 0))
    for z, col in ((.45, "band"), (-.35, "sun"), (-1.15, "band")):
        c.box((1.62, 1.35, .4), (0, 2.1, z), col, (12, 0, 0))
    # legs with mitten feet
    for name, z in (("leg_fl", .7), ("leg_bl", -1.4)):
        c.joint(name, (.65, 1.55, z), both=True)
        c.box((.5, .55, 1), (.98, 1.4, z), "deep", (38, 0, 0), joint=name, both=True)
        c.box((.48, 1, .48), (1.02, .72, z + .2), "skin", joint=name, both=True)
        c.box((.62, .32, .9), (1.02, .16, z + .35), "hot", joint=name, both=True)
    # head with a tall crest
    c.joint("head", (0, 2.7, 1))
    c.box((1.8, 1.7, 1.9), (0, 3, 1.75), "skin", joint="head")
    c.box((1.4, .75, .9), (0, 2.6, 2.95), "belly", joint="head")
    c.box((1.3, .45, .8), (0, 3.15, 2.85), "deep", joint="head")
    c.box((1.1, .8, 1.2), (0, 4.1, 1.35), "deep", (-22, 0, 0), joint="head")
    c.box((.7, .7, .8), (0, 4.65, .95), "hot", (-22, 0, 0), joint="head")
    # turret eyes that stick out
    c.box((.5, 1.05, 1.05), (1.05, 3.3, 2.05), "band", joint="head", both=True)
    c.box((.3, .72, .72), (1.36, 3.32, 2.1), "sun", joint="head", both=True, smooth=True)
    c.box((.16, .4, .4), (1.5, 3.32, 2.22), "dark", joint="head", both=True, smooth=True)
    c.box((.12, .16, .16), (1.56, 3.42, 2.32), "white", joint="head", both=True, smooth=True)
    # tongue out
    c.joint("tongue", (0, 2.62, 3.2), parent="head")
    c.box((.3, .2, 1.5), (0, 2.68, 3.9), "tongue", joint="tongue", smooth=True)
    c.box((.5, .42, .5), (0, 2.68, 4.75), "tongue", joint="tongue", smooth=True)
    c.move("tongue", "y", 14, 8, .2)
    # curled tail
    c.joint("tail", (0, 1.9, -1.8))
    c.chain((0, 1.9, -1.7), [(1, .85, .9, "skin", 0, 0), (.95, .72, .78, "deep", -14, 0), (.85, .62, .68, "skin", -32, 0), (.75, .55, .6, "deep", -62, 0),
                             (.7, .5, .52, "skin", -66, 0), (.6, .46, .46, "deep", -66, 0), (.5, .42, .42, "hot", -66, 0)], joint="tail")
    c.move("tail", "y", 8, 5, .2)
    return c
