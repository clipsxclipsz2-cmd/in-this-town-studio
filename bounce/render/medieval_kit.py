"""Medieval kit: cobblestones, castle pieces and a catalogue of buildings you can drop anywhere by name.

Used by render/setlib/castle_courtyard.py, medieval_village.py and giant_shoe.py (2026-12-15).

ADDING BUILDINGS (no code needed)
    Every set built with this kit reads a "buildings" list from its own setlib/<set>.json:
        {"kind": "tavern", "x": 30, "y": -20, "yaw": 90}             yaw 0 = front door faces the camera (+y)
        {"kind": "cottage", "x": 10, "y": -40, "face": [0, 0]}       "face": [x, y] turns the door toward a point
        {"kind": "tower", "x": 40, "y": 10, "z": 12, "scale": 0.8}   z lifts it (e.g. onto the giant shoe)
        optional: "seed" (different colours / details), "color" (wall hex), "roof" (roof hex), "label" (sign text)
    One video only: put the same list in a beat's look override, it is added on top of the set's own:
        "look": {"buildings": [{"kind": "chapel", "x": 0, "y": -60}]}
    Free spots for new buildings are listed in each set's json under "plots" (x, y, z, yaw, note).

KINDS (footprint W x D studs at scale 1; front faces local +y):
    cottage 12x10 (thatch, timber frame)    house 12x11 (two storeys, upper floor juts out, tiled roof)
    tavern 18x13 (hanging sign, barrels)    shop 12x10 (striped awning, counter, crates)
    blacksmith 13x11 (open forge, anvil)    chapel 14x22 (stone, steeple, bell, round window)
    tower 10x10 (round stone, cone roof)    windmill 10x10 (sails)        stable 16x10 (open stalls, hay)
    stall 7x4 (market stall)                well 5x5                      bakery 12x10 (bread sign, chimney smoke-dark)
    guardhouse 10x10 (stone, crenellated)   cart 4x8 (hay cart)           haystack 4x4
"""
import math
import random

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, hexcol

# ------------------------------------------------------------------ materials


