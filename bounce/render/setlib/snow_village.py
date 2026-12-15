"""snow_village: snowy Christmas village street at night (built from the reference frames in reference/).

Pastel and half-timber houses with glowing windows and string lights, snow on every roof and car, garlands across
the street, a big tree and clock tower at the far end, snow falling around the camera. Kit: render/village_kit.py.
"""
import village_kit


def build(rng, lk):
    village_kit.build(rng, lk, winter=True)
