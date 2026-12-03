#!/usr/bin/env python3
"""news-image-20261203 -- front page summing up Thursday 3 December 2026.

Stdlib only: no Pillow, no third-party packages, no network, no fonts
from disk. The PNG is encoded by hand (zlib + struct + CRC32) and all
text is drawn from a small bitmap glyph set defined below, each glyph
drawn on a 5-wide by 7-tall grid of my own design.
"""

import math
import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (179, 38, 30)
GREY = (120, 110, 96)
LIGHT = (232, 226, 212)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# Each glyph: 7 strings of 5 characters, '#' = ink pixel, '.' = empty.
# Designed here from scratch on a 5x7 grid.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "&": (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
}

CHAR_W = 5
CHAR_H = 7


def text_width(text, scale):
    """Pixel width of text at the given integer scale (1px gap)."""
    if not text:
        return 0
    return len(text) * (CHAR_W * scale + 1) - 1


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = colour[0]
            self.px[i + 1] = colour[1]
            self.px[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = colour[0]
                self.px[i + 1] = colour[1]
                self.px[i + 2] = colour[2]

    def rect(self, x, y, w, h, colour, thick=1):
        self.fill_rect(x, y, w, thick, colour)
        self.fill_rect(x, y + h - thick, w, thick, colour)
        self.fill_rect(x, y, thick, h, colour)
        self.fill_rect(x + w - thick, y, thick, h, colour)

    def hline(self, x, y, w, colour, thick=1):
        self.fill_rect(x, y, w, thick, colour)

    def vline(self, x, y, h, colour, thick=1):
        self.fill_rect(x, y, thick, h, colour)

    def filled_circle(self, cx, cy, r, colour):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                self._set(xx, cy + dy, colour)

    def circle_outline(self, cx, cy, r, colour):
        for a in range(360):
            rad = a * math.pi / 180.0
            self._set(cx + int(r * math.cos(rad)),
                      cy + int(r * math.sin(rad)), colour)

    def draw_char(self, ch, x, y, scale, colour):
        glyph = GLYPHS.get(ch, GLYPHS["?"])
        for row in range(CHAR_H):
            line = glyph[row]
            for col in range(CHAR_W):
                if line[col] == "#":
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, colour)

    def draw_text(self, text, x, y, scale, colour):
        cx = x
        for ch in text:
            self.draw_char(ch, cx, y, scale, colour)
            cx += CHAR_W * scale + 1
        return cx

    def draw_text_centred(self, text, cx, y, scale, colour):
        x = cx - text_width(text, scale) // 2
        self.draw_text(text, x, y, scale, colour)
        return x

    def paragraph(self, text, x, y, scale, colour, max_width, leading=None):
        if leading is None:
            leading = CHAR_H * scale + 4
        yy = y
        for line in wrap_text(text, scale, max_width):
            self.draw_text(line, x, yy, scale, colour)
            yy += leading
        return yy


# ---------------------------------------------------------------- PNG
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter byte: none
        start = y * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    Path(path).write_bytes(png)
    os.chmod(path, 0o644)


# ---------------------------------------------------------------- layout
MX = 36            # left/right margin
CW = W - 2 * MX    # content width = 952


