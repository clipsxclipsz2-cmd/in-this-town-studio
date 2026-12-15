"""giant_shoe: a whole town living in and around one gigantic sneaker (saved set; buildings in giant_shoe.json).

Actors stand on a cobblestone plaza around the origin. Behind them (-y) lies the huge shoe, 150 studs long and 40
tall, toe to screen-right: red canvas upper, thick white sole with a dark tread, white toe cap, a blue heel patch,
giant laces across the top and one lace hanging down the side as a rope ladder. Its side is a building: a round
front door up some steps, rows of lit windows with shutters, a balcony, a chimney out of the toe. Houses poke out of
the ankle opening and sit on the toe; cottages, a well and market stalls stand around it on the grass.

Buildings come from the "buildings" list in giant_shoe.json ("z" lifts one onto the shoe; ready-made spots on the
shoe and the ground are listed under "plots"). Shoe shape helpers: top_z(x) is the height of the shoe's top at x.
"""
import math

import medieval_kit as MK
import sets as S
from sets import Batch, plane, mat, _noise_mat

SX, SY, HALF_L = 0.0, -70.0, 75.0          # shoe centre and half length (toe at +x)
SOLE = 9.0                                  # sole height


def u_of(x):
    return (x - SX) / HALF_L


def half_w(x):
    u = max(-1.0, min(1.0, u_of(x)))
    return (21.0 + 5.0 * (u + 1) / 2) * max(0.0, 1 - abs(u) ** 2.6) ** (1 / 2.6)


def top_z(x):
    """Height of the shoe's top line at x (toe low, ankle high)."""
    u = max(-1.0, min(1.0, u_of(x)))
    pts = [(-1.0, 34.0), (-0.85, 40.0), (-0.55, 41.0), (-0.3, 36.0), (0.0, 30.0), (0.4, 23.0), (0.75, 17.0),
           (1.0, 12.0)]
    for (a, za), (b, zb) in zip(pts, pts[1:]):
        if a <= u <= b:
            return za + (zb - za) * (u - a) / (b - a)
    return 12.0


def side_y(x, z):
    """y of the shoe's camera-facing (+y) side at height z (on the upper)."""
    h = top_z(x)
    if z <= SOLE:
        return SY + half_w(x) * 1.04
    s = min(1.0, max(0.0, (z - SOLE) / (h - SOLE))) ** (1 / 0.6)
    return SY + half_w(x) * math.cos(math.asin(min(1.0, s)))


def _loft(B, xs, section, material):
    """Quads between consecutive cross-sections (each a list of (x, y, z) with the same count)."""
    rows = [section(x) for x in xs]
    n = len(rows[0])
    vs, fs = [], []
    for i, row in enumerate(rows):
        vs.extend(row)
        if i:
            o0, o1 = (i - 1) * n, i * n
            for j in range(n - 1):
                fs.append((o0 + j, o0 + j + 1, o1 + j + 1, o1 + j))
    B.poly(vs, fs, material)


def _xs(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]


def _upper_section(x, grow=1.0, th0=0.0, th1=math.pi, n=16):
    hw, h = half_w(x) * grow, top_z(x) + (grow - 1) * 6
    out = []
    for k in range(n + 1):
        th = th0 + (th1 - th0) * k / n
        out.append((x, SY + hw * math.cos(th), SOLE + (h - SOLE) * max(0.0, math.sin(th)) ** 0.6))
    return out


def _sole_section(x, z0, z1, grow):
    hw = half_w(x) * grow
    return [(x, SY - hw, z0), (x, SY - hw, z1), (x, SY + hw, z1), (x, SY + hw, z0), (x, SY - hw, z0)]


