#!/usr/bin/env python3
"""Chunkimals: blocky, animated game creatures from a short Python file.

    python3 chunkimals.py make animals/capybara.py --out out

writes out/capybara.glb (Unity, Godot, Unreal, Blender, three.js), out/capybara.rbxmx (Roblox) and
out/capybara.png (four views to look at). Python 3.9 or later, nothing to install.

Space: 1 unit is about one chunky block. x is the animal's left, y is up from the ground, z is forward.
"""
import argparse, importlib.util, json, math, struct, sys, zlib
from pathlib import Path
from xml.sax.saxutils import escape

__version__ = "0.1.0"
CELL = 0.75         # size of one printed square on a block
TILE = 16           # pixels per color in the texture

# ---------------------------------------------------------------- small math

def rot(r):
    """Matrix for degrees (x, y, z): roll first, then pitch, then yaw."""
    (a, b, c) = (math.radians(v) for v in r)
    sx, cx, sy, cy, sz, cz = math.sin(a), math.cos(a), math.sin(b), math.cos(b), math.sin(c), math.cos(c)
    return ((cy*cz + sy*sx*sz, -cy*sz + sy*sx*cz, sy*cx),
            (cx*sz, cx*cz, -sx),
            (-sy*cz + cy*sx*sz, sy*sz + cy*sx*cz, cy*cx))

def mul(m, v): return tuple(m[i][0]*v[0] + m[i][1]*v[1] + m[i][2]*v[2] for i in range(3))
def matmul(a, b): return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def scale(a, k): return tuple(x*k for x in a)

def quat(r):
    m = rot(r)
    w = math.sqrt(max(0, 1 + m[0][0] + m[1][1] + m[2][2])) / 2
    if w < 1e-4: raise ValueError("a joint may not swing half a turn")
    return ((m[2][1]-m[1][2])/(4*w), (m[0][2]-m[2][0])/(4*w), (m[1][0]-m[0][1])/(4*w), w)

def rgb(c):
    c = c.lstrip("#")
    if len(c) != 6: raise ValueError(f"color {c!r} should look like #f2a03d")
    return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))

# axis of the normal, the two edge axes, which side
FACES = [(0, 1, 2, 1), (0, 2, 1, -1), (1, 2, 0, 1), (1, 0, 2, -1), (2, 0, 1, 1), (2, 1, 0, -1)]

class Block:
    def __init__(self, size, at, color, turn, joint, glow, smooth):
        self.size, self.at, self.color, self.turn = tuple(map(float, size)), tuple(map(float, at)), color, tuple(map(float, turn))
        self.joint, self.glow, self.smooth = joint, glow, smooth
        self.m = rot(self.turn)
        self.axes = tuple(tuple(self.m[i][j] for i in range(3)) for j in range(3))

    def corners(self):
        h = scale(self.size, .5)
        return [add(self.at, mul(self.m, (h[0]*x, h[1]*y, h[2]*z))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]

    def faces(self):
        """(corner, edge a, edge b, normal, length a, length b) for the six sides, counterclockwise from outside."""
        for n, a, b, side in FACES:
            N = scale(self.axes[n], side); ea = scale(self.axes[a], self.size[a]); eb = scale(self.axes[b], self.size[b])
            mid = add(self.at, scale(N, self.size[n]/2))
            yield sub(mid, scale(add(ea, eb), .5)), ea, eb, N, self.size[a], self.size[b]

    def overlaps(self, other, slack):
        """Separating axis test for two turned boxes. slack above 0 lets a small gap count as touching."""
        d = sub(other.at, self.at); axes = list(self.axes) + list(other.axes)
        for a in self.axes:
            for b in other.axes:
                c = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]); n = math.sqrt(dot(c, c))
                if n > 1e-6: axes.append(scale(c, 1/n))
        for ax in axes:
            reach = sum(abs(dot(ax, o.axes[i]))*o.size[i]/2 for o in (self, other) for i in range(3))
            if abs(dot(d, ax)) > reach + slack: return False
        return True

# ---------------------------------------------------------------- the creature

