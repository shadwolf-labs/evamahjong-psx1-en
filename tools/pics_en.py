"""English pictures: one function per picture (or group) that edits the rendered original (work/pics/NAME.png).

    python -X utf8 tools/pics_en.py [NAME ...]   -> work/pics_en/NAME.png previews (+ x3 zoom) and a check
As a library: build() -> {BIND member name: B16 bytes} for tools/insert.py.
Wording: docs/GLOSSARY.md; list of pictures with Japanese: docs/pictures.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageFilter

import paths
import pics
from pictext import column_fill, text_width, wrap, bands, clear, erase, inpaint, label, patch_fill, place, smooth_fill, text_mask

SRC = os.path.join(paths.ROOT, "work", "pics")
OUT = os.path.join(paths.ROOT, "work", "pics_en")
EDITS = {}


def edit(*names):
    def reg(f):
        for n in names:
            EDITS[n] = f
        return f
    return reg


def load(name):
    return Image.open(os.path.join(SRC, name + ".png")).convert("RGBA")


ORANGE = dict(top=(0xF8, 0xC0, 0x30), bottom=(0xC0, 0x78, 0x00), outline=(0x18, 0x08, 0x00))
CYAN = dict(top=(0xA0, 0xFF, 0xFF), bottom=(0x00, 0xC0, 0xC0), outline=(0x08, 0x30, 0x20))

MENU = ["Game Start", "Options", "Load Data", "Story Mode", "Free Match", "Rules", "Settings", "Records",
        "Characters", "Character Voices"]


@edit("TMOJI.B16", "TMOJI1.B16")
def tmoji(name):
    im = load(name)
    style = CYAN if name == "TMOJI1.B16" else ORANGE
    clear(im, (0, 0, im.width, im.height))
    for i, t in enumerate(MENU):
        place(im, label(t, 13, maxw=im.width, **style), (0, 16 * i, im.width, 16))
    return im


SLOT = dict(top=(0xF0, 0xA0, 0x10), bottom=(0xB0, 0x78, 0x00), outline=(0x40, 0x48, 0x80))


@edit("S_L_MOJI.B16")
def s_l_moji(name):
    """Save-slot labels: route (4 rows, indented) and progress (5 rows)."""
    im = load(name)
    clear(im, (0, 0, im.width, im.height))
    rows = [("Jean's Story", 6), ("Noriko's Story", 6), ("Shinji's Story", 6), ("Misato's Story", 6),
            ("Empty", 0), ("Day Before", 0), ("Round 1 Cleared", 0), ("Round 2 Cleared", 0), ("Round 3 Cleared", 0)]
    for i, (t, x) in enumerate(rows):
        place(im, label(t, 13, maxw=im.width - x, **SLOT), (x, 16 * i, im.width - x, 16), align="left")
    return im


RED = dict(top=(0xF8, 0x70, 0x60), bottom=(0xD8, 0x48, 0x50), outline=(0x80, 0x00, 0x30), shadow=(0x98, 0x18, 0x38))
TEAL = dict(top=(0x50, 0xB0, 0xA8), bottom=(0x10, 0x70, 0x70), outline=(0x00, 0x30, 0x38))


@edit("T_VS.B8")
def t_vs(name):
    """Match banners: Round 1-4, Final Round (32-px rows), and the small 'vs' (bottom left)."""
    im = load(name)
    black = (0, 0, 0)
    clear(im, (0, 0, im.width, im.height), black)
    for i, t in enumerate(["Round 1", "Round 2", "Round 3", "Round 4", "Final Round"]):
        place(im, label(t, 25, maxw=im.width - 4, **RED), (0, 32 * i, im.width, 32))
    place(im, label("vs", 24, maxw=30, **TEAL), (0, 158, 30, 32), align="left")
    return im


SALMON = dict(top=(0xF8, 0x78, 0x68), bottom=(0xC8, 0x50, 0x48), outline=(0x40, 0x20, 0x10))


@edit("SEL2_4.B16")
def sel2_4(name):
    """2 or 4 players (over a faded picture: the Japanese is filled in from around it)."""
    im = load(name)
    red = lambda c: c[0] > c[1] + 50 or (c[0] < 0x78 and c[1] < 0x48 and c[2] < 0x30)
    for box in [(112, 92, 92, 30), (112, 122, 92, 30)]:
        im = inpaint(im, text_mask(im, box, red, grow=1))
    place(im, label("2 Players", 19, **SALMON), (100, 93, 120, 28))
    place(im, label("4 Players", 19, **SALMON), (100, 123, 120, 28))
    return im


GREEN = dict(top=(0xB8, 0xE8, 0x10), bottom=(0x70, 0xA0, 0x08), outline=(0x18, 0x48, 0x30))
TEALYN = dict(top=(0xB0, 0xE0, 0xD8), bottom=(0x70, 0xB0, 0xA8), outline=(0x28, 0x60, 0x48))
PINK = (0xF0, 0x78, 0x78)


@edit("TEN_NEXT.B16")
def ten_next(name):
    """After a match: change opponent? / play another game? (yes / no) - flat pink panels."""
    im = load(name)
    for top, lines in [(0, ["Change your", "opponent?"]), (112, ["Play another", "game?"])]:
        clear(im, (12, top + 14, 135, 78), PINK)
        for i, t in enumerate(lines):
            place(im, label(t, 14, **GREEN), (12, top + 18 + 19 * i, 135, 19))
        place(im, label("Yes", 14, **TEALYN), (22, top + 70, 50, 20))
        place(im, label("No", 14, **TEALYN), (86, top + 70, 50, 20))
    return im


GOLD = dict(top=(0xF8, 0xF0, 0x40), bottom=(0xD0, 0x98, 0x00), outline=(0x20, 0x18, 0x00))
ROUTEORANGE = dict(top=(0xF8, 0xB8, 0x30), bottom=(0xC0, 0x78, 0x00), outline=(0x60, 0x48, 0x08))
BLURB = dict(top=(0xB0, 0xE8, 0x10), bottom=(0x70, 0xB0, 0x00), outline=(0x18, 0x48, 0x20))
ROUTES = ["Jean's Story", "Noriko's Story", "Shinji's Story", "Misato's Story"]
BLURBS = [["Jean doesn't get", "how girls feel.", "So Nadia...?"],
          ["What does that", "thing in Noriko's", "dream mean?"],
          ["Toji's sudden", "question leaves", "Shinji troubled..."],
          ["Who's the beauty", "at Kaji and", "Misato's date?!"]]


WALLPAPER = [(168, 200, 0), (216, 128, 40), (168, 144, 128), (120, 184, 128), (72, 136, 184), (160, 128, 104),
             (208, 152, 0), (80, 192, 0), (24, 184, 184), (152, 152, 0)]


def scenario_header(im):
    """The heading sits on busy wallpaper (the same in all 11 pictures, never without the heading), so the Japanese
    is replaced with pieces of the clean wallpaper around it, not blurred away (1.0 left smudges)."""
    import numpy as np
    a = np.array(im)[..., :3].astype(int)
    clean = np.zeros(a.shape[:2], bool)
    for x0, y0, x1, y1 in ((186, 0, 320, 60), (192, 118, 312, 136), (190, 200, 320, 240)):
        clean[y0:y1, x0:x1] = True
    if a[118:136, 194:200].max(2).min() < 100:       # the confirm pictures have their box here
        clean[60:200] = False
    area = np.zeros_like(clean)
    area[19:54, 194:312] = True
    off = np.abs(a[:, :, None] - np.array(WALLPAPER)).sum(3).min(2) > 24
    gold = (a[..., 2] < 30) & (np.abs(a[..., 0] - a[..., 1]) < 20) & (a[..., 0] != 152)
    m = Image.fromarray(((area & (off | gold)) * 255).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(3))
    hole = (np.array(m) > 0) & area
    im = patch_fill(im, hole, clean & ~hole)
    place(im, label("Choose", 16, **GOLD), (196, 18, 112, 18))
    place(im, label("a Story", 16, **GOLD), (196, 35, 112, 18))
    return im


@edit("S_KET1.B16", "S_KET2.B16", "S_KET3.B16", "S_KET4.B16")
def s_ket(name):
    """Story select, confirm: route name, 'Start the game with this story?', yes / no."""
    r = int(name[5]) - 1
    im = scenario_header(load(name))
    im = smooth_fill(im, (201, 68, 103, 92))
    place(im, label(ROUTES[r], 13, **ROUTEORANGE), (199, 71, 108, 16))
    place(im, label("Start the game", 13, **GREEN), (199, 88, 108, 16))
    place(im, label("with this story?", 13, **GREEN), (199, 104, 108, 16))
    place(im, label("Yes", 13, **TEALYN), (199, 126, 108, 16))
    place(im, label("No", 13, **TEALYN), (199, 141, 108, 16))
    return im


@edit("S_SEL1.B16", "S_SEL1A.B16", "S_SEL2.B16", "S_SEL2A.B16", "S_SEL3.B16", "S_SEL3A.B16", "S_SEL4.B16")
def s_sel(name):
    """Story select: route list (the selected one has markers either side) and that route's blurb. The A pictures are
    the menu before Misato's story is unlocked (all three others finished): a smaller box with three stories."""
    r = int(name[5]) - 1
    im = scenario_header(load(name))
    routes = ROUTES[:3] if name[6] == "A" else ROUTES
    im = smooth_fill(im, (218, 66, 68, 3 + 13 * len(routes)))
    for i, t in enumerate(routes):
        place(im, label(t, 12, maxw=68, **TEALYN), (218, (67, 80, 94, 107)[i], 68, 14))
    im = smooth_fill(im, (200, 144, 104, 48), ink=lambda c: c[0] < c[1] + 30)
    for i, t in enumerate(BLURBS[r]):
        place(im, label(t, 13, maxw=108, **BLURB), (200, 144 + 16 * i, 104, 16))
    return im


GOTEAL = dict(top=(0xB0, 0xE8, 0xE0), bottom=(0x80, 0xB8, 0xB0), outline=(0x28, 0x60, 0x48))


@edit("GAMEOVER.B16", "G_MIS.B16", "G_NADI.B16", "G_SIN.B16", "G_TOP.B16")
def gameover(name):
    """Game over: retry / give up (the ghosted English 'continue / give up' behind is the game's own art)."""
    im = load(name)
    teal = lambda c: c[1] > c[0] + 30 and c[2] > c[0] + 20
    im = inpaint(im, text_mask(im, (100, 86, 120, 66), teal, grow=1))
    place(im, label("Retry", 24, **GOTEAL), (100, 89, 120, 28))
    place(im, label("Give Up", 24, **GOTEAL), (100, 121, 120, 28))
    return im