def cobble_mat(name="cobble", c1="#7f776f", c2="#aaa093", mortar="#4d4842", scale=0.62, rough=0.85):
    """Rounded cobblestones (Voronoi cells, each stone its own shade, dark joints, bumped), world-space."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.3
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale * 1.35, scale)       # slightly long stones
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    v1 = nt.nodes.new("ShaderNodeTexVoronoi")                             # per-stone colour
    v1.voronoi_dimensions = "2D"
    v1.inputs["Randomness"].default_value = 0.85
    nt.links.new(mp.outputs["Vector"], v1.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(v1.outputs["Color"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexcol(c1)
    ramp.color_ramp.elements[1].color = hexcol(c2)
    nt.links.new(sep.outputs[0], ramp.inputs[0])
    v2 = nt.nodes.new("ShaderNodeTexVoronoi")                             # joints
    v2.voronoi_dimensions = "2D"
    v2.feature = "DISTANCE_TO_EDGE"
    v2.inputs["Randomness"].default_value = 0.85
    nt.links.new(mp.outputs["Vector"], v2.inputs["Vector"])
    edge = nt.nodes.new("ShaderNodeValToRGB")
    edge.color_ramp.elements[0].position = 0.03
    edge.color_ramp.elements[0].color = (0, 0, 0, 1)
    edge.color_ramp.elements[1].position = 0.12
    edge.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(v2.outputs["Distance"], edge.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(edge.outputs[0], mix.inputs[0])
    mix.inputs[6].default_value = hexcol(mortar)
    nt.links.new(ramp.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    bp.inputs["Distance"].default_value = 0.08
    nt.links.new(edge.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def stone_mat(name="castle_stone", c1="#9a958c", c2="#8a857d", mortar="#6c675f", scale=0.36):
    """Big castle blocks (brick texture at block size)."""
    return S._brick_mat(name, c1, c2, mortar, scale)


_M = {}


def mats():
    """One shared material set per scene (rebuilt when the scene is rebuilt)."""
    if _M.get("_scene") == bpy.context.scene.name and _M.get("stone") and _M["stone"].name in bpy.data.materials:
        return _M
    _M.clear()
    _M["_scene"] = bpy.context.scene.name
    _M.update(
        stone=stone_mat("mk_stone"), stone_dark=stone_mat("mk_stone_dark", "#7d7870", "#706b64", "#55514b"),
        plinth=_noise_mat("mk_plinth", "#8c8478", "#a49b8d", scale=8.0, rough=0.9, bump=0.3),
        plaster=[mat("mk_plaster%d" % i, c, 0.85) for i, c in enumerate(
            ("#efe4cc", "#f3e9d6", "#e8d9b8", "#f1ddc4", "#e6e0d0", "#f4e3b5"))],
        timber=mat("mk_timber", "#4b3121", 0.75), wood=mat("mk_wood", "#8a5a36", 0.7),
        plank=_noise_mat("mk_plank", "#7a4f2e", "#94643c", scale=30.0, rough=0.8, bump=0.2),
        thatch=_noise_mat("mk_thatch", "#b98f45", "#d8b267", scale=60.0, rough=0.95, bump=0.5, detail=6),
        tiles=[_noise_mat("mk_tiles%d" % i, a, b_, scale=40.0, rough=0.8, bump=0.35) for i, (a, b_) in enumerate(
            (("#9b3d2c", "#b5503a"), ("#4b5563", "#5c6778"), ("#6b3f2c", "#7e4d36"), ("#3f5a4a", "#4b6b58")))],
        slate=_noise_mat("mk_slate", "#3d4654", "#4c5768", scale=30.0, rough=0.75, bump=0.3),
        glass=mat("mk_glass", "#2b3a4f", 0.15), glow=emit_mat("mk_glow", "#ffc76b", 2.6),
        frame=mat("mk_frame", "#efe8da", 0.6), shutter=[mat("mk_shut%d" % i, c, 0.6) for i, c in enumerate(
            ("#2f6b4f", "#2c4f7a", "#8a2f2a", "#6b5a2a"))],
        door=[mat("mk_door%d" % i, c, 0.6) for i, c in enumerate(("#5a3720", "#6b2e24", "#2d4a3a", "#3a3a52"))],
        iron=mat("mk_iron", "#2a2a2e", 0.45), gold=mat("mk_gold", "#e3b43c", 0.3),
        flower=[mat("mk_fl%d" % i, c, 0.6) for i, c in enumerate(("#e0457b", "#f2c230", "#9b59d0", "#ff6a3d"))],
        leaf=mat("mk_leaf", "#3f8f3a", 0.8), hay=_noise_mat("mk_hay", "#d8b45a", "#ecd283", scale=50.0, rough=0.95, bump=0.4),
        cloth=[mat("mk_cloth%d" % i, c, 0.8) for i, c in enumerate(
            ("#c0392b", "#2c5aa0", "#e8c547", "#2e8b57", "#8e44ad", "#f2f2f2"))],
        banner=[mat("mk_banner%d" % i, c, 0.8) for i, c in enumerate(("#b3242c", "#1f4e9c", "#2a7a4a"))],
        flame=emit_mat("mk_flame", "#ffa53a", 8.0), forge=emit_mat("mk_forge", "#ff6a1a", 10.0),
        water=mat("mk_water", "#3a7bb0", 0.05), dark=mat("mk_dark", "#141418", 0.9),
        sign=mat("mk_sign", "#6b4428", 0.7), bread=mat("mk_bread", "#c98a3c", 0.7),
    )
    return _M


# ------------------------------------------------------------------ local frame


class Fr:
    """Local frame of one building: (lx, ly, lz) -> world. Front of the building faces local +y."""

    def __init__(self, x, y, z=0.0, yaw=0.0, k=1.0):
        self.x, self.y, self.z, self.yaw, self.k = x, y, z, yaw, k
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def p(self, lx, ly, lz):
        k = self.k
        return (self.x + k * (lx * self.c - ly * self.s), self.y + k * (lx * self.s + ly * self.c), self.z + k * lz)

    def shift(self, dx, dy, dz=0.0):
        p = self.p(dx, dy, dz)
        return Fr(p[0], p[1], p[2], self.yaw, self.k)

    def disc_x(self, B, c, r, t, m, n=14):
        """Upright disc (wheel) facing local x: centre c, radius r, thickness t."""
        pts = [(c[1] + r * math.cos(2 * math.pi * i / n), c[2] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        self.prism(B, c[0] - t / 2, c[0] + t / 2, pts, m)

    def box(self, B, c, size, m, yaw=0.0):
        B.box(self.p(*c), tuple(v * self.k for v in size), m, yaw=self.yaw + yaw)

    def cone(self, B, c, r0, r1, h, m, sides=8, rot=0.0):
        B.cone(self.p(*c), r0 * self.k, r1 * self.k, h * self.k, m, sides, rot + math.radians(self.yaw))

    def prism(self, B, x0, x1, pts, m):
        """Extrude a 2D polygon pts [(ly, lz)...] along local x from x0 to x1."""
        n = len(pts)
        vs = [self.p(x0, y, z) for (y, z) in pts] + [self.p(x1, y, z) for (y, z) in pts]
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        fs += [tuple(reversed(range(n))), tuple(n + i for i in range(n))]
        B.poly(vs, fs, m)

    def prism_y(self, B, y0, y1, pts, m):
        """Extrude a 2D polygon pts [(lx, lz)...] along local y."""
        n = len(pts)
        vs = [self.p(x, y0, z) for (x, z) in pts] + [self.p(x, y1, z) for (x, z) in pts]
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        fs += [tuple(reversed(range(n))), tuple(n + i for i in range(n))]
        B.poly(vs, fs, m)


def face_yaw(x, y, tx, ty):
    """yaw that turns a building at (x, y) so its front faces (tx, ty)."""
    return math.degrees(math.atan2(ty - y, tx - x)) - 90.0


# ------------------------------------------------------------------ building parts


def gable_roof(f, B, W, D, H, R, roof, wall, o=0.9, t=0.5):
    """Gable wall triangles + two roof slabs, ridge along local x."""
    f.prism(B, -W / 2, W / 2, [(-D / 2, H), (D / 2, H), (0.0, H + R)], wall)
    e = D / 2 + o
    ez = H - o * R / (D / 2)
    for sg in (-1, 1):
        f.prism(B, -W / 2 - o, W / 2 + o, [(sg * e, ez), (0.0, H + R), (0.0, H + R + t), (sg * e, ez + t)], roof)


def window(f, B, M, face, u, z, w, h, W, D, shut=None, lit=False, box_fl=False):
    """Framed window with a cross mullion (and shutters / flower box) on a wall: face = front|back|left|right."""
    d = {"front": (0, D / 2, 0.0), "back": (0, -D / 2, 180.0), "left": (-W / 2, 0, 90.0), "right": (W / 2, 0, -90.0)}
    bx, by, yw = d[face]
    c, s = math.cos(math.radians(yw)), math.sin(math.radians(yw))

    def at(du, dn):                                   # u along the wall, dn outward from it
        lx, ly = du, dn
        return (bx + lx * c - ly * s, by + lx * s + ly * c)

    def bx_(du, dn, z_, size, m):
        x, y = at(du, dn)
        f.box(B, (x, y, z_), size, m, yaw=yw)

    glass = M["glow"] if lit else M["glass"]
    bx_(u, 0.08, z, (w + 0.5, 0.2, h + 0.5), M["frame"])
    bx_(u, 0.14, z, (w, 0.14, h), glass)
    bx_(u, 0.24, z, (0.16, 0.1, h), M["frame"])
    bx_(u, 0.24, z, (w, 0.1, 0.16), M["frame"])
    bx_(u, 0.3, z - h / 2 - 0.25, (w + 0.9, 0.5, 0.2), M["frame"])           # sill
    if shut is not None:
        for sg in (-1, 1):
            bx_(u + sg * (w / 2 + w / 4 + 0.35), 0.12, z, (w / 2, 0.14, h + 0.3), shut)
    if box_fl:
        bx_(u, 0.55, z - h / 2 - 0.6, (w + 0.4, 0.7, 0.6), M["wood"])
        for k in range(4):
            bx_(u - w / 2 + 0.3 + k * (w - 0.6) / 3, 0.55, z - h / 2 - 0.15, (0.45, 0.45, 0.45),
                M["flower"][k % len(M["flower"])])


def door(f, B, M, x, D, w=2.6, h=4.6, m=None, z0=0.0):
    f.box(B, (x, D / 2 + 0.08, z0 + h / 2 + 0.1), (w + 0.6, 0.2, h + 0.5), M["plinth"])
    f.box(B, (x, D / 2 + 0.15, z0 + h / 2), (w, 0.16, h), m or M["door"][0])
    for zz in (h * 0.3, h * 0.75):                                           # iron straps + ring
        f.box(B, (x, D / 2 + 0.25, z0 + zz), (w * 0.9, 0.06, 0.18), M["iron"])
    f.box(B, (x + w * 0.3, D / 2 + 0.3, z0 + h * 0.5), (0.22, 0.1, 0.22), M["iron"])
    f.box(B, (x, D / 2 + 0.8, z0 + 0.2), (w + 1.2, 1.4, 0.4), M["plinth"])  # step


def timber_frame(f, B, M, W, D, z0, z1, face="front"):
    """Half-timber beams on the front (or back) wall between heights z0 and z1."""
    y = D / 2 + 0.06 if face == "front" else -D / 2 - 0.06
    t = M["timber"]
    for zz in (z0, z1):
        f.box(B, (0, y, zz), (W + 0.1, 0.16, 0.38), t)
    for xx in (-W / 2 + 0.2, 0.0, W / 2 - 0.2):
        f.box(B, (xx, y, (z0 + z1) / 2), (0.38, 0.16, z1 - z0), t)
    for sg in (-1, 1):                                                       # short corner braces up top
        a, b = (sg * (W / 2 - 0.3), z0 + (z1 - z0) * 0.55), (sg * (W / 2 - 2.0), z1)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        # a rotated beam in the wall plane: build as a thin prism along y
        dx, dz = (b[0] - a[0]) / L * 0.19, (b[1] - a[1]) / L * 0.19
        pts = [(a[0] - dz, a[1] + dx), (b[0] - dz, b[1] + dx), (b[0] + dz, b[1] - dx), (a[0] + dz, a[1] - dx)]
        f.prism_y(B, y - 0.08, y + 0.08, pts, t)


def chimney(f, B, M, x, y, z, h):
    f.box(B, (x, y, z + h / 2), (1.8, 1.8, h), M["plinth"])
    f.box(B, (x, y, z + h + 0.2), (2.2, 2.2, 0.4), M["stone_dark"])


def merlons(B, p0, p1, z, m, size=(1.4, 1.2, 1.6), step=2.6):
    """Crenellations along a straight wall top from p0=(x, y) to p1."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    n = max(1, int(L / step))
    for k in range(n + 1):
        u = k / n
        B.box((p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, z + size[2] / 2), size, m, yaw=yaw)


