"""World's Worst Guard Dog: The Snack Heist.

A wordless picture-bounty entry: writes one square 1024x1024 image to
/output/entry.png. The shipped picture (picture.jpg beside this file) is the
final render: a goofy guard dog beaming with dopey pride as it tips a cookie
jar over and pours cookies onto the kitchen counter for a tiny masked raccoon
that is stuffing its cheeks, instead of guarding the house.

If the picture file is missing, a pure-stdlib painter draws the same scene
from scratch so the entrypoint still produces a valid image.
"""
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024
PICTURE_NAMES = ("picture.jpg", "picture.png")
PIX = None


def new_canvas():
    global PIX
    PIX = bytearray(W * H * 3)
    return PIX


def put(x, y, col, a=1.0):
    if x < 0 or y < 0 or x >= W or y >= H:
        return
    i = (y * W + x) * 3
    if a >= 1.0:
        PIX[i] = col[0]
        PIX[i + 1] = col[1]
        PIX[i + 2] = col[2]
    else:
        k = 1.0 - a
        PIX[i] = int(PIX[i] * k + col[0] * a)
        PIX[i + 1] = int(PIX[i + 1] * k + col[1] * a)
        PIX[i + 2] = int(PIX[i + 2] * k + col[2] * a)


def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            put(x, y, col, a)


def ellipse(cx, cy, rx, ry, col, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(x, y, col, a)


def cookie(cx, cy, r=22):
    ellipse(cx, cy, r, r, (196, 140, 84))
    ellipse(cx - r // 3, cy - r // 4, 5, 5, (96, 58, 30))
    ellipse(cx + r // 3, cy + r // 5, 5, 5, (96, 58, 30))
    ellipse(cx + r // 6, cy - r // 2, 4, 4, (96, 58, 30))


def paint_fallback():
    new_canvas()
    # warm kitchen wall + counter
    for y in range(H):
        t = y / H
        for x in range(W):
            put(x, y, (int(246 - 30 * t), int(226 - 46 * t), int(190 - 50 * t)))
    rect(0, 780, 1024, 1024, (176, 122, 78))
    rect(0, 780, 1024, 800, (206, 152, 102))

    # the dog: chunky brown-and-white mutt on its hind legs at the counter
    fur = (176, 108, 58)
    cream = (250, 238, 214)
    ellipse(360, 640, 180, 170, fur)           # body
    ellipse(360, 520, 150, 130, fur)           # head
    ellipse(300, 380, 54, 70, fur)             # ear
    ellipse(420, 380, 54, 70, fur)             # ear
    ellipse(360, 600, 88, 70, cream)           # muzzle
    ellipse(328, 500, 22, 26, (40, 30, 30))    # closed happy eye
    ellipse(392, 500, 22, 26, (40, 30, 30))
    ellipse(360, 570, 26, 20, (40, 30, 30))    # nose
    ellipse(360, 612, 40, 24, (232, 96, 110))  # tongue
    rect(310, 300, 410, 360, (60, 92, 160))    # blue guard cap
    ellipse(360, 300, 60, 34, (60, 92, 160))

    # dog front paws holding a tipped glass cookie jar, pouring cookies out
    ellipse(520, 520, 46, 36, fur)
    ellipse(250, 470, 46, 36, fur)
    rect(240, 330, 400, 500, (206, 230, 240), 0.85)   # jar body (tipped)
    rect(244, 330, 396, 500, (230, 246, 252), 0.35)
    rect(380, 400, 520, 470, (206, 230, 240), 0.85)   # jar mouth opened wide
    # stream of cookies falling toward the counter
    for i, (cx, cy) in enumerate(((540, 500), (570, 560), (600, 610), (630, 660), (600, 690), (650, 720))):
        cookie(cx, cy)

    # the tiny masked raccoon on the counter, cheeks stuffed
    grey = (128, 130, 142)
    ellipse(760, 730, 92, 84, grey)            # body
    ellipse(760, 640, 76, 66, grey)            # head
    ellipse(704, 590, 34, 36, grey)            # ear
    ellipse(816, 590, 34, 36, grey)            # ear
    ellipse(760, 648, 50, 30, (44, 44, 56))    # black mask band
    ellipse(732, 640, 16, 18, (250, 250, 250))
    ellipse(788, 640, 16, 18, (250, 250, 250))
    ellipse(734, 642, 7, 9, (20, 20, 20))
    ellipse(790, 642, 7, 9, (20, 20, 20))
    ellipse(760, 690, 34, 28, (236, 226, 214))  # stuffed cheeks
    ellipse(760, 670, 14, 10, (30, 30, 30))
    ellipse(860, 710, 70, 26, grey)            # striped tail
    cookie(700, 700, 20)
    # the jar lid lying on the counter
    ellipse(560, 800, 60, 18, (170, 186, 200))
    # the dog's tail wagging in a happy blur behind it
    ellipse(200, 700, 46, 110, fur, 0.55)
    ellipse(176, 690, 34, 90, fur, 0.35)
    # raccoon cheek stripes and a few crumbs
    for k in (-1, 0, 1):
        rect(736, 684 + k * 10, 784, 688 + k * 10, (90, 90, 104), 0.6)
    cookie(720, 760, 18)
    # a couple of cookies already on the counter
    cookie(680, 770, 24)
    cookie(630, 790, 22)
    return PIX


def write_png(path, pixels):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += pixels[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    comp = zlib.compress(bytes(raw), 9)
    with open(path, "wb") as f:
        f.write(sig)
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", comp))
        f.write(chunk(b"IEND", b""))


def output_dir():
    if os.name == "nt":
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    return "/output"


def ship_picture(out_dir):
    here = os.path.dirname(os.path.abspath(__file__))
    for name in PICTURE_NAMES:
        src = os.path.join(here, name)
        if os.path.isfile(src):
            with open(src, "rb") as f:
                data = f.read()
            path = os.path.join(out_dir, "entry.png")
            with open(path, "wb") as f:
                f.write(data)
            try:
                os.chmod(path, 0o644)
            except OSError:
                pass
            return path, len(data)
    return None


def main():
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    shipped = ship_picture(out)
    if shipped is not None:
        path, size = shipped
        sys.stdout.write("wrote %s (%d bytes, shipped picture)\n" % (path, size))
        return
    pixels = paint_fallback()
    path = os.path.join(out, "entry.png")
    write_png(path, pixels)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    sys.stdout.write("wrote %s (%d bytes, painted fallback)\n" % (path, os.path.getsize(path)))


if __name__ == "__main__":
    main()
