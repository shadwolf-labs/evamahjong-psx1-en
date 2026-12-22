r"""Movie subtitles (the opening OPEN1.STR: Rei's monologue). NOTES.md "Movie subtitles".

The movie player plays 24-bit MDEC frames, 320x240 (480 halfwords wide in video memory), uploaded in 16-pixel
strips by the decoder callback 0x8001E5E8 with LoadImage (`jal 0x80027764` at 0x8001E620; a0 = strip rectangle
0x80099FBC, x in halfwords, w 24, h 240; a1 = strip pixels, 48 bytes a row). The graphics chip cannot draw on a
24-bit picture, so - as in Yamato PSX - the text is written into each strip's pixels before the upload:

  0x8001E620 `jal LoadImage` -> `jal MV` (resident, in the never-called StoreImage 0x800277C4, 96 bytes): if our
  pack SUBS.DAT is in memory, jump to its MOVSLICE entry (pack word +12), else to LoadImage.
  MOVSLICE: the movie = its start position on the disc (CdlLOC at 0x80099F88); the frame = the stream's frame
  number (0x80099FE0, from the frame's sector header, so the timing follows the movie at any CD speed). If a
  subtitle is on for that frame, its prepared 2-bit picture (320 x BANDH: 0 = movie, 1 = black, 2 = white) is
  copied into the strip's rows BANDY.., then LoadImage.

Pictures are made here (Cabin Condensed, white letters, black outline), so the game does no text drawing.
Text: script/en/movies.tsv (movie, start s, end s, English - the Japanese is in script/ja/movies.tsv; "\n" = new line). 15 frames a second.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

TEXT = os.path.join(paths.ROOT, "script", "en", "movies.tsv")
FPS = 15
BANDY = 186                 # first picture row of the subtitle band (picture rows 0-239; TV-safe bottom ~ 220)
BANDH = 36
SIZE = 13                   # letter size (Cabin Condensed, px)
LINEH = 15
MINSHOW = 1.6               # seconds a line stays at least
TAIL = 0.4                  # seconds a line stays after its speech, when there is time before the next
# movie start positions (CdlLOC words: minute, second, sector BCD, track 0) - from the disc's file records
MOVIES = {"OPEN1": 74050}

EXE = dict(LOADIMAGE=0x80027764, CALL=0x8001E620, STOREIMAGE=0x800277C4, STOREIMAGE_END=0x80027824)

RESIDENT = r"""
MV:                         # in place of `jal LoadImage` in the movie strip callback (a0 = rect, a1 = pixels)
    lui t0, 0x800c
    lw t1, 0(t0)
    lui t2, MAGIC_HI
    ori t2, t2, MAGIC_LO
    bne t1, t2, LOADIMAGE
    nop
    lw t9, 12(t0)           # the pack's MOVSLICE (ends in LoadImage)
    nop
    jr t9
    nop
"""

ASM = r"""
MOVSLICE:                   # a0 = strip rect, a1 = strip pixels: both kept for LoadImage
    lui t0, 0x800a
    lw t1, -0x6078(t0)      # 0x80099F88: start position of this movie
    la t2, MOVLIST
MV_MOV:
    lw t3, 0(t2)
    nop
    beq t3, zero, MV_GO
    nop
    beq t3, t1, MV_FOUND
    nop
    b MV_MOV
    addiu t2, t2, 8
MV_FOUND:
    lw t3, 4(t2)            # its lines: (first frame, last frame + 1) halves, picture address
    lhu t4, -0x6020(t0)     # 0x80099FE0: frame number
    ori t9, zero, 0xffff
MV_LINE:
    lhu t5, 0(t3)
    lhu t6, 2(t3)
    beq t5, t9, MV_GO
    sltu t7, t4, t5
    bne t7, zero, MV_NEXT   # not yet (a later line may still be on: lists are by start, lines may overlap)
    sltu t7, t4, t6
    bne t7, zero, MV_SHOW
    nop
MV_NEXT:
    b MV_LINE
    addiu t3, t3, 12
