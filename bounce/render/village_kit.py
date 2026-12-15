"""Village street kit: the cozy town from the reference frames (reference/giant_window_frames).

A straight street runs along y (away from the default camera), houses face it from both sides with their gables
to the street: pastel cottages and Tudor half-timber houses, glowing windows, wreaths, chimneys. Parked blocky cars
line the curbs, lamps on the sidewalks, the street ends at a town square with a big tree and a clock tower.

    build(rng, lk, winter=True)    snowy Christmas night: snow on everything, string lights, falling snow
    build(rng, lk, winter=False)   sunny Bloxburg-style suburb: lawns, picket fences, flower beds

Used by render/setlib/snow_village.py and render/setlib/sunny_village.py.
Coordinates: actors stand on the street around the origin; the street is x in [-ROAD, ROAD].
"""
import math

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane

ROAD = 7.0          # half width of the street
WALK = 11.5         # sidewalk outer edge
FRONT = 14.0        # house fronts (|x|)
Y_FAR, Y_NEAR = -150.0, 80.0

PASTELS = ["#8fb3dc", "#f1d27c", "#f2b6bd", "#a9d9c1", "#efe3c8", "#c9b6e4", "#f4c59a", "#9fc7e8"]
ROOFS = ["#5a4a4f", "#3f4a5c", "#6b3b36", "#38473f", "#4c3f5e"]
BULB = ["#ffe2a0", "#ffe9b8", "#ffd98a"]
COLOR_BULBS = ["#ff5a5a", "#5aff7a", "#6aa8ff", "#ffd23f", "#ff7ad9"]


class House:
    """Local frame: u along the street (y), v = depth away from the street, z up. side = +1 (x>0) or -1."""

    def __init__(self, side, yc):
        self.side, self.yc = side, yc

    def w(self, u, v, z):
        return (self.side * (FRONT + v), self.yc + u, z)


def _quad(B, h, pts, material, v=-0.06):
    """Flat quad on the facade (v slightly in front of the wall): pts = 4 (u, z) corners."""
    B.poly([h.w(u, v, z) for (u, z) in pts], [(0, 1, 2, 3)], material)


def _bar(B, h, a, b, width, material, v=-0.08):
    """A straight beam on the facade from (u, z) a to b (any angle: half-timber braces)."""
    du, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(du, dz) or 1.0
    ou, oz = -dz / n * width / 2, du / n * width / 2
    _quad(B, h, [(a[0] + ou, a[1] + oz), (b[0] + ou, b[1] + oz), (b[0] - ou, b[1] - oz), (a[0] - ou, a[1] - oz)],
          material, v)


def _slab(B, h, p0, p1, v0, v1, t, material):
    """Roof slab between eave point p0=(u, z) and ridge point p1, from depth v0 to v1, thickness t (upwards)."""
    du, dz = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(du, dz)
    nu, nz = -dz / n * t, du / n * t
    if nz < 0:
        nu, nz = -nu, -nz
    pts = [(p0[0], p0[1]), (p1[0], p1[1]), (p1[0] + nu, p1[1] + nz), (p0[0] + nu, p0[1] + nz)]
    vs = [h.w(u, v0, z) for (u, z) in pts] + [h.w(u, v1, z) for (u, z) in pts]
    fs = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    B.poly(vs, fs, material)


def _bulbs_along(L, h, a, b, step, size, mats, rng, v=-0.35, sag=0.0):
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
    for k in range(n + 1):
        f = k / n
        u = a[0] + (b[0] - a[0]) * f
        z = a[1] + (b[1] - a[1]) * f - sag * 4 * f * (1 - f)
        L.box(h.w(u, v, z), (size, size, size), rng.choice(mats))