def draw_masthead(c):
    y = 40
    c.draw_text_centred("THE WORLD IN ONE PAGE", W // 2, y, 5, INK)
    y += 5 * 7 + 16
    c.hline(MX, y, CW, INK, 3)
    y += 10
    c.draw_text_centred("THURSDAY 3 DECEMBER 2026", W // 2, y, 3, RED)
    y += 3 * 7 + 12
    c.draw_text_centred("FIVE STORIES THAT DEFINED THE DAY", W // 2, y, 2, GREY)
    y += 2 * 7 + 14
    c.hline(MX, y, CW, INK, 2)
    return y + 14


def draw_train(c, x, y, w):
    """Simple armoured-train motif: three cars, windows, wheels."""
    car_h = 34
    car_w = (w - 16) // 3
    for i in range(3):
        cx = x + i * (car_w + 8)
        c.fill_rect(cx, y, car_w, car_h, INK)
        c.fill_rect(cx + 8, y + 7, car_w - 16, 10, PAPER)
        c.fill_rect(cx + 6, y + 22, car_w - 12, 4, RED)
    for i in range(3):
        cx = x + i * (car_w + 8)
        c.filled_circle(cx + 14, y + car_h + 8, 6, INK)
        c.filled_circle(cx + car_w - 14, y + car_h + 8, 6, INK)
    c.hline(x, y + car_h + 16, w, INK, 2)


def draw_timeline(c, x, y, w):
    c.draw_text("NORTH KOREAN STATE VISITS", x, y, 2, INK)
    yy = y + 26
    c.hline(x + 10, yy + 6, w - 20, INK, 2)
    c.filled_circle(x + 10, yy + 7, 7, RED)
    c.filled_circle(x + w - 10, yy + 7, 7, RED)
    c.draw_text("1982", x, yy + 22, 2, INK)
    c.draw_text("2026", x + w - 44, yy + 22, 2, INK)
    c.draw_text_centred("44 YEARS APART", x + w // 2, yy + 22, 2, RED)
    return yy + 48


def draw_lead(c, y):
    box_h = 312
    c.fill_rect(MX, y, CW, box_h, WHITE)
    c.rect(MX, y, CW, box_h, INK, 2)
    inner = MX + 24
    top = y + 18
    c.draw_text("LEAD STORY", inner, top, 2, RED)
    c.draw_text("KIM JONG UN IN BEIJING", inner, top + 26, 4, INK)
    c.draw_text("FIRST STATE VISIT IN 44 YEARS", inner, top + 26 + 36, 3, RED)
    body_y = top + 26 + 36 + 34
    left_w = 540
    c.paragraph(
        "NORTH KOREAN LEADER KIM JONG UN MADE HIS FIRST STATE "
        "VISIT TO CHINA, THE FIRST BY A NORTH KOREAN LEADER SINCE "
        "KIM IL SUNG IN 1982. HE WAS GREETED WITH A 21-GUN SALUTE "
        "AND TALKS WITH XI JINPING AT THE GREAT HALL OF THE PEOPLE.",
        inner, body_y, 2, INK, left_w)
    # Right column: timeline above, train below.
    rx = inner + left_w + 28
    rw = MX + CW - 24 - rx
    ty = draw_timeline(c, rx, body_y - 6, rw)
    c.draw_text("BY ARMOURED TRAIN - 7TH VISIT SINCE 2011",
                rx, ty + 6, 1, GREY)
    draw_train(c, rx, ty + 34, rw)
    # Bottom strip fills the lead box and states the visit's timing.
    c.hline(inner, y + box_h - 40, CW - 48, GREY, 1)
    c.draw_text("ARRIVED BY ARMOURED TRAIN ON 1 DECEMBER - VISIT CONTINUES ON THURSDAY",
                inner, y + box_h - 28, 2, GREY)
    return y + box_h


def draw_panel(c, x, y, w, h, tag, headline, body, motif):
    c.fill_rect(x, y, w, h, WHITE)
    c.rect(x, y, w, h, INK, 2)
    inner = x + 18
    top = y + 14
    c.draw_text(tag, inner, top, 2, RED)
    hy = top + 24
    for line in wrap_text(headline, 3, w - 36):
        c.draw_text(line, inner, hy, 3, INK)
        hy += 3 * 7 + 5
    # Small geometric motif at the bottom-right corner, where the
    # body copy never reaches (it keeps clear of the headline).
    mx = x + w - 56
    my = y + h - 52
    if motif == "coin":
        c.filled_circle(mx + 18, my + 18, 17, RED)
        c.draw_text("$", mx + 12, my + 9, 2, WHITE)
    elif motif == "house":
        c.fill_rect(mx, my + 16, 36, 20, INK)
        c.fill_rect(mx + 4, my + 20, 8, 8, PAPER)
        c.fill_rect(mx + 24, my + 20, 8, 8, PAPER)
        c.hline(mx - 2, my + 16, 40, RED, 3)
    elif motif == "boat":
        c.fill_rect(mx, my + 22, 36, 10, INK)
        c.vline(mx + 18, my + 2, 20, INK, 2)
        c.fill_rect(mx + 20, my + 4, 12, 12, RED)
        c.hline(mx - 4, my + 36, 44, GREY, 2)
    elif motif == "chip":
        c.fill_rect(mx + 4, my + 4, 28, 28, INK)
        c.fill_rect(mx + 12, my + 12, 12, 12, RED)
        c.hline(mx, my + 12, 36, INK, 2)
        c.hline(mx, my + 24, 36, INK, 2)
    c.paragraph(body, inner, hy + 6, 2, INK, w - 36)


def draw_grid(c, y):
    gap = 20
    pw = (CW - gap) // 2
    ph = 184
    panels = [
        ("OBITUARY", "BUFFETT DIES AT 96",
         "WARREN BUFFETT, THE ORACLE OF OMAHA, DIED AGED 96. "
         "HE LED BERKSHIRE HATHAWAY FOR SIX DECADES.", "coin"),
        ("WEST BANK", "ISRAEL RAZES 6 OUTPOSTS",
         "ISRAELI FORCES DEMOLISHED SIX SETTLER OUTPOSTS NEAR "
         "RAMALLAH AND ARRESTED 13 PEOPLE.", "house"),
        ("DISASTER", "BOAT SINKS OFF MAURITANIA",
         "A MIGRANT BOAT CARRYING 395 PEOPLE CAPSIZED OFF "
         "MAURITANIA. 224 DIED AND 171 SURVIVED.", "boat"),
        ("WASHINGTON", "HUANG FACES SENATE TODAY",
         "NVIDIA CHIEF JENSEN HUANG FACES A PUBLIC SENATE "
         "HEARING TODAY ON AI CHIPS REACHING CHINA.", "chip"),
    ]
    for i, (tag, head, body, motif) in enumerate(panels):
        px = MX + (i % 2) * (pw + gap)
        py = y + (i // 2) * (ph + gap)
        draw_panel(c, px, py, pw, ph, tag, head, body, motif)
    return y + 2 * ph + gap


def draw_ticker(c, y):
    band_h = 44
    c.fill_rect(MX, y, CW, band_h, RED)
    text = ("MICHAEL CAINE DIES AT 93 - GERMANY PLANS 6.7BN-EURO "
            "SPACE DEFENCE - RUSSIAN STRIKES KILL 8 IN KYIV")
    # Auto-fit: shrink scale until the single line fits the band.
    scale = 2
    while scale > 1 and text_width(text, scale) > CW - 24:
        scale -= 1
    tx = MX + (CW - text_width(text, scale)) // 2
    ty = y + (band_h - CHAR_H * scale) // 2
    c.draw_text(text, tx, ty, scale, WHITE)
    return y + band_h


def draw_footer(c, y):
    c.draw_text_centred("SOURCES: REUTERS - CNN - AP - WSJ - BBC",
                        W // 2, y + 12, 2, GREY)
    c.draw_text_centred("THE WORLD IN ONE PAGE - 3 DECEMBER 2026",
                        W // 2, y + 12 + 22, 1, GREY)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)

    c = Canvas(W, H, PAPER)
    c.rect(20, 20, W - 40, H - 40, INK, 2)

    y = draw_masthead(c)
    y = draw_lead(c, y)
    y = draw_grid(c, y + 16)
    y = draw_ticker(c, y + 16)
    draw_footer(c, y + 4)

    write_png(c, out_path)


if __name__ == "__main__":
    main()