# how joints swing unless c.move() says otherwise: axis, degrees walking, degrees idle, phase in turns
MOVES = [("leg_fl", 0, 26, 0, 0), ("leg_br", 0, 26, 0, 0), ("leg_fr", 0, 26, 0, .5), ("leg_bl", 0, 26, 0, .5),
         ("leg_l", 0, 30, 0, 0), ("leg_r", 0, 30, 0, .5), ("arm_l", 0, 22, 3, .5), ("arm_r", 0, 22, 3, 0),
         ("wing_l", 2, 28, 10, 0), ("wing_r", 2, -28, -10, 0), ("fin_l", 2, 16, 8, 0), ("fin_r", 2, -16, -8, 0),
         ("ear_l", 2, 5, 4, .1), ("ear_r", 2, -5, -4, .1), ("tail", 1, 14, 9, .2), ("head", 0, 4, 3, .3), ("jaw", 0, 5, 4, .1)]

class Creature:
    def __init__(self, name, colors):
        self.name, self.colors = name, {k: rgb(v) for k, v in colors.items()}
        self.blocks, self.joints, self.moves, self.bob = [], {}, {}, 0.06

    @property
    def slug(self): return "".join(ch if ch.isalnum() else "_" for ch in self.name.lower())

    def joint(self, name, pivot, parent=None, both=False):
        """A point that blocks turn around. both=True also makes the _r twin of an _l joint."""
        if parent and parent not in self.joints: raise ValueError(f"joint {name!r}: make its parent {parent!r} first")
        self.joints[name] = (tuple(map(float, pivot)), parent)
        if both:
            other = self._swap(name)
            if other == name: raise ValueError(f"joint {name!r}: both=True needs a name ending in l, like leg_l or leg_fl")
            up = self._swap(parent) if parent else None
            self.joints[other] = ((-pivot[0], pivot[1], pivot[2]), up if up in self.joints else parent)

    def move(self, joint, axis="x", walk=0, idle=0, phase=0):
        self.moves[joint] = ("xyz".index(axis), walk, idle, phase)

    @staticmethod
    def _swap(name):
        if name is None: return None
        for a, b in (("_fl", "_fr"), ("_bl", "_br"), ("_l", "_r")):
            i = name.find(a)
            if i >= 0 and (i + len(a) == len(name) or not name[i + len(a)].isalpha()): return name[:i] + b + name[i+len(a):]
        return name

    def box(self, size, at, color, turn=(0, 0, 0), joint=None, both=False, glow=False, smooth=False):
        """One block. size and at are (x, y, z), at is its center, turn is degrees.
        both=True adds the mirrored block on the other side. smooth leaves off the printed squares."""
        if color not in self.colors: raise ValueError(f"{self.name}: no color named {color!r}")
        if joint and joint not in self.joints: raise ValueError(f"{self.name}: no joint named {joint!r}")
        if min(size) <= 0: raise ValueError(f"{self.name}: block sizes must be above 0, got {size}")
        self.blocks.append(Block(size, at, color, turn, joint, glow, smooth or glow))
        if both:
            other = self._swap(joint)
            self.blocks.append(Block(size, (-at[0], at[1], at[2]), color, (turn[0], -turn[1], -turn[2]),
                                     other if other in self.joints else joint, glow, smooth or glow))

    def chain(self, start, steps, joint=None, both=False, glow=False, smooth=False):
        """Blocks end to end, for tails, necks, horns and tentacles. Each step is
        (length, width, height, color, up, side): degrees to bend before that block. Starts out facing back (-z)."""
        up, side, p = 0.0, 0.0, tuple(map(float, start))
        for length, w, h, color, du, ds in steps:
            up += du; side += ds
            a, b = math.radians(up), math.radians(side)
            d = (math.sin(b)*math.cos(a), math.sin(a), -math.cos(b)*math.cos(a))
            self.box((w, h, length), add(p, scale(d, length/2)), color, (up, -side, 0), joint, both, glow, smooth)
            p = add(p, scale(d, length*.82))
        return p

    def eyes(self, at, size=.62, joint=None, mood="cute", white="white", dark="dark", glint=None, turn=(0, 0, 0)):
        """Two flat eyes on the front of the face. at is the left eye's center, just past the face. mood: cute, angry, sleepy."""
        x, y, z = at; w = size*.8; tilt = turn
        put = lambda s, dx, dy, dz, col, t=(0, 0, 0), g=False: self.box(s, add(at, mul(rot(tilt), (dx, dy, dz))), col, add(tilt, t), joint, True, g, True)
        put((w, size, .12), 0, 0, 0, dark)
        put((w*.42, size*.36, .12), -w*.2, size*.22, .04, white)
        if glint: put((w*.5, size*.24, .12), w*.12, -size*.28, .04, glint)
        if mood == "angry": put((w*1.35, size*.3, .2), 0, size*.5, .05, dark, (0, 0, 20))
        if mood == "sleepy": put((w*1.2, size*.45, .2), 0, size*.32, .05, dark)

    # ---- checks: what an AI (or a person) gets wrong most

    def check(self):
        """A list of plain problems. Empty means it is sound."""
        bad, n = [], len(self.blocks)
        if not n: return ["there are no blocks"]
        label = lambda i: f"block {i} ({self.blocks[i].color}, at {tuple(round(v, 2) for v in self.blocks[i].at)})"
        near = [[] for _ in range(n)]
        for i in range(n):
            for j in range(i):
                if self.blocks[i].overlaps(self.blocks[j], .015): near[i].append(j); near[j].append(i)
        seen, groups = set(), []
        for i in range(n):
            if i in seen: continue
            todo, group = [i], []; seen.add(i)
            while todo:
                k = todo.pop(); group.append(k)
                for j in near[k]:
                    if j not in seen: seen.add(j); todo.append(j)
            groups.append(group)
        main = max(groups, key=len)
        for g in groups:
            if g is not main: bad.append(f"floating: {label(g[0])}" + (f" and {len(g)-1} more" if len(g) > 1 else "") + " touch nothing on the body")
        low = min((c[1], i) for i, b in enumerate(self.blocks) for c in b.corners())
        if low[0] < -.05: bad.append(f"under the ground by {-low[0]:.2f}: {label(low[1])}")
        elif low[0] > .05 and self.bob < .2: bad.append(f"hovering: the lowest block is {low[0]:.2f} above the ground (fine for a flyer: set c.bob to 0.2 or more)")
        for i in range(n):
            for j in near[i]:
                if j < i and self._fights(self.blocks[i], self.blocks[j]): bad.append(f"flicker: {label(i)} and {label(j)} have sides on the same plane, so their colors will shimmer. Move one by 0.03")
        for name, (pivot, _) in self.joints.items():
            mine = [b for b in self.blocks if b.joint == name]
            if not mine and not any(p == name for _, p in self.joints.values()): bad.append(f"joint {name!r} moves nothing"); continue
            if mine and not any(self._inside(b, pivot, .35) for b in mine): bad.append(f"joint {name!r}: its pivot is away from its own blocks, so it will swing loose")
        return bad

    @staticmethod
    def _inside(b, p, slack): return all(abs(dot(sub(p, b.at), b.axes[i])) <= b.size[i]/2 + slack for i in range(3))

    @staticmethod
    def _fights(a, b):
        if a.color == b.color and a.smooth == b.smooth: return False
        for ca, ea, eb, na, la, lb in a.faces():
            for cb, fa, fb, nb, ma, mb in b.faces():
                if dot(na, nb) < .9999 or abs(dot(sub(cb, ca), na)) > .004: continue
                ua, ub = scale(ea, 1/la), scale(eb, 1/lb)
                pts = [sub(add(cb, add(scale(fa, s), scale(fb, t))), ca) for s in (0, 1) for t in (0, 1)]
                over = 1
                for u, l in ((ua, la), (ub, lb)):
                    v = [dot(p, u) for p in pts]; over *= max(0, min(l, max(v)) - max(0, min(v)))
                if over > .02: return True
        return False

    def motion(self, joint):
        if joint in self.moves: return self.moves[joint]
        for key, *m in MOVES:
            if joint == key or joint.startswith(key) and not joint[len(key)].isalpha():
                m[3] += .12*sum(int(ch) for ch in joint if ch.isdigit()); return tuple(m)
        return (0, 0, 0, 0)

    def pose(self, clip, t):
        """Degrees for each joint and the lift of the whole body, t from 0 to 1 through the loop."""
        out = {}
        for j in self.joints:
            axis, walk, idle, phase = self.motion(j)
            r = [0, 0, 0]; r[axis] = (walk if clip == "walk" else idle)*math.sin(2*math.pi*(t + phase)); out[j] = tuple(r)
        lift = self.bob*abs(math.sin(2*math.pi*t)) if clip == "walk" else (self.bob*(.5 - .5*math.cos(2*math.pi*t)) if self.bob >= .2 else 0)
        return out, lift

    def posed(self, clip, t):
        """The blocks as they stand at one moment of a clip."""
        turns, lift = self.pose(clip, t); world = {}
        def place(j):
            if j not in world:
                pivot, parent = self.joints[j]; m, o = place(parent) if parent else (rot((0, 0, 0)), (0, lift, 0))
                m2 = matmul(m, rot(turns[j])); world[j] = (m2, sub(add(mul(m, pivot), o), mul(m2, pivot)))
            return world[j]
        out = []
        for b in self.blocks:
            m, o = place(b.joint) if b.joint else (rot((0, 0, 0)), (0, lift, 0))
            c = Block(b.size, add(mul(m, b.at), o), b.color, (0, 0, 0), b.joint, b.glow, b.smooth)
            c.m = matmul(m, b.m); c.axes = tuple(tuple(c.m[i][j] for i in range(3)) for j in range(3)); out.append(c)
        return out