MV_SHOW:
    lhu t5, 8(t3)           # first row x 48 (bytes into the strip)
    lhu t6, 10(t3)          # rows
    lw t4, 4(t3)            # its picture
    lh t2, 0(a0)            # strip x in halfwords (24 per strip)
    nop
    slti t3, t2, 480
    bne t3, zero, MV_X
    nop
    addiu t2, t2, -480
MV_X:
    srl t2, t2, 3           # strip number * 3
    ori t3, zero, 0x5556
    multu t2, t3
    mflo t2
    srl t2, t2, 16          # strip number
    sll t2, t2, 2           # 16 pixels = 4 bytes of each picture row
    addu t4, t4, t2
    addu t5, a1, t5
MV_ROW:
    lw t7, 0(t4)
    nop
    beq t7, zero, MV_NROW
    move t8, t5
    addiu t9, zero, 16
MV_PIX:
    andi t0, t7, 3
    beq t0, zero, MV_SKIP
    addiu t1, zero, 2
    beq t0, t1, MV_W
    addiu t1, zero, 0xff
    move t1, zero
MV_W:
    sb t1, 0(t8)
    sb t1, 1(t8)
    sb t1, 2(t8)
MV_SKIP:
    srl t7, t7, 2
    addiu t9, t9, -1
    bne t9, zero, MV_PIX
    addiu t8, t8, 3
MV_NROW:
    addiu t4, t4, 80
    addiu t6, t6, -1
    bne t6, zero, MV_ROW
    addiu t5, t5, 48
MV_GO:
    j LOADIMAGE
    nop
"""


def loc_word(lba):
    """CdlLOC of a sector (minute, second, sector in BCD, track 0) as a little-endian word."""
    a = lba + 150
    bcd = lambda v: (v // 10) << 4 | v % 10
    return bcd(a // 4500) | bcd(a // 75 % 60) << 8 | bcd(a % 75) << 16


def load():
    """{movie: [(first frame, end frame, English)]}, frames counted from 1 at the movie's start."""
    rows = []
    for ln in open(TEXT, encoding="utf-8").read().splitlines()[1:]:
        if ln.strip() and not ln.startswith("#"):
            m, s, e, en = ln.split("\t")
            fr = s.startswith("f")              # f1162: a movie frame number (title cards), shown as given
            s = (int(s[1:]) - 1) / FPS if fr else float(s)
            e = (int(e[1:]) - 1) / FPS if e.startswith("f") else float(e)
            rows.append((m, s, e, en.replace("\\n", "\n"), fr))
    out = {}
    for m in sorted({r[0] for r in rows}):
        lst = sorted(r[1:] for r in rows if r[0] == m)
        cards = []
        for i, (s, e, en, fr) in enumerate(lst):
            nxt = lst[i + 1][0] - 0.1 if i + 1 < len(lst) else 1e9
            if not fr:
                e = min(max(e + TAIL, s + MINSHOW), max(nxt, e))
            cards.append((round(s * FPS) + 1, round(e * FPS) + 1, en))
        out[m] = cards
    return out


