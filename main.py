# makefun anchor d7c6a6561650559e6e2aea66b6358940d839e25e round 34583199
import math
import os
import struct
import zlib

W = 576
H = 1024
BG = (242, 242, 247)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (142, 142, 147)
RED = (255, 59, 48)
BLUE = (0, 122, 255)
GREEN = (52, 199, 89)
SEPARATOR = (229, 229, 234)
PINK = (193, 53, 132)
YOUTUBE_RED = (255, 0, 0)

buf = bytearray(W * H * 3)
for i in range(W * H):
    buf[i * 3] = BG[0]
    buf[i * 3 + 1] = BG[1]
    buf[i * 3 + 2] = BG[2]


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o] = c[0]
        buf[o + 1] = c[1]
        buf[o + 2] = c[2]


def fill_rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        for xx in range(x0, x1):
            buf[o] = c[0]
            buf[o + 1] = c[1]
            buf[o + 2] = c[2]
            o += 3


def rounded_rect(x, y, w, h, r, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            inside = True
            if xx < x + r and yy < y + r:
                dx = x + r - xx - 1
                dy = y + r - yy - 1
                if dx * dx + dy * dy > r * r:
                    inside = False
            elif xx >= x + w - r and yy < y + r:
                dx = xx - (x + w - r)
                dy = y + r - yy - 1
                if dx * dx + dy * dy > r * r:
                    inside = False
            elif xx < x + r and yy >= y + h - r:
                dx = x + r - xx - 1
                dy = yy - (y + h - r)
                if dx * dx + dy * dy > r * r:
                    inside = False
            elif xx >= x + w - r and yy >= y + h - r:
                dx = xx - (x + w - r)
                dy = yy - (y + h - r)
                if dx * dx + dy * dy > r * r:
                    inside = False
            if inside:
                set_px(xx, yy, c)


def fill_circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            dx = xx - cx
            dy = yy - cy
            if dx * dx + dy * dy <= r * r:
                set_px(xx, yy, c)


def fill_ellipse(cx, cy, rx, ry, c):
    for yy in range(cy - ry, cy + ry + 1):
        for xx in range(cx - rx, cx + rx + 1):
            dx = (xx - cx) / rx
            dy = (yy - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                set_px(xx, yy, c)


def fill_triangle_up(x, y, w, h, c):
    for dy in range(h):
        tw = int((dy + 1) * w / h)
        x0 = x + (w - tw) // 2
        fill_rect(x0, y + dy, tw, 1, c)


def fill_triangle_points(p1, p2, p3, c):
    minx = min(p1[0], p2[0], p3[0])
    maxx = max(p1[0], p2[0], p3[0])
    miny = min(p1[1], p2[1], p3[1])
    maxy = max(p1[1], p2[1], p3[1])
    d = (p2[1] - p3[1]) * (p1[0] - p3[0]) + (p3[0] - p2[0]) * (p1[1] - p3[1])
    if d == 0:
        return
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            a = ((p2[1] - p3[1]) * (xx - p3[0]) + (p3[0] - p2[0]) * (yy - p3[1])) / d
            b = ((p3[1] - p1[1]) * (xx - p3[0]) + (p1[0] - p3[0]) * (yy - p3[1])) / d
            cc = 1.0 - a - b
            if a >= 0 and b >= 0 and cc >= 0:
                set_px(xx, yy, c)


FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
}


def text_width(text, scale):
    if len(text) == 0:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, c):
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            cx += 6 * scale
            continue
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale


def draw_text_centered(cx, y, text, scale, c):
    draw_text(cx - text_width(text, scale) // 2, y, text, scale, c)


def draw_text_right(rx, y, text, scale, c):
    draw_text(rx - text_width(text, scale), y, text, scale, c)


# Status bar y 0-48
draw_text(28, 14, "9:41", 3, BLACK)
# signal bars, ascending, baseline y 34
sig_x = 400
for i in range(4):
    bh = 6 + i * 4
    fill_rect(sig_x + i * 8, 34 - bh, 5, bh, BLACK)
# 5G
draw_text(436, 17, "5G", 2, BLACK)
# Wi-Fi fan: 3 arcs above a dot
wcx = 478
wcy = 34
for r in (6, 11, 16):
    for deg in range(205, 336):
        a = math.radians(deg)
        px = int(wcx + r * math.cos(a))
        py = int(wcy + r * math.sin(a))
        fill_rect(px, py, 2, 2, BLACK)
fill_circle(wcx, wcy, 2, BLACK)
# battery outline + 78% fill + nub
fill_rect(504, 17, 32, 2, BLACK)
fill_rect(504, 29, 32, 2, BLACK)
fill_rect(504, 17, 2, 14, BLACK)
fill_rect(534, 17, 2, 14, BLACK)
fill_rect(507, 20, 20, 8, BLACK)
fill_rect(536, 21, 3, 6, BLACK)

# Nav y 56-96
draw_text(28, 64, "< Settings", 2, BLUE)

# Title
draw_text(28, 104, "Screen Time", 6, BLACK)

# Subtitle
draw_text(28, 166, "Weekly Report - Nov 30 to Dec 6", 2, GREY)

# Card 1 x24 w528 y200-336
rounded_rect(24, 200, 528, 136, 24, WHITE)
draw_text(48, 220, "DAILY AVERAGE", 2, GREY)
draw_text(48, 248, "14h 37m", 8, BLACK)
fill_triangle_up(48, 312, 21, 18, RED)
draw_text(75, 310, "312% from last week", 3, RED)

# Card 2 x24 w528 y352-560
rounded_rect(24, 352, 528, 208, 24, WHITE)
draw_text(48, 372, "Daily Usage", 3, BLACK)
hours = [11, 12, 13, 12, 15, 16, 14]
labels = ["11h", "12h", "13h", "12h", "15h", "16h", "14h"]
days = ["M", "T", "W", "T", "F", "S", "S"]
base_y = 520
for i in range(7):
    bx = 48 + i * 66
    bh = (hours[i] * 110 + 8) // 16
    fill_rect(bx, base_y - bh, 44, bh, BLUE)
    draw_text_centered(bx + 22, base_y - bh - 18, labels[i], 2, BLACK)
    draw_text_centered(bx + 22, 530, days[i], 2, GREY)
fill_rect(48, 520, 440, 1, SEPARATOR)

# Card 3 x24 w528 y576-800
rounded_rect(24, 576, 528, 224, 24, WHITE)
draw_text(48, 596, "Most Used", 3, BLACK)
apps = [
    ("TikTok", "9h 41m", BLACK),
    ("Instagram", "2h 03m", PINK),
    ("YouTube", "1h 58m", YOUTUBE_RED),
    ("Messages", "41m", GREEN),
]
row_ys = [632, 672, 712, 752]
for idx in range(4):
    ry = row_ys[idx]
    name, dur, icon_c = apps[idx]
    rounded_rect(48, ry, 36, 36, 8, icon_c)
    if idx == 0:
        # white music note: head ellipse + stem
        fill_ellipse(61, 662 - (662 - ry - 30), 7, 5, WHITE)
        fill_rect(66, ry + 8, 3, 22, WHITE)
        fill_rect(66, ry + 8, 9, 3, WHITE)
    elif idx == 1:
        # white camera: rounded outline, lens circle, dot
        fill_rect(54, ry + 6, 24, 2, WHITE)
        fill_rect(54, ry + 28, 24, 2, WHITE)
        fill_rect(54, ry + 6, 2, 24, WHITE)
        fill_rect(76, ry + 6, 2, 24, WHITE)
        for yy in range(ry + 12, ry + 25):
            for xx in range(60, 73):
                dx = xx - 66
                dy = yy - (ry + 18)
                if 5 <= dx * dx + dy * dy <= 36:
                    set_px(xx, yy, WHITE)
        fill_circle(74, ry + 11, 2, WHITE)
    elif idx == 2:
        # white play triangle
        fill_triangle_points((62, ry + 10), (62, ry + 26), (76, ry + 18), WHITE)
    else:
        # white speech bubble: ellipse + tail
        fill_ellipse(66, ry + 16, 11, 8, WHITE)
        fill_triangle_points((58, ry + 21), (64, ry + 21), (59, ry + 30), WHITE)
    draw_text(100, ry + 11, name, 2, BLACK)
    draw_text_right(528, ry + 11, dur, 2, GREY)
    if idx < 3:
        fill_rect(48, ry + 40, 480, 1, SEPARATOR)

# Card 4 x24 w528 y816-952
rounded_rect(24, 816, 528, 136, 24, WHITE)
fill_rect(288, 832, 1, 72, SEPARATOR)
draw_text(48, 836, "PICKUPS", 2, GREY)
draw_text(48, 862, "847", 5, BLACK)
draw_text(48, 912, "first pickup 12:04 AM", 2, GREY)
draw_text(312, 836, "NOTIFICATIONS", 2, GREY)
draw_text(312, 862, "2,314", 5, BLACK)
draw_text(312, 912, "most from TikTok", 2, GREY)

# Home indicator
rounded_rect(208, 986, 160, 6, 3, BLACK)


def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


raw = bytearray()
for yy in range(H):
    raw.append(0)
    raw.extend(buf[yy * W * 3:(yy + 1) * W * 3])

png = bytearray()
png.extend(b"\x89PNG\r\n\x1a\n")
png.extend(chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)))
png.extend(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
png.extend(chunk(b"IEND", b""))

with open("/output/entry.png", "wb") as f:
    f.write(png)
