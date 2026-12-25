---
name: chunkimals
description: Make a blocky, cute, animated 3D creature for a game (pet, monster, mascot, boss) from a description, as a GLB for Unity, Godot, Unreal, Blender or three.js and as a Roblox model. Use when someone asks for a voxel, blocky, chunky, low poly or Roblox-style animal, pet or creature, or wants to change one made with Chunkimals. Not for realistic or smooth models, people, or buildings.
---

# Chunkimals

You write a short Python file that stacks blocks. `chunkimals.py`, next to this file, checks it and writes the 3D files and a picture. It needs Python 3.9 or later and nothing else.

## The loop

1. Read one animal in `animals/` that is closest to the request: `red_panda.py` sits, `raccoon.py` stands on two legs, `capybara.py` walks on four, `lava_shark.py` swims, `frost_dragon.py` has wings, `mushroom_snail.py` has no legs.
2. Write the new one in the person's project, not in this folder. Same shape: `from chunkimals import Creature`, a `build()` that returns it.
3. Run `python3 <this folder>/chunkimals.py make <file>.py --out <folder>`. It refuses to write a creature with floating blocks, feet under the ground, colors that flicker or joints that swing loose, and says which block. Fix those first.
4. **Open the picture and look at it.** It has four views. The checks cannot see ugly. Go through the list below, fix, run again. Two or three rounds is normal; do not hand over the first one.
5. Give the person the files, show the picture, and say what you would change next.

`--height 2` sets how tall it is in the game's units. `--plain` drops the printed squares for far fewer triangles.

## What makes one good

- **One idea you can say in a sentence.** A capybara that never drops its orange. A snail that lives in a mushroom. A plain animal is forgettable.
- **Readable as a black shape.** Push the part people know it by: huge tail, tall ears, wide gills.
- **Big head, big eyes, low on the face.** Eyes about a third of the face's height, far apart, nothing in front of them. A tall snout is the usual thing that covers them: check the first view.
- **Real build.** A shark is long, a koala is round, a chameleon is thin and tall. Do not reuse one body.
- **Three or four main colors,** one dark, one pale for belly and face, one loud. Dark tops and pale undersides make it look round.
- **Big shapes, then a few small ones.** 30 to 75 blocks. Step big shapes down (wide, then narrower on top) so they do not look like crates.
- **Look at the back.** A flat back wants a tail, a stripe, spikes or a bag.

## Writing it

1 unit is about one chunky block; most creatures are 4 to 7 tall. `x` is the animal's left, `y` is up with the ground at 0, `z` is forward, so the face is on the +z side.

```python
from chunkimals import Creature

def build():
    c = Creature("Moss Frog", {"skin": "#6fcf4f", "belly": "#e6f7b0", "dark": "#17221a", "white": "#ffffff", "pink": "#ff8fa3"})
    c.box((2.6, 1.6, 2.4), (0, 1.1, 0), "skin")                   # size, center, color
    c.box((2.0, .6, 2.2), (0, .5, .2), "belly")
    c.joint("leg_l", (1.2, .8, -.4), both=True)                   # a point to turn around, and its twin leg_r
    c.box((.9, .7, 1.6), (1.5, .35, -.2), "skin", joint="leg_l", both=True)
    c.joint("head", (0, 1.7, .5))
    c.box((2.8, 1.1, 1.8), (0, 2.2, .7), "skin", joint="head")
    c.eyes((.85, 2.75, 1.62), .8, joint="head", glint="pink")
    return c
```

- `c.box(size, at, color, turn=(0,0,0), joint=None, both=False, glow=False, smooth=False)`. `turn` is degrees around x (positive tips the front down), y (positive turns to the animal's left) and z (positive lifts the left side). `both=True` adds the mirrored block, and puts it on the `_r` joint if you gave an `_l` one. `glow` is for lava, crystals and lamps. `smooth` leaves off the printed squares: use it for noses, mouths, claws and leaves.
- `c.chain(start, steps, joint=...)` lays blocks end to end for tails, necks, horns and tentacles. It starts out pointing back. Each step is `(length, width, height, color, up, side)`, the last two in degrees of bend. A tail that should rise needs positive `up`.
- `c.eyes(at, size, joint=..., mood="cute"|"angry"|"sleepy", glint=color)`. `at` is the left eye, .05 to .15 in front of the face. The palette needs `dark` and `white`.
- `c.joint(name, pivot, parent=None, both=False)`. Put the pivot where the part meets the body, inside the part. Ears, jaws and eye stalks take `parent="head"`; a second tail piece takes `parent="tail"`.
- `c.bob = .35` for anything that flies, swims or floats.

Idle and walk loops come from the joint names: `leg_fl leg_fr leg_bl leg_br` (four legs, front and back, left and right), `leg_l leg_r`, `arm_l arm_r`, `wing_l wing_r`, `fin_l fin_r`, `ear_l ear_r`, `tail`, `head`, `jaw`. A number on the end (`tail2`, `ear_l3`) follows the first one a beat later. Any other name stays still until you say how it swings: `c.move("tongue", "y", walk=14, idle=8, phase=.2)`.

## When it complains

- `floating`: move it so it sinks into its neighbor by .05 or more. Turned blocks reach less far than they look.
- `flicker`: two colors share a flat side. Nudge one by .03 to .05, or make it a little bigger.
- `joint ... swing loose`: the pivot is not at the part. Move the pivot, not the part.

## Using the files

- **Roblox:** drag the `.rbxmx` into Studio. It is a Model of real Parts with Motor6D joints named as above, anchored at an invisible `Root`. It carries no script and no animation: a game swings the joints with its own code.
- **Everything else:** import the `.glb`. It has `idle` and `walk` clips, one material and one small texture. It faces +z.

A creature file is ordinary Python and runs when you build it. Read one from a stranger before running it.
