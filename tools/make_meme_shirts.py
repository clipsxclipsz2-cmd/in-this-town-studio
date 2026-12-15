"""Original clothing templates (Roblox classic 585x559) for two studio characters:

    huss  - "Huss": royal-blue basketball jersey with HUSS 00 on the chest, blue shorts-style pants
    neil  - "No-Pain Neil": charcoal hoodie with a pocket and a white plaster patch, dark jeans

    python tools/make_meme_shirts.py   -> assets/generated/clothes/<name>_shirt.png, <name>_pants.png
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "generated", "clothes")
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf")
W, H = 585, 559
TORSO_FRONT = (231, 74, 359, 202)
TORSO_BACK = (427, 74, 555, 202)


def template(base):
    return Image.new("RGBA", (W, H), base)


def text_c(d, box, s, size, fill):
    f = ImageFont.truetype(FONT, size)
    x0, y0, x1, y1 = box
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    d.text(((x0 + x1 - (r - l)) / 2 - l, (y0 + y1 - (b - t)) / 2 - t), s, font=f, fill=fill)


def huss():
    blue, white, navy = "#1F4FD8", "#FFFFFF", "#0F2A7A"
    s = template(blue)
    d = ImageDraw.Draw(s)
    x0, y0, x1, y1 = TORSO_FRONT
    d.polygon([(x0 + 40, y0), (x1 - 40, y0), ((x0 + x1) / 2, y0 + 26)], fill=navy)      # v-neck
    d.rectangle((x0, y1 - 10, x1, y1), fill=navy)
    text_c(d, (x0, y0 + 28, x1, y0 + 70), "HUSS", 30, white)
    text_c(d, (x0, y0 + 68, x1, y1 - 12), "00", 40, white)
    bx0, by0, bx1, by1 = TORSO_BACK
    text_c(d, (bx0, by0 + 10, bx1, by0 + 45), "HUSS", 26, white)
    text_c(d, (bx0, by0 + 45, bx1, by1 - 10), "00", 52, white)
    for x in (0, 300):                                         # sleeve trim on both arm areas
        d.rectangle((x, 355, x + 285, 365), fill=white)
    p = template(blue)
    dp = ImageDraw.Draw(p)
    for x in (217, 308, 19, 406):                              # white side stripes down each leg block
        dp.rectangle((x, 355, x + 8, 559), fill=white)
    dp.rectangle((0, 470, W, 559), fill="#E9C9A0")              # skin below the "shorts"
    return s, p


def neil():
    hood, dark, pocket = "#3A3F45", "#26292D", "#2F3338"
    s = template(hood)
    d = ImageDraw.Draw(s)
    x0, y0, x1, y1 = TORSO_FRONT
    d.rounded_rectangle((x0 + 22, y0 + 74, x1 - 22, y1 - 12), 10, fill=pocket, outline=dark, width=3)  # pocket
    d.line(((x0 + x1) / 2 - 12, y0 + 4, (x0 + x1) / 2 - 12, y0 + 44), fill="#D9D9D9", width=3)      # strings
    d.line(((x0 + x1) / 2 + 12, y0 + 4, (x0 + x1) / 2 + 12, y0 + 44), fill="#D9D9D9", width=3)
    d.rectangle((x0 + 20, y0 + 30, x0 + 52, y0 + 46), fill="#F3EDE2", outline="#C9BFAF", width=2)   # plaster
    d.line((x0 + 36, y0 + 30, x0 + 36, y0 + 46), fill="#C9BFAF", width=2)
    p = template("#2B3A55")                                     # dark jeans
    dp = ImageDraw.Draw(p)
    dp.rectangle((0, 520, W, 559), fill="#EDEDED")              # white sneakers
    return s, p


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("huss", huss), ("neil", neil)):
        s, p = fn()
        s.save(os.path.join(OUT, name + "_shirt.png"))
        p.save(os.path.join(OUT, name + "_pants.png"))
        print("made", name)
