"""Builds the series' main character, GREEN HAT KID, without Roblox installed:

    python tools/make_green_hat_kid.py            -> assets/avatars_classic/greenhat/ (use avatar "greenhat")

Character bible (reference/prompts/master_prompt_in_this_town.txt): classic blocky Roblox avatar, lime-green hooded
beanie shaped like a cute three-eyed alien with two pointed ear flaps and a small antenna, bright lime-green
t-shirt, black pants, black shoes, peach-yellow skin, simple decal face (big eyes, small mouth).

Body: an existing classic R6 body (avatar "red") with its texture atlas repainted face by face (shirt on the torso
and upper arms, skin below the sleeves, black pants and shoes). Beanie: a procedural mesh in head space, coloured
from a tiny palette texture.
"""
import json
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "avatars_classic", "red")
DST = os.path.join(ROOT, "assets", "avatars_classic", "greenhat")

SKIN = "#F2C06A"          # peach-yellow
SHIRT = "#7DDB2F"         # bright lime
SHIRT_DK = "#62B824"
PANTS = "#17171B"
SHOES = "#0B0B0D"
PALETTE = dict(lime=(0, "#86E03A"), brim=(1, "#5DB02A"), white=(2, "#FFFFFF"), black=(3, "#121214"),
               glow=(4, "#C2FF6B"), inner=(5, "#3F8F1E"))


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ------------------------------------------------------------------ body texture
def _raster_split(img, pts, ys, cut, above, below):
    """Fill a UV polygon (fan-triangulated) pixel by pixel: colour by the interpolated body height y."""
    px = img.load()
    A, B = hexrgb(above) + (255,), hexrgb(below) + (255,)
    for k in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[0], pts[k], pts[k + 1]
        h0, h1, h2 = ys[0], ys[k], ys[k + 1]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        for yy in range(int(min(y0, y1, y2)) - 1, int(max(y0, y1, y2)) + 2):
            for xx in range(int(min(x0, x1, x2)) - 1, int(max(x0, x1, x2)) + 2):
                cx, cy = xx + 0.5, yy + 0.5
                a = ((y1 - y2) * (cx - x2) + (x2 - x1) * (cy - y2)) / den
                b = ((y2 - y0) * (cx - x2) + (x0 - x2) * (cy - y2)) / den
                c = 1 - a - b
                if min(a, b, c) < -0.02:
                    continue
                if 0 <= xx < img.width and 0 <= yy < img.height:
                    px[xx, yy] = A if a * h0 + b * h1 + c * h2 > cut else B


