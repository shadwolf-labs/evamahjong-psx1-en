r"""Voice subtitles for clips that play with no text box (match reactions, title calls, announcements ...).

Text: script/en/voices.tsv (clip, speaker, en, note); "\p" = next card (cards share the clip's time by length).
Design (from ..\Patlabor PSX\tools\voicesubs.py; NOTES.md "Voice subtitles"):
- Every file the game loads goes through 0x8001679C, which calls LOAD(name, dest) = 0x80016E48 at 0x800167C8.
  That call becomes `jal VH`. Resident code (VH, DH: 184 bytes in libgpu MoveImage 0x80027824, never called):
  VH loads our pack SUBS.DAT (BIND entry of the unused PSBIND.SCR) to 0x800C0000 with LOAD itself whenever it is
  missing (magic check), then jumps to the pack's VOICE entry, which notes a .VB clip of ours (cards, start =
  VSync counter 0x80051798, length) and tail-calls LOAD.
- DrawOTag (0x80027AAC) starts with `j DH`: with the pack present, DH jumps to the pack's DRAW entry: the game's
  list first, then (while the clip's time runs) our packet chain - black box + letters as solid GPU rectangles
  (Cabin Condensed, tools/subfont.py), no video memory used. The chain is rebuilt only when the card changes
  (after DrawSync 0x800274B8).
- RAM 0x800C0000-0x800DFFFF: no program reference, zero in every dump (NOTES.md). The pack is ~25 KB.

  python -X utf8 tools/voicesubs.py        -> sizes (insert.py builds it into the test discs)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import vb2wav

ROOT = paths.ROOT
TEXT = os.path.join(ROOT, "script", "en", "voices.tsv")
MAGIC = 0x31425553          # 'SUB1'
ORG = 0x800C0000            # where SUBS.DAT is loaded
NAME = "SUBS.DAT"
FPS = 60
SCREEN_W = 320
LH = 12
BOTTOM = 47                 # bottom of the box: the top band of the match screen (the opponent's face-down tiles)
PADX, PADT, PADB = 5, 2, 3
MAXW = 300
MAXLINES = 2
LINGER = 20                 # frames the last card stays after the clip's sound ends
PKTSIZE = 0x1C00

EXE = dict(LOAD=0x80016E48, LOADCALL=0x800167C8, VCOUNT=0x80051798, DRAWOTAG=0x80027AAC, DRAWSYNC=0x800274B8,
           MOVEIMAGE=0x80027824, MOVEIMAGE_END=0x800278DC)

RESIDENT = r"""
DH:                         # DrawOTag(a0 = list): its first two instructions are in ORIG
    lui t0, 0x800c
    lw t1, 0(t0)
    lui t2, MAGIC_HI
    ori t2, t2, MAGIC_LO
    bne t1, t2, ORIG
    nop
    lw t9, 8(t0)            # the pack's DRAW (returns to the game's caller itself)
    nop
    jr t9
    nop
ORIG:
    lui v0, 0x8005
    j DRAWOTAG8
    lbu v0, 0x3a(v0)
VH:                         # in place of `jal LOAD` (a0 = name, a1 = where to)
    lui t0, 0x800c
    lw t1, 0(t0)
    lui t2, MAGIC_HI
    ori t2, t2, MAGIC_LO
    beq t1, t2, VH_GO
    nop
    addiu sp, sp, -32
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw a1, 24(sp)
    lui a0, %hi(SNAME)
    addiu a0, a0, %lo(SNAME)
    jal LOAD                # our pack first (a few sectors, once)
    lui a1, 0x800c
    lw ra, 16(sp)
    lw a0, 20(sp)
    lw a1, 24(sp)
    addiu sp, sp, 32
    lui t0, 0x800c
    lw t1, 0(t0)
    lui t2, MAGIC_HI
    ori t2, t2, MAGIC_LO
    bne t1, t2, LOAD        # still missing: just the game's load
    nop
VH_GO:
    lw t9, 4(t0)            # the pack's VOICE (ends in the game's LOAD)
    nop
    jr t9
    nop
SNAME:
    .ascii "SUBS.DAT"
    .byte 0
"""

PACK = r"""
BASE:
    .word MAGIC
    .word VOICE
    .word DRAW
    .word MOVSLICE          # movie subtitles (tools/moviesubs.py)
VOICE:                      # a0 = file name, a1 = destination: note the clip, then the game's LOAD(a0, a1)
    move t0, a0
    addiu t1, zero, 46      # '.'