def build(rng, lk):
    M = MK.mats()
    night = bool(lk.get("night")) or lk.get("name") in ("night", "dusk")
    plane("gs_grass", -900, -900, 900, 900, 0.0, S.grass_mat("gs_grass"))
    G = Batch("gs_ground")
    cob = MK.cobble_mat("gs_cobble")
    G.cone((0.0, -6.0, 0.0), 26.0, 26.0, 0.07, cob, sides=40)
    G.box((-12.0, -28.0, 0.04), (8.0, 22.0, 0.06), cob)                         # path to the shoe's door
    G.box((0.0, 40.0, 0.04), (8.0, 70.0, 0.06), cob)
    G.box((60.0, -8.0, 0.04), (80.0, 7.0, 0.06), cob)
    G.box((-60.0, -8.0, 0.04), (80.0, 7.0, 0.06), cob)
    G.build()

    canvas = _noise_mat("gs_canvas", "#c9262d", "#dc3a3f", scale=90.0, rough=0.85, bump=0.25, detail=6)
    rubber = mat("gs_rubber", "#f4f1ea", 0.55)
    gum = _noise_mat("gs_gum", "#3a2c26", "#4a3a31", scale=40.0, rough=0.8, bump=0.3)
    heel = mat("gs_heel", "#23439a", 0.7)
    lace = mat("gs_lace", "#fbfaf5", 0.7)
    inside = mat("gs_inside", "#2a1d1d", 0.9)
    xs = _xs(SX - HALF_L + 0.01, SX + HALF_L - 0.01, 60)
    U = Batch("gs_shoe")
    _loft(U, xs, lambda x: _sole_section(x, 0.0, 1.8, 1.05), gum)                # outsole
    _loft(U, xs, lambda x: _sole_section(x, 1.8, SOLE, 1.03), rubber)            # midsole
    for k in range(-6, 7):                                                       # tread blocks peeking out
        x = SX + k * 11.0
        U.box((x, SY + half_w(x) * 1.05 + 0.2, 0.9), (4.5, 0.6, 1.4), gum)
    U.box((SX, SY + half_w(SX) * 1.03 + 0.1, 5.3), (HALF_L * 1.7, 0.3, 0.5), mat("gs_line", "#c9262d", 0.5))
    _loft(U, xs, lambda x: _upper_section(x), canvas)                            # the upper
    toe = [x for x in xs if u_of(x) > 0.62]
    _loft(U, toe, lambda x: _upper_section(x, 1.025, n=16), rubber)              # toe cap
    hl = [x for x in xs if u_of(x) < -0.72]
    _loft(U, hl, lambda x: _upper_section(x, 1.02, 0.0, math.pi * 0.35, n=6), heel)   # heel patch (camera side)
    _loft(U, hl, lambda x: _upper_section(x, 1.02, math.pi * 0.65, math.pi, n=6), heel)
    # ankle opening: a dark oval on top + padded collar ring
    cx0, cx1 = SX - HALF_L * 0.78, SX - HALF_L * 0.33
    ccx, crx = (cx0 + cx1) / 2, (cx1 - cx0) / 2
    ring = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        x = ccx + crx * math.cos(a)
        ring.append((x, SY + half_w(x) * 0.62 * math.sin(a), top_z(ccx) + 0.15))
    U.poly(ring, [tuple(range(24))], inside)
    for k in range(24):
        a = 2 * math.pi * k / 24
        x = ccx + (crx + 1.0) * math.cos(a)
        U.box((x, SY + (half_w(x) * 0.62 + 1.0) * math.sin(a), top_z(ccx) + 0.4), (3.2, 2.0, 1.6), heel,
              yaw=math.degrees(a) + 90)
    # tongue sticking up in front of the opening, pull tab at the heel
    U.box((cx1 + 3.0, SY, top_z(cx1) + 3.0), (5.0, half_w(cx1) * 1.0, 9.0), canvas, yaw=0)
    U.box((cx1 + 3.0, SY, top_z(cx1) + 7.6), (5.4, half_w(cx1) * 1.05, 0.8), rubber)
    U.box((SX - HALF_L + 1.0, SY, 42.5), (1.2, 6.0, 6.0), heel)
    # laces across the top (eyelets + crossing laces), one lace hanging down the side as a rope ladder
    for k in range(7):
        x = cx1 + 6.0 + k * 6.5
        hw, h = half_w(x), top_z(x)
        zt = SOLE + (h - SOLE) * math.sin(math.radians(55)) ** 0.6
        for sg in (-1, 1):
            U.box((x, SY + sg * hw * 0.57, zt + 0.3), (1.6, 1.6, 0.8), M["iron"])
        U.box((x + 1.6, SY, h + 0.9), (1.3, hw * 1.25, 0.9), lace, yaw=12 if k % 2 else -12)
    lx = cx1 + 6.0 + 6 * 6.5
    for sg in (-1, 1):                                                           # bow loops
        U.box((lx + 4.0, SY + sg * 5.0, top_z(lx) + 2.0), (1.2, 9.0, 1.2), lace, yaw=sg * 25)
    LX = 18.0                                                                    # the hanging lace ladder
    y_top = side_y(LX, top_z(LX) - 2.0)
    for sx in (-1.6, 1.6):
        for k in range(9):
            z = 1.0 + k * (top_z(LX) - 3.0) / 9
            U.box((LX + sx, side_y(LX + sx, z) + 1.4, z + 1.2), (1.0, 1.0, (top_z(LX) - 3.0) / 9 + 0.3), lace)
    for k in range(1, 9):
        z = 1.0 + k * (top_z(LX) - 3.0) / 9
        U.box((LX, side_y(LX, z) + 1.5, z), (4.2, 0.8, 0.5), M["wood"])
    U.build()

    # the shoe as a house: door, steps, windows, balcony, chimney, sign
    H = Batch("gs_house")
    DX = -12.0
    dy = side_y(DX, SOLE + 0.5)
    H.box((DX, dy + 1.4, SOLE / 2), (12.0, 2.8, SOLE), M["plinth"])            # porch on the sole
    for k in range(5):
        H.box((DX, dy + 3.6 + k * 1.3, SOLE - 1.6 - k * 1.8), (8.0, 1.3, 1.8), M["plinth"])
    for k in range(5):
        H.box((DX, dy + 3.0 + k * 1.3, (SOLE - 1.6 - k * 1.8) / 2), (8.0, 1.3, SOLE - 1.6 - k * 1.8), M["plinth"])
    dz = SOLE + 4.0
    for k in range(14):                                                          # round-topped door + frame
        a = math.pi * k / 13
        H.box((DX + 3.2 * math.cos(a), side_y(DX, dz + 2.0) + 0.6, dz + 1.8 + 3.2 * math.sin(a)), (1.0, 1.2, 1.0),
              M["timber"])
    for sg in (-1, 1):
        H.box((DX + sg * 3.2, side_y(DX, dz) + 0.6, dz), (0.9, 1.2, 7.6), M["timber"])
    H.box((DX, side_y(DX, dz) + 0.5, dz - 0.2), (5.6, 1.0, 7.6), M["door"][2])
    H.box((DX, side_y(DX, dz) + 1.0, dz + 3.6), (2.0, 0.4, 2.0), M["door"][2])
    H.box((DX + 1.8, side_y(DX, dz) + 1.1, dz), (0.4, 0.3, 0.4), M["gold"])
    glow = M["glow"] if night else M["glass"]
    for (x, z) in ((-50.0, 14.0), (-38.0, 14.0), (-26.0, 14.0), (2.0, 14.0), (16.0, 22.0) if False else (14.0, 14.0),
                   (32.0, 14.0), (48.0, 12.5), (-50.0, 24.0), (-38.0, 25.0), (-24.0, 25.0), (-8.0, 23.5),
                   (6.0, 21.0), (-44.0, 33.0), (-30.0, 33.0)):
        if z > top_z(x) - 3.5:
            continue
        y = side_y(x, z)
        H.box((x, y + 0.3, z), (4.0, 1.2, 3.8), M["frame"])
        H.box((x, y + 0.75, z), (3.2, 0.6, 3.0), M["glow"] if (night or (x + z) % 3 < 1) else M["glass"])
        H.box((x, y + 1.0, z), (0.3, 0.4, 3.0), M["frame"])
        H.box((x, y + 1.0, z), (3.2, 0.4, 0.3), M["frame"])
        for sg in (-1, 1):
            H.box((x + sg * 2.8, y + 0.6, z), (1.6, 0.4, 3.9), M["shutter"][int(abs(x)) % 4])
        H.box((x, y + 1.1, z - 2.3), (4.6, 1.4, 0.4), M["frame"])
    bx, bz = -32.0, 21.0                                                         # balcony with railing
    by = side_y(bx, bz)
    H.box((bx, by + 2.0, bz - 2.4), (12.0, 4.0, 0.6), M["plank"])
    for k in range(9):
        H.box((bx - 5.6 + k * 1.4, by + 3.8, bz - 1.2), (0.3, 0.3, 2.0), M["wood"])
    H.box((bx, by + 3.8, bz - 0.1), (12.0, 0.4, 0.3), M["wood"])
    for sg in (-1, 1):
        H.box((bx + sg * 5.5, by + 2.0, bz - 3.6), (0.4, 3.6, 0.4), M["wood"])
    MK.chimney(MK.Fr(52.0, SY + 4.0), H, M, 0, 0, top_z(52.0) - 2.0, 9.0)
    H.box((DX, side_y(DX, 22.0) + 0.9, 22.0 + 4.6), (10.0, 0.4, 2.4), M["sign"])
    H.build()
    from sets_school import text
    text("SHOE TOWN", (DX, side_y(DX, 22.0) + 1.2, 26.6), 1.4, "#ffd23f", rot=(math.radians(90), 0, 0))

    # buildings from the json (on and around the shoe) + this video's extras
    MK.build_list(MK.specs_for("giant_shoe", lk), rng, "gs_buildings", night=night)
    # lamps around the plaza, trees around everything
    lamps = []
    for (x, y) in ((-20.0, 12.0), (20.0, 12.0), (-24.0, -18.0), (24.0, -18.0)):
        P = Batch("gs_post")
        P.box((x, y, 3.0), (0.35, 0.35, 6.0), M["iron"])
        P.box((x, y, 6.2), (0.9, 0.9, 0.9), M["flame"] if night else M["glass"])
        S.occluder(P.build(), pad=0.2)
        lamps.append((x, y, 7.0))
    MK.night_lights(lk, lamps + [(DX, side_y(DX, 14.0) + 4.0, 16.0)], energy=600.0)

    def clear(x, y):
        if abs(x - SX) < HALF_L + 12 and abs(y - SY) < 40:
            return False
        if math.hypot(x, y + 6) < 60 or abs(x) < 8:
            return False
        return True
    MK.scatter_trees(rng, 110, 60, 240, clear)
    hill = _noise_mat("gs_hill", "#5f9a4a", "#78b05a", scale=3.0, rough=0.95)
    Hh = Batch("gs_hills")
    for i in range(14):
        a = 2 * math.pi * i / 14 + rng.uniform(-0.15, 0.15)
        r = rng.uniform(260, 360)
        Hh.cone((math.cos(a) * r, math.sin(a) * r, 0.0), rng.uniform(60, 110), rng.uniform(10, 25),
                rng.uniform(28, 60), hill, sides=12)
    Hh.build(shadows=False)