# ------------------------------------------------------------------ building catalogue


def b_cottage(f, B, M, r, o):
    W, D, H, R = 12.0, 10.0, 6.4, 5.2
    wall = o.get("wall") or r.choice(M["plaster"])
    f.box(B, (0, 0, 0.6), (W + 0.4, D + 0.4, 1.2), M["plinth"])
    f.box(B, (0, 0, H / 2 + 0.6), (W, D, H), wall)
    timber_frame(f, B, M, W, D, 1.2, H + 0.4)
    timber_frame(f, B, M, W, D, 1.2, H + 0.4, face="back")
    gable_roof(f, B, W, D, H + 0.6, R, o.get("roof") or M["thatch"], wall, o=1.2, t=1.1)
    dx = r.choice((-2.6, 2.6))
    door(f, B, M, dx, D, m=r.choice(M["door"]), z0=0.6)
    shut = r.choice(M["shutter"])
    window(f, B, M, "front", -dx, 4.2, 2.4, 2.2, W, D, shut=shut, box_fl=True)
    for face in ("left", "right"):
        window(f, B, M, face, 0, 4.2, 2.0, 2.0, W, D, shut=shut)
    window(f, B, M, "back", 0, 4.2, 2.2, 2.0, W, D)
    chimney(f, B, M, r.choice((-3.5, 3.5)), -1.5, H + 2.0, 5.0)


def b_house(f, B, M, r, o):
    W, D, H1, H2, R = 12.0, 11.0, 5.4, 5.0, 5.0
    wall = o.get("wall") or r.choice(M["plaster"])
    f.box(B, (0, 0, H1 / 2), (W, D, H1), M["plinth"])                        # stone ground floor
    f.box(B, (0, 0.6, H1 + H2 / 2), (W + 0.8, D + 1.2, H2), wall)            # jettied upper floor
    f.box(B, (0, D / 2 + 1.0, H1 + 0.1), (W + 0.8, 0.6, 0.6), M["timber"])
    timber_frame(f, B, M, W + 0.8, D + 2.4, H1 + 0.2, H1 + H2)               # upper front sits at D/2 + 1.2
    gable_roof(f.shift(0, 0.6), B, W + 0.8, D + 1.2, H1 + H2, R, o.get("roof") or r.choice(M["tiles"]), wall,
               o=0.9, t=0.5)
    dx = r.choice((-3.0, 3.0))
    door(f, B, M, dx, D, m=r.choice(M["door"]))
    shut = r.choice(M["shutter"])
    window(f, B, M, "front", -dx, 2.9, 2.2, 2.0, W, D, shut=shut)
    for u in (-3.0, 3.0):
        window(f, B, M, "front", u, H1 + 2.6, 2.0, 2.0, W + 0.8, D + 1.2 + 1.2, shut=shut, box_fl=r.random() < 0.6)
    for face in ("left", "right"):
        window(f, B, M, face, 0, H1 + 2.6, 2.0, 2.0, W + 0.8, D + 1.2)
    window(f, B, M, "front", 0, H1 + H2 + R * 0.45, 1.4, 1.4, W + 0.8, D + 1.2)
    chimney(f, B, M, r.choice((-3.6, 3.6)), -2.0, H1 + H2 + 1.5, 5.5)