V_DOT:
    lbu t2, 0(t0)
    nop
    beq t2, zero, V_NO
    nop
    beq t2, t1, V_EXT
    nop
    b V_DOT
    addiu t0, t0, 1
V_EXT:
    lbu t2, 1(t0)
    lbu t3, 2(t0)
    ori t2, t2, 0x20
    ori t3, t3, 0x20
    addiu t2, t2, -118      # 'v'
    bne t2, zero, V_NO
    addiu t3, t3, -98       # 'b'
    bne t3, zero, V_NO
    lbu t2, 3(t0)
    nop
    bne t2, zero, V_NO
    nop
    lui t9, 0x800c          # a voice: look it up (names stored upper case, 8 bytes, zero padded)
    addiu t9, t9, CLIPS-BASE
V_CL:
    lbu t2, 0(t9)
    nop
    beq t2, zero, V_NONE    # end of the list: not one of ours
    move t4, zero
V_CMP:
    addu t5, a0, t4
    lbu t5, 0(t5)
    addu t6, t9, t4
    lbu t6, 0(t6)
    addiu t7, t5, -97       # lower case -> upper
    sltiu t7, t7, 26
    beq t7, zero, V_C2
    nop
    addiu t5, t5, -32
V_C2:
    addiu t7, zero, 46
    bne t5, t7, V_C3
    nop
    move t5, zero           # the name ends at '.'
V_C3:
    bne t5, t6, V_NX
    nop
    beq t5, zero, V_HIT
    addiu t4, t4, 1
    sltiu t7, t4, 8
    bne t7, zero, V_CMP
    nop
    addu t5, a0, t4         # 8 letters matched: the name must end here
    lbu t5, 0(t5)
    addiu t7, zero, 46
    beq t5, t7, V_HIT
    nop
V_NX:
    b V_CL
    addiu t9, t9, 12
V_HIT:
    lhu t2, 8(t9)           # its cards
    lhu t3, 10(t9)          # its length in frames
    lui t4, 0x800c
    addu t2, t2, t4
    b V_SET
    nop
V_NONE:
    move t2, zero
    move t3, zero
V_SET:
    lui t4, 0x800c
    sw t2, CUR-BASE(t4)
    sw t3, DUR-BASE(t4)
    lui t5, 0x8005
    lw t5, 0x1798(t5)       # VSync counter
    nop
    sw t5, START-BASE(t4)
V_NO:
    j LOAD
    nop

DRAW:                       # DrawOTag(a0): the game's list, then ours on top
    addiu sp, sp, -64
    sw ra, 16(sp)
    sw s0, 20(sp)
    sw s1, 24(sp)
    sw s2, 28(sp)
    sw s3, 32(sp)
    sw s4, 36(sp)
    sw s5, 40(sp)
    sw s6, 44(sp)
    sw s7, 48(sp)
    jal ORIG
    nop
    lui s7, 0x800c
    lw t1, CUR-BASE(s7)     # current clip's cards
    nop
    beq t1, zero, D_OUT
    nop
    lui t2, 0x8005
    lw t2, 0x1798(t2)
    lw t3, START-BASE(s7)
    lw t4, DUR-BASE(s7)
    subu t2, t2, t3         # frames since the clip was loaded
    sltu t5, t2, t4
    bne t5, zero, D_CARD
    nop
    b D_OUT
    sw zero, CUR-BASE(s7)   # time is up
D_CARD:                     # cards {start frame u16, text offset u16}, end 0xFFFF; last one whose start <= t2
    move s2, zero
D_C1:
    lhu t5, 0(t1)
    ori t6, zero, 0xffff
    beq t5, t6, D_HAVE
    sltu t6, t2, t5
    bne t6, zero, D_HAVE
    nop
    lhu s2, 2(t1)
    b D_C1
    addiu t1, t1, 4
D_HAVE:
    beq s2, zero, D_OUT
    nop
    lw t1, SHOWN-BASE(s7)
    nop
    beq t1, s2, D_LIST
    nop
    jal DRAWSYNC            # the GPU may still be reading the old chain
    move a0, zero
    sw s2, SHOWN-BASE(s7)
    bal RENDER
    addu a0, s7, s2
D_LIST:
    jal ORIG
    addiu a0, s7, PKT-BASE
D_OUT:
    lw ra, 16(sp)
    lw s0, 20(sp)
    lw s1, 24(sp)
    lw s2, 28(sp)
    lw s3, 32(sp)
    lw s4, 36(sp)
    lw s5, 40(sp)
    lw s6, 44(sp)
    lw s7, 48(sp)
    jr ra
    addiu sp, sp, 64

