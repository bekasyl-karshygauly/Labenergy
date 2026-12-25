# -*- coding: utf-8 -*-
"""
Dev tool: draws the icons of the site (icons/*.png): the lit lamp from the workshop over the bench,
in front of the tiled wall. The lamp is rendered from its own 3D model by make_pics.py.

    python assemble.py && python make_icons.py

Needs playwright (with Chrome installed) and Pillow. The site itself does not need it.
"""
import base64
import io
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import make_pics

HERE = os.path.dirname(os.path.abspath(__file__))
N = 1024        # everything is drawn at this size and made smaller afterwards
WALL, SEAM, LINE = (58, 166, 160), (50, 151, 145), (20, 42, 48)
WOOD, WOOD_EDGE, WOOD_LOW = (184, 116, 54), (214, 154, 90), (143, 85, 34)


def scene(lamp, size, foot):
    """wall, light, bench and the outlined lamp; size is the height of the lamp, foot is where it stands"""
    im = Image.new('RGB', (N, N), WALL)
    d = ImageDraw.Draw(im)
    top = foot - 46
    for row, y in enumerate(range(top % 190 - 190, top, 190)):
        d.rectangle((0, y - 5, N, y + 4), fill=SEAM)
        for x in range(-190 if row % 2 else 0, N, 380):
            d.rectangle((x + 185, y, x + 194, y + 190), fill=SEAM)
    w = round(size * lamp.width / lamp.height)
    pic = lamp.resize((w, size), Image.LANCZOS)
    x, y = (N - w) // 2, foot - size + 12
    bulb = (N // 2, y + round(size * .215))                 # the middle of the glass
    for k, colour in ((.62, (96, 188, 172)), (.44, (156, 211, 170))):
        r = size * k
        ring = Image.new('L', (N, N), 0)
        ImageDraw.Draw(ring).ellipse((bulb[0] - r, bulb[1] - r, bulb[0] + r, bulb[1] + r), fill=255)
        im.paste(colour, (0, 0), ring)
    d.rectangle((0, top, N, N), fill=WOOD)
    d.rectangle((0, top, N, top + 26), fill=WOOD_EDGE)
    d.ellipse((N // 2 - w * .42, foot - 22, N // 2 + w * .42, foot + 40), fill=WOOD_LOW)
    solid = Image.new('L', (N, N), 0)
    solid.paste(pic.getchannel('A').point(lambda v: 255 if v > 30 else 0), (x, y))
    im.paste(LINE, (0, 0), solid.filter(ImageFilter.MaxFilter(23)).filter(ImageFilter.GaussianBlur(2)))
    im.paste((255, 255, 255), (0, 0), solid)
    glass = solid.copy()
    ImageDraw.Draw(glass).rectangle((0, y + round(size * .47), N, N), fill=0)
    im.paste((255, 203, 51), (0, 0), glass)                 # the glass is full of light
    im.paste(pic, (x, y), pic)
    return im


def framed(im, r=210, b=44):
    """rounded corners and the thick border of the panels of the site"""
    big = Image.new('L', (N, N), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, N - 1, N - 1), r, fill=255)
    hole = Image.new('L', (N, N), 0)
    ImageDraw.Draw(hole).rounded_rectangle((b, b, N - 1 - b, N - 1 - b), r - b, fill=255)
    out = Image.new('RGBA', (N, N), LINE + (0,))
    out.paste(im, (0, 0), hole)
    out.paste(LINE + (255,), (0, 0), ImageChops.subtract(big, hole))
    return out


def main():
    raw = make_pics.render(['lamp'])['lamp-on']['u']
    lamp = Image.open(io.BytesIO(base64.b64decode(raw.split(',')[1]))).convert('RGBA')
    lamp = lamp.crop(lamp.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox())
    any_ = framed(scene(lamp, 760, 880))
    full = scene(lamp, 620, 812)        # phones cut the corners off: the lamp stays in the middle
    for name, im, px in [('icon-192', any_, 192), ('icon-512', any_, 512), ('maskable-512', full, 512), ('apple-180', full, 180)]:
        im = im.resize((px, px), Image.LANCZOS)
        im.quantize(256, method=Image.Quantize.FASTOCTREE if im.mode == 'RGBA' else Image.Quantize.MEDIANCUT).save(
            os.path.join(HERE, 'icons', name + '.png'), optimize=True)
        print(name, os.path.getsize(os.path.join(HERE, 'icons', name + '.png')) // 1024, 'KB')


if __name__ == '__main__':
    main()