def house(B, L, h, rng, M, winter, W=None, D=None):
    W = W or rng.uniform(11.0, 14.0)
    D = D or rng.uniform(12.0, 16.0)
    tudor = rng.random() < 0.38
    floors = 2 if rng.random() < 0.75 else 1
    H = 4.6 + 4.2 * floors
    R = W * rng.uniform(0.55, 0.75)                     # steep gable
    wall = M["cream"] if tudor else rng.choice(M["walls"])
    roof = rng.choice(M["roofs"])
    hw = W / 2
    # body, stone plinth, gable triangle (front and back)
    cx, cy, cz = h.w(0, D / 2, H / 2)
    B.box((cx, cy, cz), (D, W, H), wall)
    B.box(h.w(0, D / 2, 0.7), (D + 0.4, W + 0.4, 1.4), M["stone"])
    for v in (0.0, D):
        B.poly([h.w(-hw, v, H), h.w(hw, v, H), h.w(0, v, H + R)], [(0, 1, 2)], wall)
    # roof: two slabs with overhang, snow on top in winter
    o = 0.9
    eL, eR, top = (-hw - o, H - o * R / hw), (hw + o, H - o * R / hw), (0.0, H + R)
    _slab(B, h, eL, top, -0.8, D + 0.8, 0.45, roof)
    _slab(B, h, eR, top, -0.8, D + 0.8, 0.45, roof)
    if winter:
        lift = lambda p: (p[0], p[1] + 0.42)
        _slab(B, h, lift(eL), lift(top), -0.85, D + 0.85, 0.35, M["snow_cap"])
        _slab(B, h, lift(eR), lift(top), -0.85, D + 0.85, 0.35, M["snow_cap"])
    # chimney
    cu = rng.choice((-1, 1)) * hw * 0.5
    B.box(h.w(cu, D * 0.6, H + R * 0.75), (1.6, 1.6, R * 0.9), M["brick"])
    if winter:
        B.box(h.w(cu, D * 0.6, H + R * 1.2 + 0.2), (1.8, 1.8, 0.35), M["snow_cap"])
    # half-timber beams on the facade
    if tudor:
        bw = 0.42
        for zz in (1.4, H * 0.5 if floors == 2 else None, H):
            if zz:
                _bar(B, h, (-hw, zz), (hw, zz), bw, M["beam"])
        for uu in (-hw + 0.2, -hw * 0.45, hw * 0.45, hw - 0.2):
            _bar(B, h, (uu, 1.4), (uu, H), bw, M["beam"])
        _bar(B, h, (-hw * 0.45, 1.4), (-hw + 0.2, H * 0.5), bw * 0.8, M["beam"])
        _bar(B, h, (hw * 0.45, 1.4), (hw - 0.2, H * 0.5), bw * 0.8, M["beam"])
        _bar(B, h, (-hw, H), (0, H + R), bw, M["beam"])
        _bar(B, h, (hw, H), (0, H + R), bw, M["beam"])
        _bar(B, h, (0, H), (0, H + R - 0.4), bw, M["beam"])
    # windows: warm glow, white frame, cross mullions; door with a wreath
    glow = rng.choice(M["glows"])
    def window(u, z, ww, wh):
        _quad(B, h, [(u - ww / 2 - 0.25, z - wh / 2 - 0.25), (u + ww / 2 + 0.25, z - wh / 2 - 0.25),
                     (u + ww / 2 + 0.25, z + wh / 2 + 0.25), (u - ww / 2 - 0.25, z + wh / 2 + 0.25)], M["frame"], -0.1)
        _quad(B, h, [(u - ww / 2, z - wh / 2), (u + ww / 2, z - wh / 2), (u + ww / 2, z + wh / 2),
                     (u - ww / 2, z + wh / 2)], glow, -0.14)
        _bar(B, h, (u, z - wh / 2), (u, z + wh / 2), 0.16, M["frame"], -0.17)
        _bar(B, h, (u - ww / 2, z), (u + ww / 2, z), 0.16, M["frame"], -0.17)
        if winter:
            B.box(h.w(u, -0.35, z - wh / 2 - 0.35), (0.7, ww + 0.7, 0.25), M["snow_cap"])   # snowy sill
    du = hw * 0.48
    door_u = rng.choice((-du, du))
    window(-door_u, 3.6, 3.0, 2.6)
    if floors == 2:
        for uu in (-du, du):
            window(uu, H * 0.5 + 2.6, 2.6, 2.4)
    window(0.0, H + R * 0.38, 1.8, 1.8)                     # attic window in the gable
    _quad(B, h, [(door_u - 1.5, 1.4), (door_u + 1.5, 1.4), (door_u + 1.5, 6.4), (door_u - 1.5, 6.4)], M["frame"], -0.1)
    _quad(B, h, [(door_u - 1.2, 1.4), (door_u + 1.2, 1.4), (door_u + 1.2, 6.1), (door_u - 1.2, 6.1)],
          rng.choice(M["doors"]), -0.14)
    B.box(h.w(door_u + 0.75, -0.3, 3.7), (0.25, 0.25, 0.25), M["brass"])
    B.box(h.w(door_u, -0.6, 0.7), (1.2, 3.6, 1.4), M["stone"])                               # step
    if winter:                                              # wreath with a red bow
        for k in range(10):
            a = 2 * math.pi * k / 10
            B.box(h.w(door_u + 0.75 * math.cos(a), -0.3, 5.0 + 0.75 * math.sin(a)), (0.3, 0.5, 0.5), M["pine"])
        B.box(h.w(door_u, -0.4, 4.3), (0.2, 0.6, 0.4), M["red"])
    # lights: warm bulbs on the gable edges and the eave line (some houses coloured)
    if winter:
        bm = M["bulbs"] if rng.random() < 0.7 else M["cbulbs"]
        _bulbs_along(L, h, (eL[0] + 0.3, eL[1] + 0.2), (0, H + R + 0.1), 0.85, 0.2, bm, rng, v=-0.95)
        _bulbs_along(L, h, (eR[0] - 0.3, eR[1] + 0.2), (0, H + R + 0.1), 0.85, 0.2, bm, rng, v=-0.95)
        if floors == 2:
            _bulbs_along(L, h, (-hw, H * 0.5 + 0.3), (hw, H * 0.5 + 0.3), 0.8, 0.18, bm, rng, v=-0.4, sag=0.35)
    return W, H + R


