"""BIND.DAT / BIND.TBL - the AI5 engine's one big archive (Eva to Yukai; same layout expected in Girlfriend of Steel).

BIND.TBL: 19-byte records, sorted by name: name[8] + ext[3] (space padded, ASCII), u32 BE offset, u32 BE size.
BIND.DAT: the members back to back in TBL order, no gaps, no alignment, no padding.

Usage:
  python -X utf8 -I tools/bind.py list   [BIND.TBL] [PATTERN]   list members (fnmatch pattern, e.g. *.MES)
  python -X utf8 -I tools/bind.py unpack [OUTDIR] [PATTERN]     extract members (default work/bind)
  python -X utf8 -I tools/bind.py check                         rebuild from the members, must equal the original

Library: read(dat, tbl) -> list of (name, bytes); pack(members) -> (dat_bytes, tbl_bytes).
"""
import fnmatch
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

DAT = os.path.join(paths.DISCDIR, "EVA", "BIND.DAT")
TBL = os.path.join(paths.DISCDIR, "EVA", "BIND.TBL")
REC = 19


def entries(tbl_bytes):
    out = []
    for i in range(len(tbl_bytes) // REC):
        e = tbl_bytes[i * REC:(i + 1) * REC]
        name = e[:8].decode("ascii").rstrip(" ")
        ext = e[8:11].decode("ascii").rstrip(" ")
        off, size = struct.unpack(">II", e[11:19])
        out.append((name + "." + ext, off, size))
    return out


def read(dat=DAT, tbl=TBL):
    t = open(tbl, "rb").read()
    d = open(dat, "rb").read()
    return [(n, d[o:o + s]) for n, o, s in entries(t)]


def pack(members):
    """members: list of (name, bytes) in the original (name-sorted) order."""
    dat = bytearray()
    tbl = bytearray()
    for name, data in members:
        base, ext = name.split(".")
        tbl += base.ljust(8).encode("ascii") + ext.ljust(3).encode("ascii")
        tbl += struct.pack(">II", len(dat), len(data))
        dat += data
    return bytes(dat), bytes(tbl)


def main(a):
    cmd = a[0] if a else "list"
    if cmd == "list":
        tbl = a[1] if len(a) > 1 else TBL
        pat = a[2] if len(a) > 2 else "*"
        for n, o, s in entries(open(tbl, "rb").read()):
            if fnmatch.fnmatch(n, pat):
                print(f"{n:14s} {o:10d} {s:9d}")
    elif cmd == "unpack":
        out = a[1] if len(a) > 1 else os.path.join(paths.ROOT, "work", "bind")
        pat = a[2] if len(a) > 2 else "*"
        os.makedirs(out, exist_ok=True)
        k = 0
        for n, data in read():
            if fnmatch.fnmatch(n, pat):
                open(os.path.join(out, n), "wb").write(data)
                k += 1
        print(f"{k} members -> {out}")
    elif cmd == "check":
        dat, tbl = pack(read())
        ok = dat == open(DAT, "rb").read() and tbl == open(TBL, "rb").read()
        print("identical" if ok else "DIFFERENT")
        sys.exit(0 if ok else 1)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