# ---------------------------------------------------------------- the printed square

def tint(c, k): return tuple(max(0, min(255, round(v*k))) for v in c)

def print_shade(u, v):
    """Light and dark edges of one printed square, u and v from 0 to 1."""
    e = min(u, v, 1-u, 1-v)
    if e < .05: return .9
    if e < .12: return 1.1 if (e == v or e == u) else .86
    return 1.0

def png(w, h, rows):
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + \
        chunk(b"IDAT", zlib.compress(b"".join(b"\0" + bytes(r) for r in rows), 9)) + chunk(b"IEND", b"")

# ---------------------------------------------------------------- GLB for every engine

def write_glb(c, path, height=None, plain=False):
    names = list(c.colors); n = len(names); W, H = TILE*n, TILE*2
    glows = {b.color for b in c.blocks if b.glow}
    color, glow = [], []
    for y in range(H):
        row, grow = [], []
        for name in names:
            for x in range(TILE):
                k = print_shade((x+.5)/TILE, (y+.5)/TILE) if y < TILE and not plain else 1
                row += tint(c.colors[name], k); grow += c.colors[name] if name in glows and y >= TILE else (0, 0, 0)
        color.append(row); glow.append(grow)
    corners = [p for b in c.blocks for p in b.corners()]
    size = height/(max(p[1] for p in corners) - min(0, min(p[1] for p in corners))) if height else 1
    blob, views, access = bytearray(), [], []
    def put(data, target=None):
        while len(blob) % 4: blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), **({"target": target} if target else {})}); blob.extend(data); return len(views)-1
    def acc(vals, kind, comp=5126, target=None, bounds=False):
        w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[kind]; flat = [x for v in vals for x in (v if w > 1 else (v,))]
        a = {"bufferView": put(struct.pack(f"<{len(flat)}{'f' if comp == 5126 else 'I'}", *flat), target), "componentType": comp, "count": len(vals), "type": kind}
        if bounds:
            f32 = lambda x: struct.unpack("<f", struct.pack("<f", x))[0]
            a["min"] = [f32(min(v[i] if w > 1 else v for v in vals)) for i in range(w)]; a["max"] = [f32(max(v[i] if w > 1 else v for v in vals)) for i in range(w)]
        access.append(a); return len(access)-1
    order = [None] + list(c.joints); index = {j: i + 1 for i, j in enumerate(order)}; meshes, nodes, tris = [], [{"name": c.name, "children": [1]}], 0
    for j in order:
        pivot, parent = c.joints[j] if j else ((0, 0, 0), None); base = c.joints[parent][0] if parent else (0, 0, 0)
        node = {"name": j or "body", "translation": list(scale(sub(pivot, base), size))}
        pos, nor, uv, idx = [], [], [], []
        for b in (b for b in c.blocks if b.joint == j):
            for p, ea, eb, N, la, lb in b.faces():
                na, nb = (1, 1) if b.smooth or plain else (max(1, round(la/CELL)), max(1, round(lb/CELL)))
                k = names.index(b.color); pad = .5
                u0, u1 = (k*TILE + pad)/W, ((k+1)*TILE - pad)/W; v0, v1 = ((TILE if b.smooth else 0) + pad)/H, ((TILE*2 if b.smooth else TILE) - pad)/H
                for s in range(na):
                    for t in range(nb):
                        o = len(pos)
                        for (ds, dt) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                            q = add(p, add(scale(ea, (s+ds)/na), scale(eb, (t+dt)/nb)))
                            pos.append(scale(sub(q, pivot), size)); nor.append(N); uv.append((u1 if ds else u0, v0 if dt else v1))
                        idx += [o, o+1, o+2, o, o+2, o+3]
        if pos:
            node["mesh"] = len(meshes); tris += len(idx)//3
            meshes.append({"name": j or "body", "primitives": [{"attributes": {"POSITION": acc(pos, "VEC3", target=34962, bounds=True), "NORMAL": acc(nor, "VEC3", target=34962),
                           "TEXCOORD_0": acc(uv, "VEC2", target=34962)}, "indices": acc(idx, "SCALAR", 5125, 34963), "material": 0}]})
        kids = [index[k] for k in c.joints if (c.joints[k][1] or None) == j]
        if kids: node["children"] = kids
        nodes.append(node)
    anims = []
    for clip, secs in (("idle", 2.4), ("walk", .9)):
        steps = 16; times = acc([secs*i/steps for i in range(steps+1)], "SCALAR", bounds=True); sam, cha = [], []
        poses = [c.pose(clip, i/steps) for i in range(steps+1)]
        for j in c.joints:
            if any(abs(v) > 1e-3 for p, _ in poses for v in p[j]):
                cha.append({"sampler": len(sam), "target": {"node": index[j], "path": "rotation"}}); sam.append({"input": times, "output": acc([quat(p[j]) for p, _ in poses], "VEC4")})
        if any(l for _, l in poses):
            cha.append({"sampler": len(sam), "target": {"node": 1, "path": "translation"}}); sam.append({"input": times, "output": acc([(0, l*size, 0) for _, l in poses], "VEC3")})
        if cha: anims.append({"name": clip, "channels": cha, "samplers": sam})
    images = [{"bufferView": put(png(W, H, color)), "mimeType": "image/png", "name": "color"}]
    mat = {"name": c.slug, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": .75}}
    if glows:
        images.append({"bufferView": put(png(W, H, glow)), "mimeType": "image/png", "name": "glow"}); mat.update(emissiveTexture={"index": 1}, emissiveFactor=[1, 1, 1])
    while len(blob) % 4: blob.append(0)
    doc = {"asset": {"version": "2.0", "generator": f"Chunkimals {__version__}"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": nodes, "meshes": meshes, "materials": [mat],
           "textures": [{"source": i, "sampler": 0} for i in range(len(images))], "samplers": [{"magFilter": 9729, "minFilter": 9729, "wrapS": 33071, "wrapT": 33071}],
           "images": images, "accessors": access, "bufferViews": views, "buffers": [{"byteLength": len(blob)}], **({"animations": anims} if anims else {})}
    js = json.dumps(doc, separators=(",", ":")).encode(); js += b" "*(-len(js) % 4)
    Path(path).write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))
    return tris

