"""World's Worst Guard Dog: The Snack Heist.

A wordless picture-bounty entry. Writes exactly one square 1024x1024 PNG to
/output/entry.png (or .\\out\\entry.png on Windows). The shipped picture
(picture.jpg beside this file) is the final render: a dopey brown-and-white
guard dog in a blue cap tipping a cookie jar over the kitchen counter, pouring
cookies for a tiny masked grey raccoon that is stuffing its cheeks.

If picture.jpg is missing, a pure-stdlib painter draws the same scene so the
entrypoint still produces a valid image. No text, no network, deterministic.
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
PICTURE = "picture.jpg"
PIX = None


def canvas():
    global PIX
    PIX = bytearray(W * H * 3)
    return PIX


def put(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            PIX[i:i + 3] = bytes(col)
        else:
            k = 1.0 - a
            PIX[i] = int(PIX[i] * k + col[0] * a + 0.5)
            PIX[i + 1] = int(PIX[i + 1] * k + col[1] * a + 0.5)
            PIX[i + 2] = int(PIX[i + 2] * k + col[2] * a + 0.5)


def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            put(x, y, col, a)


def ell(cx, cy, rx, ry, col, a=1.0):
    if rx <= 0 or ry <= 0:
        return
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(max(0, y0), min(H, y1 + 1)):
        dy = (y - cy) / ry
        span = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
        for x in range(max(0, int(cx - span)), min(W, int(cx + span) + 1)):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                put(x, y, col, a)


def cookie(cx, cy, r=22):
    ell(cx, cy, r, r, (198, 142, 86))
    ell(cx, cy, r, r, (232, 184, 122), 0.35)
    for ox, oy, rr in ((-0.35, -0.25, 0.22), (0.35, 0.20, 0.20), (0.10, -0.55, 0.16)):
        ell(cx + ox * r, cy + oy * r, rr * r, rr * r, (98, 60, 32), 0.9)


def paint_fallback():
    canvas()
    # warm wall gradient with a soft counter-top band
    for y in range(H):
        t = y / float(H)
        col = (int(248 - 34 * t), int(228 - 52 * t), int(192 - 56 * t))
        for x in range(W):
            put(x, y, col)
    # window glow top-left, keeps the wall from looking flat
    ell(180, 150, 260, 200, (255, 246, 222), 0.35)
    # counter
    rect(0, 760, W, H, (178, 124, 80))
    rect(0, 760, W, 786, (210, 158, 106))
    rect(0, 786, W, 792, (150, 100, 62), 0.5)

    fur, cream = (176, 108, 58), (250, 240, 218)
    shadow = (120, 78, 46)

    # dog (left, rear up at the counter)
    ell(352, 660, 200, 190, shadow, 0.18)
    ell(348, 646, 176, 168, fur)
    ell(348, 646, 150, 140, (190, 122, 70), 0.6)
    ell(348, 524, 150, 132, fur)                       # head
    ell(286, 386, 54, 72, fur)                         # ears
    ell(410, 386, 54, 72, fur)
    ell(348, 600, 92, 74, cream)                       # muzzle
    ell(348, 566, 28, 22, (42, 32, 32))                # nose
    ell(348, 618, 42, 26, (232, 96, 112))              # tongue
    ell(310, 504, 20, 24, (38, 28, 28))                # happy eyes
    ell(386, 504, 20, 24, (38, 28, 28))
    ell(304, 496, 8, 8, (255, 255, 255), 0.8)          # glints
    ell(380, 496, 8, 8, (255, 255, 255), 0.8)
    # blue guard cap
    ell(348, 402, 118, 74, (58, 92, 162))
    rect(230, 402, 466, 430, (58, 92, 162))
    rect(230, 402, 466, 412, (78, 116, 190), 0.7)
    ell(348, 402, 96, 40, (78, 116, 190), 0.45)

    # tipped cookie jar pouring cookies, held in both paws
    ell(250, 486, 48, 38, fur)                         # left paw
    ell(548, 512, 48, 38, fur)                         # right paw
    ell(400, 430, 120, 92, (206, 230, 240), 0.55)      # jar glow
    rect(286, 330, 452, 512, (200, 226, 238), 0.9)     # jar body
    rect(292, 336, 446, 506, (236, 250, 255), 0.35)
    rect(430, 400, 560, 476, (200, 226, 238), 0.9)     # open mouth
    ell(500, 438, 44, 34, (168, 198, 214), 0.6)
    for cx, cy, r in ((548, 520, 24), (582, 574, 22), (612, 626, 24),
                      (640, 678, 22), (600, 712, 20), (664, 724, 22)):
        cookie(cx, cy, r)

    # tiny masked raccoon (right, stuffing its cheeks)
    grey = (128, 132, 144)
    ell(774, 742, 104, 88, shadow, 0.16)
    ell(770, 736, 94, 86, grey)                        # body
    ell(770, 646, 78, 68, grey)                        # head
    ell(712, 594, 34, 38, grey)                        # ears
    ell(828, 594, 34, 38, grey)
    ell(712, 598, 18, 20, (196, 200, 210), 0.7)
    ell(828, 598, 18, 20, (196, 200, 210), 0.7)
    ell(770, 654, 56, 30, (44, 44, 56))                # mask band
    ell(740, 646, 17, 19, (250, 250, 250))             # eye patches
    ell(800, 646, 17, 19, (250, 250, 250))
    ell(742, 648, 8, 10, (20, 20, 20))                 # eyes
    ell(802, 648, 8, 10, (20, 20, 20))
    ell(770, 698, 40, 32, (238, 228, 216))             # stuffed cheeks
    ell(770, 676, 15, 11, (30, 30, 30))                # nose
    for k in (-1, 0, 1):                               # cheek stripes
        rect(744, 690 + k * 11, 796, 694 + k * 11, (92, 94, 108), 0.55)
    ell(880, 716, 74, 28, grey)                        # striped tail
    rect(896, 700, 918, 734, (74, 76, 90), 0.6)
    rect(930, 702, 952, 732, (74, 76, 90), 0.6)
    # paws full of cookies
    ell(712, 724, 34, 26, (110, 114, 128))
    ell(830, 724, 34, 26, (110, 114, 128))
    cookie(704, 736, 19)
    cookie(838, 740, 19)

    # soft pooled reflection of the falling cookies on the counter
    ell(596, 762, 150, 22, (226, 186, 138), 0.35)
    ell(760, 764, 90, 16, (226, 186, 138), 0.25)

    # jar lid + crumbs + cookies already on the counter
    ell(568, 806, 64, 18, (170, 188, 202))
    ell(568, 800, 50, 12, (206, 222, 234), 0.6)
    for cx, cy, r in ((682, 782, 25), (632, 800, 22), (726, 806, 18),
                      (500, 826, 20), (452, 812, 16)):
        cookie(cx, cy, r)
    for i in range(26):                                # deterministic crumbs
        x = 300 + (i * 137) % 640
        y = 770 + (i * 71) % 200
        ell(x, y, 3, 2, (150, 100, 62), 0.6)
    return PIX


def write_png(path, pixels):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += pixels[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)))
        f.write(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        f.write(chunk(b"IEND", b""))


def output_dir():
    if os.name == "nt":
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    return "/output"


def ship_picture(out_dir):
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), PICTURE)
    if not os.path.isfile(src):
        return None
    with open(src, "rb") as f:
        data = f.read()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    return path


def chmod_644(path):
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    return path


def main():
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    path = ship_picture(out)
    if path is not None:
        kind = "shipped picture"
    else:
        path = os.path.join(out, "entry.png")
        write_png(path, paint_fallback())
        kind = "painted fallback"
    chmod_644(path)
    sys.stdout.write("wrote %s (%d bytes, %s)\n" % (path, os.path.getsize(path), kind))


if __name__ == "__main__":
    main()
