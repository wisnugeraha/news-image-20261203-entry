#!/usr/bin/env python3
"""news-image-20261203 entry (Python 3.13, Pillow only, no network).

Draws a newspaper front page summing up the world news of Thursday
3 December 2026: one lead (Kim Jong Un's state visit to China) plus a
2x2 grid (Warren Buffett dies at 96; Israel demolishes six settler
outposts in the West Bank; a migrant boat capsizes off Mauritania;
Nvidia chief Jensen Huang faces a public Senate hearing), with a
ticker of three further stories from the same day.

Date audit (browser.search, news vertical, 3 Dec 2026): the stories
above are the ones dominating the Reuters world-news summary dated
3 December 2026 — the news cycle of that day. Their underlying events
fall on 1–2 December (Kim arrived in Beijing on Tuesday 1 Dec, the
visit continuing through Thursday; Buffett and Caine died Tuesday
1 Dec; the West Bank demolitions, the Germany space package, the
migrant-boat toll of 224 and the Syria determination were reported
Wednesday 2 Dec). The one event that is itself on 3 December is
Huang's public Senate hearing, at 10:00 ET on Thursday 3 December,
and his written statement for it, submitted on 3 December, which
drops his earlier claim that Nvidia complied with export controls.
No wording in the image claims a 1–2 December event happened on
3 December: the masthead names the paper's day, and the Huang panel
says the hearing is "today".

The program writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png
outside the grader): a 1024x1024 PNG under 1 MiB. Two runs produce
byte-identical output: fixed text, fixed geometry, no timestamps,
no randomness, no network.

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (179, 38, 30)
MUTED = (90, 85, 74)
RULE = (180, 172, 156)
PANEL_BG = (255, 252, 244)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, spacing=4):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def motif_coin(draw, x, y, s):
    """A coin with a dollar sign (Buffett / business)."""
    draw.ellipse([x, y, x + s, y + s], outline=INK, width=3)
    draw.ellipse([x + s * 0.14, y + s * 0.14, x + s * 0.86, y + s * 0.86],
                 outline=MUTED, width=2)
    draw.text((x + s * 0.32, y + s * 0.16), "$",
              font=font(SANS_BOLD, int(s * 0.62)), fill=RED)


def motif_house_crack(draw, x, y, s):
    """A house split by a crack (demolished outposts)."""
    draw.polygon([(x, y + s * 0.38), (x + s / 2, y),
                  (x + s, y + s * 0.38)], outline=INK, width=3)
    draw.rectangle([x + s * 0.1, y + s * 0.38, x + s * 0.9, y + s],
                   outline=INK, width=3)
    draw.line([(x + s * 0.55, y + s * 0.05), (x + s * 0.42, y + s * 0.38),
               (x + s * 0.58, y + s * 0.62), (x + s * 0.45, y + s * 0.95)],
              fill=RED, width=4)


def motif_boat(draw, x, y, s):
    """A small boat on waves (migrant crossing)."""
    draw.polygon([(x, y + s * 0.45), (x + s, y + s * 0.45),
                  (x + s * 0.82, y + s * 0.72), (x + s * 0.18, y + s * 0.72)],
                 outline=INK, width=3)
    draw.line([(x + s * 0.5, y + s * 0.45), (x + s * 0.5, y + s * 0.05)],
              fill=INK, width=3)
    draw.polygon([(x + s * 0.5, y + s * 0.08), (x + s * 0.82, y + s * 0.32),
                  (x + s * 0.5, y + s * 0.32)], fill=RED)
    for wy in (y + s * 0.82, y + s * 0.94):
        draw.line([(x, wy), (x + s * 0.25, wy - 5), (x + s * 0.5, wy),
                   (x + s * 0.75, wy - 5), (x + s, wy)],
                  fill=MUTED, width=3)


def motif_chip(draw, x, y, s):
    """A microchip (Nvidia / AI chips)."""
    for i in range(3):
        px = x + s * (0.2 + i * 0.3)
        draw.line([(px, y), (px, y + s * 0.16)], fill=INK, width=3)
        draw.line([(px, y + s * 0.84), (px, y + s)], fill=INK, width=3)
        py = y + s * (0.2 + i * 0.3)
        draw.line([(x, py), (x + s * 0.16, py)], fill=INK, width=3)
        draw.line([(x + s * 0.84, py), (x + s, py)], fill=INK, width=3)
    draw.rectangle([x + s * 0.16, y + s * 0.16, x + s * 0.84, y + s * 0.84],
                   outline=INK, width=3)
    draw.rectangle([x + s * 0.36, y + s * 0.36, x + s * 0.64, y + s * 0.64],
                   fill=RED)


def motif_train(draw, x, y, s):
    """A locomotive front (Kim's armoured train)."""
    w = s * 1.5
    draw.rectangle([x, y + s * 0.2, x + w, y + s * 0.75],
                   outline=INK, width=3)
    draw.rectangle([x + w * 0.62, y, x + w * 0.82, y + s * 0.2],
                   fill=INK)
    draw.rectangle([x + w * 0.12, y + s * 0.32, x + w * 0.42, y + s * 0.58],
                   outline=INK, width=2)
    draw.rectangle([x + w * 0.55, y + s * 0.32, x + w * 0.85, y + s * 0.58],
                   fill=RED)
    for wx in (x + w * 0.25, x + w * 0.7):
        draw.ellipse([wx - s * 0.11, y + s * 0.72, wx + s * 0.11,
                      y + s * 0.94], fill=INK)
    draw.line([(x - 6, y + s * 0.98), (x + w + 6, y + s * 0.98)],
              fill=MUTED, width=3)


def fit_font(draw, text, start_size, max_width, path=SANS_BOLD):
    """Largest bold size at or below start_size that fits max_width."""
    size = start_size
    while size > 12 and draw.textlength(text, font=font(path, size)) > max_width:
        size -= 1
    return font(path, size)


def panel(draw, x, y, w, h, kicker, headline, body, motif):
    draw.rectangle([x, y, x + w, y + h], fill=PANEL_BG, outline=RULE, width=2)
    px, py = x + 18, y + 14
    draw.text((px, py), kicker, font=font(SANS_BOLD, 17), fill=RED)
    py += 26
    hf = fit_font(draw, headline, 25, w - 36)
    draw.text((px, py), headline, font=hf, fill=INK)
    py += hf.size + 11
    lines = wrap(draw, body, font(SANS, 18), w - 36)
    draw_lines(draw, px, py, lines, font(SANS, 18), INK, spacing=3)
    motif(draw, x + w - 62, y + h - 58, 44)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36  # margin
    right = W - mx

    # Outer frame.
    d.rectangle([20, 20, W - 20, H - 20], outline=INK, width=3)

    # ---- Masthead ----
    y = 40
    d.text((mx, y), "THE WORLD IN ONE DAY", font=font(SANS_BOLD, 30), fill=INK)
    y += 44
    d.line([(mx, y), (right, y)], fill=INK, width=3)
    y += 10
    d.text((mx, y), "3 DECEMBER 2026", font=font(SANS_BOLD, 72), fill=INK)
    y += 88
    d.text((mx, y), "THURSDAY \u2014 FIVE STORIES THAT DEFINED THE DAY",
           font=font(SANS_BOLD, 20), fill=RED)
    y += 32
    d.line([(mx, y), (right, y)], fill=INK, width=3)

    # ---- Lead: Kim in Beijing ----
    ly = y + 14
    lh = 268
    d.rectangle([mx, ly, right, ly + lh], fill=PANEL_BG, outline=INK, width=2)
    lx, ty = mx + 20, ly + 16
    d.text((lx, ty), "CHINA \u00b7 NORTH KOREA \u2014 THE LEAD STORY",
           font=font(SANS_BOLD, 18), fill=RED)
    ty += 28
    d.text((lx, ty), "KIM IN BEIJING",
           font=fit_font(d, "KIM IN BEIJING", 56, 600), fill=INK)
    ty += 66
    sub = ("First state visit by a North Korean leader in 44 years")
    lines = wrap(d, sub, font(SANS_BOLD, 24), 560)
    ty = draw_lines(d, lx, ty, lines, font(SANS_BOLD, 24), INK, spacing=2)
    ty += 6
    body = ("Kim Jong Un meets Xi Jinping with full state honours \u2014 a "
            "21-gun salute, talks at the Great Hall of the People and tea "
            "at Zhongnanhai \u2014 as the isolated North draws closer to "
            "its biggest backer.")
    lines = wrap(d, body, font(SANS, 18), 560)
    draw_lines(d, lx, ty, lines, font(SANS, 18), INK, spacing=3)

    # Timeline graphic, right side of the lead box.
    bx = right - 320
    d.text((bx, ly + 18), "NORTH KOREAN STATE VISITS",
           font=font(SANS_BOLD, 17), fill=MUTED)
    tl_y = ly + 92
    d.line([(bx, tl_y), (bx + 290, tl_y)], fill=INK, width=3)
    d.ellipse([bx - 7, tl_y - 7, bx + 7, tl_y + 7], fill=INK)
    d.ellipse([bx + 283, tl_y - 7, bx + 297, tl_y + 7], fill=RED)
    d.text((bx, tl_y - 30), "KIM IL SUNG", font=font(SANS_BOLD, 14), fill=INK)
    kjw = d.textlength("KIM JONG UN", font=font(SANS_BOLD, 14))
    d.text((bx + 290 - kjw, tl_y - 30), "KIM JONG UN",
           font=font(SANS_BOLD, 14), fill=INK)
    d.text((bx, tl_y + 14), "1982", font=font(SANS_BOLD, 17), fill=INK)
    d.text((bx + 290 - 48, tl_y + 14), "2026",
           font=font(SANS_BOLD, 17), fill=INK)
    d.text((bx, tl_y + 44), "44 YEARS APART",
           font=font(SANS_BOLD, 18), fill=RED)
    motif_train(d, bx, tl_y + 78, 52)
    d.text((bx + 92, tl_y + 86), "By armoured train",
           font=font(SANS_BOLD, 17), fill=INK)
    d.text((bx + 92, tl_y + 110), "7th visit since 2011",
           font=font(SANS, 17), fill=MUTED)

    # ---- 2x2 grid ----
    gy = ly + lh + 16
    gw, gh, gap = 468, 186, 16
    panel(d, mx, gy, gw, gh,
          "UNITED STATES \u00b7 BUSINESS", "BUFFETT DIES AT 96",
          "Warren Buffett, the \u2018Oracle of Omaha\u2019 who built "
          "Berkshire Hathaway into a giant, dies at 96 after six "
          "decades at its helm.",
          motif_coin)
    panel(d, mx + gw + gap, gy, gw, gh,
          "WEST BANK \u00b7 ISRAEL", "SIX OUTPOSTS RAZED",
          "Israel demolishes six settler outposts near Ramallah and "
          "arrests 13 in a rare crackdown after attacks on churches.",
          motif_house_crack)
    panel(d, mx, gy + gh + gap, gw, gh,
          "MAURITANIA \u00b7 MIGRATION", "224 DEAD OFF AFRICA",
          "A boat carrying 395 migrants capsizes off Mauritania; "
          "224 die and 171 survive in one of the deadliest Atlantic "
          "crossings.",
          motif_boat)
    panel(d, mx + gw + gap, gy + gh + gap, gw, gh,
          "UNITED STATES \u00b7 TECHNOLOGY", "HUANG FACES SENATE",
          "Nvidia chief Jensen Huang faces a public Senate hearing "
          "today over AI chips reaching China.",
          motif_chip)

    # ---- Ticker ----
    ty = gy + 2 * gh + gap + 16
    d.line([(mx, ty), (right, ty)], fill=INK, width=2)
    ty += 12
    ticker = ("ALSO: Michael Caine dies at 93  \u00b7  Germany plans "
              "\u20ac6.7bn space defence  \u00b7  Russian strikes kill 8 "
              "in Kyiv")
    tsize = 18
    while tsize > 13:
        tfnt = font(SANS_BOLD, tsize)
        if len(wrap(d, ticker, tfnt, right - mx)) <= 1:
            break
        tsize -= 1
    ty = draw_lines(d, mx, ty, [ticker], tfnt, INK, spacing=3)
    ty += 4
    d.line([(mx, ty), (right, ty)], fill=INK, width=2)

    # ---- Footer ----
    fy = H - 58
    d.text((mx, fy),
           "The world news of Thursday 3 December 2026  \u00b7  Sources: "
           "Reuters, CNN, AP, WSJ",
           font=font(SANS, 15), fill=MUTED)
    d.text((mx, fy + 20),
           "Drawn entirely in code \u2014 no photographs, no network.",
           font=font(SANS, 15), fill=MUTED)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    img.save(dest, format="PNG")
    os.chmod(dest, 0o644)


if __name__ == "__main__":
    main()