def paint_body(avatar):
    W, H = 2048, 1024
    img = Image.new("RGBA", (W, H), hexrgb(SKIN) + (255,))
    dr = ImageDraw.Draw(img)
    for pname, p in avatar["parts"].items():
        if p["texture"] != "body.png":
            continue
        v, uv = np.array(p["verts"]), np.array(p["uvs"])
        for f in p["faces"]:
            ys = v[list(f), 1]
            y = ys.mean()
            yspan = ys.max() - ys.min()
            if pname == "Torso":
                col = SHIRT
            elif "Arm" in pname:
                # sleeve on the top third; side faces span the whole arm, so split them below
                col = None if yspan > 0.2 else (SHIRT if y > 0.1 else SKIN)
            else:  # legs
                col = SHOES if y < -0.75 and yspan < 0.5 else PANTS
            pts = [(uv[i][0] * W, uv[i][1] * H) for i in f]
            if col:
                dr.polygon(pts, fill=hexrgb(col))
            else:
                _raster_split(img, pts, [v[i][1] for i in f], 0.1, SHIRT, SKIN)
    # soft fabric shading noise so the shirt is not flat plastic
    rng = np.random.default_rng(3)
    arr = np.array(img).astype(np.float32)
    noise = Image.fromarray((rng.normal(0, 1, (H // 8, W // 8)) * 40 + 128).clip(0, 255).astype(np.uint8))
    noise = np.array(noise.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)
    arr[..., :3] *= (1.0 + (noise[..., None] - 128) / 128 * 0.06)
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


# ------------------------------------------------------------------ beanie mesh (head space: x right, y up, -z front)
class Mesh:
    def __init__(self):
        self.v, self.n, self.uv, self.f = [], [], [], []

    def add(self, verts, normals, faces, color):
        o = len(self.v)
        k, _ = PALETTE[color]
        u = (k + 0.5) / len(PALETTE)
        self.v += [list(map(float, p)) for p in verts]
        self.n += [list(map(float, q)) for q in normals]
        self.uv += [[u, 0.5]] * len(verts)
        self.f += [[o + a for a in face] for face in faces]

    def ellipsoid(self, c, r, color, lat=(-90, 90), seg=24, rings=14, rot=None):
        verts, norms, faces = [], [], []
        l0, l1 = math.radians(lat[0]), math.radians(lat[1])
        for i in range(rings + 1):
            phi = l0 + (l1 - l0) * i / rings
            for j in range(seg):
                th = 2 * math.pi * j / seg
                d = np.array([math.cos(phi) * math.cos(th), math.sin(phi), math.cos(phi) * math.sin(th)])
                p = d * r
                nrm = d / np.array(r)
                if rot is not None:
                    p, nrm = rot @ p, rot @ nrm
                verts.append(np.array(c) + p)
                norms.append(nrm / (np.linalg.norm(nrm) or 1))
        for i in range(rings):
            for j in range(seg):
                a, b = i * seg + j, i * seg + (j + 1) % seg
                faces.append([a, b, b + seg])
                faces.append([a, b + seg, a + seg])
        self.add(verts, norms, faces, color)

    def cone(self, base, tip, r, color, seg=14):
        base, tip = np.array(base, float), np.array(tip, float)
        ax = tip - base
        ax_n = ax / np.linalg.norm(ax)
        t1 = np.cross(ax_n, [0, 0, 1.0])
        if np.linalg.norm(t1) < 1e-3:
            t1 = np.cross(ax_n, [1.0, 0, 0])
        t1 /= np.linalg.norm(t1)
        t2 = np.cross(ax_n, t1)
        verts, norms, faces = [], [], []
        for j in range(seg):
            th = 2 * math.pi * j / seg
            d = math.cos(th) * t1 + math.sin(th) * t2
            verts.append(base + d * r)
            norms.append(d)
        verts.append(tip)
        norms.append(ax_n)
        for j in range(seg):
            faces.append([j, (j + 1) % seg, seg])
        self.add(verts, norms, faces, color)

    def cylinder(self, a, b, r, color, seg=10):
        a, b = np.array(a, float), np.array(b, float)
        ax = (b - a) / np.linalg.norm(b - a)
        t1 = np.cross(ax, [0, 0, 1.0])
        t1 /= np.linalg.norm(t1)
        t2 = np.cross(ax, t1)
        verts, norms, faces = [], [], []
        for end in (a, b):
            for j in range(seg):
                th = 2 * math.pi * j / seg
                d = math.cos(th) * t1 + math.sin(th) * t2
                verts.append(end + d * r)
                norms.append(d)
        for j in range(seg):
            k = (j + 1) % seg
            faces += [[j, k, seg + k], [j, seg + k, seg + j]]
        self.add(verts, norms, faces, color)


def beanie():
    m = Mesh()
    # hood dome over the top of the head (head half-size 0.6); bottom edge sits above the eyebrows
    m.ellipsoid((0, 0.34, 0.02), (0.69, 0.6, 0.69), "lime", lat=(-6, 90), seg=32, rings=16)
    # rolled brim ring
    for k in range(28):
        th = 2 * math.pi * k / 28
        m.ellipsoid((0.7 * math.cos(th), 0.31, 0.02 + 0.7 * math.sin(th)), (0.1, 0.08, 0.1), "brim", seg=8, rings=5)
    # hood sides that come down over the ears (the "hooded" part)
    for sx in (-1, 1):
        m.ellipsoid((sx * 0.62, -0.02, 0.16), (0.13, 0.38, 0.36), "lime", seg=14, rings=8)
    # three alien eyes on the front of the dome (front = -z)
    for (x, y, s) in ((-0.3, 0.66, 0.15), (0.0, 0.78, 0.17), (0.3, 0.66, 0.15)):
        z = -math.sqrt(max(0.0, 0.69 ** 2 * (1 - x * x / 0.69 ** 2 - (y - 0.34) ** 2 / 0.6 ** 2))) - 0.02
        m.ellipsoid((x, y, z), (s, s, s * 0.7), "white", seg=16, rings=10)
        m.ellipsoid((x, y - 0.01, z - s * 0.6), (s * 0.5, s * 0.55, s * 0.3), "black", seg=12, rings=8)
        m.ellipsoid((x + s * 0.22, y + s * 0.25, z - s * 0.85), (s * 0.14, s * 0.14, s * 0.08), "white", seg=8,
                    rings=5)
    # two pointed ear flaps, up and out
    for sx in (-1, 1):
        m.cone((sx * 0.5, 0.72, 0.05), (sx * 0.95, 1.3, 0.05), 0.2, "lime", seg=16)
        m.cone((sx * 0.52, 0.76, 0.0), (sx * 0.88, 1.2, -0.02), 0.11, "inner", seg=12)
    # antenna with a glowing ball
    m.cylinder((0, 0.92, 0.02), (0.05, 1.32, 0.02), 0.035, "brim")
    m.ellipsoid((0.055, 1.37, 0.02), (0.09, 0.09, 0.09), "glow", seg=12, rings=8)
    return m


def main():
    if os.path.exists(DST):
        shutil.rmtree(DST)
    os.makedirs(DST)
    av = json.load(open(os.path.join(SRC, "avatar.json")))
    av["name"] = "greenhat"
    av["parts"]["Head"]["color"] = [c / 255 for c in hexrgb(SKIN)]
    paint_body(av).save(os.path.join(DST, "body.png"))
    # face: big-eyed classic decal on the peach-yellow head
    face_src = os.path.join(ROOT, "assets", "generated", "faces_classic", "neutral.png")
    Image.open(face_src).save(os.path.join(DST, "face.png"))
    pal = Image.new("RGBA", (len(PALETTE) * 8, 8))
    for name, (k, col) in PALETTE.items():
        pal.paste(hexrgb(col) + (255,), (k * 8, 0, k * 8 + 8, 8))
    pal.save(os.path.join(DST, "acc_alien_beanie.png"))
    b = beanie()
    av["accessories"] = [dict(id="alien_beanie", name="Alien Beanie", part="Head", texture="acc_alien_beanie.png",
                              tint=[1.0, 1.0, 1.0], verts=b.v, normals=b.n, uvs=b.uv, faces=b.f)]
    json.dump(av, open(os.path.join(DST, "avatar.json"), "w"))
    spec = dict(name="greenhat", role="GREEN HAT KID: the series narrator (lime alien beanie, lime tee, black pants)",
                height=1.0, body_colors={k: SKIN for k in ("head", "torso", "left_arm", "right_arm", "left_leg",
                                                             "right_leg")},
                face="assets/generated/faces_classic/happy.png", accessories=[], built_by="tools/make_green_hat_kid.py")
    json.dump(spec, open(os.path.join(ROOT, "avatars_classic", "greenhat.json"), "w"), indent=2)
    print("Green Hat Kid ->", DST)


if __name__ == "__main__":
    main()
