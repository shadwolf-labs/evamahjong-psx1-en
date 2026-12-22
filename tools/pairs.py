"""English "pair codes": two 6-pixel letters in one character cell of the game's text.

The game draws every character from the BIOS font (Krom2RawAdd, 16x15, 1 bit per pixel) into a text buffer with
16-px cells (14 a line), which is shown on screen at 3/4 width. A cell holds two 8-px letters made from the
6x12 X11 font (tools/font6.py) so that each shows as 6 px after the squeeze (widen()). Our GLYPH routine
(tools/exepatch.py) builds the cell for any code whose first byte is 0x82-0x9D; other codes (Japanese, the
％ line break 0x8193, ...) go on to the BIOS as before. The code is computed, no table:

  idx = a * N + b          a, b = positions of the two letters in ALPHA (N letters)
  code = (0x82 + idx // 254) << 8 | (2 + idx % 254)      second byte 0x02-0xFF: never 00/01, which the
                                                         engine counts when it skips a block of script.
A .MES stores it as one dictionary byte (the 128 most used codes of the file) or as two bytes (first - 0x20).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ALPHA = (" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
         ".,!?'\"-:;()&/~*+%#…♪♥")
N = len(ALPHA)                     # 84
POS = {c: i for i, c in enumerate(ALPHA)}
LEAD0 = 0x82
assert N * N <= 254 * (0x9F - LEAD0 + 1)
NEWLINE = "％"                      # the engine's line break (0x8193)

# text substitutions before encoding (typographic characters -> our alphabet)
SUBST = {"’": "'", "‘": "'", "“": '"', "”": '"', "—": "-", "–": "-", "...": "…"}


def code(a, b):
    idx = POS[a] * N + POS[b]
    return (LEAD0 + idx // 254) << 8 | (2 + idx % 254)


def decode(c):
    idx = ((c >> 8) - LEAD0) * 254 + (c & 0xFF) - 2
    return ALPHA[idx // N] + ALPHA[idx % N]


def clean(s):
    for k, v in SUBST.items():
        s = s.replace(k, v)
    return s


def line_codes(line):
    """One display line -> list of codes (odd length padded with a space)."""
    line = clean(line)
    bad = [c for c in line if c not in POS]
    if bad:
        raise ValueError(f"characters not in the English font: {''.join(sorted(set(bad)))!r} in {line!r}")
    if len(line) % 2:
        line += " "
    return [code(line[i], line[i + 1]) for i in range(0, len(line), 2)]


def text_codes(text, trailing_break):
    """English text with '\\n' line breaks -> codes; ％ (0x8193) between lines and at the end if wanted."""
    out = []
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        out += line_codes(ln)
        if i < len(lines) - 1 or trailing_break:
            out.append(0x8193)
    return out


def font_rows(ch):
    """13 display rows (6-bit masks) for one letter: a blank top row + the 12 rows of the 6x12 font."""
    import font6
    if ch == "…":
        g = [0] * 12
        g[9] = 0b101010
    elif ch == "♪":
        g = [0, 0b000110, 0b000101, 0b000101, 0b000100, 0b000100, 0b011100, 0b111100, 0b011000, 0, 0, 0]
    elif ch == "♥":
        g = [0, 0, 0b011011, 0b111111, 0b111111, 0b111111, 0b011110, 0b001100, 0, 0, 0, 0]
    else:
        g = font6.glyph(ch)
    return [0] + g


def widen(r):
    """6-px row (bit 5 = left) -> 8-px row (bit 7 = left) for a cell that is shown at 3/4 width.
    The text buffer (16-px cells, 224 px a line) is drawn on screen 168 px wide, which drops buffer columns
    3, 7, 11, 15 (u = x * 4/3): columns 3 and 7 repeat their left neighbour, so the letter shows as its 6 px
    whichever way the rounding goes."""
    c = [(r >> (5 - i)) & 1 for i in range(6)]
    cols = [c[0], c[1], c[2], c[2], c[3], c[4], c[5], c[5]]
    return sum(b << (7 - i) for i, b in enumerate(cols))


def font_table():
    """N letters x 13 bytes (8-px rows, bit 7 = leftmost pixel) for GLYPH."""
    out = bytearray()
    for ch in ALPHA:
        for r in font_rows(ch):
            out.append(widen(r))
    return bytes(out)


if __name__ == "__main__":
    for s in ("He", "y!", "  ", "♥…"):
        c = code(s[0], s[1])
        print(repr(s), hex(c), repr(decode(c)))
    print(N, "letters; font table", len(font_table()), "bytes; max code", hex(code(ALPHA[-1], ALPHA[-1])))