# ---- save / load / memory card -------------------------------------------------------------------------------
MSG = dict(top=(0xA0, 0xD0, 0x00), bottom=(0x70, 0xA0, 0x08), outline=(0x18, 0x48, 0x30))
MSGYN = dict(top=(0x80, 0xC8, 0xC0), bottom=(0x50, 0x98, 0x98), outline=(0x18, 0x48, 0x40))
HDR = dict(top=(0xF8, 0xF8, 0x30), bottom=(0xC8, 0xA0, 0x00), outline=(0x20, 0x18, 0x00), shadow=(0x68, 0x58, 0x00))
LEFT, CENTRE, MEMBOX = (18, 60, 90, 104), (84, 88, 152, 104), (84, 66, 152, 106)
CARD = ["Checking the", "Memory Card..."]
INSERT = ["Please insert a", "Memory Card", "into slot 1."]
PANELS = {   # name: (header, box, question lines, yes/no: None, "rows" or "cols")
    "SAVE.B16": ("Save Point", LEFT, ["Where do", "you want", "to save?"], None),
    "SAVE0.B16": ("Save Point", CENTRE, CARD, None),
    "SAVE1.B16": ("Save Point", CENTRE, INSERT, None),
    "SAVE2.B16": ("Save Point", LEFT, ["Preparing.", "Saving needs", "3 free blocks."], None),
    "SAVE3.B16": ("Save Point", LEFT, ["Overwrite", "this slot?"], "rows"),
    "SAVE4.B16": ("Save Point", CENTRE, ["Not enough free", "space to save."], None),
    "SAVE5.B16": ("Save Point", LEFT, ["Save here?"], "rows"),
    "SAVE6.B16": ("Save Point", CENTRE, ["Saving data..."], None),
    "SAVE7.B16": ("Save Point", CENTRE, ["Saving failed.", "Please try again."], None),
    "SAVE_SEL.B16": ("Save Point", CENTRE, ["Save your", "progress so far?"], "rows"),
    "CONT_SEL.B16": ("Save Point", CENTRE, ["Return to the", "title screen?"], "rows"),
    "LOAD.B16": ("Load Data", LEFT, ["Which data", "do you want", "to load?"], None),
    "LOAD0.B16": ("Load Data", CENTRE, CARD, None),
    "LOAD1.B16": ("Load Data", CENTRE, INSERT, None),
    "LOAD5.B16": ("Load Data", LEFT, ["Load this", "data?"], "rows"),
    "LOAD6.B16": ("Load Data", CENTRE, ["Loading..."], None),
    "LOAD7.B16": ("Load Data", CENTRE, ["Loading failed.", "Please try again."], None),
    "LOAD8.B16": ("Load Data", LEFT, ["No saved", "data found."], None),
    "MEM0.B16": (None, CENTRE, ["This Memory Card is", "not formatted.", "Format it?"], "cols"),
    "MEM1.B16": (None, MEMBOX, ["Formatting..."], None),
    "MEM2.B16": (None, MEMBOX, ["Formatting failed.", "Please try again."], None),
}


def card_text(c):
    """Green message text and teal yes/no (fill + dark outline), not the yellow panel or the art behind it."""
    return c[1] >= c[0] + 40 and c[2] <= c[1] + 8


@edit(*PANELS)
def panel(name):
    hdr, box, lines, yn = PANELS[name]
    im = load(name)
    x, y, w, h = box
    if name == "MEM0.B16":
        x, y, w, h = 70, 72, 180, 95
    m = text_mask(im, (x, y, w, h), card_text, grow=0)
    mp = m.load()
    ink = lambda r: sum(1 for j in range(*r) for i in range(x, x + w) if mp[i, j])
    rows = [r for r in bands(m, (x, y, w, h), gap=0) if r[1] - r[0] >= 10 and ink(r) >= 60]
    if hdr:
        gold = lambda c: c[0] >= 0x18 and c[0] > c[2] + 0x18
        im = inpaint(im, text_mask(im, (62, 22, 196, 27), gold, grow=1))
        place(im, label(hdr, 25, **HDR), (62, 22, 196, 27))
    im = inpaint(im, text_mask(im, (x, y, w, h), card_text, grow=1))
    tx, tw = x + 2, w - 4
    if yn == "rows":
        y2 = rows[-1][0]                        # the last line is "no"; "yes" is one line (16 px) above it
        y1 = y2 - 16
        place(im, label("Yes", 13, **MSGYN), (tx, y1 - 1, tw, 15))
        place(im, label("No", 13, **MSGYN), (tx, y2 - 1, tw, 15))
        qtop, qbot = rows[0][0], y1 - 2
    elif yn == "cols":
        r = rows[-1]
        cols = bands(m, (x, r[0], w, r[1] - r[0]), gap=6, axis=1)
        a, b = cols[0], cols[1]
        place(im, label("Yes", 13, **MSGYN), (a[0] - 10, r[0] - 2, a[1] - a[0] + 20, 15))
        place(im, label("No", 13, **MSGYN), (b[0] - 10, r[0] - 2, b[1] - b[0] + 20, 15))
        qtop, qbot = rows[0][0], rows[-2][1]
    else:
        qtop, qbot = rows[0][0], rows[-1][1]
    pitch = 15
    top = (qtop + qbot) // 2 - pitch * len(lines) // 2
    for i, t in enumerate(lines):
        place(im, label(t, 13, maxw=tw, **MSG), (tx, top + pitch * i, tw, pitch))
    return im


@edit("SAVELOAD.B16")
def saveload(name):
    """Save-slot parts: the pink 'Free' (free match) tag before the digits; the rest has no Japanese."""
    im = load(name)
    clear(im, (0, 27, 32, 18))
    place(im, label("Free", 14, top=(0xF8, 0xA0, 0xC0), bottom=(0xF0, 0x80, 0xA8), outline=(0x40, 0x10, 0x20)),
          (0, 27, 32, 18))
    return im


# ---- match screen ----------------------------------------------------------------------------------------------
CALL = dict(top=(0x80, 0xD8, 0xFF), bottom=(0x40, 0xA0, 0xD8), outline=(0x00, 0x40, 0x40))
BANNER = dict(top=(0xF8, 0xF0, 0x40), bottom=(0xD0, 0xC0, 0x00), outline=(0x40, 0x38, 0x00), shadow=(0x70, 0x68, 0x00))
# The call prompt's words: a 40-px column (x 264-303) copied to video memory as one piece (seen in a match's VRAM
# dump); the sprite width is not known, so each English word stays inside the Japanese word's own ink (x 265-293).
CALLS = [(105, "Win"), (121, "Ready"), (137, "Pong"), (153, "Chow"), (169, "Kong"), (185, "Win")]   # ツモ: "Win" (28 px)


@edit("PAI_ALL.B16")
def pai_all(name):
    """Match-screen atlas: call-prompt words, Draw / Ready / Not Ready banners, round box, seat winds, the
    'ura-dora' tag. (The left-hand call words: see docs/DECISIONS.md.)"""
    im = load(name)
    for y, t in CALLS:
        x0, x1 = (264, 304) if t == "Ready" else (265, 294)
        clear(im, (262, y - 1, 304 - 262, 16 if y < 185 else 14))
        place(im, label(t, 12, maxw=x1 - x0, **CALL), (x0, y - 1, x1 - x0, 15 if y < 185 else 13))
    clear(im, (2, 198, 86, 43))
    place(im, label("Draw", 30, maxw=78, **BANNER), (5, 200, 79, 39))
    clear(im, (112, 177, 104, 30))
    place(im, label("Not Ready", 21, maxw=98, **BANNER), (115, 179, 99, 26))
    clear(im, (112, 208, 104, 31))
    place(im, label("Ready", 21, maxw=98, **BANNER), (115, 211, 99, 26))
    # Left-hand call words: VS2.MES makes sprites of only two of them - 307 = カン at (224, 104, 40 x 16) and 2 =
    # the big orange カン at (216, 136, 48 x 24); チカン (224, 120) is never a sprite and is left as it is.
    clear(im, (224, 104, 38, 16))
    place(im, label("Kong", 12, maxw=29, **CALL), (225, 104, 29, 15))
    clear(im, (216, 136, 48, 24))
    place(im, label("Kong", 20, maxw=46, top=(248, 176, 0), bottom=(208, 128, 0), outline=(96, 72, 8)),
          (217, 136, 46, 24))
    round_box(im)
    seat_stamps(im)
    clear(im, (139, 244, 17, 37), (144, 192, 0))              # 裏ドラ tag -> "Hidden" on its side (user, 2026-12-21)
    lab = label("Hidden", 11, top=(248, 232, 0), outline=(88, 120, 0)).rotate(-90, expand=True)
    im.alpha_composite(lab, (139 + (17 - lab.width) // 2, 244 + (37 - lab.height + 1) // 2))
    return im


# Round box pieces (user, 2026-12-21: "E1 / 11 left"): 東南西北 (16 x 12 cells at y 168) -> E S W N, 局 -> blank,
# 残 -> "left"; the kanji numbers 〇-九 (8 x 16 sprites at x 160, y 160) -> 0-9. 牌 (x 80) is left as it is.
ROUND = dict(top=(208, 208, 255), bottom=(112, 112, 255), outline=(40, 8, 144))


LEFT = ["#............",
        "#.......##.#.",
        "#......#...#.",
        "#.###.###.###",
        "#.#.#..#...#.",
        "#.###..#...#.",
        "#.#....#...#.",
        "#.###..#...##"]


def pixel_word(rows, top, bottom, outline):
    """A word drawn from '#' rows (fill gradient top -> bottom) with a 1-px outline all round."""
    w, h = max(len(r) for r in rows), len(rows)
    m = Image.new("L", (w + 2, h + 2), 0)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "#":
                m.putpixel((x + 1, y + 1), 255)
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", m.size, outline + (255,)), (0, 0), m.filter(ImageFilter.MaxFilter(3)))
    for y in range(m.height):
        t = max(0, min(1, (y - 1) / max(1, h - 1)))
        col = tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)) + (255,)
        row = m.crop((0, y, m.width, y + 1))
        out.paste(Image.new("RGBA", (m.width, 1), col), (0, y), row)
    return out