def car(B, x, y, flip, rng, M, winter):
    """Blocky parked car along y (flip: faces -y)."""
    body = rng.choice(M["cars"])
    d = -1 if flip else 1
    B.box((x, y, 1.45), (4.2, 9.0, 1.7), body)
    B.box((x, y - d * 0.5, 2.95), (3.7, 5.0, 1.4), body)
    B.box((x, y - d * 0.5, 2.95), (3.8, 4.4, 1.1), M["glass"])               # windows band
    B.box((x, y - d * 0.5, 2.95), (3.0, 5.1, 1.1), M["glass"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * 1.95, y + sy * 2.9, 0.85), (0.8, 1.9, 1.7), M["tire"])
            B.box((x + sx * 2.37, y + sy * 2.9, 0.85), (0.06, 0.9, 0.9), M["hub"])
    for sx in (-1, 1):
        B.box((x + sx * 1.4, y + d * 4.52, 1.7), (0.9, 0.08, 0.5), M["headlight"])
        B.box((x + sx * 1.5, y - d * 4.52, 1.7), (0.7, 0.08, 0.45), M["taillight"])
    B.box((x, y + d * 4.55, 1.0), (4.0, 0.15, 0.4), M["frame"])                # bumper
    if winter:
        B.box((x, y - d * 0.5, 3.75), (3.5, 4.7, 0.3), M["snow_cap"])
        B.box((x, y + d * 3.2, 2.35), (3.9, 2.3, 0.22), M["snow_cap"])


def _garland(L, x0, x1, y, z, sag, rng, mats, step=0.9):
    n = int(abs(x1 - x0) / step)
    for k in range(n + 1):
        f = k / n
        L.box((x0 + (x1 - x0) * f, y, z - sag * 4 * f * (1 - f)), (0.2, 0.2, 0.2), rng.choice(mats))


def clock_tower(B, L, y, M, winter):
    B.box((0, y, 11), (12, 12, 22), M["stone"])
    B.box((0, y, 26), (10, 10, 10), M["cream"])
    for k in range(4):                                        # clock faces (no numbers)
        a = k * math.pi / 2
        cx, cy = math.sin(a) * 5.1, y + math.cos(a) * 5.1
        B.box((cx, cy, 26), (6.0 if k % 2 == 0 else 0.2, 0.2 if k % 2 == 0 else 6.0, 6.0), M["clockface"])
    B.cone((0, y, 31), 8.0, 0.0, 12.0, M["roofs"][1], sides=4, rot=math.pi / 4)
    if winter:
        B.cone((0, y, 31.4), 7.0, 0.0, 6.0, M["snow_cap"], sides=4, rot=math.pi / 4)


