import json, struct, sys, tempfile, unittest, zlib
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "skills" / "chunkimals"
sys.path.insert(0, str(HERE))
import chunkimals as ck

ANIMALS = sorted((HERE / "animals").glob("*.py"))


def cube(**colors):
    return ck.Creature("Cube", {"a": "#ff0000", "b": "#00ff00", **colors})


def read_glb(path):
    raw = Path(path).read_bytes(); magic, version, total = struct.unpack_from("<III", raw)
    assert (magic, version, total) == (0x46546C67, 2, len(raw))
    n, kind = struct.unpack_from("<II", raw, 12); assert kind == 0x4E4F534A
    doc = json.loads(raw[20:20+n]); m, kind = struct.unpack_from("<II", raw, 20+n); assert kind == 0x004E4942
    return doc, raw[28+n:28+n+m]


def values(doc, blob, i):
    a = doc["accessors"][i]; v = doc["bufferViews"][a["bufferView"]]; w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    flat = struct.unpack_from(f"<{a['count']*w}{'f' if a['componentType'] == 5126 else 'I'}", blob, v["byteOffset"])
    return [flat[k:k+w] for k in range(0, len(flat), w)]


class Checks(unittest.TestCase):
    def problems(self, c, word): return [b for b in c.check() if b.startswith(word)]

    def test_floating_block_is_found(self):
        c = cube(); c.box((1, 1, 1), (0, .5, 0), "a"); c.box((1, 1, 1), (0, 1.5, 0), "a"); self.assertEqual(c.check(), [])
        c.box((1, 1, 1), (4, .5, 0), "a"); self.assertEqual(len(self.problems(c, "floating")), 1)

    def test_corner_gap_between_turned_blocks_is_found(self):
        c = cube(); c.box((1, 1, 1), (0, .5, 0), "a"); c.box((1, 1, 1), (1.3, .75, 1.3), "a", (0, 45, 0)); self.assertTrue(self.problems(c, "floating"))

    def test_same_plane_colors_are_found(self):
        c = cube(); c.box((2, 1, 2), (0, .5, 0), "a"); c.box((1, 1, 1), (0, .5, .5), "b"); self.assertTrue(self.problems(c, "flicker"))
        c = cube(); c.box((2, 1, 2), (0, .5, 0), "a"); c.box((1, .9, 1), (0, .6, .55), "b"); self.assertFalse(self.problems(c, "flicker"))

    def test_ground(self):
        c = cube(); c.box((1, 1, 1), (0, .2, 0), "a"); self.assertTrue(self.problems(c, "under the ground"))
        c = cube(); c.box((1, 1, 1), (0, 3, 0), "a"); self.assertTrue(self.problems(c, "hovering")); c.bob = .3; self.assertFalse(self.problems(c, "hovering"))

    def test_loose_joint_is_found(self):
        c = cube(); c.joint("tail", (0, .5, -5)); c.box((1, 1, 1), (0, .5, 0), "a"); c.box((1, 1, 1), (0, .5, -1), "a", joint="tail"); self.assertTrue(self.problems(c, "joint"))

    def test_mistakes_say_what_is_wrong(self):
        c = cube(); self.assertEqual(c.check(), ["there are no blocks"])
        for bad in (lambda: c.box((1, 1, 1), (0, 0, 0), "nope"), lambda: c.box((1, 0, 1), (0, 0, 0), "a"), lambda: c.box((1, 1, 1), (0, 0, 0), "a", joint="nope"),
                    lambda: c.joint("x", (0, 0, 0), parent="nope"), lambda: c.joint("tail", (1, 0, 0), both=True), lambda: ck.rgb("red")):
            self.assertRaises(ValueError, bad)


class Shapes(unittest.TestCase):
    def test_mirror_is_a_true_mirror(self):
        c = cube(); c.joint("leg_fl", (1, 1, 1), both=True); c.box((.5, 1, .7), (1, .8, 1), "a", (20, 30, 40), joint="leg_fl", both=True); a, b = c.blocks
        self.assertEqual((a.joint, b.joint), ("leg_fl", "leg_fr")); key = lambda p: tuple(round(v, 6) + 0 for v in p)
        self.assertEqual({key((-x, y, z)) for x, y, z in a.corners()}, {key(p) for p in b.corners()})

    def test_joint_twins(self):
        for a, b in (("leg_fl", "leg_fr"), ("leg_bl", "leg_br"), ("wing_l2", "wing_r2"), ("ear_l", "ear_r"), ("tail", "tail"), ("frost_lava", "frost_lava")): self.assertEqual(ck.Creature._swap(a), b)

    def test_chain_links_touch(self):
        c = cube(); c.chain((0, 2, 0), [(1, .6, .6, "a", 25, 20)]*8); c.bob = 1; self.assertEqual(self_floats(c), [])

    def test_sides_face_out(self):
        for p, a, b, n, _, _ in ck.Block((1, 2, 3), (0, 0, 0), "a", (10, 20, 30), None, False, False).faces():
            cross = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]); self.assertGreater(ck.dot(cross, n), 0); self.assertGreater(ck.dot(p, n), 0)

    def test_loops_close(self):
        for f in ANIMALS:
            c = ck.load(f)
            for clip in ("idle", "walk"):
                (a, la), (b, lb) = c.pose(clip, 0), c.pose(clip, 1); self.assertAlmostEqual(la, lb, 6)
                for j in a:
                    for x, y in zip(a[j], b[j]): self.assertAlmostEqual(x, y, 6)


def self_floats(c): return [b for b in c.check() if b.startswith("floating")]


