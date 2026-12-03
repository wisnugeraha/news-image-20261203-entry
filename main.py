"""News front page: Thursday 3 December 2026, summed up in one image.

A single 1024x1024 newspaper front page drawn with Pillow only. The
stories are the news cycle dominating reporting dated 3 December 2026;
the Huang hearing is the event occurring on 3 December itself. The
masthead names the paper's day, as a newspaper does; no wording claims
a 1-2 December event happened on 3 December.

Deterministic: no network, no timestamps, no randomness. Running this
module twice writes byte-identical PNGs.
"""

import os

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (179, 38, 30)
MUTED = (90, 85, 72)
RULE = (180, 172, 152)
FAINT = (214, 208, 192)

# Fonts ship in the repository (fonts/), so the program does not depend on
# the system having DejaVu installed; the system directory is a fallback.
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_FONTS = os.path.join(_HERE, "fonts")
_SYSTEM_FONTS = "/usr/share/fonts/truetype/dejavu"


def _font_file(name):
    for directory in (_REPO_FONTS, _SYSTEM_FONTS):
        candidate = os.path.join(directory, name)
        if os.path.isfile(candidate):
            return candidate
    return None


SANS = _font_file("DejaVuSans.ttf")
SANS_BOLD = _font_file("DejaVuSans-Bold.ttf")

W, H = 1024, 1024
MARGIN = 36
CONTENT = W - 2 * MARGIN  # 952


# ------------------------------------------------------------------- fonts
def font(path, size):
    if path is not None:
        return ImageFont.truetype(path, size)
    try:
        return ImageFont.load_default(size)
    except TypeError:  # old Pillow: load_default takes no size
        return ImageFont.load_default()


def load_fonts():
    """Every size used on the page, loaded once."""
    return {
        "name": font(SANS_BOLD, 26),
        "date": font(SANS_BOLD, 46),
        "tag": font(SANS, 16),
        "kicker": font(SANS_BOLD, 15),
        "lead_head": font(SANS_BOLD, 41),
        "lead_body": font(SANS, 18),
        "lead_small": font(SANS, 15),
        "tl_year": font(SANS_BOLD, 22),
        "tl_label": font(SANS, 13),
        "tl_mid": font(SANS_BOLD, 15),
        "panel_kicker": font(SANS_BOLD, 13),
        "panel_head": font(SANS_BOLD, 23),
        "panel_body": font(SANS, 15),
        "ticker": font(SANS_BOLD, 17),
        "footer": font(SANS, 13),
    }