def b_tavern(f, B, M, r, o):
    W, D, H1, H2, R = 18.0, 13.0, 6.0, 5.4, 6.0
    wall = o.get("wall") or M["plaster"][2]
    f.box(B, (0, 0, H1 / 2), (W, D, H1), M["plinth"])
    f.box(B, (0, 0.5, H1 + H2 / 2), (W + 0.8, D + 1.0, H2), wall)
    timber_frame(f, B, M, W + 0.8, D + 2.0, H1 + 0.2, H1 + H2)
    gable_roof(f.shift(0, 0.5), B, W + 0.8, D + 1.0, H1 + H2, R, o.get("roof") or M["tiles"][0], wall, o=1.0, t=0.55)
    door(f, B, M, 0, D, w=3.4, h=5.0, m=M["door"][1])
    for u in (-5.5, 5.5):
        window(f, B, M, "front", u, 3.2, 3.2, 2.4, W, D, lit=True)
        window(f, B, M, "front", u, H1 + 2.7, 2.4, 2.2, W + 0.8, D + 2.0, shut=M["shutter"][2], box_fl=True)
    window(f, B, M, "front", 0, H1 + 2.7, 2.0, 2.2, W + 0.8, D + 2.0, shut=M["shutter"][2])
    for face in ("left", "right"):
        window(f, B, M, face, -2, 3.2, 2.4, 2.2, W, D, lit=True)
    # hanging sign on an iron bracket
    f.box(B, (W / 2 - 1.5, D / 2 + 1.6, H1 + 0.6), (0.2, 3.2, 0.2), M["iron"])
    f.box(B, (W / 2 - 1.5, D / 2 + 2.6, H1 - 1.0), (2.8, 0.2, 2.0), M["sign"])
    f.box(B, (W / 2 - 1.5, D / 2 + 2.72, H1 - 1.0), (1.2, 0.05, 1.0), M["gold"])     # tankard emblem
    for (bx, by) in ((-W / 2 + 1.5, D / 2 + 1.5), (-W / 2 + 3.3, D / 2 + 1.3), (W / 2 - 3.0, D / 2 + 1.2)):
        barrel(f, B, M, bx, by)
    for sg in (-1, 1):
        chimney(f, B, M, sg * (W / 2 - 2.0), -2.5, H1 + H2 + 1.8, 5.5)
    o["_name"] = o.get("label", "TAVERN")


def b_shop(f, B, M, r, o):
    W, D, H, R = 12.0, 10.0, 6.4, 4.6
    wall = o.get("wall") or r.choice(M["plaster"])
    f.box(B, (0, 0, 0.5), (W + 0.4, D + 0.4, 1.0), M["plinth"])
    f.box(B, (0, 0, H / 2 + 0.5), (W, D, H), wall)
    timber_frame(f, B, M, W, D, 1.0, H + 0.5, face="back")
    gable_roof(f, B, W, D, H + 0.5, R, o.get("roof") or r.choice(M["tiles"]), wall)
    f.box(B, (-1.0, D / 2 + 0.05, 3.2), (7.0, 0.2, 3.6), M["dark"])               # open shop window
    f.box(B, (-1.0, D / 2 + 1.0, 1.6), (7.4, 1.8, 0.4), M["plank"])               # counter
    f.box(B, (-1.0, D / 2 + 0.6, 0.8), (7.4, 1.0, 1.6), M["wood"])
    c1, c2 = r.choice(M["cloth"][:5]), M["cloth"][5]
    for k in range(7):                                                            # striped awning (sloped)
        x = -4.5 + k * 7.4 / 7 + 0.53
        f.prism(B, x - 0.53, x + 0.53, [(D / 2 + 0.2, 5.8), (D / 2 + 2.8, 4.6), (D / 2 + 2.8, 4.4),
                                         (D / 2 + 0.2, 5.6)], c1 if k % 2 else c2)
    for k in range(4):                                                            # goods on the counter
        f.box(B, (-3.8 + k * 1.8, D / 2 + 1.0, 2.1), (1.0, 0.9, 0.6), M["cloth"][(k + 2) % 6])
    door(f, B, M, 4.0, D, w=2.4, h=4.4, m=r.choice(M["door"]), z0=0.5)
    window(f, B, M, "left", 0, 4.0, 2.0, 2.0, W, D, shut=r.choice(M["shutter"]))
    window(f, B, M, "right", 0, 4.0, 2.0, 2.0, W, D, shut=r.choice(M["shutter"]))
    for (bx, by) in ((W / 2 + 1.2, D / 2 - 1.0), (W / 2 + 1.0, D / 2 - 2.6)):
        f.box(B, (bx, by, 0.7), (1.4, 1.4, 1.4), M["wood"])
    o["_name"] = o.get("label")


def b_bakery(f, B, M, r, o):
    b_shop(f, B, M, r, dict(o, wall=o.get("wall") or M["plaster"][5]))
    W, D = 12.0, 10.0
    f.box(B, (-1.0, D / 2 + 3.2, 6.6), (3.0, 0.2, 1.4), M["sign"])               # bread sign
    f.box(B, (-1.0, D / 2 + 3.32, 6.6), (1.8, 0.1, 0.7), M["bread"])
    for k in range(4):
        f.box(B, (-3.8 + k * 1.8, D / 2 + 1.0, 2.15), (1.2, 0.7, 0.5), M["bread"])
    chimney(f, B, M, 3.5, -2.0, 9.0, 4.5)


def b_blacksmith(f, B, M, r, o):
    W, D, H, R = 13.0, 11.0, 6.0, 4.0
    f.box(B, (0, -D / 2 + 1.0, H / 2), (W, 2.0, H), M["plinth"])                 # back wall
    f.box(B, (-W / 2 + 0.6, 0, H / 2), (1.2, D, H), M["plinth"])
    for sg in (-1, 1):
        f.box(B, (sg * (W / 2 - 0.4), D / 2 - 0.4, H / 2), (0.8, 0.8, H), M["timber"])  # front posts
    f.box(B, (0, D / 2 - 0.4, H - 0.3), (W, 0.8, 0.6), M["timber"])
    gable_roof(f, B, W, D, H, R, o.get("roof") or M["slate"], M["plinth"], o=0.8, t=0.4)
    f.box(B, (-3.0, -D / 2 + 3.2, 1.4), (4.0, 3.0, 2.8), M["stone_dark"])        # forge + coals
    f.box(B, (-3.0, -D / 2 + 3.2, 2.85), (3.2, 2.2, 0.15), M["forge"])
    chimney(f, B, M, -3.0, -D / 2 + 2.0, H + R - 1.0, 5.0)
    f.box(B, (2.5, 1.5, 1.0), (1.2, 1.2, 2.0), M["plank"])                       # anvil on a stump
    f.box(B, (2.5, 1.5, 2.35), (2.6, 0.9, 0.7), M["iron"])
    f.box(B, (3.9, 1.5, 2.45), (0.6, 0.5, 0.4), M["iron"])
    barrel(f, B, M, 5.0, 3.5, m=M["water"])
    for k in range(4):                                                            # tools on the wall
        f.box(B, (1.0 + k * 1.2, -D / 2 + 2.1, 3.6), (0.18, 0.1, 2.4), M["iron"])
    o["_glow"] = f.p(-3.0, -D / 2 + 3.2, 3.6)