def picture(text):
    """2-bit picture 320 x BANDH (bytes, 80 a row; pixel i of a 16-pixel group = bits 2i of a little-endian word)
    and the PIL preview."""
    from PIL import Image, ImageFilter
    from pictext import mask
    W = 320
    lines = text.split("\n")
    white = Image.new("L", (W, BANDH), 0)
    top = (BANDH - LINEH * len(lines)) // 2 + 1
    for i, ln in enumerate(lines):
        m = mask(ln, SIZE, maxw=W - 16)
        white.paste(m, ((W - m.width) // 2, top + i * LINEH + (LINEH - m.height) // 2), m)
    black = white.filter(ImageFilter.MaxFilter(3))
    import numpy as np
    wv = np.array(white) > 0
    bv = np.array(black) > 0
    v = np.where(wv, 2, np.where(bv, 1, 0)).astype(np.uint32)
    out = bytearray()
    for y in range(BANDH):
        for g in range(W // 16):
            word = 0
            for i in range(16):
                word |= int(v[y, g * 16 + i]) << (2 * i)
            out += struct.pack("<I", word)
    return bytes(out), v


TITLE_Y, TITLE_H = 80, 68      # the movie's last seconds: the Japanese title (rows 85-142) on black
TITLE = {"[title1]": 1, "[title2]": 2}


def title_card(level):
    """The English title as on the title screen (BTITLE): NEON GENESIS EVANGELION / Eva and Good Friends + heart,
    on black over rows TITLE_Y.. (level 1: first line only, while the second is not shown yet)."""
    from PIL import Image
    import numpy as np
    from pictext import mask
    W = 320
    v = np.zeros((TITLE_H, W), np.uint32)
    v[:, 32:288] = 1
    m = np.array(mask("NEON GENESIS EVANGELION", 13)) > 0
    x, y = (W - m.shape[1]) // 2, 88 - TITLE_Y
    v[y:y + m.shape[0], x:x + m.shape[1]][m] = 2
    if level == 2:
        heart = np.array(Image.open(os.path.join(paths.ROOT, "work", "pics", "BTITLE.B16.png")).convert("L"))
        heart = heart[112:142, 256:278] > 100           # the title screen's heart (tools/pics.py render)
        t = np.array(mask("Eva and Good Friends", 24, maxw=200)) > 0
        x0 = (W - t.shape[1] - heart.shape[1] - 2) // 2
        y = 109 + (30 - t.shape[0]) // 2 - TITLE_Y
        v[y:y + t.shape[0], x0:x0 + t.shape[1]][t] = 2
        hx = x0 + t.shape[1] + 2
        v[112 - TITLE_Y:142 - TITLE_Y, hx:hx + heart.shape[1]][heart] = 2
    return v


def pack_bits(v):
    out = bytearray()
    for y in range(v.shape[0]):
        for g in range(v.shape[1] // 16):
            word = 0
            for i in range(16):
                word |= int(v[y, g * 16 + i]) << (2 * i)
            out += struct.pack("<I", word)
    return bytes(out)


def card_picture(en):
    """-> (2-bit values array, first row)."""
    if en in TITLE:
        return title_card(TITLE[en]), TITLE_Y
    return picture(en)[1], BANDY


def data(base):
    """-> MOVLIST + lines + pictures, placed at `base`. Line = (first frame, end frame, picture, row x 48, rows)."""
    subs = load()
    pics, index = [], {}
    for m, cards in subs.items():
        for _, _, en in cards:
            if en not in index:
                v, y = card_picture(en)
                index[en] = (len(pics), y, v.shape[0])
                pics.append(pack_bits(v))
    ml_size = 8 * len(subs) + 8
    lines_size = sum(12 * len(c) + 12 for c in subs.values())
    pic0 = base + ml_size + lines_size
    pic0 += -pic0 % 4
    offs, a = [], pic0
    for p in pics:
        offs.append(a)
        a += len(p)
    out, la = bytearray(), base + ml_size
    lines = bytearray()
    for m, cards in subs.items():
        out += struct.pack("<II", loc_word(MOVIES[m]), la + len(lines))
        for s, e, en in cards:
            i, y, h = index[en]
            lines += struct.pack("<HHIHH", s, e, offs[i], y * 48, h)
        lines += struct.pack("<HHIHH", 0xFFFF, 0xFFFF, 0, 0, 0)
    out += bytes(8) + lines
    out += bytes(pic0 - base - len(out))
    for p in pics:
        out += p
    return bytes(out)


def preview(path):
    from PIL import Image
    import numpy as np
    subs = load()
    vs = [card_picture(en)[0] for c in subs.values() for _, _, en in c]
    H = sum(v.shape[0] for v in vs)
    a = np.zeros((H, 320, 3), np.uint8)
    a[:] = (40, 60, 120)
    y = 0
    for v in vs:
        blk = a[y:y + v.shape[0]]
        blk[v == 1] = 0
        blk[v == 2] = 255
        y += v.shape[0]
    Image.fromarray(a).resize((640, 2 * H), Image.NEAREST).save(path)


if __name__ == "__main__":
    for m, c in load().items():
        for s, e, en in c:
            print(m, s, e, en.replace("\n", " / "))
    if len(sys.argv) > 1:
        preview(sys.argv[1])