""" + "%RENDER%" + r"""
    .align 2
CUR:
    .word 0
START:
    .word 0
DUR:
    .word 0
SHOWN:
    .word 0
BOTV:
    .word BOTPB
"""

RENDER_ASM = r"""
RENDER:                     # a0 = packed text -> packet chain at PKT (s7 = BASE); uses s0-s6
    addiu sp, sp, -24
    sw ra, 16(sp)
    addiu s6, s7, FONT-BASE
    lw s4, CX2V-BASE(s7)    # twice the centre x of the lines
    addiu a1, s7, TXT-BASE  # unpack the text (byte pairs, codes 128-255) into TXT
    addiu t2, s7, DSTK-BASE
    move t3, t2
D_NEXT:
    beq t3, t2, D_SRC
    nop
    addiu t3, t3, -1
    lbu t0, 0(t3)
    b D_C
    nop
D_SRC:
    lbu t0, 0(a0)
    addiu a0, a0, 1
D_C:
    sltiu t1, t0, 128
    bne t1, zero, D_LIT
    addiu t1, t0, -128
    sll t1, t1, 1
    addiu t4, s7, PAIRS-BASE
    addu t1, t1, t4
    lbu t0, 0(t1)
    lbu t4, 1(t1)
    nop
    sb t4, 0(t3)            # push the second half, go on with the first
    b D_C
    addiu t3, t3, 1
D_LIT:
    sb t0, 0(a1)
    bne t0, zero, D_NEXT
    addiu a1, a1, 1
    addiu t0, s7, TXT-BASE  # line widths -> LWID, lines -> s5, widest -> t5
    addiu t1, s7, LWID-BASE
    move s5, zero
    move t2, zero
    move t5, zero
R_W:
    lbu t3, 0(t0)
    addiu t0, t0, 1
    beq t3, zero, R_WL
    addiu t4, t3, -10
    beq t4, zero, R_WL
    addiu t3, t3, -32
    sltiu t4, t3, 95
    bne t4, zero, R_WC
    nop
    move t3, zero
R_WC:
    addu t4, s6, t3
    lbu t4, 0(t4)
    b R_W
    addu t2, t2, t4
R_WL:                       # end of a line (t3 = 0 at the end of the text)
    sh t2, 0(t1)
    addiu t1, t1, 2
    addiu s5, s5, 1
    sltu t4, t5, t2
    beq t4, zero, R_WN
    nop
    move t5, t2
R_WN:
    bne t3, zero, R_W
    move t2, zero
    sll t0, s5, 3           # lines * LH (12)
    sll t1, s5, 2
    addu t6, t0, t1
    lw s3, BOTV-BASE(s7)    # bottom of the last line
    nop
    subu s3, s3, t6         # s3 = top of the first line
    lw t7, APPV-BASE(s7)
    nop
    bne t7, zero, R_BOX     # APPV: add to the chain built so far (several boxes)
    nop
    addiu s0, s7, PKT-BASE  # chain: s0 = write pointer, s1 = current packet, s2 = words in it
    move s1, s0
    addiu s0, s0, 4
    move s2, zero
R_BOX:
    lhu t7, BOXV+4-BASE(s7) # BOXV: fixed box (x, y, w, h), text top TOPV; width 0 = box around the text
    nop
    beq t7, zero, R_AUTO
    nop
    lh a0, BOXV-BASE(s7)
    lh a1, BOXV+2-BASE(s7)
    move a2, t7
    lhu a3, BOXV+6-BASE(s7)
    lw s3, TOPV-BASE(s7)
    b R_EMB
    nop
R_AUTO:
    subu t0, s4, t5         # box
    sra t0, t0, 1
    addiu a0, t0, MPADX
    addiu a2, t5, PADX2
    addiu a1, s3, MPADT
    addiu a3, t6, PADTB
R_EMB:
    bal EMIT
    lui v1, 0x6000          # black
    addiu t0, s7, LWID-BASE
    sw t0, 8(sp)            # RENDER's frame: 0 pen x, 4 advance, 8 line width pointer
    addiu s5, s7, TXT-BASE
R_LINE:
    lw t1, 8(sp)
    nop
    lhu t0, 0(t1)
    addiu t1, t1, 2
    sw t1, 8(sp)
    subu t0, s4, t0
    sra t0, t0, 1
    sw t0, 0(sp)            # pen x