def b_chapel(f, B, M, r, o):
    W, D, H, R = 14.0, 22.0, 10.0, 6.0
    st = M["stone"]
    f.box(B, (0, 0, H / 2), (W, D, H), st)
    # roof ridge runs along y: rotate a gable by building the prism along y
    f.prism_y(B, -D / 2, D / 2, [(-W / 2, H), (W / 2, H), (0, H + R)], st)
    for sg in (-1, 1):
        f.prism_y(B, -D / 2 - 0.8, D / 2 + 0.8, [(sg * (W / 2 + 0.9), H - 0.6), (0, H + R), (0, H + R + 0.5),
                                                 (sg * (W / 2 + 0.9), H - 0.1)], M["slate"])
    # steeple over the front
    f.box(B, (0, D / 2 - 3.0, H + 5.0), (6.0, 6.0, 10.0 + R), st)
    f.cone(B, (0, D / 2 - 3.0, H + R + 5.0), 4.6, 0.0, 10.0, M["slate"], sides=4, rot=math.pi / 4)
    f.box(B, (0, D / 2 - 3.0, H + R + 15.6), (0.3, 0.3, 2.4), M["gold"])           # cross
    f.box(B, (0, D / 2 - 3.0, H + R + 16.2), (1.4, 0.3, 0.3), M["gold"])
    f.box(B, (0, D / 2 + 0.05, H + 7.0), (2.4, 0.3, 3.2), M["dark"])             # bell opening + bell
    f.cone(B, (0, D / 2 - 0.2, H + 5.8), 0.9, 0.4, 1.6, M["gold"], sides=10)
    door(f, B, M, 0, D, w=3.6, h=6.2, m=M["door"][0])
    # round rose window: a ring of glass petals
    for k in range(12):
        a = 2 * math.pi * k / 12
        f.box(B, (1.3 * math.cos(a), D / 2 + 0.2, 9.0 + 1.3 * math.sin(a)), (0.9, 0.15, 0.9), M["cloth"][k % 5])
    f.box(B, (0, D / 2 + 0.25, 9.0), (1.0, 0.15, 1.0), M["gold"])
    for face in ("left", "right"):                                                # tall pointed windows
        for u in (-6.0, -1.0, 4.0):
            window(f, B, M, face, u, 5.5, 1.6, 4.2, W, D)
    for sg in (-1, 1):                                                            # buttresses
        for u in (-8.0, -3.0, 2.0, 7.0):
            f.box(B, (sg * (W / 2 + 0.6), u, 3.5), (1.2, 1.2, 7.0), M["plinth"])


def b_tower(f, B, M, r, o):
    Rr, H = 5.0, o.get("height", 22.0)
    f.cone(B, (0, 0, 0), Rr, Rr, H, M["stone"], sides=20)
    f.cone(B, (0, 0, H), Rr + 0.8, Rr + 0.8, 1.0, M["stone_dark"], sides=20)
    if o.get("cap", "roof") == "roof":
        f.cone(B, (0, 0, H + 1.0), Rr + 1.6, 0.0, 9.0, o.get("roof") or M["slate"], sides=20)
        f.box(B, (0, 0, H + 11.0), (0.25, 0.25, 3.0), M["iron"])
        f.box(B, (1.0, 0, H + 12.0), (2.0, 0.1, 1.2), r.choice(M["banner"]))
    else:
        for k in range(12):
            a = 2 * math.pi * k / 12
            f.box(B, ((Rr + 0.3) * math.cos(a), (Rr + 0.3) * math.sin(a), H + 1.8), (1.4, 1.0, 1.6),
                  M["stone_dark"], yaw=math.degrees(a) + 90)
    for k, zz in enumerate((6.0, 12.0, 18.0)):                                    # arrow slits / windows
        if zz > H - 2:
            continue
        a = math.radians(90 + 60 * (k - 1))
        f.box(B, ((Rr + 0.02) * math.cos(a), (Rr + 0.02) * math.sin(a), zz), (0.6, 0.3, 2.2), M["dark"],
              yaw=math.degrees(a) + 90)
    door(f, B, M, 0, 2 * Rr - 0.3, w=2.4, h=4.4, m=M["door"][3])


def b_windmill(f, B, M, r, o):
    f.cone(B, (0, 0, 0), 5.0, 3.4, 16.0, M["plaster"][0], sides=8)
    f.cone(B, (0, 0, 16.0), 4.2, 0.0, 5.0, M["thatch"], sides=8)
    door(f, B, M, 0, 9.6, w=2.4, h=4.0, m=M["door"][0])
    f.box(B, (0, 3.6, 16.0), (0.8, 2.4, 0.8), M["timber"])                    # axle + hub
    f.box(B, (0, 4.6, 16.0), (1.4, 0.8, 1.4), M["timber"])
    for k in range(4):                                                            # sails (lattice + cloth)
        a = math.radians(45 + 90 * k)
        cx, cz = math.cos(a) * 6.5, math.sin(a) * 6.5
        f.prism_y(B, 4.55, 4.75, _rot_rect(cx, 16.0 + cz, 11.0, 2.4, a, off=1.4), M["cloth"][5])
        f.prism_y(B, 4.5, 4.9, _rot_rect(cx, 16.0 + cz, 12.5, 0.45, a), M["timber"])


def _rot_rect(cx, cz, L, w, a, off=0.0):
    """Rectangle (L along angle a, width w) centred at (cx, cz), shifted `off` sideways: 2D pts in (x, z)."""
    ux, uz = math.cos(a), math.sin(a)
    vx, vz = -uz, ux
    cx, cz = cx + vx * off, cz + vz * off
    return [(cx - ux * L / 2 - vx * w / 2, cz - uz * L / 2 - vz * w / 2),
            (cx + ux * L / 2 - vx * w / 2, cz + uz * L / 2 - vz * w / 2),
            (cx + ux * L / 2 + vx * w / 2, cz + uz * L / 2 + vz * w / 2),
            (cx - ux * L / 2 + vx * w / 2, cz - uz * L / 2 + vz * w / 2)]


