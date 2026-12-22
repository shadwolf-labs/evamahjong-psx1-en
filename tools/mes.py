"""AI5 engine .MES scripts (PS1 "Eva to Yukai na Nakama-tachi"; written so Girlfriend of Steel PS1 can copy it).

File layout (worked out from the interpreter in SLPS_014.85, 0x80011EA4.., see NOTES.md):
  u16 LE  code_start (= 2 + 2 * number of dictionary characters)
  dictionary: two-byte Shift-JIS characters (big-endian), up to 128
  code: statements, until the end of the file

Text is not a command: any byte >= 0x61 met where a statement is expected is a character:
  0x80-0xFF  dictionary character (b - 0x80)
  0x61-0x7F  two bytes = Shift-JIS character with the first byte lowered by 0x20 (0x81-0x9F -> 0x61-0x7F)
  Special characters: ％ (0x8193) = new line, ＠ (0x8197) = handled specially by the engine (see NOTES.md).

Statements (byte -> arguments):
  00 end of block / return      01 block start (a no-op when run)      02 end (return 0)
  04 SS  sub-command: 10 = WHILE  0F EXPR BLOCK;  11, 12 = none;  other = PLIST
  06 .. 06  string (skipped)
  0A  NUM EXPR {02 EXPR}        0B  EXPR EXPR {02 EXPR}        0C  VAR EXPR
  0D, 0E  VAR EXPR EXPR {02 EXPR}
  0F  IF: EXPR BLOCK {02 [0F EXPR] BLOCK}   (02 + BLOCK = else, 02 0F EXPR BLOCK = else-if)
  11  none            10, 12-1F  PLIST
BLOCK = 01 statements 00.  Control flow is only nested blocks - there are no jump offsets, so text may change
length freely.
EXPR = RPN tokens ending with 03: 30-3F small number, 07 x / 08 x y / 09 x y z number, 40-5A variable,
  20-2F operator (2D and 2F are followed by a NUM). Any other byte also ends the expression (and is consumed).
PLIST = up to 20 items separated by 02; an item is 06 string 06, a BLOCK, or an EXPR (only if the byte is
  07-09 or 20-5A; otherwise the list is empty/ends).

Usage:
  python -X utf8 -I tools/mes.py check            parse + re-encode every work/bind/*.MES, must be identical
  python -X utf8 -I tools/mes.py text FILE.MES    print the text segments
"""
import glob
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

BIND = os.path.join(paths.ROOT, "work", "bind")


class ParseError(Exception):
    pass


def char(b2):
    """Two bytes -> the Shift-JIS character, or {XXXX} for a code that isn't one (English pair codes)."""
    try:
        return b2.decode("cp932")
    except UnicodeDecodeError:
        return "{%02X%02X}" % (b2[0], b2[1])