class Animals(unittest.TestCase):
    def test_every_animal_is_sound(self):
        self.assertGreaterEqual(len(ANIMALS), 10)
        for f in ANIMALS:
            with self.subTest(f.stem): self.assertEqual(ck.load(f).check(), [])

    def test_nothing_comes_off_while_moving(self):
        for f in ANIMALS:
            c = ck.load(f)
            for clip in ("idle", "walk"):
                for t in (.125, .25, .5, .75):
                    with self.subTest(f"{f.stem} {clip} {t}"):
                        moved = ck.Creature(c.name, {}); moved.blocks = c.posed(clip, t); self.assertEqual(self_floats(moved), [])


class Files(unittest.TestCase):
    def setUp(self): self.dir = tempfile.TemporaryDirectory(); self.out = Path(self.dir.name)
    def tearDown(self): self.dir.cleanup()

    def test_glb(self):
        for f in ANIMALS:
            with self.subTest(f.stem):
                c = ck.load(f); tris = ck.write_glb(c, self.out/"a.glb", height=2); doc, blob = read_glb(self.out/"a.glb"); total = 0
                self.assertEqual(doc["buffers"][0]["byteLength"], len(blob)); self.assertEqual([a["name"] for a in doc["animations"]], ["idle", "walk"])
                for m in doc["meshes"]:
                    p = m["primitives"][0]; idx = values(doc, blob, p["indices"]); pos = values(doc, blob, p["attributes"]["POSITION"]); total += len(idx)//3
                    self.assertLess(max(i[0] for i in idx), len(pos)); a = doc["accessors"][p["attributes"]["POSITION"]]
                    self.assertEqual([min(v[k] for v in pos) for k in range(3)], a["min"])
                self.assertEqual(total, tris)
                for a in doc["animations"]:
                    for s, ch in zip(a["samplers"], a["channels"]):
                        out = values(doc, blob, s["output"]); self.assertEqual(len(out), len(values(doc, blob, s["input"])))
                        if ch["target"]["path"] == "rotation":
                            for q in out: self.assertAlmostEqual(sum(v*v for v in q), 1, 5)
                def world(i, at=(0, 0, 0)):
                    n = doc["nodes"][i]; at = ck.add(at, n.get("translation", (0, 0, 0)))
                    if "mesh" in n: yield from (ck.add(at, v) for v in values(doc, blob, doc["meshes"][n["mesh"]]["primitives"][0]["attributes"]["POSITION"]))
                    for k in n.get("children", []): yield from world(k, at)
                ys = [p[1] for p in world(0)]; self.assertAlmostEqual(max(ys) - min(0, min(ys)), 2, 3)

    def test_plain_is_lighter(self):
        c = ck.load(HERE/"animals"/"capybara.py"); self.assertEqual(ck.write_glb(c, self.out/"b.glb", plain=True), len(c.blocks)*12); self.assertGreater(ck.write_glb(c, self.out/"c.glb"), len(c.blocks)*12)

    def test_roblox_file(self):
        for f in ANIMALS:
            with self.subTest(f.stem):
                c = ck.load(f); ck.write_rbxmx(c, self.out/"a.rbxmx", height=5); root = ET.parse(self.out/"a.rbxmx").getroot(); items = list(root.iter("Item"))
                refs = [i.get("referent") for i in items]; self.assertEqual(len(refs), len(set(refs)))
                for r in root.iter("Ref"): self.assertIn(r.text, refs)
                kinds = [i.get("class") for i in items]; self.assertEqual(kinds.count("Motor6D"), len(c.joints)); self.assertEqual(kinds.count("Weld"), len(c.blocks)); self.assertEqual(kinds.count("Part"), len(c.blocks) + len(c.joints) + 1)
                frames = {i.get("referent"): cframe(i.find("Properties"), "CFrame") for i in items if i.get("class") == "Part"}
                for i in items:
                    if i.get("class") in ("Weld", "Motor6D"):
                        p = i.find("Properties"); a, b = (p.find(f"Ref[@name='{n}']").text for n in ("Part0", "Part1")); (ma, oa), (mb, ob), (mc, oc) = frames[a], frames[b], cframe(p, "C0")
                        for x, y in zip(ck.add(oa, ck.mul(ma, oc)), ob): self.assertAlmostEqual(x, y, 2)
                        for r1, r2 in zip(ck.matmul(ma, mc), mb):
                            for x, y in zip(r1, r2): self.assertAlmostEqual(x, y, 3)

    def test_picture(self):
        c = ck.load(HERE/"animals"/"capybara.py"); ck.write_picture(c, self.out/"a.png", size=64); raw = (self.out/"a.png").read_bytes()
        self.assertEqual(raw[:8], b"\x89PNG\r\n\x1a\n"); self.assertEqual(struct.unpack(">II", raw[16:24]), (128, 128)); n = struct.unpack(">I", raw[33:37])[0]; self.assertEqual(len(zlib.decompress(raw[41:41+n])), 128*(128*3+1))

    def test_command_refuses_a_broken_animal(self):
        (self.out/"bad.py").write_text("from chunkimals import Creature\ndef build():\n    c = Creature('Bad', {'a': '#ffffff'}); c.box((1,1,1),(0,.5,0),'a'); c.box((1,1,1),(9,.5,0),'a'); return c\n")
        self.assertEqual(ck.main(["make", str(self.out/"bad.py"), "--out", str(self.out/"o")]), 1); self.assertFalse((self.out/"o").exists())


def cframe(props, name):
    e = props.find(f"CoordinateFrame[@name='{name}']"); g = lambda t: float(e.find(t).text)
    return tuple(tuple(g(f"R{i}{j}") for j in range(3)) for i in range(3)), (g("X"), g("Y"), g("Z"))


if __name__ == "__main__":
    unittest.main()
