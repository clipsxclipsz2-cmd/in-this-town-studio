"""castle_courtyard: inside a stone castle (saved set; metadata + building list in castle_courtyard.json).

Actors stand on the cobblestone courtyard around the origin. Behind them (-y): the well, then the great keep with
corner turrets, banners, torches and a big double door up a flight of steps. Curtain walls with crenellations and
round towers close the courtyard on the left, right and back; the gatehouse with its portcullis is behind the
camera (+y, seen in reverse shots). Timber-frame buildings (blacksmith, stable, tavern, bakery, shops, houses) line
both side walls and market stalls stand at the edges of the courtyard: all of them come from the "buildings" list
in the json, so add or move buildings there (kinds: render/medieval_kit.py). Day by default; LOOK=dusk / night work
(torches and forges light up).
"""
import math

import medieval_kit as MK
import sets as S
import sets_school as K
from sets import Batch, plane, _noise_mat

X_W, Y_BACK, Y_FRONT, WALL_H = 64.0, -90.0, 78.0, 18.0


def build(rng, lk):
    M = MK.mats()
    night = bool(lk.get("night")) or lk.get("name") in ("night", "dusk")
    plane("cc_grass", -900, -900, 900, 900, 0.0, S.grass_mat("cc_grass"))
    G = Batch("cc_cobble")
    G.box((0, (Y_BACK + Y_FRONT) / 2, 0.03), (2 * X_W, Y_FRONT - Y_BACK, 0.06), MK.cobble_mat("cc_cobble"))
    G.box((0, 6.0, 0.07), (10.0, 140.0, 0.04), MK.cobble_mat("cc_path", "#a59c8f", "#c4baa9", "#5f574d", 0.8))
    G.build()

    B = Batch("cc_castle")
    yf = MK.keep(B, 0.0, -62.0, 44.0, 28.0, 30.0, M)
    # curtain walls + towers
    for sx in (-1, 1):
        MK.curtain_wall(B, (sx * X_W, Y_BACK), (sx * X_W, Y_FRONT), WALL_H, 5.0, M)
        MK.curtain_wall(B, (sx * X_W, Y_FRONT), (sx * 17.0, Y_FRONT), WALL_H, 5.0, M)
    MK.curtain_wall(B, (-X_W, Y_BACK), (X_W, Y_BACK), WALL_H, 5.0, M)
    for (x, y, r) in ((-X_W, Y_BACK, 7.5), (X_W, Y_BACK, 7.5), (-X_W, Y_FRONT, 7.0), (X_W, Y_FRONT, 7.0),
                      (-X_W, -8.0, 6.0), (X_W, -8.0, 6.0)):
        MK.round_tower(B, x, y, r, WALL_H + 10.0, M, roof=True, banner=M["banner"][int(abs(x + y)) % 3])
    MK.gatehouse(B, 0.0, Y_FRONT, M, yaw=180.0)
    # wall walk stairs (left wall), banners and torches on the inner wall faces
    for k in range(12):
        B.box((-X_W + 4.0, -50.0 + k * 1.4, 0.75 + k * 1.5), (3.0, 1.4, 1.5), M["stone_dark"])
    for sx in (-1, 1):
        for y in (-70.0, 50.0):
            MK.hanging_banner(B, sx * (X_W - 2.6), y, WALL_H - 1.5, 3.0, 8.0, M["banner"][1 if sx > 0 else 2], M,
                              yaw=90.0 * sx)
    MK.hanging_banner(B, -26.0, Y_BACK + 2.6, WALL_H - 1.5, 3.0, 8.0, M["banner"][2], M)
    MK.hanging_banner(B, 26.0, Y_BACK + 2.6, WALL_H - 1.5, 3.0, 8.0, M["banner"][1], M)
    torches = [(-5.2, yf + 0.6, 5.9), (5.2, yf + 0.6, 5.9)]
    for sx in (-1, 1):
        for y in (-40.0, 25.0, 60.0):
            MK.torch(B, sx * (X_W - 2.7), y, 6.5, M, yaw=90)
            torches.append((sx * (X_W - 3.2), y, 7.4))
    # distant hills over the walls (the castle sits in green country)
    hill = _noise_mat("cc_hill", "#5f9a4a", "#78b05a", scale=3.0, rough=0.95)
    for i in range(14):
        a = 2 * math.pi * i / 14 + rng.uniform(-0.15, 0.15)
        r = rng.uniform(260, 360)
        B.cone((math.cos(a) * r, math.sin(a) * r, 0.0), rng.uniform(60, 110), rng.uniform(10, 25),
               rng.uniform(28, 60), hill, sides=12)
    B.build()

    # props in the courtyard (own batches: hidden if they would block the hero)
    P = Batch("cc_props")
    for (x, y) in ((-42.0, -34.0), (-40.0, -36.5), (44.0, -38.0), (41.0, 22.0), (-44.0, 46.0)):
        MK.barrel(MK.Fr(x, y), P, M, 0, 0)
    for (x, y, s) in ((-46.0, -16.0, 1.6), (-44.5, -18.0, 1.2), (46.0, 4.0, 1.4)):
        P.box((x, y, s / 2), (s, s, s), M["wood"], yaw=rng.uniform(0, 40))
    P.build()
    occ = []
    for (x, y, yaw) in ((-30.0, 30.0, 70.0), (34.0, -46.0, 20.0)):
        b = Batch("cc_cart%d" % len(occ))
        MK.b_cart(MK.Fr(x, y, 0, yaw), b, M, rng, {})
        occ.append(b)
    for (x, y) in ((24.0, 34.0), (28.0, 36.0)):                         # training dummies + archery target
        b = Batch("cc_dummy%d" % len(occ))
        b.box((x, y, 2.0), (0.4, 0.4, 4.0), M["timber"])
        b.box((x, y, 3.6), (2.6, 0.4, 0.4), M["timber"])
        b.box((x, y, 3.0), (1.4, 1.0, 2.0), M["hay"])
        b.box((x, y, 4.4), (0.9, 0.9, 0.9), M["hay"])
        occ.append(b)
    b = Batch("cc_target")
    f = MK.Fr(36.0, 46.0, 0, -150.0)
    for k, mm in enumerate((M["cloth"][5], M["cloth"][0], M["cloth"][5], M["cloth"][2])):
        f.disc_x(b, (0.1 * k, 0, 3.0), 2.0 - 0.5 * k, 0.3, mm)
    f.box(b, (-0.6, 1.2, 1.4), (0.3, 0.3, 3.0), M["timber"])
    f.box(b, (-0.6, -1.2, 1.4), (0.3, 0.3, 3.0), M["timber"])
    occ.append(b)
    for b in occ:
        S.occluder(b.build(), pad=0.3)

    # buildings from the json (+ this video's extras)
    MK.build_list(MK.specs_for("castle_courtyard", lk), rng, "cc_buildings", night=night)
    # scenery outside the walls
    MK.scatter_trees(rng, 60, 110, 220, lambda x, y: True)
    MK.night_lights(lk, torches)