def b_stable(f, B, M, r, o):
    W, D, H, R = 16.0, 10.0, 5.5, 3.6
    f.box(B, (0, -D / 2 + 0.5, H / 2), (W, 1.0, H), M["plank"])
    for sg in (-1, 1):
        f.box(B, (sg * (W / 2 - 0.5), 0, H / 2), (1.0, D, H), M["plank"])
    for k in range(5):
        x = -W / 2 + 0.5 + k * (W - 1.0) / 4
        f.box(B, (x, D / 2 - 0.4, H / 2), (0.6, 0.6, H), M["timber"])
        if 0 < k:
            f.box(B, (x - (W - 1.0) / 8, D / 2 - 0.4, 1.4), ((W - 1.0) / 4 - 0.6, 0.3, 0.25), M["timber"])
            f.box(B, (x - (W - 1.0) / 8, D / 2 - 0.4, 0.6), ((W - 1.0) / 4 - 0.6, 0.3, 0.25), M["timber"])
    for k in range(3):                                                            # stall dividers
        f.box(B, (-W / 2 + 4.0 + k * 4.0, 0, 1.6), (0.3, D - 1.6, 3.2), M["plank"])
    gable_roof(f, B, W, D, H, R, o.get("roof") or M["tiles"][2], M["plank"], o=0.9, t=0.45)
    f.box(B, (0, -1.5, 0.5), (W - 2.0, 5.0, 1.0), M["hay"])
    haystack(f, B, M, W / 2 + 2.0, D / 2 - 1.0)