class Mes:
    """seg list: ('code', bytes) and ('text', str) alternate as they occur in the file."""

    def __init__(self, data):
        self.data = data
        start = struct.unpack("<H", data[:2])[0]
        self.dic = [char(data[i:i + 2]) for i in range(2, start, 2)]
        self.start = start
        self.segs = []
        self._code = bytearray()
        self.p = start
        n = len(data)
        while self.p < n:
            self.stmt(top=True)
        self._flush()

    # -- output helpers
    def _flush(self):
        if self._code:
            self.segs.append(("code", bytes(self._code)))
            self._code = bytearray()

    def take(self, k=1):
        if self.p + k > len(self.data):
            raise ParseError(f"past end at {self.p:#x}")
        b = self.data[self.p:self.p + k]
        self._code += b
        self.p += k
        return b

    def peek(self, k=0):
        return self.data[self.p + k] if self.p + k < len(self.data) else None

    # -- grammar
    def num(self):
        b = self.take()[0]
        if b == 7:
            self.take(1)
        elif b == 8:
            self.take(2)
        elif b == 9:
            self.take(3)

    def expr(self):
        while True:
            b = self.take()[0]
            if b == 3:
                return
            if 0x30 <= b <= 0x3F or 0x40 <= b <= 0x5A:
                continue
            if b == 7:
                self.take(1)
            elif b == 8:
                self.take(2)
            elif b == 9:
                self.take(3)
            elif 0x20 <= b <= 0x2F:
                if b in (0x2D, 0x2F):
                    self.num()
            else:
                return                                   # unknown byte ends the expression (engine does the same)

    def exprlist(self):
        self.expr()
        while self.peek() == 2:
            self.take()
            self.expr()

    def string(self):
        self.take()                                      # 06
        while self.peek() != 6:
            if self.peek() is None:
                raise ParseError("unterminated string")
            self.take()
        self.take()

    def block(self):
        if self.peek() != 1:
            raise ParseError(f"block expected at {self.p:#x}")
        q = self.p
        self.take()
        while True:
            b = self.peek()
            if b is None:
                raise ParseError(f"unterminated block from {q:#x}")
            if b == 0:
                self.take()
                break
            self.stmt()
        # the engine skips blocks by counting raw 01/00 bytes: make sure that gives the same end
        depth, r = 0, q
        while True:
            c = self.data[r]
            r += 1
            if c == 1:
                depth += 1
            elif c == 0:
                depth -= 1
                if depth == 0:
                    break
        if r != self.p:
            raise ParseError(f"block {q:#x}: structural end {self.p:#x} != raw end {r:#x}")

    def plist(self):
        for _ in range(20):
            b = self.peek()
            if b == 6:
                self.string()
            elif b == 1:
                self.block()
            elif b is not None and (7 <= b <= 9 or 0x20 <= b <= 0x5A):
                self.expr()
            else:
                return
            if self.peek() == 2:
                self.take()
            else:
                return

    def text(self):
        self._flush()
        out = []
        d = self.data
        while self.p < len(d) and d[self.p] >= 0x61:
            b = d[self.p]
            if b >= 0x80:
                out.append(self.dic[b - 0x80])
                self.p += 1
            else:
                out.append(char(bytes([b + 0x20, d[self.p + 1]])))
                self.p += 2
        self.segs.append(("text", "".join(out)))

    def stmt(self, top=False):
        b = self.peek()
        if b >= 0x61:
            return self.text()
        self.take()
        if b in (0, 1, 2):
            return
        if b == 4:
            s = self.take()[0]
            if s == 0x10:
                self.take()                              # the engine skips one byte (always 0F) before the condition
                self.expr()
                self.block()
            elif s in (0x11, 0x12):
                pass
            else:
                self.plist()
        elif b == 6:
            self.p -= 1
            self._code = self._code[:-1]
            self.string()
        elif b == 0x0A:
            self.num()
            self.exprlist()
        elif b == 0x0B:
            self.expr()
            self.exprlist()
        elif b == 0x0C:
            self.take()
            self.expr()
        elif b in (0x0D, 0x0E):
            self.take()
            self.expr()
            self.exprlist()
        elif b == 0x0F:
            self.expr()
            self.block()
            while self.peek() == 2 and self.p + 1 < len(self.data):
                self.take()
                if self.peek() == 0x0F:                  # else-if
                    self.take()
                    self.expr()
                self.block()
        elif b == 0x11:
            pass
        elif 0x10 <= b <= 0x1F:
            self.plist()
        else:
            raise ParseError(f"unknown statement byte {b:#04x} at {self.p - 1:#x}")


def encode_text(s, dic):
    """Characters -> bytes with the given dictionary (list of chars, max 128)."""
    idx = {c: i for i, c in enumerate(dic)}
    out = bytearray()
    for ch in s:
        if ch in idx:
            out.append(0x80 + idx[ch])
        else:
            b = ch.encode("cp932")
            if len(b) != 2 or not (0x81 <= b[0] <= 0x9F):
                raise ValueError(f"character {ch!r} cannot be stored (needs a Shift-JIS lead 81-9F)")
            out += bytes([b[0] - 0x20, b[1]])
    return bytes(out)


def build(segs, dic):
    """segments (code bytes / text str) + dictionary -> .MES bytes."""
    if len(dic) > 128:
        raise ValueError("dictionary has more than 128 characters")
    head = struct.pack("<H", 2 + 2 * len(dic)) + b"".join(c.encode("cp932") for c in dic)
    body = b"".join(v if k == "code" else encode_text(v, dic) for k, v in segs)
    return head + body


def make_dic(segs, keep=None):
    """Pick the 128 most frequent characters that can't be stored as one byte otherwise."""
    from collections import Counter
    c = Counter()
    for k, v in segs:
        if k == "text":
            c.update(v)
    return [ch for ch, _ in c.most_common(128)]


def files():
    return sorted(glob.glob(os.path.join(BIND, "*.MES")))


def main(a):
    cmd = a[0] if a else "check"
    if cmd == "check":
        bad = 0
        for f in files():
            d = open(f, "rb").read()
            try:
                m = Mes(d)
                ok = build(m.segs, m.dic) == d
            except (ParseError, ValueError, IndexError) as e:
                ok = False
                print(os.path.basename(f), "ERROR", e)
            nt = sum(1 for k, _ in m.segs if k == "text") if ok else 0
            nc = sum(len(v) for k, v in m.segs if k == "text") if ok else 0
            print(f"{os.path.basename(f):12s} {'identical' if ok else 'DIFFERENT'}  {nt:5d} text runs {nc:6d} chars")
            bad += not ok
        sys.exit(1 if bad else 0)
    elif cmd == "text":
        m = Mes(open(a[1], "rb").read())
        for k, v in m.segs:
            if k == "text":
                print(v)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