# ------------------------------------------------------------------ helpers
def wrap_text(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def text_width(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def centred(draw, y, text, fnt, fill, x0=MARGIN, x1=W - MARGIN):
    """Draw one line centred between x0 and x1; returns its width."""
    width = text_width(draw, text, fnt)
    draw.text(((x0 + x1 - width) / 2, y), text, font=fnt, fill=fill)
    return width


def paragraph(draw, x, y, lines, fnt, fill, leading):
    """Draw pre-wrapped lines; returns the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hrule(draw, y, x0=MARGIN, x1=W - MARGIN, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ------------------------------------------------------------------ masthead
def draw_masthead(draw, fonts):
    centred(draw, 26, "THE WORLD IN ONE PAGE", fonts["name"], INK)
    centred(draw, 60, "THURSDAY 3 DECEMBER 2026", fonts["date"], INK)
    hrule(draw, 122, width=2)
    centred(draw, 130, "FIVE STORIES THAT DEFINED THE DAY",
            fonts["tag"], MUTED)
    hrule(draw, 156, width=4)
    hrule(draw, 161, width=1)


# ---------------------------------------------------------------------- lead
def draw_train(draw, x, y, scale=1.0):
    """Simple armoured-train motif: engine, two cars, wheels, smoke."""
    def r(x0, y0, x1, y1, fill, outline=None, width=2):
        draw.rectangle([x0, y0, x1, y1], fill=fill,
                       outline=outline, width=width)

    body, dark, window = INK, (60, 60, 60), PAPER
    # smoke puffs
    for cx, cy, rad in ((x + 22, y + 2, 6), (x + 34, y - 6, 8),
                        (x + 48, y - 12, 6)):
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad],
                     outline=MUTED, width=2)
    # engine
    r(x, y + 18, x + 78, y + 62, body)
    r(x + 52, y + 2, x + 78, y + 18, body)  # cab
    r(x + 58, y + 8, x + 72, y + 16, window)  # cab window
    r(x + 8, y + 26, x + 28, y + 40, window)  # engine window
    draw.line([(x + 78, y + 40), (x + 92, y + 40)], fill=body, width=4)
    # two cars
    r(x + 96, y + 22, x + 150, y + 62, dark)
    r(x + 104, y + 30, x + 120, y + 44, window)
    r(x + 128, y + 30, x + 144, y + 44, window)
    r(x + 154, y + 22, x + 208, y + 62, dark)
    r(x + 162, y + 30, x + 178, y + 44, window)
    r(x + 186, y + 30, x + 202, y + 44, window)
    # wheels
    for cx in (x + 16, x + 62, x + 112, x + 140, x + 170, x + 198):
        draw.ellipse([cx - 7, y + 60, cx + 7, y + 74], fill=INK)
    # rail
    draw.line([(x - 6, y + 78), (x + 214, y + 78)], fill=INK, width=3)


def draw_timeline(draw, fonts, x, y, width):
    """1982 -> 2026 state-visit timeline across the lead box."""
    mid_y = y + 26
    draw.line([(x + 10, mid_y), (x + width - 10, mid_y)], fill=INK, width=3)
    # 1982 dot, left
    draw.ellipse([x + 4, mid_y - 7, x + 18, mid_y + 7], fill=RED)
    draw.text((x + 2, y - 14), "1982", font=fonts["tl_year"], fill=INK)
    draw.text((x + 2, mid_y + 12), "KIM IL SUNG", font=fonts["tl_label"],
              fill=MUTED)
    # 2026 dot, right
    rx = x + width - 18
    draw.ellipse([rx, mid_y - 7, rx + 14, mid_y + 7], fill=RED)
    year = "2026"
    draw.text((x + width - 2 - text_width(draw, year, fonts["tl_year"]),
               y - 14), year, font=fonts["tl_year"], fill=INK)
    label = "KIM JONG UN"
    draw.text((x + width - 2 - text_width(draw, label, fonts["tl_label"]),
               mid_y + 12), label, font=fonts["tl_label"], fill=MUTED)
    # centre badge
    badge = "44 YEARS APART"
    bw = text_width(draw, badge, fonts["tl_mid"]) + 24
    bx = x + (width - bw) / 2
    draw.rectangle([bx, mid_y - 13, bx + bw, mid_y + 13], fill=RED)
    draw.text((bx + 12, mid_y - 10), badge, font=fonts["tl_mid"],
              fill=PAPER)
    # arrowhead at the right end
    draw.polygon([(x + width - 10, mid_y - 7), (x + width - 10, mid_y + 7),
                  (x + width + 2, mid_y)], fill=INK)


def draw_lead(draw, fonts):
    x0, y0 = MARGIN, 172
    box_w, box_h = CONTENT, 312
    draw.rectangle([x0, y0, x0 + box_w, y0 + box_h], outline=INK, width=2)
    inner = x0 + 18
    draw.text((inner, y0 + 12), "LEAD STORY  ·  BEIJING",
              font=fonts["kicker"], fill=RED)

    head_lines = wrap_text(draw, "Kim's first state visit to China in 44 years",
                           fonts["lead_head"], box_w - 36)
    y = paragraph(draw, inner, y0 + 36, head_lines, fonts["lead_head"],
                  INK, 48)

    body = ("North Korea's leader arrives in Beijing by armoured train for "
            "talks with Xi Jinping at the Great Hall of the People — the "
            "first state visit by a North Korean leader since Kim Il Sung "
            "in 1982.")
    body_lines = wrap_text(draw, body, fonts["lead_body"], 560)
    body_end = paragraph(draw, inner, y + 8, body_lines, fonts["lead_body"],
                         INK, 24)

    note = ("21-gun salute in the capital. His seventh visit since 2011.")
    note_lines = wrap_text(draw, note, fonts["lead_small"], 560)
    paragraph(draw, inner, body_end + 6, note_lines, fonts["lead_small"],
              MUTED, 20)

    # train motif, right of the body copy
    draw_train(draw, x0 + box_w - 252, y0 + 96)
    draw.text((x0 + box_w - 252, y0 + 178), "BY ARMOURED TRAIN",
              font=fonts["tl_label"], fill=MUTED)

    # timeline strip across the bottom of the lead box
    hrule(draw, y0 + box_h - 66, x0 + 18, x0 + box_w - 18, width=1, fill=RULE)
    draw_timeline(draw, fonts, x0 + 18, y0 + box_h - 58, box_w - 36)
    return y0 + box_h


# ---------------------------------------------------------------------- grid
def motif_coin(draw, x, y):
    draw.ellipse([x, y, x + 56, y + 56], outline=INK, width=3)
    draw.ellipse([x + 6, y + 6, x + 50, y + 50], outline=RULE, width=1)
    draw.text((x + 18, y + 10), "$", font=font(SANS_BOLD, 34), fill=INK)


def motif_house(draw, x, y):
    # house outline with a zigzag crack through it
    draw.polygon([(x + 4, y + 26), (x + 28, y + 4), (x + 52, y + 26)],
                 outline=INK, width=3)
    draw.rectangle([x + 8, y + 26, x + 48, y + 56], outline=INK, width=3)
    draw.line([(x + 28, y + 8), (x + 24, y + 20), (x + 32, y + 30),
               (x + 26, y + 42), (x + 32, y + 54)], fill=RED, width=3)


def motif_boat(draw, x, y):
    # hull and mast, riding on two waves
    draw.polygon([(x + 2, y + 22), (x + 54, y + 22), (x + 46, y + 38),
                  (x + 10, y + 38)], fill=INK)
    draw.line([(x + 28, y + 22), (x + 28, y + 2)], fill=INK, width=3)
    draw.polygon([(x + 30, y + 4), (x + 30, y + 20), (x + 46, y + 20)],
                 fill=RED)
    for wy in (y + 46, y + 54):
        draw.arc([x, wy - 6, x + 18, wy + 6], 0, 180, fill=MUTED, width=2)
        draw.arc([x + 20, wy - 6, x + 38, wy + 6], 0, 180, fill=MUTED,
                 width=2)
        draw.arc([x + 40, wy - 6, x + 56, wy + 6], 0, 180, fill=MUTED,
                 width=2)


def motif_chip(draw, x, y):
    draw.rectangle([x + 8, y + 8, x + 48, y + 48], fill=INK)
    draw.rectangle([x + 20, y + 20, x + 36, y + 36], fill=RED)
    for px in (x + 16, x + 28, x + 40):
        draw.line([(px, y), (px, y + 8)], fill=INK, width=3)
        draw.line([(px, y + 48), (px, y + 56)], fill=INK, width=3)
    for py in (y + 16, y + 28, y + 40):
        draw.line([(x, py), (x + 8, py)], fill=INK, width=3)
        draw.line([(x + 48, py), (x + 56, py)], fill=INK, width=3)


MOTIFS = {"coin": motif_coin, "house": motif_house,
          "boat": motif_boat, "chip": motif_chip}


def draw_panel(draw, fonts, x, y, w, h, kicker, headline, body, motif):
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)
    pad = 16
    draw.text((x + pad, y + 12), kicker, font=fonts["panel_kicker"],
              fill=RED)
    head_lines = wrap_text(draw, headline, fonts["panel_head"], w - 2 * pad)
    cy = paragraph(draw, x + pad, y + 34, head_lines, fonts["panel_head"],
                   INK, 28)
    body_lines = wrap_text(draw, body, fonts["panel_body"],
                           w - 2 * pad - 72)
    paragraph(draw, x + pad, cy + 8, body_lines, fonts["panel_body"],
              INK, 20)
    MOTIFS[motif](draw, x + w - 72, y + h - 72)


PANELS = [
    ("OBITUARY  ·  OMAHA", "Warren Buffett dies at 96",
     "The 'Oracle of Omaha' built Berkshire Hathaway into an empire. "
     "He stepped down as chief executive at the end of 2025.", "coin"),
    ("WEST BANK", "Israel demolishes six settler outposts",
     "Troops dismantled six outposts near Ramallah in an overnight "
     "operation, arresting 13 settlers and seizing six vehicles.",
     "house"),
    ("OFF MAURITANIA", "Migrant boat capsizes; 224 dead",
     "395 people were aboard the vessel from Senegal. 171 survived the "
     "sinking near Nouadhibou — one of the year's deadliest crossings.",
     "boat"),
    ("WASHINGTON  ·  TODAY", "Huang faces Senate hearing on AI chips",
     "Nvidia's chief executive testifies today before the Senate Banking "
     "Committee on how advanced AI chips reach China.", "chip"),
]


def draw_grid(draw, fonts, top):
    gap = 16
    pw = (CONTENT - gap) // 2
    ph = 196
    for i, (kicker, headline, body, motif) in enumerate(PANELS):
        col, row = i % 2, i // 2
        x = MARGIN + col * (pw + gap)
        y = top + row * (ph + gap)
        draw_panel(draw, fonts, x, y, pw, ph, kicker, headline, body, motif)
    return top + 2 * ph + gap


# ------------------------------------------------------------------ footer
def draw_ticker(draw, fonts, y):
    band_h = 46
    draw.rectangle([MARGIN, y, MARGIN + CONTENT, y + band_h], fill=RED)
    ticker = ("MICHAEL CAINE DIES AT 93  ·  GERMANY PLANS €6.7BN SPACE "
              "DEFENCE  ·  RUSSIAN STRIKES KILL 8 IN KYIV")
    # Shrink the ticker font until the whole line fits inside the band.
    fnt = fonts["ticker"]
    while text_width(draw, ticker, fnt) > CONTENT - 24 and fnt.size > 11:
        fnt = font(SANS_BOLD, fnt.size - 1)
    centred(draw, y + (band_h - fnt.size) // 2 - 1, ticker, fnt, PAPER)
    return y + band_h


def draw_footer(draw, fonts, y):
    centred(draw, y + 12,
            "Sources: Reuters, CNN, AP, WSJ, BBC — stories dominating "
            "reporting on Thursday 3 December 2026",
            fonts["footer"], MUTED)


# ---------------------------------------------------------------------- main
def build_page():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    fonts = load_fonts()
    draw_masthead(draw, fonts)
    grid_top = draw_lead(draw, fonts) + 16
    ticker_top = draw_grid(draw, fonts, grid_top) + 16
    footer_top = draw_ticker(draw, fonts, ticker_top)
    draw_footer(draw, fonts, footer_top)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    build_page().save(path, format="PNG")
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