def b_stall(f, B, M, r, o):
    W, D = 7.0, 4.0
    f.box(B, (0, 0.6, 1.1), (W, 2.2, 0.3), M["plank"])
    f.box(B, (0, 0.6, 0.6), (W, 2.0, 1.0), M["wood"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.box(B, (sx * (W / 2 - 0.2), sy * (D / 2 - 0.2), 2.3), (0.3, 0.3, 4.6), M["timber"])
    col = o.get("wall") or r.choice(M["cloth"][:5])
    for k in range(7):
        x = -W / 2 + 0.5 + k * (W / 7)
        f.prism(B, x - W / 14, x + W / 14, [(-D / 2 - 0.4, 4.4), (0.0, 5.4), (D / 2 + 0.4, 4.4),
                                             (D / 2 + 0.4, 4.25), (0.0, 5.25), (-D / 2 - 0.4, 4.25)],
                col if k % 2 else M["cloth"][5])
    for k in range(5):
        f.box(B, (-2.6 + k * 1.3, 0.8, 1.55), (0.8, 0.8, 0.6), r.choice(M["flower"] + [M["bread"], M["leaf"]]))


def b_well(f, B, M, r, o):
    f.cone(B, (0, 0, 0), 2.6, 2.6, 2.4, M["stone"], sides=16)
    f.cone(B, (0, 0, 2.35), 2.0, 2.0, 0.1, M["water"], sides=16)
    for sg in (-1, 1):
        f.box(B, (sg * 2.2, 0, 3.6), (0.4, 0.4, 4.6), M["timber"])
    f.box(B, (0, 0, 5.2), (4.8, 0.35, 0.35), M["timber"])
    f.box(B, (0, 0, 4.2), (0.8, 0.8, 0.9), M["wood"])                            # bucket
    f.prism(B, -2.8, 2.8, [(-2.2, 5.6), (0, 7.4), (2.2, 5.6), (2.2, 5.3), (0, 7.1), (-2.2, 5.3)], M["tiles"][0])


def b_guardhouse(f, B, M, r, o):
    W, D, H = 10.0, 10.0, 9.0
    f.box(B, (0, 0, H / 2), (W, D, H), M["stone"])
    for (a, b_) in (((-W / 2, D / 2), (W / 2, D / 2)), ((-W / 2, -D / 2), (W / 2, -D / 2)),
                    ((-W / 2, -D / 2), (-W / 2, D / 2)), ((W / 2, -D / 2), (W / 2, D / 2))):
        p0, p1 = f.p(a[0], a[1], 0), f.p(b_[0], b_[1], 0)
        merlons(B, p0[:2], p1[:2], f.z + H * f.k, M["stone_dark"])
    door(f, B, M, 0, D, w=2.8, h=5.0, m=M["door"][3])
    for u in (-3.0, 3.0):
        f.box(B, (u, D / 2 + 0.05, 6.0), (0.6, 0.2, 2.2), M["dark"])
    f.box(B, (0, D / 2 + 0.1, 7.6), (3.0, 0.15, 1.6), M["banner"][0])


def barrel(f, B, M, x, y, m=None):
    f.cone(B, (x, y, 0), 0.75, 0.75, 2.0, M["plank"], sides=10)
    for zz in (0.35, 1.65):
        f.cone(B, (x, y, zz), 0.8, 0.8, 0.12, M["iron"], sides=10)
    f.cone(B, (x, y, 1.95), 0.65, 0.65, 0.08, m or M["wood"], sides=10)


def haystack(f, B, M, x, y, s=1.0):
    f.cone(B, (x, y, 0), 2.0 * s, 1.6 * s, 1.6 * s, M["hay"], sides=10)
    f.cone(B, (x, y, 1.6 * s), 1.6 * s, 0.3 * s, 1.6 * s, M["hay"], sides=10)


def b_haystack(f, B, M, r, o):
    haystack(f, B, M, 0, 0)


def b_cart(f, B, M, r, o):
    f.box(B, (0, 0, 2.0), (3.6, 7.0, 0.4), M["plank"])
    for sx in (-1, 1):
        f.box(B, (sx * 1.7, 0, 2.8), (0.25, 7.0, 1.4), M["plank"])
        for sy in (-1, 1):
            f.disc_x(B, (sx * 2.05, sy * 2.2, 1.5), 1.5, 0.3, M["timber"])
            f.disc_x(B, (sx * 2.25, sy * 2.2, 1.5), 0.35, 0.2, M["iron"], n=8)
    f.box(B, (0, 0, 3.0), (3.2, 6.4, 1.8), M["hay"])
    f.box(B, (0, 5.0, 1.9), (0.25, 4.0, 0.25), M["timber"])


KINDS = dict(cottage=b_cottage, house=b_house, tavern=b_tavern, shop=b_shop, bakery=b_bakery,
             blacksmith=b_blacksmith, chapel=b_chapel, tower=b_tower, windmill=b_windmill, stable=b_stable,
             stall=b_stall, well=b_well, guardhouse=b_guardhouse, haystack=b_haystack, cart=b_cart)
SIZE = dict(cottage=7.5, house=8.0, tavern=11.0, shop=8.0, bakery=8.0, blacksmith=8.5, chapel=13.0, tower=6.0,
            windmill=8.0, stable=10.0, stall=4.5, well=3.0, guardhouse=7.5, haystack=2.5, cart=4.5)


def building(spec, B, L=None, occ_batches=None, rng=None):
    """Build one building from a spec dict (see module doc). Returns its info (name, glow points)."""
    kind = spec["kind"]
    x, y, z = float(spec.get("x", 0)), float(spec.get("y", 0)), float(spec.get("z", 0))
    yaw = spec.get("yaw")
    if spec.get("face") is not None:
        yaw = face_yaw(x, y, spec["face"][0], spec["face"][1])
    f = Fr(x, y, z, float(yaw or 0.0), float(spec.get("scale", 1.0)))
    M = mats()
    r = random.Random(spec.get("seed", int(abs(x) * 31 + abs(y) * 17 + z)))
    o = {}
    if spec.get("color"):
        o["wall"] = mat("mk_c_%s" % spec["color"].strip("#"), spec["color"], 0.8)
    if spec.get("roof"):
        o["roof"] = mat("mk_r_%s" % spec["roof"].strip("#"), spec["roof"], 0.75)
    if spec.get("label"):
        o["label"] = spec["label"]
    for k_ in ("height", "cap"):
        if k_ in spec:
            o[k_] = spec[k_]
    target = B
    if spec.get("occ") and occ_batches is not None:                    # small free-standing pieces: own batch
        target = Batch("mk_occ_%s_%d" % (kind, len(occ_batches)))
        occ_batches.append(target)
    KINDS[kind](f, target, M, r, o)
    return o, f


def build_list(specs, rng=None, name="mk_buildings", night=False):
    """Build many buildings into one batch (+ a batch per occluder). Returns glow points (forges) for lights."""
    B = Batch(name)
    occ = []
    glows = []
    labels = []
    for sp in specs or []:
        if sp.get("kind") not in KINDS:
            print("medieval_kit: unknown building kind %r (kinds: %s)" % (sp.get("kind"), ", ".join(sorted(KINDS))))
            continue
        o, f = building(sp, B, occ_batches=occ, rng=rng)
        if o.get("_glow"):
            glows.append(o["_glow"])
        if o.get("_name"):
            labels.append((o["_name"], f))
    B.build()
    for ob in occ:
        S.occluder(ob.build(), pad=0.3)
    for (p) in glows:
        S.point(p, "#ff8a3a", energy=600.0 if night else 150.0, radius=1.0)
    for (txt, f) in labels:
        if txt:
            pass
    return glows


def specs_for(set_name, lk):
    """The set's own buildings (setlib/<set>.json "buildings") + this video's extra ones (look override)."""
    import json
    import os
    jp = os.path.join(S.HERE, "setlib", set_name + ".json")
    base = json.load(open(jp, encoding="utf8")).get("buildings", []) if os.path.exists(jp) else []
    return list(base) + list((lk or {}).get("buildings", []) or [])


# ------------------------------------------------------------------ castle pieces


def curtain_wall(B, p0, p1, h, t, M, walk=True):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    cx, cy = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    B.box((cx, cy, h / 2), (L, t, h), M["stone"], yaw=yaw)
    B.box((cx, cy, 0.8), (L, t + 0.8, 1.6), M["stone_dark"], yaw=yaw)
    nx, ny = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    for sg in (-1, 1):
        q0 = (p0[0] + nx * sg * (t / 2 - 0.6), p0[1] + ny * sg * (t / 2 - 0.6))
        q1 = (p1[0] + nx * sg * (t / 2 - 0.6), p1[1] + ny * sg * (t / 2 - 0.6))
        merlons(B, q0, q1, h, M["stone"])


def round_tower(B, x, y, r, h, M, roof=True, banner=None):
    B.cone((x, y, 0), r, r, h, M["stone"], sides=24)
    B.cone((x, y, 0), r + 0.6, r + 0.6, 1.8, M["stone_dark"], sides=24)
    B.cone((x, y, h - 0.4), r + 0.9, r + 0.9, 1.2, M["stone_dark"], sides=24)
    n = max(8, int(2 * math.pi * r / 2.6))
    for k in range(n):
        a = 2 * math.pi * k / n
        B.box((x + (r + 0.4) * math.cos(a), y + (r + 0.4) * math.sin(a), h + 1.6), (1.6, 1.1, 1.8),
              M["stone"], yaw=math.degrees(a) + 90)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        for zz in (h * 0.4, h * 0.7):
            B.box((x + (r + 0.02) * math.cos(a), y + (r + 0.02) * math.sin(a), zz), (0.6, 0.3, 2.4), M["dark"],
                  yaw=math.degrees(a) + 90)
    if roof:
        B.cone((x, y, h + 0.6), r + 1.4, 0.0, r * 2.0, M["slate"], sides=24)
        flag(B, x, y, h + 0.6 + r * 2.0, banner or M["banner"][0], M)


def flag(B, x, y, z, cloth, M, yaw=0.0):
    B.box((x, y, z + 2.0), (0.25, 0.25, 4.0), M["iron"])
    B.box((x + 1.6, y, z + 3.2), (3.0, 0.12, 1.8), cloth, yaw=yaw)


def hanging_banner(B, x, y, z, w, h, cloth, M, yaw=0.0, emblem=True):
    """A long banner hanging down a wall face (pole on top, emblem), z = top."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    B.box((x, y, z + 0.2), (w + 0.8, 0.3, 0.3), M["iron"], yaw=yaw)
    B.box((x, y, z - h / 2), (w, 0.14, h), cloth, yaw=yaw)
    # pointed tail
    B.box((x - w / 4 * c, y - w / 4 * s, z - h - 0.5), (w / 2 - 0.1, 0.14, 1.0), cloth, yaw=yaw)
    B.box((x + w / 4 * c, y + w / 4 * s, z - h - 0.5), (w / 2 - 0.1, 0.14, 1.0), cloth, yaw=yaw)
    if emblem:
        ox, oy = -s * 0.1, c * 0.1
        B.box((x + ox, y + oy, z - h * 0.42), (w * 0.45, 0.06, w * 0.45), M["gold"], yaw=yaw + 0)
        B.box((x + ox * 1.6, y + oy * 1.6, z - h * 0.42), (w * 0.2, 0.06, w * 0.6), M["gold"], yaw=yaw)


def torch(B, x, y, z, M, yaw=0.0):
    """Wall torch: bracket + flame (flame is emissive; add a light only at night)."""
    B.box((x, y, z), (0.25, 0.25, 1.4), M["iron"], yaw=yaw)
    B.box((x, y, z + 0.9), (0.45, 0.45, 0.6), M["flame"], yaw=yaw + 45)


def keep(B, cx, cy, W, D, H, M, banners=True):
    """The castle's great tower: block with corner turrets, crenellations, big door with steps, banners."""
    B.box((cx, cy, H / 2), (W, D, H), M["stone"])
    B.box((cx, cy, 1.0), (W + 1.2, D + 1.2, 2.0), M["stone_dark"])
    B.box((cx, cy, H - 0.4), (W + 1.0, D + 1.0, 1.0), M["stone_dark"])
    yf = cy + D / 2
    for (a, b_) in (((cx - W / 2, yf), (cx + W / 2, yf)), ((cx - W / 2, cy - D / 2), (cx + W / 2, cy - D / 2)),
                    ((cx - W / 2, cy - D / 2), (cx - W / 2, yf)), ((cx + W / 2, cy - D / 2), (cx + W / 2, yf))):
        merlons(B, a, b_, H, M["stone"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            round_tower(B, cx + sx * W / 2, cy + sy * D / 2, 4.2, H + 8.0, M, roof=True,
                        banner=M["banner"][(sx + sy) % 3])
    # inner top block (second tier)
    B.box((cx, cy - 2.0, H + 5.0), (W * 0.5, D * 0.5, 10.0), M["stone"])
    merlons(B, (cx - W * 0.25, cy - 2 + D * 0.25), (cx + W * 0.25, cy - 2 + D * 0.25), H + 10.0, M["stone"])
    flag(B, cx, cy - 2.0, H + 10.0, M["banner"][0], M)
    # great door: stone surround, double doors with iron bands, a landing and steps down toward the courtyard
    B.box((cx, yf + 0.3, 5.8), (10.0, 0.8, 11.6), M["stone_dark"])
    B.box((cx, yf + 0.5, 5.4), (7.0, 0.4, 8.4), M["dark"])
    for sg in (-1, 1):
        B.box((cx + sg * 1.72, yf + 0.75, 5.2), (3.3, 0.2, 8.0), M["door"][0])
        for zz in (2.7, 5.2, 7.7):
            B.box((cx + sg * 1.72, yf + 0.9, zz), (3.1, 0.08, 0.3), M["iron"])
    B.box((cx, yf + 3.0, 0.6), (12.0, 5.0, 1.2), M["stone_dark"])
    for k in range(3):
        B.box((cx, yf + 6.0 + k * 1.0, 0.45 - k * 0.15), (12.0, 1.0, 0.9 - k * 0.3), M["stone_dark"])
    # windows: arched slits in rows, lit at night
    for row, zz in enumerate((13.0, 21.0)):
        for k in range(-3, 4):
            if k == 0 and row == 0:
                continue
            B.box((cx + k * W / 8, yf + 0.06, zz), (1.4, 0.2, 3.2), M["dark"])
            B.box((cx + k * W / 8, yf + 0.12, zz + 1.7), (1.8, 0.2, 0.4), M["stone_dark"])
    if banners:
        for k in (-1, 1):
            hanging_banner(B, cx + k * W * 0.3, yf + 0.4, H - 2.0, 3.4, 12.0, M["banner"][0], M)
    for k in (-1, 1):
        torch(B, cx + k * 5.2, yf + 0.6, 5.0, M)
    return yf


def gatehouse(B, cx, cy, M, yaw=0.0, W=24.0, H=22.0, D=10.0):
    """Gate with two round towers and a portcullis, facing +y (yaw rotates)."""
    f = Fr(cx, cy, 0.0, yaw)
    for sg in (-1, 1):
        p = f.p(sg * (W / 2), 0, 0)
        round_tower(B, p[0], p[1], 5.5, H + 4.0, M, roof=True)
    for sg in (-1, 1):
        f.box(B, (sg * (W / 4 + 1.0), 0, H / 2), (W / 2 - 4.0, D, H), M["stone"])
    f.box(B, (0, 0, H - 4.0), (10.0, D, 8.0), M["stone"])
    p0, p1 = f.p(-W / 2, D / 2 - 0.6, 0), f.p(W / 2, D / 2 - 0.6, 0)
    merlons(B, p0[:2], p1[:2], H, M["stone"])
    p0, p1 = f.p(-W / 2, -D / 2 + 0.6, 0), f.p(W / 2, -D / 2 + 0.6, 0)
    merlons(B, p0[:2], p1[:2], H, M["stone"])
    f.box(B, (0, 0, (H - 8.0) / 2), (8.0, D + 0.2, H - 8.0), M["dark"])          # passage (dark)
    for k in range(7):                                                            # portcullis bars
        f.box(B, (-3.6 + k * 1.2, D / 2 + 0.15, (H - 8.0) / 2 + 1.0), (0.3, 0.3, H - 8.0 - 2.0), M["iron"])
    for k in range(6):
        f.box(B, (0, D / 2 + 0.15, 1.5 + k * 2.2), (8.0, 0.3, 0.3), M["iron"])
    hanging_banner_f(B, f, 0, D / 2 + 0.3, H - 1.0, 4.0, 5.0, M["banner"][1], M)


def hanging_banner_f(B, f, lx, ly, z, w, h, cloth, M):
    p = f.p(lx, ly, 0)
    hanging_banner(B, p[0], p[1], z, w, h, cloth, M, yaw=f.yaw)


# ------------------------------------------------------------------ scenery helpers


def scatter_trees(rng, n, r0, r1, clear, pines=False, leafy_scale=(0.9, 1.4)):
    """Trees in a ring around the set; clear(x, y) -> False skips a spot."""
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(r0, r1)
        x, y = math.cos(a) * r, math.sin(a) * r
        if not clear(x, y):
            continue
        if pines:
            K.place("2620742046", (x, y, 0.0), yaw=rng.uniform(0, 360), scale=rng.uniform(0.5, 0.9), shadows=r < 90)
        else:
            K.place("5003870763", (x, y, 0.0), yaw=rng.uniform(0, 360), scale=rng.uniform(*leafy_scale),
                    shadows=r < 90)


def night_lights(lk, pts, color="#ffb35c", energy=700.0):
    if lk.get("night") or lk.get("name") in ("night", "winter_night", "dusk"):
        for p in pts:
            S.point(p, color, energy=energy, radius=0.8)