# ---------------------------------------------------------------- Roblox

def write_rbxmx(c, path, height=None):
    """A Model of real Parts on Motor6D joints. Roblox faces -z, so everything is turned half way round."""
    top = max(p[1] for b in c.blocks for p in b.corners()); k = height/top if height else 1
    turn = rot((0, 180, 0)); out = []; ids = iter(range(1, 10**6))
    f = lambda v: f"{v:.5g}"
    def cf(name, p, m=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        return f'<CoordinateFrame name="{name}">' + "".join(f"<{t}>{f(v)}</{t}>" for t, v in zip("XYZ", p)) + "".join(f"<R{i}{j}>{f(m[i][j])}</R{i}{j}>" for i in range(3) for j in range(3)) + "</CoordinateFrame>"
    def part(ref, name, p, m, size, col, mat, extra="", inner=""):
        r, g, b = col
        return (f'<Item class="Part" referent="{ref}"><Properties><string name="Name">{escape(name)}</string>{cf("CFrame", p, m)}'
                f'<Vector3 name="size"><X>{f(size[0])}</X><Y>{f(size[1])}</Y><Z>{f(size[2])}</Z></Vector3><Color3uint8 name="Color3uint8">{(255<<24)|(r<<16)|(g<<8)|b}</Color3uint8>'
                f'<token name="Material">{mat}</token><token name="TopSurface">0</token><token name="BottomSurface">0</token><bool name="Massless">true</bool>'
                f'<bool name="CanCollide">false</bool>{extra}</Properties>{inner}</Item>')
    def link(kind, name, a, b, c0="", c1=""):
        return (f'<Item class="{kind}" referent="R{next(ids)}"><Properties><string name="Name">{escape(name)}</string><Ref name="Part0">{a}</Ref><Ref name="Part1">{b}</Ref>{c0}{c1}</Properties></Item>')
    joints = []; hub = {None: "ROOT"}
    where = lambda j: scale(mul(turn, c.joints[j][0]), k) if j else (0, 0, 0)
    for i, j in enumerate(c.joints): hub[j] = f"JOINT{i}"
    for j, (_, parent) in c.joints.items():
        joints.append(link("Motor6D", j, hub[parent], hub[j], cf("C0", sub(where(j), where(parent))), cf("C1", (0, 0, 0))))
        out.append(part(hub[j], j, where(j), rot((0, 0, 0)), (.2, .2, .2), (255, 255, 255), 272, '<float name="Transparency">1</float>'))
    for b in c.blocks:
        ref = f"R{next(ids)}"; p = scale(mul(turn, b.at), k); m = matmul(turn, b.m); h = where(b.joint)
        weld = link("Weld", "Weld", hub[b.joint], ref, cf("C0", sub(p, h), m), cf("C1", (0, 0, 0)))
        out.append(part(ref, b.color, p, m, [max(.05, s*k) for s in b.size], c.colors[b.color], 288 if b.glow else 272, "", weld))
    root = part("ROOT", "Root", (0, 0, 0), rot((0, 0, 0)), (.2, .2, .2), (255, 255, 255), 272, '<float name="Transparency">1</float><bool name="Anchored">true</bool>', "".join(joints))
    Path(path).write_text(f'<roblox version="4"><Item class="Model" referent="MODEL"><Properties><string name="Name">{escape(c.name)}</string><Ref name="PrimaryPart">ROOT</Ref></Properties>{root}{"".join(out)}</Item></roblox>\n')

# ---------------------------------------------------------------- pictures

VIEWS = {"front": (12, 32), "side": (8, 90), "back": (16, 212), "face": (4, 0)}

def draw(blocks, colors, size=420, view="front", back=("#5b8fd6", "#3f6db5"), ss=2, box=None):
    """A picture of the blocks as rows of RGB, seen without perspective."""
    pitch, yaw = VIEWS[view] if isinstance(view, str) else view
    cam = matmul(rot((pitch, 0, 0)), rot((0, -yaw, 0))); S = size*ss
    pts = [mul(cam, p) for b in (box or blocks) for p in b.corners()]
    x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    z = S*.86/max(x1-x0, y1-y0); ox, oy = S/2 - z*(x0+x1)/2, S/2 + z*(y0+y1)/2
    a, b2 = rgb(back[0]), rgb(back[1]); img = []
    for y in range(S):
        t = y/S; c = bytes(round(a[i]*(1-t) + b2[i]*t) for i in range(3)); img.append(bytearray(c*S))
    ground = [q for b in (box or blocks) for q in b.corners()]
    gx = (min(q[0] for q in ground) + max(q[0] for q in ground))/2; gz = (min(q[2] for q in ground) + max(q[2] for q in ground))/2
    rx, rz = (max(q[0] for q in ground)-gx)*.95, (max(q[2] for q in ground)-gz)*.95
    if pitch > 2:
        m = mul(cam, (gx, 0, gz)); ux, uz = mul(cam, (rx, 0, 0)), mul(cam, (0, 0, rz)); A, B, C, D = ux[0]*z, uz[0]*z, -ux[1]*z, -uz[1]*z; det = A*D - B*C
        cx, cy = m[0]*z+ox, oy-m[1]*z; hx, hy = abs(A)+abs(B), abs(C)+abs(D)
        if abs(det) > 1e-6:
            for y in range(max(0, int(cy-hy)), min(S, int(cy+hy)+1)):
                row = img[y]
                for x in range(max(0, int(cx-hx)), min(S, int(cx+hx)+1)):
                    s, t = (D*(x-cx) - B*(y-cy))/det, (A*(y-cy) - C*(x-cx))/det; r = s*s + t*t
                    if r < 1:
                        k = 1 - .42*min(1, (1-r)*1.6)
                        for i in range(3): row[x*3+i] = int(row[x*3+i]*k)
    depth = [[-1e9]*S for _ in range(S)]; light = (.34, .76, .55)
    for b in blocks:
        base = colors[b.color]
        for p, ea, eb, N, la, lb in b.faces():
            n = mul(cam, N)
            if n[2] <= 1e-4: continue
            lit = max(0, dot(n, light)); k = .94 + .2*lit if b.glow else .76 + .36*lit + .05*n[1]
            q, u, v = mul(cam, p), mul(cam, ea), mul(cam, eb)
            X, Y, A, C, B, D = q[0]*z+ox, oy-q[1]*z, u[0]*z, -u[1]*z, v[0]*z, -v[1]*z; det = A*D - B*C
            if abs(det) < 1e-6: continue
            na, nb = max(1, round(la/CELL)), max(1, round(lb/CELL)); flat = bytes(tint(base, k)); shades = {}
            xs, ys = (X, X+A, X+B, X+A+B), (Y, Y+C, Y+D, Y+C+D); xa, xb = max(0, int(min(xs))), min(S-1, int(max(xs))+1)
            for y in range(max(0, int(min(ys))), min(S-1, int(max(ys))+1)+1):
                row, dep = img[y], depth[y]; dy = y + .5 - Y
                for x in range(xa, xb+1):
                    dx = x + .5 - X; s = (D*dx - B*dy)/det
                    if s < 0 or s > 1: continue
                    t = (A*dy - C*dx)/det
                    if t < 0 or t > 1: continue
                    d = q[2] + s*u[2] + t*v[2]
                    if d <= dep[x]: continue
                    dep[x] = d
                    if b.smooth: col = flat
                    else:
                        g = print_shade(s*na % 1, 1 - (t*nb % 1)); col = shades.get(g)
                        if col is None: col = shades[g] = bytes(tint(base, k*g))
                    row[x*3:x*3+3] = col
    if ss == 1: return img
    out = []
    for y in range(0, S, ss):
        row = bytearray(size*3); rows = img[y:y+ss]
        for x in range(size):
            for i in range(3): row[x*3+i] = sum(r[(x*ss+dx)*3+i] for r in rows for dx in range(ss))//(ss*ss)
        out.append(row)
    return out

def write_picture(c, path, size=420, views=("front", "side", "back", "face")):
    pics = [draw(c.blocks, c.colors, size, v) for v in views]
    if len(pics) == 4: rows = [a + b for a, b in zip(pics[0], pics[1])] + [a + b for a, b in zip(pics[2], pics[3])]
    else: rows = [sum((p[y] for p in pics), bytearray()) for y in range(size)]
    Path(path).write_bytes(png(len(rows[0])//3, len(rows), rows))

# ---------------------------------------------------------------- command line

def load(path):
    """Runs a creature file and returns what its build() makes. It is ordinary Python: only run files you trust."""
    spec = importlib.util.spec_from_file_location(Path(path).stem, path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    if not hasattr(mod, "build"): raise SystemExit(f"{path} needs a build() that returns a Creature")
    return mod.build()

def main(argv=None):
    ap = argparse.ArgumentParser(prog="chunkimals", description="Blocky, animated game creatures from a short Python file.")
    ap.add_argument("--version", action="version", version=__version__); sub_ = ap.add_subparsers(dest="cmd", required=True)
    m = sub_.add_parser("make", help="check creatures and write their files"); m.add_argument("files", nargs="+"); m.add_argument("--out", default="out")
    m.add_argument("--height", type=float, help="how tall it should be in your game's units"); m.add_argument("--plain", action="store_true", help="no printed squares, far fewer triangles")
    m.add_argument("--force", action="store_true", help="write the files even if a check fails")
    k = sub_.add_parser("check", help="only look for problems"); k.add_argument("files", nargs="+")
    a = ap.parse_args(argv); failed = 0
    for file in a.files:
        c = load(file); bad = c.check()
        for b in bad: print(f"  problem: {b}")
        if bad: failed += 1
        if a.cmd == "check" or bad and not a.force: print(f"{c.name}: {len(c.blocks)} blocks, {len(bad)} problem{'s'*(len(bad) != 1)}" + ("" if a.cmd == "check" else ", nothing written")); continue
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True); base = out/c.slug
        tris = write_glb(c, f"{base}.glb", a.height, a.plain); write_rbxmx(c, f"{base}.rbxmx", a.height); write_picture(c, f"{base}.png")
        print(f"{c.name}: {len(c.blocks)} blocks, {tris} triangles -> {base}.glb, .rbxmx, .png")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.modules["chunkimals"] = sys.modules["__main__"]
    sys.exit(main())
