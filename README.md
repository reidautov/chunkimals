# Chunkimals

**Tell your AI "make me a lava shark" and get a blocky, animated 3D creature for your game.**

![Ten blocky creatures walking](docs/chunkimals.gif)

Chunkimals is a free skill for Claude Code, Codex and other coding agents. The AI writes a short file that stacks blocks, the tool checks its work, and you get a model that already walks.

- **Any engine.** A `.glb` for Unity, Godot, Unreal, Blender and three.js, and a `.rbxmx` for Roblox made of real Parts and joints.
- **Already moves.** Idle and walk loops in the `.glb`.
- **Nothing to install** but Python 3.9 or later. No Blender, no API key, no account.
- **Light.** The ten animals here are 31 to 74 blocks and 800 to 1,540 triangles each, with one small texture.
- **Checks itself.** Floating blocks, feet under the ground, flickering colors and loose joints are caught before a file is written.

## Get it

**Claude Code**

```
/plugin marketplace add reidautov/chunkimals
/plugin install chunkimals@chunkimals
```

**Codex and others:** copy the `skills/chunkimals` folder into your project's `.agents/skills/` folder.

Then ask for what you want: *"Make me a blocky snail that lives in a teapot, for Godot."*

## Take the animals

All ten are free to use in your game, sold or not.

| | | | | |
|---|---|---|---|---|
| ![](docs/animals/capybara.png) | ![](docs/animals/lava_shark.png) | ![](docs/animals/axolotl.png) | ![](docs/animals/frost_dragon.png) | ![](docs/animals/red_panda.png) |
| Capybara | Lava Shark | Axolotl | Frost Dragon | Red Panda |
| ![](docs/animals/mushroom_snail.png) | ![](docs/animals/raccoon.png) | ![](docs/animals/chameleon.png) | ![](docs/animals/koala.png) | ![](docs/animals/hedgehog.png) |
| Mushroom Snail | Raccoon | Chameleon | Koala | Hedgehog |

```sh
git clone https://github.com/reidautov/chunkimals.git
cd chunkimals/skills/chunkimals
python3 chunkimals.py make animals/*.py --out ~/Desktop/creatures
```

Add `--height 2` to set how tall they are in your game, or `--plain` to drop the printed squares for the fewest triangles.

## Write one by hand

```python
from chunkimals import Creature

def build():
    c = Creature("Moss Frog", {"skin": "#6fcf4f", "belly": "#e6f7b0", "dark": "#17221a", "white": "#ffffff", "pink": "#ff8fa3"})
    c.box((2.6, 1.6, 2.4), (0, 1.1, 0), "skin")
    c.box((2.0, .6, 2.2), (0, .5, .2), "belly")
    c.joint("leg_l", (1.2, .8, -.4), both=True)
    c.box((.9, .7, 1.6), (1.5, .35, -.2), "skin", joint="leg_l", both=True)
    c.joint("head", (0, 1.7, .5))
    c.box((2.8, 1.1, 1.8), (0, 2.2, .7), "skin", joint="head")
    c.eyes((.85, 2.75, 1.62), .8, joint="head", glint="pink")
    return c
```

[SKILL.md](skills/chunkimals/SKILL.md) explains every call, and what makes a creature look good.

## Where it stands

This is 0.1.0, the first version. The `.glb` files are tested by opening all ten in Blender. The Roblox files pass a check of every part, weld and joint, but have not been opened in Studio yet. Other engines are untested. If one gives you trouble, open an issue with the engine and its version.

- The Roblox model has joints but no animation. Your game's code swings them.
- Creatures only, in one blocky style. No smooth shapes.
- A creature file is Python and runs when you build it. Read one from a stranger first.

## Help out

Made a good one? Send it as a pull request: one file in `skills/chunkimals/animals/`, your own design, no characters from games or shows. Run `python3 -m unittest discover -s tests` first; it checks every animal in the folder.

## License

MIT, the animals included. See [LICENSE](LICENSE).
