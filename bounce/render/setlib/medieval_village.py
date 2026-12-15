"""medieval_village: an old storybook village around a cobblestone square (saved set; buildings in the json).

Actors stand on the round cobblestone square around the origin. Behind them (-y): the stone well and two market
stalls, then the chapel with its steeple at the end of the square. Thatched cottages, timber houses, the tavern,
the bakery, a shop and the blacksmith ring the square, cobbled lanes lead out left, right, back and toward the
camera. Out in the country: a windmill, crop fields, fences, haystacks and trees. Every building comes from the
"buildings" list in medieval_village.json (add or move them there; kinds in render/medieval_kit.py).
"""
import math

import medieval_kit as MK
import sets as S
from sets import Batch, plane, mat


def build(rng, lk):
    M = MK.mats()
    night = bool(lk.get("night")) or lk.get("name") in ("night", "dusk")
    plane("mv_grass", -900, -900, 900, 900, 0.0, S.grass_mat("mv_grass"))
    cob = MK.cobble_mat("mv_cobble")
    G = Batch("mv_ground")
    G.cone((0.0, -10.0, 0.0), 34.0, 34.0, 0.07, cob, sides=40)                 # the square
    G.box((0.0, 0.0, 0.04), (260.0, 9.0, 0.06), cob)                           # lanes out
    G.box((0.0, -60.0, 0.04), (9.0, 100.0, 0.06), cob)
    G.box((0.0, 45.0, 0.04), (9.0, 70.0, 0.06), cob)
    dirt = mat("mv_dirt", "#8a6a45", 0.95)
    G.box((-60.0, -95.0, 0.03), (5.0, 60.0, 0.04), dirt)                       # farm track to the windmill
    G.build()

    # fields with crop rows and fences
    F = Batch("mv_fields")
    crop = [mat("mv_crop0", "#6fae3a", 0.9), mat("mv_crop1", "#d9b54a", 0.9)]
    soil = mat("mv_soil", "#6b4c32", 0.95)
    for (cx, cy, w, d, c) in ((-100.0, -70.0, 50.0, 36.0, 0), (-100.0, -115.0, 50.0, 36.0, 1),
                              (95.0, -80.0, 56.0, 40.0, 1), (100.0, 40.0, 50.0, 40.0, 0)):
        F.box((cx, cy, 0.05), (w, d, 0.1), soil)
        for k in range(int(d / 3)):
            F.box((cx, cy - d / 2 + 1.5 + k * 3, 0.5), (w - 2, 1.4, 0.9), crop[c])
        for (a, b) in (((cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2)), ((cx - w / 2, cy + d / 2), (cx + w / 2, cy + d / 2)),
                       ((cx - w / 2, cy - d / 2), (cx - w / 2, cy + d / 2)), ((cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2))):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            for k in range(int(L / 3) + 1):
                u = k / max(1, int(L / 3))
                F.box((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 0.9), (0.4, 0.4, 1.8), M["timber"])
            F.box(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1.3), (L, 0.25, 0.3), M["wood"], yaw=yaw)
            F.box(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.7), (L, 0.25, 0.3), M["wood"], yaw=yaw)
    F.build()
    # distant hills
    H = Batch("mv_hills")
    hill = S._noise_mat("mv_hill", "#5f9a4a", "#78b05a", scale=3.0, rough=0.95)
    for i in range(14):
        a = 2 * math.pi * i / 14 + rng.uniform(-0.15, 0.15)
        r = rng.uniform(260, 360)
        H.cone((math.cos(a) * r, math.sin(a) * r, 0.0), rng.uniform(60, 110), rng.uniform(10, 25),
               rng.uniform(28, 60), hill, sides=12)
    H.build(shadows=False)

    MK.build_list(MK.specs_for("medieval_village", lk), rng, "mv_buildings", night=night)
    for (x, y) in ((-12.0, -30.0), (-10.5, -31.5), (14.0, -32.0), (-22.0, 18.0)):
        bb = Batch("mv_barrel")
        MK.barrel(MK.Fr(x, y), bb, M, 0, 0)
        S.occluder(bb.build(), pad=0.2)

    def clear(x, y):
        if math.hypot(x, y + 10) < 75:
            return False
        if abs(y) < 8 or (abs(x) < 8 and y < 80):                              # keep lanes open
            return False
        return not any(abs(x - cx) < w / 2 + 3 and abs(y - cy) < d / 2 + 3 for (cx, cy, w, d) in
                       ((-100, -70, 50, 36), (-100, -115, 50, 36), (95, -80, 56, 40), (100, 40, 50, 40)))
    MK.scatter_trees(rng, 120, 70, 240, clear)
    lamps = []
    for (x, y) in ((-7.0, 22.0), (7.0, 22.0), (-26.0, -4.5), (26.0, -4.5), (-6.0, -44.0), (6.0, -44.0)):
        P = Batch("mv_post")
        P.box((x, y, 3.0), (0.35, 0.35, 6.0), M["iron"])
        P.box((x, y, 6.2), (0.9, 0.9, 0.9), M["flame"] if night else M["glass"])
        S.occluder(P.build(), pad=0.2)
        lamps.append((x, y, 7.0))
    MK.night_lights(lk, lamps, energy=500.0)
