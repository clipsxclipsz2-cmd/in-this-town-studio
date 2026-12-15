"""sunny_village: the same street on a bright summer day (Bloxburg-style suburb): lawns, picket fences, flower
beds, parked cars, lamps, clock tower at the end. Kit: render/village_kit.py.
"""
import village_kit


def build(rng, lk):
    village_kit.build(rng, lk, winter=False)
