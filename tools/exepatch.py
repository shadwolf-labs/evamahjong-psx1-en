"""Build the patched game program SLPS_014.85 (same size as the original: no disc layout change).

- English font: the only Krom2RawAdd call (`jal 0x8002399C` at 0x800186BC, in the character drawer 0x80018614)
  now calls GLYPH. A pair code (first byte 0x82-0x9D, tools/pairs.py) is drawn from our 6x12 letters, two per
  cell; any other code goes on to the BIOS font as before.
- Where it lives: RAM 0x800BE000-0x800BFFFF, after the end of the program's variables (0x800BDB28). The game
  never calls malloc and no code addresses that range; it stayed zero in every RAM dump and a write watch
  (NOTES.md "Free RAM"). It is not part of the loaded file, so:
- Loader: the last 0x5E0 bytes of the file (RAM 0x80052220-0x800527FF) are zeros that the startup code clears
  anyway (the variables start at 0x80052220). Our STUB + the block are stored there; the header's entry point
  is set to STUB, which copies the block to 0x800BE000, flushes the instruction cache and jumps to the original
  entry 0x8003D6BC.

  python -X utf8 -I tools/exepatch.py OUT        write the patched program (for checks)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pairs
import paths
from mipsasm import assemble

EXE = os.path.join(paths.DISCDIR, "SLPS_014.85")
LOAD = 0x80010000
ENTRY = 0x8003D6BC
KROM = 0x8002399C
HOOK = 0x800186BC                  # jal KROM in the character drawer
BLOCK = 0x800BE000                 # our RAM block (8 KB free: 0x800BE000-0x800BFFFF)
BLOCK_END = 0x800C0000
STUB_AT = 0x80052220               # file tail that the startup code zeroes anyway
STUB_END = 0x80052800

BLOCK_ASM = r"""
GLYPH:                          # a0 = character code; returns v0 = 16x15 glyph (2 bytes a row) like Krom2RawAdd
    andi t0, a0, 0xffff
    srl t1, t0, 8
    addiu t1, t1, -0x82
    sltiu t2, t1, 28            # first byte 0x82..0x9D: pair code
    bne t2, zero, PAIR
    nop
    j KROM
    nop
PAIR:
    andi t2, t0, 0xff
    addiu t2, t2, -2
    sll t3, t1, 8
    subu t3, t3, t1
    subu t3, t3, t1             # t1 * 254
    addu t3, t3, t2             # idx = a * N + b
    ori t4, zero, NLET
    divu t3, t4
    mflo t5                     # a
    mfhi t6                     # b
    sll t7, t5, 3
    sll t8, t5, 2
    addu t7, t7, t8
    addu t7, t7, t5             # a * 13
    sll t8, t6, 3
    sll t9, t6, 2
    addu t8, t8, t9
    addu t8, t8, t6             # b * 13
    la t9, FONT
    addu t7, t7, t9             # left letter rows
    addu t8, t8, t9             # right letter rows
    la v0, BUF
    move t4, v0
    move t5, zero               # display row 0..12
ROW:
    ori t9, zero, 4             # the drawer ORs source rows 3+4 and 12+13: put a blank row before rows 4 and 12
    beq t5, t9, BLANK
    ori t9, zero, 12
    bne t5, t9, LETTERS
    nop
BLANK:
    sb zero, 0(t4)
    sb zero, 1(t4)
    addiu t4, t4, 2
LETTERS:
    lbu t1, 0(t7)               # left letter: pixels 0..7
    lbu t2, 0(t8)               # right letter: pixels 8..15
    sb t1, 0(t4)
    sb t2, 1(t4)
    addiu t4, t4, 2
    addiu t7, t7, 1
    addiu t8, t8, 1
    addiu t5, t5, 1
    sltiu t9, t5, 13
    bne t9, zero, ROW
    nop
    jr ra
    nop
    .align 2
BUF:
    .space 32
FONT:
"""

STUB_ASM = r"""
STUB:
    la t0, SRC
    lui t1, %hi(BLOCK)
    addiu t1, t1, %lo(BLOCK)
    ori t2, zero, WORDS
COPY:
    lw t3, 0(t0)
    addiu t0, t0, 4
    sw t3, 0(t1)
    addiu t2, t2, -1
    bne t2, zero, COPY
    addiu t1, t1, 4
    ori t2, zero, 0xa0          # BIOS A(0x44) FlushCache: the block is code
    jalr t2
    ori t1, zero, 0x44
    j ENTRY
    nop
    .align 2
SRC:
"""


def build_block():
    code, labels = assemble(BLOCK_ASM, origin=BLOCK, extern={"KROM": KROM, "NLET": pairs.N})
    block = bytes(code) + pairs.font_table()
    block += b"\0" * (-len(block) % 4)
    if BLOCK + len(block) > BLOCK_END:
        raise SystemExit("block too big")
    return block, labels


def build():
    exe = bytearray(open(EXE, "rb").read())
    block, labels = build_block()
    stub, sl = assemble(STUB_ASM, origin=STUB_AT,
                        extern={"BLOCK": BLOCK, "WORDS": len(block) // 4, "ENTRY": ENTRY})
    blob = bytes(stub) + block
    if STUB_AT + len(blob) > STUB_END:
        raise SystemExit(f"stub + block {len(blob)} bytes > {STUB_END - STUB_AT} free at the file end")
    off = lambda a: a - LOAD + 0x800
    tail = exe[off(STUB_AT):off(STUB_END)]
    if any(tail):
        raise SystemExit("file tail is not empty")
    exe[off(STUB_AT):off(STUB_AT) + len(blob)] = blob
    # the hook: jal GLYPH
    old = struct.unpack_from("<I", exe, off(HOOK))[0]
    if old != (0x0C000000 | (KROM >> 2) & 0x3FFFFFF):
        raise SystemExit(f"unexpected instruction at hook: {old:08x}")
    struct.pack_into("<I", exe, off(HOOK), 0x0C000000 | (labels["GLYPH"] >> 2) & 0x3FFFFFF)
    # entry point -> STUB
    assert struct.unpack_from("<I", exe, 0x10)[0] == ENTRY
    struct.pack_into("<I", exe, 0x10, sl["STUB"])
    return bytes(exe), dict(block=len(block), stub=len(stub), free=STUB_END - STUB_AT - len(blob))


if __name__ == "__main__":
    data, info = build()
    print(info)
    if len(sys.argv) > 1:
        open(sys.argv[1], "wb").write(data)