def falling_snow(n=2600, box=(46.0, 46.0, 26.0), seed=11):
    """Snowflakes in a box that always surrounds the camera (world-anchored, wrapped), drifting down."""
    import random
    import bmesh  # noqa
    rng = random.Random(seed)
    flakes = [(rng.uniform(0, box[0]), rng.uniform(0, box[1]), rng.uniform(0, box[2]), rng.uniform(1.6, 3.2),
               rng.uniform(0, 6.28), rng.uniform(0.045, 0.1)) for _ in range(n)]
    me = bpy.data.meshes.new("snowfall")
    verts, faces = [], []
    for i in range(n):                                        # tiny octahedra: look the same from every side
        o = len(verts)
        verts += [(0, 0, 0)] * 6
        faces += [(o + a, o + b, o + c) for a, b, c in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4),
                                                       (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    me.from_pydata(verts, [], faces)
    m = emit_mat("snowflake", "#f4f8ff", 0.9)
    m["no_haze"] = True
    me.materials.append(m)
    ob = S._link(bpy.data.objects.new("snowfall", me))
    ob.visible_shadow = False
    offs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]

    def hook(frame, data, fr):
        t = frame / float(data.get("fps", 24))
        cx, cy, cz = fr["cam"]["pos"] if fr and fr.get("cam") else (0.0, 20.0, 5.0)
        co = []
        for (x0, y0, z0, spd, ph, sz) in flakes:
            x = x0 + 0.6 * math.sin(t * 0.9 + ph) + 0.5 * t
            z = z0 - spd * t
            x = cx + ((x - cx) % box[0]) - box[0] / 2
            y = cy + ((y0 - cy) % box[1]) - box[1] / 2
            z = max(0.0, cz - 6.0) + (z % box[2])
            if (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 < 6.0:      # never a giant flake on the lens
                sz = 0.0
            for (a, b, c) in offs:
                co += (x + a * sz, y + b * sz, z + c * sz * 1.2)
        me.vertices.foreach_set("co", co)
        me.update()
    S.FRAME_HOOKS.append(hook)
    return ob


def build(rng, lk, winter=True):
    M = dict(
        walls=[mat("vwall%d" % i, c, 0.75) for i, c in enumerate(PASTELS)],
        roofs=[mat("vroof%d" % i, c, 0.7) for i, c in enumerate(ROOFS)],
        cream=mat("vcream", "#f1e6cf", 0.8), beam=mat("vbeam", "#4a3022", 0.7),
        stone=_noise_mat("vstone", "#9c958c", "#bdb6aa", scale=6.0, rough=0.9, bump=0.3),
        brick=mat("vbrick", "#9a4b3c", 0.85), frame=mat("vframe", "#f7f4ee", 0.5),
        doors=[mat("vdoor%d" % i, c, 0.5) for i, c in enumerate(("#a8322d", "#2f5d46", "#2c4a7a", "#6b4630"))],
        brass=mat("vbrass", "#d8b24a", 0.3), pine=mat("vpine", "#24663a", 0.8), red=mat("vred", "#d62c2c", 0.4),
        glass=mat("vglass", "#1f2a3a", 0.15), tire=mat("vtire", "#1b1b1e", 0.8), hub=mat("vhub", "#c7cbd2", 0.3),
        cars=[mat("vcar%d" % i, c, 0.35) for i, c in enumerate(("#c8342b", "#e8e2d0", "#3f8f8f", "#2d4a7a", "#e0a32e"))],
        clockface=emit_mat("vclock", "#fff3d6", 1.6 if winter else 0.3),
        snow_cap=_noise_mat("vsnowcap", "#f2f6ff", "#ffffff", scale=8.0, rough=0.5, bump=0.2),
    )
    if winter:
        M["glows"] = [emit_mat("vglow%d" % i, c, 3.2) for i, c in enumerate(("#ffc96b", "#ffd58a", "#ffb85c"))]
        M["headlight"] = emit_mat("vhead", "#fff6d8", 4.0)
        M["taillight"] = emit_mat("vtail", "#ff3030", 3.0)
        M["bulbs"] = [emit_mat("vbulb%d" % i, c, 9.0) for i, c in enumerate(BULB)]
        M["cbulbs"] = [emit_mat("vcbulb%d" % i, c, 8.0) for i, c in enumerate(COLOR_BULBS)]
    else:
        M["glows"] = [mat("vwin%d" % i, c, 0.1) for i, c in enumerate(("#bfe3f7", "#a9d3ee", "#cfeaf9"))]
        M["headlight"] = mat("vhead", "#f2f2e6", 0.2)
        M["taillight"] = mat("vtail", "#c62828", 0.3)

    # ground: snow (or lawns), the street, sidewalks with curbs
    if winter:
        ground = _noise_mat("vsnow", "#e6eefc", "#ffffff", scale=10.0, rough=0.55, bump=0.25, detail=5)
        road = _noise_mat("vroad", "#c3cede", "#d8e1ee", scale=24.0, rough=0.65, bump=0.15)
        side = _noise_mat("vside", "#dce5f3", "#eef3fb", scale=18.0, rough=0.6, bump=0.15)
        track = mat("vtrack", "#aab6c9", 0.6)
    else:
        ground = S.grass_mat("vgrass")
        road = S.asphalt_mat("vroad")
        side = S.concrete_mat("vside")
        track = mat("vline", "#f2c230", 0.6)
    plane("vground", -900, -900, 900, 900, 0.0, ground)
    G = Batch("vstreet")
    G.box((0, (Y_FAR + Y_NEAR) / 2, 0.02), (2 * ROAD, Y_NEAR - Y_FAR + 60, 0.04), road)
    for sx in (-1, 1):
        G.box((sx * (ROAD + WALK) / 2, (Y_FAR + Y_NEAR) / 2, 0.2), (WALK - ROAD, Y_NEAR - Y_FAR + 60, 0.4), side)
        if winter:                                               # tyre tracks in the snow
            G.box((sx * 2.6, (Y_FAR + Y_NEAR) / 2, 0.05), (1.1, Y_NEAR - Y_FAR + 60, 0.02), track)
    if not winter:                                               # dashed yellow centre line
        for yy in range(int(Y_FAR), int(Y_NEAR), 8):
            G.box((0, yy, 0.05), (0.35, 4.0, 0.02), track)
    G.build()

    # houses on both sides, gables to the street
    B, L = Batch("vhouses"), Batch("vlights")
    for side in (-1, 1):
        y = Y_NEAR
        while y > Y_FAR:
            W = rng.uniform(11.0, 14.0)
            y -= W / 2
            h = House(side, y)
            house(B, L, h, rng, M, winter, W=W)
            gap = rng.uniform(2.5, 5.0)
            if not winter:                                       # front lawn with a picket-fence feel + flowers
                for k in range(int(W / 1.2)):
                    B.box((side * (WALK + 0.6), y - W / 2 + 0.6 + k * 1.2, 1.0), (0.25, 0.35, 2.0), M["frame"])
                B.box((side * (WALK + 0.6), y, 1.6), (0.2, W, 0.25), M["frame"])
            y -= W / 2 + gap
    # garlands across the street (winter) at regular spacing
    if winter:
        for yy in range(int(Y_NEAR) - 20, int(Y_FAR) + 40, -22):
            _garland(L, -FRONT - 0.5, FRONT + 0.5, yy + rng.uniform(-2, 2), 15.5, 2.8, rng, M["bulbs"])
    clock_tower(B, L, Y_FAR - 18.0, M, winter)
    B.build()
    L.build(shadows=False)

    # cars along the curbs, avoiding the acting area near the origin
    C = Batch("vcars")
    for side in (-1, 1):
        for yy in (52.0, 34.0, -30.0, -48.0, -74.0, -98.0, -122.0):
            if rng.random() < 0.8:
                car(C, side * (ROAD - 2.4), yy + rng.uniform(-3, 3), side > 0, rng, M, winter)
    C.build()

    # props: lamps (with a warm light at night), trees, snowmen / flowers
    for yy in range(int(Y_NEAR) - 10, int(Y_FAR), -30):
        for side in (-1, 1):
            x = side * (WALK - 0.7)
            K.place("lamp", (x, yy + side * 6, 0.4), yaw=90 if side > 0 else -90, scale=0.95, occ=True)
            if winter and abs(yy) < 70:
                S.point((x, yy + side * 6, 10.5), "#ffc98a", energy=900.0, radius=0.8)
    if winter:
        K.place("16638069675", (0.0, Y_FAR + 14.0, 0.0), yaw=0, scale=1.25)      # town-square Christmas tree
    else:
        for x in (-6.0, 0.0, 6.0):
            K.place("5003870763", (x, Y_FAR + 14.0, 0.0), yaw=x * 20, scale=2.2)  # leafy trees on the square
    if winter:
        S.point((0.0, Y_FAR + 18.0, 8.0), "#ffd08a", energy=4000.0, radius=3.0)
        for (x, y, yaw) in ((-9.5, -16.0, 30), (9.6, 22.0, -150), (-9.5, 40.0, 60)):
            K.place("11901972106", (x, y, 0.4), yaw=yaw, scale=0.7, occ=True)        # snowmen on the sidewalk
        K.place("112611696733811", (8.8, -20.0, 0.4), yaw=-20, scale=0.5, occ=True)  # presents
    else:
        for yy in range(int(Y_NEAR) - 6, int(Y_FAR), -13):
            for side in (-1, 1):
                K.place("9053621191", (side * (FRONT - 1.0), yy, 0.0), yaw=90 * side, scale=0.7)
    # pines behind the houses (snowy in winter)
    for i in range(90):
        side = rng.choice((-1, 1))
        x = side * rng.uniform(34, 90)
        y = rng.uniform(Y_FAR - 30, Y_NEAR + 10)
        K.place("2620742046" if winter else "5003870763", (x, y, 0.0), yaw=rng.uniform(0, 360),
                scale=rng.uniform(0.5, 0.9) if winter else rng.uniform(0.9, 1.4), shadows=False)

    if winter:
        falling_snow()
    return dict(winter=winter)
