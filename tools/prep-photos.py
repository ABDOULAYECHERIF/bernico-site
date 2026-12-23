# -*- coding: utf-8 -*-
"""Cut the web-size model photographs from the client originals.

    python tools/prep-photos.py

Reads _originals/boat-images (git-ignored, from the client's Drive folder
"Boat Images", 23 Dec 2026) and writes assets/models/<slug>/. This file is the
record of which original each published frame came from and how it was cropped.
Max 2400 px, JPEG quality 82; EXIF (including GPS) is not carried over.
"""
import os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageOps

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "_originals", "boat-images", "Leisure")
OUT = os.path.join(ROOT, "assets", "models")

# (output, original, (top, bottom) crop in source pixels or None for the full frame)
P = "FTX 27/6P5A%s-LRSE2K.jpg"
JOBS = [
    ("vc35/01.jpg", "VC 35/d4989a55-9655-4cd1-824d-dc95a6dab6aa.jpg", None),
    ("vc35/02.jpg", "VC 35/f2f9d84a-4be5-4c8e-8e2d-43498cba581e.jpg", (780, 2048)),
    ("vc35/03.jpg", "VC 35/a8bb4a3a-b5de-4350-a322-ad885263f6f1.jpg", None),
    ("vc35/04.jpg", "VC 35/e230be43-0623-4078-aa80-3fdeb335b14f.jpg", None),
    ("vc35/05.jpg", "VC 35/968d2188-ccba-4cd3-a11c-5324088e118e.jpg", None),
    ("vc35/06.jpg", "VC 35/82449e85-bffd-4fa1-b0e7-0ec8468f9242.jpg", None),
    ("vc35/07.jpg", "VC 35/5b40a79a-ca03-4cc2-9984-26842788506d.JPG", None),
    ("vc35/08.jpg", "VC 35/fa94c0e7-6096-489c-84ef-c4efd36697b3.JPG", None),

    # The FTX27 set is all upright detail work, so the wide slots are crops.
    ("ftx27/01.jpg", P % "5782", (520, 1853)),
    ("ftx27/02.jpg", P % "5824", None),
    ("ftx27/03.jpg", P % "5602", (650, 2000)),
    ("ftx27/04.jpg", P % "5592", (1300, 2800)),
    ("ftx27/05.jpg", P % "5722", (750, 2250)),
    ("ftx27/06.jpg", P % "5815", (600, 2100)),
    ("ftx27/07.jpg", P % "5563", (1100, 2600)),
    ("ftx27/08.jpg", P % "5751", (200, 1700)),
    ("ftx27/09.jpg", P % "5605", (900, 2400)),

    # Only the boat lettered "RX10". The same folder holds a second, unlettered
    # RIB with orange-striped engines (IMG_7001-7009); it is not used.
    ("rx10/13.jpg", "RX10/start page picture.jpg", None),
    ("rx10/14.jpg", "RX10/d7208db3-2129-4338-925a-d238f30090f0.jpg", None),
    ("rx10/15.jpg", "RX10/f5c89d25-3d75-4e69-9070-19febc668eda.jpg", None),
    ("rx10/16.jpg", "RX10/ee700d30-85d6-412f-9b49-eb07821d2a44.jpg", None),
    ("rx10/17.jpg", "RX10/IMG_6988.jpg", None),
    ("rx10/18.jpg", "RX10/IMG_6999.JPG", None),

    ("f1-xtreme/16.jpg", "F1 Xtreme/IMG_5656.jpg", (900, 3150)),

    ("f2-xtreme/03.jpg", "F2 Xtreme/F2_DRIESSEN_2025.34.png", None),
    ("f2-xtreme/05.jpg", "F2 Xtreme/F2_DRIESSEN_2025.36.png", None),
    ("f2-xtreme/06.jpg", "F2 Xtreme/F2_DRIESSEN_2025.35.png", None),
]


def save(im, rel):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.thumbnail((2400, 2400), Image.LANCZOS)
    im.convert("RGB").save(path, quality=82, optimize=True, progressive=True)
    print("%-20s %dx%d %d KB" % (rel, *im.size, os.path.getsize(path) // 1024))


def photo(job):
    rel, src, crop = job
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, src))).convert("RGB")
    if crop:
        im = im.crop((0, crop[0], im.width, crop[1]))
    save(im, rel)


def studio(size, centre, glow, edge):
    """A plain backdrop: one soft light at `centre`, falling off to `edge`."""
    w, h = size
    r = Image.radial_gradient("L").resize((int(w * 1.7), int(h * 1.7)), Image.BICUBIC)
    x, y = int(r.width / 2 - centre[0] * w), int(r.height / 2 - centre[1] * h)
    r = r.crop((x, y, x + w, y + h))
    return Image.composite(Image.new("RGB", size, edge), Image.new("RGB", size, glow), r)


def renders():
    # F2: a transparent render with a white glow baked in; keep only the boat.
    f2 = Image.open(os.path.join(SRC, "F2 Xtreme", "F2_DRIESSEN_2025.12.png"))
    f2.putalpha(f2.getchannel("A").point(lambda v: max(0, min(255, (v - 235) * 13))))
    size = (2400, 1500)

    hero = studio(size, (.56, .45), (92, 98, 104), (14, 15, 17))
    boat = f2.resize((1840, 1149), Image.LANCZOS)
    hero.paste(boat, (420, 90), boat)
    save(hero, "f2-xtreme/01.jpg")

    stick = studio((1280, 1600), (.5, .45), (92, 98, 104), (14, 15, 17))
    stick.paste(f2, (-420, 0), f2)
    save(stick, "f2-xtreme/02.jpg")

    top = Image.new("RGB", f2.size, "white")
    top.paste(f2, (0, 0), f2)
    save(top, "f2-xtreme/04.jpg")

    # RXP14: one side-on render, near-black on flat grey (225), so multiplying
    # it over the backdrop keeps the boat and drops the grey.
    rx = Image.open(os.path.join(SRC, "RXP14", "RXP_14.46.png")).convert("RGB")
    rx = rx.point(lambda v: min(255, int(v * 255 / 224))).resize((1960, 1242), Image.LANCZOS)
    sheet = Image.new("RGB", size, "white")
    sheet.paste(rx, (300, -170))
    save(ImageChops.multiply(studio(size, (.53, .38), (214, 219, 223), (52, 56, 60)), sheet),
         "rxp14/01.jpg")


if __name__ == "__main__":
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(photo, JOBS))
    renders()