def round_box(im):
    for i, t in enumerate("ESWN"):
        clear(im, (16 * i, 168, 16, 12))
        lab = label(t, 13, **ROUND)
        im.alpha_composite(lab, (16 * i + 15 - lab.width, 168 + (12 - lab.height + 1) // 2))
    clear(im, (64, 168, 16, 12))
    clear(im, (96, 168, 16, 12))
    lab = pixel_word(LEFT, **ROUND)                          # 16 px is too narrow for the font: hand-drawn letters
    im.alpha_composite(lab, (96 + (16 - lab.width) // 2, 168 + (12 - lab.height) // 2 + 1))
    # sprites 450-459 are 8 x 16 from y 160 and drawn level with the wind (16 x 16 from y 168): same size and top as E
    e = label("E", 13, **ROUND)
    for i in range(10):
        clear(im, (160 + 8 * i, 160, 8, 16))
        lab = label(str(i), 13, maxw=8, **ROUND)
        im.alpha_composite(lab.crop((0, 0, min(8, lab.width), min(16, lab.height))), (160 + 8 * i, 160 + (12 - e.height + 1) // 2))


# Seat-wind stamps (16 x 16 at x 256, y 240): rows 東 南 東 南, columns = the kanji turned 0 / 90 / 180 / 270 degrees
# to face each seat; the letters stay upright in all four (DECISIONS 33).
def seat_stamps(im):
    for r, t in enumerate("ESES"):
        cell = Image.new("RGBA", (16, 16), (160, 64, 64, 255))
        lab = label(t, 15, top=(240, 240, 240), outline=(200, 112, 88))
        cell.alpha_composite(lab, ((16 - lab.width) // 2, (16 - lab.height + 1) // 2))
        for c in range(4):
            im.paste(cell, (256 + 16 * c, 240 + 16 * r))   # upright in every seat: a turned E reads as "3"


def big_parts(m, minsize):
    """Keep the connected parts (8-neighbour) of a mask that have at least minsize pixels."""
    W, H = m.size
    px = m.load()
    out = Image.new("L", m.size, 0)
    op = out.load()
    seen = set()
    for y in range(H):
        for x in range(W):
            if px[x, y] and (x, y) not in seen:
                part, todo = [], [(x, y)]
                seen.add((x, y))
                while todo:
                    a, b = todo.pop()
                    part.append((a, b))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            q = (a + dx, b + dy)
                            if 0 <= q[0] < W and 0 <= q[1] < H and q not in seen and px[q]:
                                seen.add(q)
                                todo.append(q)
                if len(part) >= minsize:
                    for q in part:
                        op[q] = 255
    return out


# ---- call cut-ins: big katakana behind Ritsuko (E) and Gendo (F) ---------------------------------------------
CUTIN = {"EBS01.B16": "READY!", "EBS02.B16": "PONG!", "EBS03.B16": "WIN!",
         "FBS01.B16": "READY!", "FBS02.B16": "CHOW!", "FBS03.B16": "WIN!"}


@edit(*CUTIN)
def cutin(name):
    """The katakana are one flat colour and sit behind the character. Remove them (fill from the background
    around), then draw the English in the same colour only where it can be 'behind' too: on pixels that were
    katakana or plain background, near where the katakana were."""
    from PIL import ImageFilter, ImageChops
    im = load(name)
    key = (0x10, 0x90, 0x50) if name[0] == "E" else (0x68, 0x90, 0x10)
    near = lambda c, k, t: sum(abs(a - b) for a, b in zip(c, k)) <= t
    W, H = im.size
    if name[0] == "E":     # flat green letters
        green = lambda c: near(c, key, 60) or (c[1] > c[0] + 40 and c[1] > c[2] + 10)
    else:                  # yellow-green outlines with dark green shading inside (the coat is blue-green: b > g)
        green = lambda c: c[1] > c[0] + 6 and c[1] > c[2] + 10
    band = text_mask(im, (0, 0, W, H), lambda c: near(c, key, 60), grow=0).getbbox()   # the letters' rows
    k = big_parts(text_mask(im, (0, band[1], W, band[3] - band[1] + 1), green, grow=0), 60)   # not the eyes
    x0, y0, x1, y1 = k.getbbox()
    if name[0] == "E":     # black and the red flower
        bg = lambda c: max(c) < 0x40 or (c[0] > c[1] + 40 and c[0] > c[2] + 20)
    else:                  # the dark backdrop (Gendo's hair is a little lighter and browner: #282820 and up)
        bg = lambda c: max(c) <= 0x24 or (max(c) <= 0x30 and abs(c[0] - c[2]) <= 4 and abs(c[0] - c[1]) <= 4)
    bglike = text_mask(im, (0, 0, W, H), bg, grow=0)
    # only wide areas: the thin black line art inside the character is not background
    bglike = bglike.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7))
    near_k = k.filter(ImageFilter.MaxFilter(9))
    allowed = ImageChops.lighter(k, bglike)
    clean = inpaint(im, k.filter(ImageFilter.MaxFilter(3)))
    clean.paste(im, (0, 0), ImageChops.invert(k.filter(ImageFilter.MaxFilter(3))))
    lab = label(CUTIN[name], y1 - y0 + 6, top=key, bottom=key, outline=None, maxw=x1 - x0 + 8)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    place(layer, lab, (x0 - 4, y0 - 3, x1 - x0 + 8, y1 - y0 + 6))
    a = ImageChops.multiply(layer.getchannel("A"), allowed)
    clean.paste(layer, (0, 0), a)
    return clean


# ---- settings / rules -----------------------------------------------------------------------------------------
OPT_BRIGHT = dict(top=(0x60, 0xE8, 0xFF), bottom=(0x30, 0xB0, 0xE8), outline=(0x20, 0x20, 0x88))
OPT_DIM = dict(top=(0x50, 0x58, 0x40), bottom=(0x48, 0x50, 0x40), outline=(0x38, 0x38, 0x48))
# KANKYOSP: rows of option values (y range of the Japanese) x three 72-px columns; (word, bright?) per column.
N, S, P = "Normal", "Sachiel", "Pen Pen"
OPTROWS = [((3, 14), [None, (N, 1), (N, 1)]), ((18, 29), [None, None, (S, 0)]), ((34, 45), [None, None, (P, 0)]),
           ((51, 62), [None, (N, 1), (N, 0)]), ((66, 78), [(S, 1), (S, 0), (S, 1)]),
           ((82, 93), [(P, 0), None, (P, 0)]), ((99, 110), [(S, 0), (N, 0), (N, 0)]),
           ((114, 126), [(P, 1), (S, 1), (S, 0)]), ((129, 142), [("Fastest", 1), None, (P, 1)]),
           ((146, 158), [("Mid", 0), (N, 1), None]), ((164, 175), [("Slow", 0), (P, 0), None]),
           ((178, 189), [("Fastest", 0), None, None]), ((193, 206), [("Mid", 1), (N, 0), None]),
           ((211, 223), [("Slow", 0), (P, 1), None]), ((226, 237), [("Fastest", 0), None, None]),
           ((242, 253), [("Mid", 0), None, None]), ((258, 271), [("Slow", 1), None, None])]


# message speed: the markers of 普通 / 低速 leave only x 21-45 (25 px) between them, so 普通 = "Mid"
SPEEDBOX = {"Fastest": (14, 47), "Mid": (21, 25), "Slow": (21, 25)}


@edit("KANKYOSP.B16")
def kankyosp(name):
    """Settings values. ON / OFF are already English and the dim '?' stays; the orange markers either side of a
    selected value are kept (they are found as orange blobs and protected)."""
    from PIL import ImageFilter, ImageChops
    im = load(name)
    W, H = im.size
    dots = text_mask(im, (0, 0, W, H), lambda c: c[0] > 0x60 and c[0] > c[1] * 2 and c[2] < 0x50, grow=0)
    dots = dots.filter(ImageFilter.MaxFilter(5))
    for (y0, y1), cells in OPTROWS:
        for col, cell in enumerate(cells):
            if not cell:
                continue
            word, bright = cell
            x0 = 72 * col
            region = Image.new("L", im.size, 0)
            region.paste(255, (x0 + 4, y0 - 1, x0 + 68, y1 + 2))
            cut = ImageChops.subtract(region, dots)
            im.paste(Image.new("RGBA", im.size, (0, 0, 0, 0)), (0, 0), cut)
            bx, bw = SPEEDBOX.get(word, (x0 + 10, 52))
            place(im, label(word, 13, maxw=bw, **(OPT_BRIGHT if bright else OPT_DIM)), (bx, y0 - 1, bw, y1 - y0 + 3))
    return im


PLATE = dict(top=(0xF8, 0xF8, 0xF0), bottom=(0xE0, 0xD8, 0xC8), outline=(0x10, 0x10, 0x08))
SETGREEN = dict(top=(0xA8, 0xD8, 0x00), bottom=(0x80, 0xB0, 0x00), outline=(0x18, 0x48, 0x30))
RULEYEL = dict(top=(0xF8, 0xF8, 0xB0), bottom=(0xE0, 0xD0, 0x80), outline=(0x30, 0x28, 0x10))


def plate(im, text, box=(127, 20, 66, 14)):
    """The small white title on the plate at the top (x 134-185, y 21-32 on Settings / Rules)."""
    # the text is white (Settings) or lavender (Rules) with a dark outline; the plate is olive
    im = inpaint(im, text_mask(im, box, lambda c: min(c) > 0xC0 or max(c) < 0x20 or c[2] > c[0] + 16, grow=1))
    x, y, w, h = box
    place(im, label(text, 13, maxw=w, **PLATE), (x - 1, y - 2, w + 2, h + 3))
    return im


@edit("KANKYO.B16", "KANKYO1.B16")
def kankyo(name):
    """Settings: five panels (the value is drawn to the right of each label by the game)."""
    im = plate(load(name), "Settings")
    green = lambda c: c[1] >= c[0] + 40
    for (x0, y0, x1, y1), lines in [((35, 66, 72, 81), ["Voices"]), ((176, 60, 240, 87), ["Message", "Speed"]),
                                    ((35, 129, 72, 143), ["Wallpaper"]), ((175, 123, 245, 150), ["Auto-Show", "Wins/Calls"]),
                                    ((35, 192, 50, 206), ["Tiles"])]:
        im = inpaint(im, text_mask(im, (x0 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4), green, grow=1))
        cx = (x0 + x1) // 2
        left = 18 if x0 < 160 else 168
        w = 2 * (cx - left)
        cy = (y0 + y1) // 2
        for i, t in enumerate(lines):
            place(im, label(t, 13, maxw=w, **SETGREEN), (cx - w // 2, cy - 8 * len(lines) + 16 * i, w, 16))
    return im


# The game draws ON / OFF from x 100 (left list) and x 258 (right list): names must end before x 97 / 255.
RULES_L = ["Hidden Bonus", "Kong Bonus", "One-Shot", "Discard Hand", "Open Simples",
           "Four Step Pongs", "Big Wheels", "13 Unconnected", "Counted Limit"]
RULES_R = ["Double Limit Hand", "8 Wins in a Row", "Min. 2 Doubles", "Dead Wait Penalty", "Stay if Not Ready",
           "Bust", "West Round"]


@edit("RULE.B16")
def rule(name):
    """Rule settings: two lists (ON / OFF drawn by the game to the right of each line)."""
    im = plate(load(name), "Rules")
    yel = lambda c: (c[0] > 0xD0 and c[1] > 0xD0 and c[2] < 0xB0) or max(c) < 0x68
    for x, y0, names, w in [(23, 57, RULES_L, 74), (171, 56, RULES_R, 84)]:
        im = inpaint(im, text_mask(im, (x - 2, y0 - 2, 84, 18 * len(names) + 2), yel, grow=1))
        for i, t in enumerate(names):
            place(im, label(t, 12, maxw=w, **RULEYEL), (x - 1, y0 - 2 + 18 * i, w, 16), align="left")
    return im


# ---- character voices (SE_*) -------------------------------------------------------------------------------
SEYEL = dict(top=(0xF8, 0xF0, 0xA0), bottom=(0xF0, 0xD0, 0x70), outline=(0x30, 0x28, 0x18))
SEGREEN = dict(top=(0xA8, 0xD8, 0x00), bottom=(0x80, 0xB0, 0x00), outline=(0x10, 0x38, 0x28))
SEORANGE = dict(top=(0xF8, 0xC8, 0x20), bottom=(0xE0, 0xA0, 0x00), outline=(0x30, 0x28, 0x18))


@edit("SE_BG.B16", "SE_BG1.B16", "SE_BG2.B16")
def se_bg(name):
    """Character voices screen: title, the four voice buttons (green; orange in SE_BG1), and the hint."""
    im = load(name)
    yel = lambda c: (c[0] > 0xC0 and c[1] > 0xB0 and c[0] > c[2] + 20) or (max(c) < 0x40 and c[0] >= c[2])
    for box in [(104, 20, 112, 16), (44, 183, 232, 33)]:
        im = inpaint(im, text_mask(im, box, yel, grow=1))
    place(im, label("Character Voices", 13, maxw=110, **SEYEL), (104, 19, 112, 17))
    place(im, label("Play a character more often, then", 13, maxw=228, **SEYEL), (44, 183, 232, 16))
    place(im, label("press Circle to hear their voices!", 13, maxw=228, **SEYEL), (44, 199, 232, 16))
    if name != "SE_BG2.B16":
        fill = (0xF0, 0xB0, 0x00) if name == "SE_BG1.B16" else (0x90, 0xC0, 0x00)
        near = lambda c: sum(abs(a - b) for a, b in zip(c, fill)) <= 60 or (max(c) < 0x40 and c[0] >= c[2])
        im = inpaint(im, text_mask(im, (248, 50, 48, 68), near, grow=1))
        style = SEORANGE if name == "SE_BG1.B16" else SEGREEN
        for i in range(4):
            place(im, label("Voice %d" % (i + 1), 13, maxw=56, **style), (244, 51 + 17 * i, 56, 15))
    return im


CAST_L = [((2, 39), ["Noriko Takaya &", "Jean Roque Raltique", "Noriko Hidaka"]),
          ((46, 75), ["Gendo Ikari", "Fumihiko Tachiki"]), ((86, 115), ["Shinji Ikari", "Megumi Ogata"]),
          ((126, 155), ["Misato Katsuragi", "Kotono Mitsuishi"]),
          ((161, 199), ["Asuka Langley Soryu", "Yuko Miyamura"]), ((206, 235), ["Rei Ayanami", "Megumi Hayashibara"]),
          ((245, 274), ["Ritsuko Akagi", "Yuriko Yamaguchi"]),
          ((281, 318), ["Electra &", "Kazumi Amano", "Rei Sakuma"])]
CAST_R = [((5, 34), ["Nadia", "Yoshino Takamori"]), ((45, 74), ["Marie", "Yuko Mizutani"]),
          ((86, 115), ["Jung Freud", "Maria Kawamura"]), ((125, 154), ["Koichiro Ohta", "Norio Wakamoto"])]
CASTORANGE = dict(top=(0xF0, 0xB8, 0x40), bottom=(0xC0, 0x88, 0x28), outline=(0x60, 0x48, 0x08))


@edit("SE_SP.B16")
def se_sp(name):
    """Voice cast (character - actor, Western name order), one 40-px block each; SE 1-4 below."""
    im = load(name)
    org = lambda c: c[0] > c[2] + 60
    for x0, blocks in [(0, CAST_L), (120, CAST_R)]:
        for (y0, y1), lines in blocks:
            im = inpaint(im, text_mask(im, (x0, y0 - 1, 120, min(y1 + 2, 320) - y0 + 1), org, grow=1))
            n = len(lines)
            pitch = min(15, (y1 - y0 + 2) // n)
            top = (y0 + y1 + 1) // 2 - pitch * n // 2
            for i, t in enumerate(lines):
                actor = i == n - 1
                place(im, label(t, 12 if pitch >= 14 else 11, maxw=116, **CASTORANGE), (x0 + 2, top + pitch * i, 116, pitch))
    gr = lambda c: c[1] > c[0] + 40 and c[1] > c[2] + 20 or (max(c) < 0x40 and c[1] > c[0])
    clear(im, (0, 321, 120, 63))       # SE 1-4 (y 322-381, 16 px apart) below the panel (which ends at y 320)
    for i in range(4):
        place(im, label("Voice %d" % (i + 1), 13, maxw=56, **SEGREEN), (2, 321 + 16 * i, 56, 15), align="left")
    return im


# ---- free match: player select, records ----------------------------------------------------------------------
YNTEAL = dict(top=(0xA8, 0xD8, 0xD0), bottom=(0x78, 0xB0, 0xA8), outline=(0x30, 0x60, 0x48))
PLAYERRED = dict(top=(0xF8, 0x78, 0x68), bottom=(0xC8, 0x50, 0x48), outline=(0x48, 0x18, 0x10))
WIND = dict(top=(0xF8, 0xB0, 0x10), bottom=(0xD0, 0x88, 0x00), outline=(0x60, 0x48, 0x08))
MSGCREAM = dict(top=(0xA0, 0xD0, 0x00), bottom=(0x80, 0xB0, 0x00), outline=(0x18, 0x48, 0x30))


@edit("SELECT_C.B16")
def select_c(name):
    """Free match atlas (below the group picture): yes / no, confirm, 'Player' markers (the triangles stay),
    seat winds, 'choose your character / opponent'."""
    im = load(name)
    teal = lambda c: c[1] > c[0] + 25 and c[2] > c[0] + 15
    green = lambda c: c[1] > c[0] + 40 and c[1] > c[2] + 40
    both = lambda c: teal(c) or green(c)
    im = inpaint(im, text_mask(im, (12, 249, 90, 19), teal, grow=2))
    place(im, label("Yes", 14, **YNTEAL), (12, 250, 32, 17))
    place(im, label("No", 14, **YNTEAL), (56, 250, 44, 17))
    im = inpaint(im, text_mask(im, (140, 256, 90, 38), both, grow=1))
    place(im, label("Confirm?", 14, **MSGCREAM), (140, 256, 88, 17))
    place(im, label("Yes", 14, **YNTEAL), (140, 276, 32, 17))
    place(im, label("No", 14, **YNTEAL), (182, 276, 46, 17))
    for line, box in [(["Choose your", "character."], (139, 314, 140, 39)), (["Choose your", "opponent."], (139, 379, 140, 39))]:
        im = inpaint(im, text_mask(im, box, green, grow=2))
        for i, t in enumerate(line):
            place(im, label(t, 14, **MSGCREAM), (box[0], box[1] + 1 + 19 * i, box[2], 18))
    clear(im, (21, 279, 86, 21))                      # keep the ◁ (x 4-18)
    place(im, label("Player", 14, **PLAYERRED), (22, 280, 84, 19), align="left")
    clear(im, (0, 325, 86, 21))                       # keep the △ above
    place(im, label("Player", 14, **PLAYERRED), (1, 326, 84, 19), align="left")
    clear(im, (0, 352, 128, 34))
    for (x0, x1), t in zip([(3, 29), (34, 63), (66, 94), (98, 127)], ["East", "South", "West", "North"]):
        place(im, label(t, 16, maxw=x1 - x0 + 2, **WIND), (x0 - 1, 354, x1 - x0 + 2, 31))
    return im


RECORD = dict(top=(0xF8, 0xC8, 0x60), bottom=(0xE8, 0xA0, 0x40), outline=(0x70, 0x48, 0x48))
NAMEYEL = dict(top=(0xF8, 0xF0, 0x60), bottom=(0xE0, 0xC0, 0x40), outline=(0x70, 0x48, 0x48))
TAISEN_NAMES = ["Jean", "Noriko", "Shinji", "Misato", "Jung", "Kazumi", "Electra", "Nadia", "Ritsuko", "Gendo",
                "Rei", "Marie", "Asuka", "Coach"]


@edit("TAISEN.B16")
def taisen(name):
    """Records: three panels (games / total points / best score) and the 14 names (16 px apart, x 0-57)."""
    im = load(name)
    org = lambda c: (c[0] > 0xB0 and c[1] > 0x80 and c[2] < 0x80) or (c[0] > c[2] + 0x30 and max(c) < 0x78 and c[1] < 0x58)
    for x0 in (24, 129, 234):
        im = inpaint(im, text_mask(im, (x0 - 2, 114, 58, 82), org, grow=1))
        for y0, t in [(115, "Games"), (148, "Total Points"), (181, "Best Score")]:
            place(im, label(t, 12, maxw=60, **RECORD), (x0 - 3, y0, 60, 15))
    clear(im, (0, 257, 60, 222))
    for i, t in enumerate(TAISEN_NAMES):
        place(im, label(t, 13, maxw=58, **NAMEYEL), (0, 257 + 16 * i, 58, 15))
    return im


# ---- boot screens ------------------------------------------------------------------------------------------------
@edit("BTITLE.B16")
def btitle(name):
    """Title screen: the logo and copyright lines stay; our credit goes in the black gap under the logo
    (y 143-163; PUSH START BUTTON is drawn lower, at about y 171)."""
    im = load(name)
    # Logo lines in English too (user, 2026-12-21, to match the menu screen): 新世紀エヴァンゲリオン (y 88-102) and
    # エヴァと愉快な仲間たち (y 115-140); the heart after them (x 256-276) is kept and moved after the English.
    heart = im.crop((255, 112, 278, 140))
    clear(im, (36, 84, 248, 58), (8, 0, 0))
    WHITE = dict(top=(248, 248, 248), bottom=(184, 184, 184), outline=(40, 40, 40))
    place(im, label("NEON GENESIS EVANGELION", 13, **WHITE), (40, 86, 240, 17))
    t = label("Eva and Good Friends", 24, maxw=200, **WHITE)
    x0 = (320 - t.width - heart.width - 2) // 2
    im.alpha_composite(t, (x0, 109 + (30 - t.height) // 2))
    im.alpha_composite(heart, (x0 + t.width + 2, 112))
    place(im, label("Translation by shadwolf-labs", 12, top=(0xC8, 0xC8, 0xC8), outline=None, maxw=200), (60, 147, 200, 14))
    return im


# ---- menu screen logo (TITLE.B16: two 320x240 frames, the rays' colours swapped in the second) -----------------
# User's choice 2026-12-21 (option A): the Japanese title エヴァと愉快な仲間たち is painted out and redrawn in English
# ("Eva and Good Friends", same colours); 新世紀 -> "NEON GENESIS". EVANGELION, the yellow burst, the tiles stay.
LOGO_AREA = [(22, 150), (26, 98), (58, 88), (62, 66), (130, 62), (165, 70), (200, 78), (232, 84), (236, 118),
             (270, 121), (296, 150), (296, 192), (22, 192)]
LOGO_KEEP = (248, 76, 50, 45)                              # Shinji's tile
RAY_CENTRE = (160, 240)                                    # fitted from the stripe edges
LOGO_YEL, LOGO_ORG = (248, 208, 0), (200, 96, 0)


def rays_fill(a, hole):
    """Redraw masked pixels from a model of the rays: red/green share by angle, colour by distance from the centre."""
    import numpy as np
    H, W, _ = a.shape
    ys, xs = np.mgrid[0:H, 0:W]
    cx, cy = RAY_CENTRE
    NB = 1440
    ang = ((np.arctan2(ys - cy, xs - cx) + np.pi) / (2 * np.pi) * NB).astype(int) % NB
    rho = np.hypot(xs - cx, ys - cy).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    isr = (r >= 120) & (g <= 24) & (b <= 24)
    isg = (g >= 120) & (r <= 48) & (b <= 24)
    ok = ~hole & (isr | isg)
    rc = np.bincount(ang[ok], weights=isr[ok], minlength=NB)
    tc = np.bincount(ang[ok], minlength=NB).astype(float)
    known = tc > 0
    idx = np.arange(NB)
    fr = np.interp(idx, idx[known], rc[known] / tc[known], period=NB)
    vis = ~hole & ((ys > 192) | isr | isg)
    prof = {}
    R = rho.max() + 1
    rr = np.arange(R)
    for key, sel in (("r", fr[ang] > 0.95), ("g", fr[ang] < 0.05)):
        m = vis & sel
        cnt = np.bincount(rho[m], minlength=R).astype(float)
        cols = np.stack([np.bincount(rho[m], weights=a[..., c][m], minlength=R) for c in range(3)], 1)
        have = cnt > 0
        prof[key] = np.stack([np.interp(rr, rr[have], cols[have, c] / cnt[have]) for c in range(3)], 1)
    out = a.copy()
    f = fr[ang[hole]][:, None]
    out[hole] = prof["r"][rho[hole]] * f + prof["g"][rho[hole]] * (1 - f)
    return out


def logo_text(text, size, top, bottom, inner, widths=(1, 3, 1), maxw=None):
    """Logo lettering: gradient fill, then thin inner / thick yellow / thin orange outlines."""
    from PIL import ImageDraw
    from pictext import mask
    m = mask(text, size, maxw=maxw)
    pad = sum(widths) + 1
    W, H = m.width + 2 * pad, m.height + 2 * pad
    base = Image.new("L", (W, H), 0)
    base.paste(m, (pad, pad))
    layers, cur = [], base
    for w in widths:
        cur = cur.filter(ImageFilter.MaxFilter(2 * w + 1))
        layers.append(cur)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for col, lay in zip((LOGO_ORG, LOGO_YEL, inner), reversed(layers)):
        out.paste(Image.new("RGBA", (W, H), col + (255,)), (0, 0), lay)
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        t = max(0, min(1, (y - pad) / max(1, m.height - 1)))
        gd.line([(0, y), (W, y)], fill=tuple(round(p + (q - p) * t) for p, q in zip(top, bottom)) + (255,))
    out.paste(grad, (0, 0), base)
    return out


def english_logo(frame):
    import numpy as np
    from PIL import ImageDraw
    a = np.array(frame.convert("RGB")).astype(float)
    m = Image.new("L", frame.size, 0)
    ImageDraw.Draw(m).polygon(LOGO_AREA, fill=255)
    hole = np.array(m) > 0
    x, y, w, h = LOGO_KEEP
    hole[y:y + h, x:x + w] = False
    im = Image.fromarray(np.clip(rays_fill(a, hole) + .5, 0, 255).astype(np.uint8)).convert("RGBA")
    sx = text_mask(im, (128, 21, 64, 14), lambda c: min(c[:3]) >= 120 and max(c[:3]) - min(c[:3]) <= 60, grow=1)
    im = inpaint(im, sx)                                                     # 新世紀
    place(im, label("NEON GENESIS", 9, top=(232, 232, 232), bottom=(176, 176, 176), outline=(16, 16, 16)),
          (100, 20, 120, 14))
    eva = logo_text("Eva", 44, (200, 104, 216), (104, 32, 144), inner=(248, 152, 200))
    im.alpha_composite(eva, (66, 60))
    andw = logo_text("and", 20, (96, 200, 255), (32, 120, 232), inner=(255, 255, 255), widths=(0, 2, 1))
    im.alpha_composite(andw, (66 + eva.width - 6, 94))
    gf = logo_text("Good Friends", 38, (248, 152, 200), (224, 88, 136), inner=(255, 232, 240), maxw=250)
    im.alpha_composite(gf, ((320 - gf.width) // 2 + 4, 122))
    return im


@edit("TITLE.B16")
def title(name):
    im = load(name)
    out = Image.new("RGBA", im.size)
    for f in range(im.height // 240):
        out.paste(english_logo(im.crop((0, 240 * f, 320, 240 * f + 240))), (0, 240 * f))
    return out


@edit("CHOSAKU.B16")
def chosaku(name):
    """Copyright warning: the Japanese half says the same as the English half below it, so it goes and the
    English moves up to the middle of the screen."""
    im = load(name)
    eng = im.crop((0, 99, 320, 211))
    clear(im, (0, 28, 320, 184), (0x08, 0x08, 0x08))
    im.paste(eng, (0, (240 - eng.height) // 2))
    return im


# ---- character profiles (SYO*) ---------------------------------------------------------------------------------
PROFILE = dict(top=(0xE0, 0xE0, 0x80), bottom=(0xC8, 0xC0, 0x70), outline=(0x60, 0x50, 0x38))


def profiles():
    rows = open(os.path.join(paths.ROOT, "script", "en", "profiles.tsv"), encoding="utf8").read().splitlines()[1:]
    return {r.split("\t")[0]: r.split("\t")[1].replace("\\n", "\n") for r in rows if r.strip()}


@edit(*["SYO%d.B16" % i for i in range(1, 20)])
def syo(name):
    """Profile text, 264 x 168, transparent; paragraphs indented as in the original. Largest size that fits."""
    im = load(name)
    clear(im, (0, 0, im.width, im.height))
    text = profiles()[name]
    for size in (13, 12, 11):
        lines = wrap(text, size, im.width - 12, indent="   ")
        pitch = size + 3 if size > 11 else 13
        if len(lines) * pitch <= im.height:
            break
    for i, t in enumerate(lines):
        x = 9 if t.startswith(" ") else 1          # paragraph indent
        place(im, label(t.strip(), size, maxw=im.width - x - 1, **PROFILE), (x, i * pitch, im.width - x - 1, pitch), align="left")
    return im


NGREEN = dict(top=(0xA8, 0xD8, 0x00), bottom=(0x80, 0xB0, 0x00), outline=(0x20, 0x28, 0x18))
NTEAL = dict(top=(0x70, 0xD0, 0xC8), bottom=(0x48, 0xA0, 0x98), outline=(0x00, 0x10, 0x10))
NORANGE = dict(top=(0xE8, 0xA8, 0x10), bottom=(0xB8, 0x80, 0x00), outline=(0x28, 0x10, 0x00))
TITLEOL = (0x40, 0x40, 0x40)
G, T, O = "g", "t", "o"
NAMES_L = [("Nadia", G), ("Shinji Ikari", T), ("Noriko Takaya", O), ("Rei Ayanami", T), ("Marie", G),
           ("Misato Katsuragi", T), ("Jean Roque Raltique", G), ("Ritsuko Akagi", T), ("Kazumi Amano", O),
           ("Electra", G)]
NAMES_R = [("Toji Suzuhara", T), ("Koichiro Ohta", O), ("Gendo Ikari", T), ("King the Lion", G),
           ("Asuka Langley Soryu", T), ("Jung Freud", O), ("Gunbuster", O + "*"),
           ("Nadia: The Secret of Blue Water", G + "*"), ("Neon Genesis Evangelion", T + "*")]


def namestyle(k):
    st = dict({"g": NGREEN, "t": NTEAL, "o": NORANGE}[k[0]])
    if k.endswith("*"):                     # the three series titles have a grey outline
        st["outline"] = TITLEOL
    return st


def namemask(c):
    """Name letters: green, teal or orange fill, or their dark / grey outlines."""
    return ((c[1] > c[0] + 40 and c[1] > c[2] + 30) or (c[1] > c[0] + 40 and c[2] > c[0] + 40 and c[1] > 0x90)
            or (c[0] > 0xA0 and c[1] > 0x70 and c[2] < 0x40) or max(c) < 0x30 or (max(c) - min(c) < 8 and max(c) < 0x48))


def namefill(c):
    """Only the letters' fill colours (the outline is covered by growing the mask)."""
    return ((c[1] > c[0] + 40 and c[1] > c[2] + 30) or (c[1] > c[0] + 40 and c[2] > c[0] + 40 and c[1] > 0x90)
            or (c[0] > 0xA0 and c[1] > 0x70 and c[2] < 0x40))


@edit("SYO_NAME.B16")
def syo_name(name):
    """Big name labels for the profile screen: two 120-px columns of 48-px cells; the colour swatches stay."""
    im = load(name)
    for x0, names in [(0, NAMES_L), (120, NAMES_R)]:
        for i, (t, k) in enumerate(names):
            y0 = 48 * i
            clear(im, (x0, y0, 120, 48))
            words = t.split()
            lines = [t]
            if text_width(t, 16) > 114:            # two lines, split near the middle
                best = min(range(1, len(words)), key=lambda j: abs(text_width(" ".join(words[:j]), 16) - text_width(" ".join(words[j:]), 16)))
                lines = [" ".join(words[:best]), " ".join(words[best:])]
            for j, ln in enumerate(lines):
                place(im, label(ln, 16, maxw=116, **namestyle(k)), (x0 + 2, y0 + 24 - 10 * len(lines) + 20 * j, 116, 20))
    return im


@edit("SYO_SEL.B16")
def syo_sel(name):
    """Character list: 10 rows 16 px apart from y 58; left names from x 32, right names end at x 288."""
    im = plate(load(name), "Characters", (110, 21, 100, 15))
    # the letters use the same colours as the big labels in SYO_NAME: take that exact colour set
    src = load("SYO_NAME.B16")
    glyphs = {p[:3] for p in src.crop((0, 0, 240, 432)).get_flattened_data() if p[3]}
    from PIL import ImageChops
    allm = Image.new("L", im.size, 0)
    for i in range(10):                                   # one mask for all rows, then one fill
        y = 58 + 16 * i
        m = text_mask(im, (30, y - 1, 260, 14), lambda c: c in glyphs or max(c) < 0x50 or (c[0] > 0xA0 and c[1] > 0x70 and c[2] < 0x40) or (c[1] > c[0] + 40 and c[1] > c[2] + 30), grow=1)
        band = Image.new("L", im.size, 0)
        band.paste(255, (30, y - 1, 290, y + 13))         # not the underline below the row
        allm = ImageChops.lighter(allm, ImageChops.multiply(m, band))
    im = column_fill(im, allm, reach=16)
    # second pass: anything still far from its column's usual colour (leftover bits of letters) is refilled
    px = im.load()
    rows = [y for i in range(10) for y in range(57 + 16 * i, 71 + 16 * i)]
    m2 = Image.new("L", im.size, 0)
    mp = m2.load()
    for x in range(30, 290):
        col = sorted((px[x, y][:3] for y in rows), key=sum)
        med = col[len(col) // 2]
        for y in rows:
            if sum(abs(a - b) for a, b in zip(px[x, y][:3], med)) > 90:
                mp[x, y] = 255
    im = column_fill(im, m2, reach=16)
    for i in range(10):
        y = 58 + 16 * i
        t, k = NAMES_L[i]
        place(im, label(t, 12, maxw=150, **namestyle(k)), (31, y - 1, 150, 15), align="left")
        r = i if i < 6 else (i - 1 if i > 6 else None)
        if r is not None:
            t, k = NAMES_R[r]
            if t.startswith("Nadia:"):
                t = "The Secret of Blue Water"
            place(im, label(t, 12, maxw=128, **namestyle(k)), (160, y - 1, 129, 15), align="right")
    return im


@edit("SYO_BG.B16")
def syo_bg(name):
    """Profile screen frame: the 'play voice' button (the round play icon stays)."""
    im = load(name)
    # the box above shows the same stripes with nothing on them: take the strip behind the text from there
    im.paste(im.crop((199, 37, 266, 61)), (199, 92))
    place(im, label("Play Voice", 14, maxw=66, top=(0xE8, 0x80, 0x68), bottom=(0xC0, 0x60, 0x50), outline=(0x40, 0x20, 0x10)), (199, 93, 68, 22))
    return im


# ---- location captions (white on transparent, laid over scene pictures) --------------------------------------
CAPTION = dict(top=(0xF8, 0xF8, 0xF8), bottom=(0xC8, 0xC8, 0xC8), outline=(0x40, 0x40, 0x40))
HALL = "Mahjong Tournament Hall"
SCHOOL = "Okinawa Girls' Space High School"
CAPTIONS = {"SJ1_00.B16": ["Jean and Nadia's House"], "SJ1_18.B16": [HALL], "SM1_17.B16": [HALL, "After Round 1"],
            "SN1_00.B16": [SCHOOL], "SN1_10B.B16": [SCHOOL, "Locker Room"], "SN1_18.B16": ["Noriko's House"],
            "SN1_22B.B16": [SCHOOL, "School Grounds", "... The Next Day ..."], "SN1_26B.B16": [HALL],
            "SN1_29.B16": [HALL, "Cafeteria"], "SS1_20.B16": [HALL], "SS1_21B.B16": ["Inside the " + HALL]}


@edit(*CAPTIONS)
def caption(name):
    """One line centred at y 63-80, two lines at 51-68 / 76-93, as in the original."""
    im = load(name)
    clear(im, (0, 0, im.width, im.height))
    lines = CAPTIONS[name]
    tops = {1: [62], 2: [50, 75], 3: [40, 60, 84]}[len(lines)]
    for t, y in zip(lines, tops):
        place(im, label(t, 15, maxw=212, **CAPTION), (2, y, 212, 20))
    return im


# ---- the tournament flyer (in the art) ---------------------------------------------------------------------------
@edit("K_09.B16")
def k_09(name):
    """Dimmed backdrop of tournament flyers (one whole in the middle, x 78-242, with two more 80 px to either side
    lying under it). Text found by colour (it differs from the paper by only a few levels), filled in,
    English drawn in the same dim colours on the middle flyer and copied, shifted, onto the side flyers."""
    from PIL import ImageChops
    im = load(name)
    paper = (0x48, 0x48, 0x38)
    off = lambda c: sum(abs(a - b) for a, b in zip(c, paper)) > 12
    grey = lambda c: abs(c[0] - c[2]) <= 8 and c[0] >= 0x50
    rows = [((11, 33), off), ((33, 77), off), ((77, 95), off), ((124, 163), grey), ((197, 234), off)]
    W = im.width
    for (y0, y1), test in rows:
        for x0, x1 in [(0, 77), (80, 241), (243, W)]:
            im = inpaint(im, text_mask(im, (x0, y0, x1 - x0, y1 - y0), test, grow=1))
    small = dict(top=(0x40, 0x30, 0x28), bottom=(0x40, 0x30, 0x28), outline=None)
    title = dict(top=(0x38, 0x28, 0x20), bottom=(0x38, 0x30, 0x20), outline=(0x50, 0x50, 0x48))
    burst = dict(top=(0x60, 0x60, 0x60), bottom=(0x58, 0x58, 0x58), outline=(0x38, 0x30, 0x20))
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cx, cw = 80, 160
    for y, t in [(11, "Date: __ / __ (Sat)"), (22, "Place: Gaina Hall")]:
        place(layer, label(t, 10, **small), (cx, y, cw, 11))
    place(layer, label("GAINA MAHJONG", 17, maxw=cw, **title), (cx, 33, cw, 20))
    place(layer, label("TOURNAMENT", 17, maxw=cw, **title), (cx, 52, cw, 20))
    for y, t in [(77, "A mahjong tournament will be held."), (86, "Everyone is welcome to enter!")]:
        place(layer, label(t, 10, maxw=cw - 20, **small), (cx, y, cw, 10))
    place(layer, label("We'll grant you", 14, maxw=cw - 10, **burst), (cx, 126, cw, 18))
    place(layer, label("one wish!", 14, maxw=cw - 10, **burst), (cx, 144, cw, 18))
    for y, t in [(199, "Prize: the winner of this tournament"), (208, "gets one wish granted."), (222, "Organizer: GAINAX")]:
        place(layer, label(t, 10, maxw=cw - 16, **small), (cx, y, cw, 10))
    for dx, (x0, x1) in [(0, (77, 243)), (-80, (0, 77)), (80, (243, W))]:   # the side flyers lie under the middle one
        part = Image.new("RGBA", im.size, (0, 0, 0, 0))
        part.paste(layer, (dx, 0))
        clip = Image.new("L", im.size, 0)
        clip.paste(255, (x0, 0, x1, im.height))
        part.putalpha(ImageChops.multiply(part.getchannel("A"), clip))
        im.alpha_composite(part)
    return im


FLY_TITLE = dict(top=(0xD0, 0x58, 0x10), bottom=(0xC0, 0x48, 0x00), outline=(0xF8, 0xF8, 0xF0))
FLY_BURST = dict(top=(0xF8, 0xF8, 0xF8), bottom=(0xF0, 0xF0, 0xF0), outline=(0xB0, 0x40, 0x00))
# the flyer held up in three scenes: rough boxes around the title (red-orange letters, white edge) and around the
# slogan on the burst (white letters, 1 or 2 lines); position and angle are measured from the letters themselves.
FLYERS = {
    "SN1_13.B16": [([(38, 40), (140, 14), (146, 40), (44, 66)], ["GAINA MAHJONG"]), ((58, 66, 108, 46), ["We'll grant you", "one wish!"])],
    "SM1_15.B16": [((84, 16, 104, 52), ["GAINA MAHJONG"]), ((44, 48, 84, 64), ["We'll grant you", "one wish!"])],
    "SJ1_12.B16": [((64, 100, 108, 20), ["GAINA MAHJONG"])],
}
# SN1_13's slogan has pinkish anti-aliased edges: a wider white test and a bigger eraser there
WIDE = {"SN1_13.B16"}
WIDE_WHITE = lambda c: min(c) > 0xB8 or (c[0] > 0xE8 and c[1] > 0xB8 and c[2] > 0x90)
# where the measured angle / spacing is off (the flyer is bent): fixed (centre x, y, angle, length, font size)
FLYER_FIX = {("SN1_13.B16", 0): [(92, 40, 15.0, 100, 14)],
             ("SN1_13.B16", 1): [(105, 81, 13.0, 70, 10), (108, 95, 13.0, 84, 10)]}


def lines_of(m, n):
    """Principal axis of the mask's pixels -> n lines: [(centre x, y, angle deg ccw, length, height)]."""
    import numpy as np
    ys, xs = np.nonzero(np.array(m))
    pts = np.stack([xs, ys], 1).astype(float)
    c = pts.mean(0)
    u, sv, vt = np.linalg.svd(pts - c, full_matrices=False)
    d = vt[0] if vt[0][0] >= 0 else -vt[0]
    nrm = np.array([-d[1], d[0]])
    t, q = (pts - c) @ d, (pts - c) @ nrm
    out = []
    if n == 1:
        groups = [np.ones(len(q), bool)]
    elif n == 2:
        cut = (np.percentile(q, 25) + np.percentile(q, 75)) / 2
        groups = [q < cut, q >= cut]
    else:                                                   # the n - 1 widest gaps between rows of pixels
        qs = np.unique(np.round(q))
        gaps = np.argsort(np.diff(qs))[::-1][:n - 1]
        cuts = sorted((qs[i] + qs[i + 1]) / 2 for i in gaps)
        edges = [-np.inf] + cuts + [np.inf]
        groups = [(q >= a) & (q < b) for a, b in zip(edges, edges[1:])]
    import math
    for g in groups:
        tt, qq = t[g], q[g]
        mid = c + d * (tt.min() + tt.max()) / 2 + nrm * (qq.min() + qq.max()) / 2
        out.append((mid[0], mid[1], -math.degrees(math.atan2(d[1], d[0])), tt.max() - tt.min(), qq.max() - qq.min()))
    return sorted(out, key=lambda r: r[1])


@edit(*FLYERS)
def flyer(name):
    """Title and slogan of the flyer: the Japanese is removed and the English drawn at the same place and angle,
    only on the flyer's own colours, so hands and paws in front stay in front."""
    from PIL import ImageChops
    im = load(name)
    paperish = lambda c: (c[0] > 0xC8 and c[1] > 0x98 and c[2] < 0xB0) or (c[0] > 0xA8 and c[1] < 0x90 and c[2] < 0x60) or min(c) > 0xD8
    flyer_px = text_mask(im, (0, 0, im.width, im.height), paperish, grow=0)
    from PIL import ImageDraw
    for area, texts in FLYERS[name]:
        region = Image.new("L", im.size, 0)            # a box (x, y, w, h) or a polygon [(x, y), ...]
        if isinstance(area, tuple):
            x, y, w, h = area
            region.paste(255, (x, y, x + w, y + h))
        else:
            ImageDraw.Draw(region).polygon(area, fill=255)
        title = texts == ["GAINA MAHJONG"]
        core = (lambda c: c[0] > 0xB0 and c[0] - c[1] > 0x50 and c[2] < 0x60) if title else (WIDE_WHITE if name in WIDE else lambda c: min(c) > 0xD8)
        m = ImageChops.multiply(text_mask(im, (0, 0, im.width, im.height), core, grow=0), region)
        if title:   # the letters plus their white edge (the flyer's orange border is not inside the area)
            edge = ImageChops.multiply(text_mask(im, (0, 0, im.width, im.height), lambda c: min(c) > 0xD8, grow=0), region)
            m = ImageChops.lighter(m, edge)
        found = lines_of(m, len(texts))
        fix = FLYER_FIX.get((name, FLYERS[name].index((area, texts))))
        im = inpaint(im, m.filter(__import__("PIL.ImageFilter", fromlist=["x"]).MaxFilter(5 if name in WIDE and not title else 3)))
        style = FLY_TITLE if title else FLY_BURST
        for k, ((cx, cy, ang, ln, ht), text) in enumerate(zip(found, texts)):
            size = max(11, min(16, int(ht + 4)))
            if fix:
                cx, cy, ang, ln, size = fix[k]
            lab = label(text, size, maxw=int(ln + 6), **style)
            big = Image.new("RGBA", (lab.width + 8, lab.height + 8), (0, 0, 0, 0))
            big.alpha_composite(lab, (4, 4))
            rot = big.rotate(ang, resample=Image.BICUBIC, expand=True)
            rot.putalpha(rot.getchannel("A").point(lambda v: 255 if v >= 128 else 0))
            layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
            layer.alpha_composite(rot, (int(round(cx - rot.width / 2)), int(round(cy - rot.height / 2))))
            layer.putalpha(ImageChops.multiply(layer.getchannel("A"), flyer_px))
            im.alpha_composite(layer)
    return im


# ---- staff credits (ending pictures J_/M_/N_/S_ + card; text in script/en/credits.tsv) ------------------------
def _credit_cards():
    import csv
    cards = {}
    for r in csv.DictReader(open(os.path.join(paths.ROOT, "script", "en", "credits.tsv"), encoding="utf8"), delimiter="\t"):
        cards.setdefault(r["card"], []).append(r)
    return cards


CREDIT_CARDS = _credit_cards()
CREDIT_NAMES = ["%s_%s.B16" % (r, c) for c in CREDIT_CARDS for r in "JMNS"]
# extra areas (x, y, w, h) holding Japanese the glyph finder misses (letters blended into pale art, or bigger
# letters): their bright pixels are erased too
CREDIT_EXTRA = {}
# card 11 keeps the GAINAX logo and web address; only 企画 制作 is replaced (area of the letters)
CARD11 = {"J_11.B16": (26, 110, 100, 26), "M_11.B16": (10, 164, 104, 26),
          "N_11.B16": (34, 26, 104, 26), "S_11.B16": (16, 26, 104, 26)}


# cards with bigger letters: (tallest glyph group, English size)
CREDIT_BIG = {"10": (22, 14), "05": (22, 11), "05A": (22, 11), "06": (22, 11), "09": (22, 12)}


def credit_glyphs(im, tall=16):
    """Boxes (x0, y0, x1, y1) of white (#f8f8f8-ish) glyph groups the size of a line of credit text."""
    import numpy as np
    a = np.array(im.convert("RGB")).astype(int)
    w = (a.min(2) >= 0xA8) & (a.max(2) - a.min(2) <= 0x18)    # strokes are blended with the art (#b0-#e0)
    d = w.copy()
    for k in range(1, 7):
        d[:, k:] |= w[:, :-k]
        d[:, :-k] |= w[:, k:]
    H, W = d.shape
    seen = np.zeros_like(d)
    out, parts = [], []
    for y0 in range(H):
        for x0 in np.nonzero(d[y0] & ~seen[y0])[0]:
            if seen[y0, x0]:
                continue
            st, pts = [(y0, x0)], []
            seen[y0, x0] = True
            while st:
                y, x = st.pop()
                pts.append((y, x))
                for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= yy < H and 0 <= xx < W and d[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        st.append((yy, xx))
            pts = np.array(pts)
            (ya, xa), (yb, xb) = pts.min(0), pts.max(0) + 1
            parts.append([int(xa), int(ya), int(xb), int(yb)])
    merged = True                       # pieces of one glyph row stacked within 2 px (e.g. the top of 寧)
    while merged:
        merged = False
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                p, q = parts[i], parts[j]
                if p[0] < q[2] and q[0] < p[2] and max(p[1], q[1]) - min(p[3], q[3]) <= 2 \
                        and max(p[3], q[3]) - min(p[1], q[1]) <= tall:
                    parts[i] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]
                    del parts[j]
                    merged = True
                    break
            if merged:
                break
    for xa, ya, xb, yb in parts:
        core = (a[ya:yb, xa:xb].min(2) >= 0xE8).sum()
        if 7 <= yb - ya <= tall and xb - xa >= 6 and w[ya:yb, xa:xb].sum() >= 18 and core >= 6:
            out.append((xa, ya, xb, yb))

    def lined_up(b):   # text sits in rows and left-aligned columns; stray highlights in the art rarely do
        for o in out:
            if o is b:
                continue
            if abs(o[1] - b[1]) <= 2 and abs(o[3] - b[3]) <= 2:
                return True
            if (abs(o[0] - b[0]) <= 2 or abs(o[2] - b[2]) <= 2) and abs(o[1] - b[1]) <= 40:
                return True
        return False
    return out


ROLE = dict(top=(0xB8, 0xD0, 0xF8), bottom=(0x98, 0xB0, 0xE0), outline=None)
NAME = dict(top=(0xF8, 0xF8, 0xF8), bottom=(0xD8, 0xD8, 0xD8), outline=None)
SAFE = (16, 12, 304, 228)


def credit_box(im, rows, x, y, centre=False, size=11, middle=False):
    """Black box at (x, y) (moved inside the safe area) with the card's lines: a role (pale blue) and a name
    (white) in two columns; a line with only a person's name goes in the name column."""
    from PIL import ImageDraw
    lh, pad, gap = size + 2, 4, 8
    parts = []
    for r in rows:
        en = r["en"].replace("・", " · ").replace(" (?)", "")
        if "  " in en:
            role, nm = en.split("  ", 1)
        elif r["person"] and not centre:              # 姓　名 in the Japanese: a person (or studio) under the name column
            role, nm = "", en
        else:
            role, nm = en, None
        parts.append((role, nm))
    roles = [label(r, size, **(NAME if centre else ROLE)) for r, n in parts]
    names = [label(n, size, **NAME) if n else None for r, n in parts]
    paired = [i for i, (r, n) in enumerate(parts) if n is not None]
    col = max([roles[i].width for i in paired if parts[i][0]] or [0])
    col = col + gap if col else 0
    width = max([(col + names[i].width) if names[i] else roles[i].width for i in range(len(parts))])
    maxw = SAFE[2] - SAFE[0] - 2 * pad
    if width > maxw:                                   # too wide: smaller letters
        return credit_box(im, rows, x, y, centre, size - 1, middle)
    bw, bh = width + 2 * pad, len(parts) * lh + 2 * pad
    if middle:                                         # (x, y) is the centre of the box
        x, y = x - bw // 2 + pad, y - bh // 2 + pad
    x = min(max(x - pad, SAFE[0]), SAFE[2] - bw)
    y = min(max(y - pad, SAFE[1]), SAFE[3] - bh)
    ImageDraw.Draw(im).rectangle([x, y, x + bw - 1, y + bh - 1], fill=(0, 0, 0, 255))
    for i, (role, nm) in enumerate(parts):
        ly = y + pad + i * lh
        if centre:
            im.alpha_composite(roles[i], (x + (bw - roles[i].width) // 2, ly))
            continue
        if role:
            im.alpha_composite(roles[i], (x + pad + ((col - gap - roles[i].width) if nm else 0), ly))
        if nm:
            im.alpha_composite(names[i], (x + pad + col, ly))
    return (x, y, bw, bh)


# the flyer is also seen, dimmed, behind some ending cards: area around its title (polygon), letter colour test
END_FLYER = {n: ([(140, 28), (306, 70), (300, 106), (132, 62)], True) for n in ("M_05.B16", "M_05A.B16", "M_05B.B16", "M_05C.B16")}
END_FLYER["J_02B.B16"] = ([(90, 154), (256, 150), (256, 190), (90, 193)], True)
# J_02 / J_02A: the title is under the credits box; only the bottoms of its letters show: erased, no English
END_FLYER.update({n: ([(88, 174), (258, 172), (258, 194), (88, 196)], False) for n in ("J_02.B16", "J_02A.B16")})
END_TITLE = dict(top=(0x58, 0x20, 0x00), bottom=(0x50, 0x18, 0x00), outline=(0x70, 0x68, 0x60))


# The flyer's small print on J_02B (big enough to read there): (box, colour test, English lines or None = erase only).
# Short English: the full sentences would be ~5 px letters in boxes this size.
PRINT_DARK = lambda c: c[1] <= 64 and c[0] >= 64 and c[0] - c[2] >= 48      # dark red-brown letters on dim yellow
PRINT_GREY = lambda c: abs(c[0] - c[2]) <= 16 and c[0] >= 72                # grey letters on the orange burst
END_PRINT = {"J_02B.B16": [((118, 139, 92, 13), PRINT_DARK, ["Place: Gaina Hall"]),
                           ((136, 186, 96, 19), PRINT_DARK, ["Mahjong tournament!", "Everyone welcome!"]),
                           ((146, 230, 100, 10), PRINT_GREY, None)]}
# J_02 / J_02A: the same flyer lower down, its title under the credits box; the two middle lines still show
# (the flyer sits exactly where it is on J_02B, but the title eraser took the tops of these letters, so the lines
# are placed where they were measured on J_02B: centre x, y, angle, length)
END_PRINT.update({n: [((126, 180, 116, 26), PRINT_DARK, [("Mahjong tournament!", 181, 190, 3.1, 93),
                                                         ("Everyone welcome!", 183, 202, 3.1, 87)]),
                      ((136, 230, 120, 10), PRINT_GREY, None)] for n in ("J_02.B16", "J_02A.B16")})
# M_05 / M_05A / M_05C (same flyer, title already replaced): date + place above the title, two lines below it.
# M_05B: the slogan on the burst and three lines of prize text. Areas may be polygons; the letters are told from the
# paper (96, 72-88, 32-64) and the title / burst (80, 32, 0: no blue) by colour.
PRINT_M = lambda c: c[2] >= 8 and ((72 <= c[0] <= 88 and c[1] <= 72) or (c[0] >= 96 and c[1] <= 56))
def _band(x0, y0, length, height, ang):
    """Polygon of a strip starting at (x0, y0), running `ang` degrees below the horizontal."""
    import math
    d = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    return [(round(x0 + d[0] * s - d[1] * t), round(y0 + d[1] * s + d[0] * t))
            for s, t in ((0, 0), (length, 0), (length, height), (0, height))]


# all four M_05 cards show the same flyer in the same place (measured shift 0); only the credits box differs
M_FLYER = [(_band(192, 6, 100, 36, 14.2), PRINT_M, ["Date: Oct. __ (Sat)", "Place: Gaina Hall"]),
           (_band(148, 56, 128, 30, 14.2), PRINT_M,
            # measured (208, 78) / (207, 92) at -14.4; line 1 kept clear of the English title's end
            [("Mahjong tournament!", 199, 76, -14.4, 96), ("Everyone welcome!", 205, 92, -14.4, 112)]),
           ([(84, 98), (128, 95), (214, 157), (204, 186), (80, 126)], PRINT_GREY, ["We'll grant you", "one wish!"]),
           # three lines too close for the automatic split: placed from the zoomed original
           ([(36, 140), (70, 138), (180, 212), (176, 240), (36, 212)], PRINT_M,
            [("Prize: the winner of this tournament", 105, 189, -32.0, 141),
             ("gets one wish granted.", 93, 192, -34.0, 103),
             ("Organizer: GAINAX", 78, 206, -35.0, 59)])]
for _n in ("M_05.B16", "M_05A.B16", "M_05B.B16", "M_05C.B16"):
    END_PRINT[_n] = M_FLYER
END_PRINT_BURST = dict(top=(0x60, 0x60, 0x60), bottom=(0x58, 0x58, 0x58), outline=(0x40, 0x18, 0x00))
END_PRINT_STYLE = dict(top=(0x58, 0x28, 0x10), bottom=(0x58, 0x28, 0x10), outline=None)


def end_print(im, items):
    from PIL import ImageChops, ImageDraw
    for area, test, lines in items:
        if isinstance(area, list):                             # polygon
            region = Image.new("L", im.size, 0)
            ImageDraw.Draw(region).polygon(area, fill=255)
            x0, y0, x1, y1 = region.getbbox()
            m = ImageChops.multiply(text_mask(im, (x0, y0, x1 - x0, y1 - y0), test, grow=1), region)
        else:
            m = text_mask(im, area, test, grow=1)
        if not m.getbbox():
            continue
        style, size = (END_PRINT_BURST, 14) if test is PRINT_GREY else (END_PRINT_STYLE, 9)
        if lines and isinstance(lines[0], tuple):              # fixed places
            found, lines = [l[1:] + (0,) for l in lines], [l[0] for l in lines]
        else:
            found = lines_of(m, len(lines)) if lines else []
        im = inpaint(im, m)
        for (cx, cy, ang, length, _), t in zip(found, lines or []):
            lab = label(t, size, maxw=int(length) + 6, **style).rotate(ang, expand=True, resample=Image.BICUBIC)
            pos = (round(cx - lab.width / 2), round(cy - lab.height / 2))
            under = im.crop(pos + (pos[0] + lab.width, pos[1] + lab.height)).convert("RGB")
            paper = under.point(lambda v: 0).convert("L")     # only on the paper: not on the pen lying across it
            paper.putdata([255 if c[2] < 0x50 else 0 for c in under.get_flattened_data()])
            lab.putalpha(ImageChops.multiply(lab.getchannel("A"), paper))
            im.alpha_composite(lab, pos)
    return im


def end_flyer(im, poly, draw=True):
    """Replace the dimmed flyer title ガイナ麻雀大会 with GAINA MAHJONG at the same angle (letters dark red-brown
    with a grey edge on dimmed yellow paper)."""
    from PIL import ImageChops, ImageDraw, ImageFilter as F
    region = Image.new("L", im.size, 0)
    ImageDraw.Draw(region).polygon(poly, fill=255)
    full = (0, 0, im.width, im.height)
    core = ImageChops.multiply(text_mask(im, full, lambda c: c[0] >= 0x40 and c[1] <= 0x30 and c[2] <= 0x18, grow=0), region)
    edge = ImageChops.multiply(text_mask(im, full, lambda c: min(c) >= 0x60 and max(c) - min(c) <= 0x10, grow=0), region)
    found = lines_of(core, 1)[0]
    im = inpaint(im, ImageChops.lighter(core, edge).filter(F.MaxFilter(3)))
    if not draw:
        return im
    cx, cy, ang, ln, ht = found
    lab = label("GAINA MAHJONG", max(14, min(24, int(ht + 2))), maxw=int(ln + 6), **END_TITLE)
    big = Image.new("RGBA", (lab.width + 8, lab.height + 8), (0, 0, 0, 0))
    big.alpha_composite(lab, (4, 4))
    rot = big.rotate(ang, resample=Image.BICUBIC, expand=True)
    rot.putalpha(rot.getchannel("A").point(lambda v: 255 if v >= 128 else 0))
    im.alpha_composite(rot, (int(round(cx - rot.width / 2)), int(round(cy - rot.height / 2))))
    return im


@edit(*CREDIT_NAMES)
def credits(name):
    """Japanese glyphs erased (filled in from the art around them), the card's English drawn on one black box
    starting where the Japanese text started."""
    from PIL import ImageChops
    im = load(name)
    card = name[2:-4]
    if card == "11":
        x, y, w, h = CARD11[name]
        m = text_mask(im, (x, y, w, h), lambda c: min(c) >= 0xC0, grow=1)
        im = inpaint(im, m)
        bb = m.getbbox()
        credit_box(im, CREDIT_CARDS[card][:1], bb[0], bb[1] + 2, size=13)
        return im
    if name in END_FLYER:
        im = end_flyer(im, *END_FLYER[name])
    rows = CREDIT_CARDS["01C" if card == "01" and name[0] != "J" else card]
    tall, size = CREDIT_BIG.get(card, (16, 11))
    boxes = credit_glyphs(im, tall)
    m = Image.new("L", im.size, 0)
    import numpy as np
    rgb = np.array(im.convert("RGB")).astype(int)
    for x0, y0, x1, y1 in boxes:
        # brighter than the art just around this word (the ring 2 px outside its box) = part of the letters
        ring = np.concatenate([rgb[max(y0 - 2, 0), x0:x1], rgb[min(y1 + 1, im.height - 1), x0:x1],
                               rgb[y0:y1, max(x0 - 2, 0)], rgb[y0:y1, min(x1 + 1, im.width - 1)]])
        bg = int(np.median(ring.min(1)))
        lim = min(0xA8, bg + 0x28)
        m = ImageChops.lighter(m, text_mask(im, (x0, y0, x1 - x0, y1 - y0),
                                            lambda c, lim=lim: min(c) >= lim and max(c) - min(c) <= 0x18, grow=2))
    for x, y, w, h in CREDIT_EXTRA.get(name, []):
        m = ImageChops.lighter(m, text_mask(im, (x, y, w, h), lambda c: min(c) >= 0xC0, grow=1))
    im = inpaint(im, m)
    # leftovers: thin marks (ー, 。) that are too small to be found alone, next to (within 8 px of) erased text
    near = m.filter(ImageFilter.MaxFilter(17))
    left = ImageChops.multiply(text_mask(im, (0, 0, im.width, im.height), lambda c: min(c) >= 0xB8 and max(c) - min(c) <= 0x18, grow=1), near)
    if left.getbbox():
        im = inpaint(im, left)
    if name in END_PRINT:                               # after the staff text is gone (it crosses the flyer)
        im = end_print(im, END_PRINT[name])
    import numpy as np
    ys, xs = np.nonzero(np.array(m))                    # centre of the Japanese text, weighted by its pixels
    credit_box(im, rows, int(xs.mean()), int(ys.mean()), centre=card == "12", size=size, middle=True)
    return im


# ---- win screen: hand names and player names (YAKU_SP atlas) --------------------------------------------------
# cells 72 x 16 at x 80 / 160 / 240, row y = 16 * i; names 24 px apart in x 0-70. Glossary names; the long ones
# shortened as on the Rules screen. (240, 192) is an unclear extra cell: never made a sprite (VS2.MES), left.
YAKU = {80: ["Concealed Draw", "Ready, One-Shot", "Ready", "All Runs", "All Simples", "Double Run", "Two Double Runs",
             "Value Tiles", "Value Tiles", "Value Tiles", "All Triplets", "Outside Hand", "Three-Color Run",
             "Straight", "3-Color Triplets", "Terminals & Honors", "3 Hidden Triplets", "Three Kongs",
             "Little 3 Dragons", "Half Flush", "Full Flush", "Pure Outside Hand", "Seven Pairs", "Last Tile Draw",
             "Last Discard", "Double Ready", "Bonus Tiles", "Hidden Bonus", "After a Kong", "Robbing a Kong"],
        160: ["4 Hidden Triplets", "Big 3 Dragons", "Big Four Winds", "Little Four Winds", "All Honors",
              "All Terminals", "All Green", "Four Kongs", "Thirteen Orphans", "Heavenly Hand", "Earthly Hand",
              "Discard Hand", "Human Hand", "8 Wins in a Row", "Nine Gates", "8 Wins in a Row", None, "Kong Bonus",
              "Big Wheels", "Four Step Pongs"],
        240: ["Limit Hand", "Full Hand", "Big Hand", "Double Hand", "Triple Hand", "Counted Limit", "Double Limit Hand"]}
YAKU_13 = (160, 336)          # 十三不塔 sits in its own box lower down
YAKU_STYLE = dict(top=(0xA0, 0x60, 0x48), bottom=(0x88, 0x48, 0x30), outline=(0xD8, 0xB8, 0x90))


@edit("YAKU_SP.B16")
def yaku_sp(name):
    im = load(name)
    cells = [(x, 16 * i, t) for x, ts in YAKU.items() for i, t in enumerate(ts) if t]
    cells.append(YAKU_13 + ("13 Unconnected",))
    for x, y, t in cells:
        clear(im, (x, y, 72, 16))
        size = 11 if text_width(t, 11) <= 70 else 10
        place(im, label(t, size, maxw=71, **YAKU_STYLE), (x, y + 2, 72, 13), valign="top")
    for i, t in enumerate(TAISEN_NAMES):
        clear(im, (0, 24 * i, 70, 24))
        place(im, label(t, 15, maxw=68, **NAMEYEL), (0, 24 * i + 3, 70, 19))
    return im


# ---- versus screen: name stars (T_NAME.B8, 480 x 320: 3 columns of 160, 5 rows of 64) ------------------------
T_NAMES = [["Jean", "Kazumi", "Rei"], ["Noriko", "Electra", "Marie"], ["Shinji", "Nadia", "Asuka"],
           ["Misato", "Ritsuko", "Shirotsugh"], ["Jung", "Gendo", None]]
STARNAME = dict(top=(0xC8, 0x98, 0xC0), bottom=(0xA0, 0x78, 0xA8), outline=(0x58, 0x48, 0x88))


@edit("T_NAME.B8")
def t_name(name):
    im = load(name)
    purple = lambda c: c[2] >= c[1] + 0x18
    for r, row in enumerate(T_NAMES):
        for k, t in enumerate(row):
            if not t:
                continue
            box = (160 * k, 64 * r, 160, 64)
            m = text_mask(im, box, purple, grow=1)
            bb = m.getbbox()
            im = inpaint(im, m)
            cx, cy = (bb[0] + bb[2]) // 2, (bb[1] + bb[3]) // 2
            lab = label(t, 21, maxw=max(bb[2] - bb[0] + 16, 70), **STARNAME)
            place(im, lab, (cx - 80, cy - 14, 160, 28))
    return im


def pack_any(name, im):
    return pics.pack_b8(im, name) if name.upper().endswith(".B8") else pics.pack_image(im)


def build(names=None):
    out = {}
    for n in names or sorted(EDITS):
        im = EDITS[n](n)
        out[n] = pack_any(n, im)
    return out


def main(a):
    os.makedirs(OUT, exist_ok=True)
    for n in a or sorted(EDITS):
        im = EDITS[n](n)
        im.save(os.path.join(OUT, n + ".png"))
        bg = Image.new("RGBA", im.size, (40, 40, 40, 255))
        bg.alpha_composite(im)
        bg.resize((im.width * 3, im.height * 3), Image.NEAREST).save(os.path.join(OUT, n + ".x3.png"))
        orig = open(os.path.join(pics.BIND, n), "rb").read()
        assert len(pack_any(n, im)) == len(orig), n
        print(n, "ok")


if __name__ == "__main__":
    main(sys.argv[1:])