R_CH:
    lbu t0, 0(s5)
    addiu s5, s5, 1
    beq t0, zero, R_END
    addiu t1, t0, -10
    bne t1, zero, R_GL
    nop
    lw t1, LHV-BASE(s7)     # line height
    nop
    b R_LINE
    addu s3, s3, t1
R_GL:
    addiu t0, t0, -32
    sltiu t1, t0, 95
    bne t1, zero, R_G2
    nop
    move t0, zero
R_G2:
    sll t1, t0, 1
    addu t1, t1, s6
    lhu t2, 96(t1)          # its first rectangle
    lhu t3, 98(t1)          # the next glyph's first
    addu t4, s6, t0
    lbu t4, 0(t4)           # advance
    nop
    sw t4, 4(sp)
R_R:
    beq t2, t3, R_ADV
    sll t5, t2, 2
    addu t5, t5, s6
    lb a0, 288(t5)          # x (signed), y, w, h
    lbu a1, 289(t5)
    lbu a2, 290(t5)
    lbu a3, 291(t5)
    lw t4, 0(sp)
    addu a1, a1, s3
    addu a0, a0, t4
    lui v1, 0x60e8
    bal EMIT
    ori v1, v1, 0xe8e8      # near white
    b R_R
    addiu t2, t2, 1
R_ADV:
    lw t4, 4(sp)
    lw t0, 0(sp)
    nop
    addu t0, t0, t4
    b R_CH
    sw t0, 0(sp)
R_END:
    sll t0, s2, 24          # last packet: its length, end of list
    lui t1, 0x00ff
    ori t1, t1, 0xffff
    or t0, t0, t1
    sw t0, 0(s1)
    lw ra, 16(sp)
    nop
    jr ra
    addiu sp, sp, 24

EMIT:                       # rectangle a0 = x, a1 = y, a2 = w, a3 = h, v1 = command + colour (keeps t0-t5)
    addiu t6, s7, PKTEND-BASE
    sltu t6, s0, t6
    beq t6, zero, EM_R      # packet space full: drop it
    addiu t6, zero, 15      # (a real GPU loses words of a packet longer than its 16-word command buffer)
    bne s2, t6, EM_1
    lui t7, 0x0f00          # packet full (15 words = 5 rectangles): close it, start the next
    lui t8, 0x00ff
    ori t8, t8, 0xffff
    and t9, s0, t8
    or t7, t7, t9
    sw t7, 0(s1)
    move s1, s0
    addiu s0, s0, 4
    move s2, zero
EM_1:
    sw v1, 0(s0)
    sll t7, a1, 16
    andi t9, a0, 0xffff
    or t7, t7, t9
    sw t7, 4(s0)
    sll t8, a3, 16
    or t8, t8, a2
    sw t8, 8(s0)
    addiu s0, s0, 12
    addiu s2, s2, 3
EM_R:
    jr ra
    nop


RVARS:                      # RENDER's settings (the defaults draw one card centred above BOTV)
CX2V:
    .word SCREEN_W
APPV:
    .word 0
TOPV:
    .word 0
LHV:
    .word LH
BOXV:
    .word 0
    .word 0
"""

def wrap(text, maxlines=3):
    import subfont
    words = text.replace('|', ' | ').split()
    lines, cur = [], ''
    for w in words:
        if w == '|':
            lines.append(cur)
            cur = ''
            continue
        t = (cur + ' ' + w).strip()
        if subfont.width(t, False) <= MAXW:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    lines = [l for l in lines if l]
    if len(lines) == 2:     # balance two lines
        ws = text.replace('|', ' ').split()
        best = None
        for i in range(1, len(ws)):
            a, b = ' '.join(ws[:i]), ' '.join(ws[i:])
            w = max(subfont.width(a, False), subfont.width(b, False))
            if w <= MAXW and (best is None or w < best[0]):
                best = (w, [a, b])
        if best and '|' not in text:
            lines = best[1]
    assert len(lines) <= maxlines, text
    return lines


def pairs_pack(texts):
    """Byte-pair packing: codes 128-255 stand for two codes. -> (pair table 256 bytes, packed texts)."""
    seqs = [list(t) for t in texts]
    table = []
    for code in range(128, 256):
        cnt = {}
        for s in seqs:
            for a, b in zip(s, s[1:]):
                cnt[(a, b)] = cnt.get((a, b), 0) + 1
        if not cnt:
            break
        (a, b), n = max(cnt.items(), key=lambda kv: kv[1])
        if n < 3:
            break
        table.append((a, b))
        for i, s in enumerate(seqs):
            o, j = [], 0
            while j < len(s):
                if j + 1 < len(s) and s[j] == a and s[j + 1] == b:
                    o.append(code)
                    j += 2
                else:
                    o.append(s[j])
                    j += 1
            seqs[i] = o
    pt = bytearray(256)
    for k, (a, b) in enumerate(table):
        pt[2 * k], pt[2 * k + 1] = a, b
    return bytes(pt), [bytes(s) + b'\0' for s in seqs]


def load_text(path=TEXT):
    """-> {clip name upper (no .VB): english with \\n / \\p kept as text}"""
    out = {}
    if not os.path.exists(path):
        return out
    lines = open(path, encoding="utf-8").read().splitlines()
    head = lines[0].split("\t")
    col = head.index("en")
    for ln in lines[1:]:
        f = ln.split("\t")
        if len(f) > col and f[col].strip():
            out[f[0].upper()] = f[col]
    return out


def clean(t):
    return (t.replace("…", "...").replace("♪", "~").replace("♥", "<3").replace("“", '"').replace("”", '"')
            .replace("’", "'"))


def cards_for(en):
    """English -> list of card texts (each at most MAXLINES lines, wrapped to the subtitle font)."""
    out = []
    for page in clean(en).split("\\p"):
        lines = wrap(page.replace("\\n", " "), maxlines=99)
        for i in range(0, len(lines), MAXLINES):
            out.append("\n".join(lines[i:i + MAXLINES]))
    return out


def clip_frames(name):
    d = open(os.path.join(ROOT, "work", "bind", name + ".VB"), "rb").read()
    return round(len(vb2wav.decode(d)) / 22050 * FPS)


def pack(log=print):
    import subfont
    from mipsasm import assemble
    text = load_text()
    if os.environ.get("EVA_SUBTEST"):           # test builds: show the clip name for every voice not in the table
        pass
    for k in sorted(text):                      # title calls: the name clip (TT odd) plays while the screen is
        m = k[2:].isdigit() and k.startswith("TT") and int(k[2:]) % 2 == 0   # still black (nothing drawn), so the
        prev = "TT%03d" % (int(k[2:]) - 1) if m else None                    # title clip (TT even) shows it first
        if prev and prev in text and "\\p" not in text[k]:
            text[k] = text[prev] + "\\p" + text[k]
    clips = []                                  # (name, [(start frame, text index)], length frames)
    texts, index = [], {}
    for name in sorted(text):
        cs = cards_for(text[name])
        n = clip_frames(name)
        weights = [max(len(c), 8) for c in cs]
        tot, acc, lst = sum(weights), 0, []
        for c, w in zip(cs, weights):
            if c not in index:
                index[c] = len(texts)
                texts.append(c.encode("ascii"))
            lst.append((round(n * acc / tot), index[c]))
            acc += w
        clips.append((name, lst, n + LINGER))
    ptab, packed = pairs_pack(texts)
    font = subfont.blob(False)
    import moviesubs
    src = PACK.replace("%RENDER%", RENDER_ASM) + moviesubs.ASM

    def layout(code_len):
        lab, a = {}, code_len
        a += -a % 4
        lab["PAIRS"] = a; a += 256
        lab["FONT"] = a; a += len(font); a += -a % 4
        lab["CLIPS"] = a; a += 12 * len(clips) + 12
        lab["CARDS"] = a; a += sum(4 * len(l) + 4 for _, l, _ in clips)
        lab["TEXTS"] = a; a += sum(len(p) for p in packed); a += -a % 4
        lab["TXT"] = a; a += 256
        lab["DSTK"] = a; a += 128
        lab["LWID"] = a; a += 32
        lab["PKT"] = a; a += PKTSIZE
        lab["PKTEND"] = a - 16
        lab["END"] = a
        lab["MOVLIST"] = a                      # movie subtitles: absolute addresses, after the s7-reached part
        return {k: ORG + v for k, v in lab.items()}

    ext = dict(EXE, MAGIC=MAGIC, SCREEN_W=SCREEN_W, BOTPB=BOTTOM - PADB, MPADX=-PADX, PADX2=2 * PADX,
               MPADT=-PADT, PADTB=PADT + PADB, LH=LH, ORIG=resident_syms()["ORIG"],
               LOADIMAGE=moviesubs.EXE["LOADIMAGE"])
    code, _ = assemble(src, ORG, dict(ext, **layout(0)))
    lab = layout(len(code))
    code, sym = assemble(src, ORG, dict(ext, **lab))
    lab = {k: v - ORG for k, v in lab.items()}
    assert lab["END"] < 0x8000, lab["END"]          # s7-relative loads reach 32 KB
    out = bytearray(code)
    out += bytes(lab["PAIRS"] - len(out)) + ptab
    out += font + bytes(lab["CLIPS"] - lab["FONT"] - len(font))
    toff, a = [], lab["TEXTS"]
    for p in packed:
        toff.append(a)
        a += len(p)
    cl, cd = bytearray(), bytearray()
    for name, lst, n in clips:
        cl += name.encode("ascii").ljust(8, b"\0") + struct.pack("<HH", lab["CARDS"] + len(cd), min(n, 0xFFFF))
        for s, ti in lst:
            cd += struct.pack("<HH", s, toff[ti])
        cd += b"\xff\xff\0\0"
    out += cl + bytes(12)
    out += cd
    out += bytes(lab["TEXTS"] - len(out))
    for p in packed:
        out += p
    out += bytes(lab["END"] - len(out))
    mov = moviesubs.data(ORG + lab["MOVLIST"])
    out += mov
    assert len(out) <= 0x20000, len(out)            # 0x800C0000-0x800DFFFF
    log(f"movie subtitles: {len(mov)} bytes")
    log(f"voice subtitles: {len(clips)} clips, {len(texts)} cards, SUBS.DAT {len(out)} bytes")
    return bytes(out)


def resident_syms():
    from mipsasm import assemble
    _, sym = assemble(RESIDENT, EXE["MOVEIMAGE"], dict(EXE, DRAWOTAG8=EXE["DRAWOTAG"] + 8,
                                                       MAGIC_HI=MAGIC >> 16, MAGIC_LO=MAGIC & 0xFFFF))
    return sym


def exe_patch(exe):
    """MoveImage -> resident hooks; DrawOTag -> j DH; the loader's `jal LOAD` -> `jal VH`."""
    from mipsasm import assemble
    exe = bytearray(exe)

    def off(a):
        return a - 0x80010000 + 0x800
    code, sym = assemble(RESIDENT, EXE["MOVEIMAGE"], dict(EXE, DRAWOTAG8=EXE["DRAWOTAG"] + 8,
                                                          MAGIC_HI=MAGIC >> 16, MAGIC_LO=MAGIC & 0xFFFF))
    assert EXE["MOVEIMAGE"] + len(code) <= EXE["MOVEIMAGE_END"], len(code)
    o = off(EXE["MOVEIMAGE"])
    exe[o:o + len(code)] = code
    o = off(EXE["DRAWOTAG"])
    assert exe[o:o + 8] == bytes.fromhex("0580023c3a004290"), exe[o:o + 8].hex()
    j, _ = assemble("j DH\nnop", EXE["DRAWOTAG"], {"DH": sym["DH"]})
    exe[o:o + 8] = j
    o = off(EXE["LOADCALL"])
    old, _ = assemble("jal LOAD", EXE["LOADCALL"], EXE)
    assert exe[o:o + 4] == old, exe[o:o + 4].hex()
    new, _ = assemble("jal VH", EXE["LOADCALL"], {"VH": sym["VH"]})
    exe[o:o + 4] = new
    import moviesubs                            # movie subtitles: resident stub in StoreImage (never called)
    M = moviesubs.EXE
    mcode, msym = assemble(moviesubs.RESIDENT, M["STOREIMAGE"], dict(M, MAGIC_HI=MAGIC >> 16, MAGIC_LO=MAGIC & 0xFFFF))
    assert M["STOREIMAGE"] + len(mcode) <= M["STOREIMAGE_END"], len(mcode)
    o = off(M["STOREIMAGE"])
    assert exe[o:o + 4] == bytes.fromhex("e0ffbd27"), exe[o:o + 4].hex()     # addiu sp, sp, -32
    exe[o:o + len(mcode)] = mcode
    o = off(M["CALL"])
    old, _ = assemble("jal LOADIMAGE", M["CALL"], M)
    assert exe[o:o + 4] == old, exe[o:o + 4].hex()
    new, _ = assemble("jal MV", M["CALL"], {"MV": msym["MV"]})
    exe[o:o + 4] = new
    return bytes(exe), len(code)


if __name__ == "__main__":
    p = pack()
    print("resident", resident_syms())
