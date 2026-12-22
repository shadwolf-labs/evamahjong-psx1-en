"""Build a test disc: a NEW copy of the original image with some data changed. The original is only read.

  python -X utf8 -I tools/build_disc.py NAME [--same]   --same: rewrite every BIND member unchanged (the image
                                                          must then equal the original)
As a library:
  build(name, members={"SINZI.MES": bytes}, files={"/SLPS_014.85": bytes}, log=print) -> path of the .cue

BIND members (tools/bind.py):
- a member no bigger than before is written in place (the rest of its old span is left as it was);
- a bigger one goes into SECRET.BIN (32 MB of zeros at the end of the disc, never read by the game), sector
  aligned; its BIND.TBL offset then points past the end of BIND.DAT (offset = sectors from BIND.DAT's start *
  2048). The game opens BIND.DAT and seeks start + offset without a size check (NOTES.md).
- BIND.TBL gets the new offset and size (same length, rewritten in place).
Other files (the program) are written in place and must keep their sector count.
Every changed sector gets a correct header, subheader and EDC/ECC (tools/cdsector.py); unchanged sectors are
copied as they are.
"""
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import bind
from cdsector import fix_form1

SECTOR = 2352


def msf(lba):
    a = lba + 150
    bcd = lambda v: (v // 10) << 4 | v % 10
    return bytes((bcd(a // 4500), bcd(a // 75 % 60), bcd(a % 75), 2))


def make_sector(lba, data, last):
    s = bytearray(SECTOR)
    s[0:12] = b"\x00" + b"\xff" * 10 + b"\x00"
    s[12:16] = msf(lba)
    sub = bytes((1, 0, 0x89 if last else 0x08, 0))
    s[16:24] = sub + sub
    s[24:24 + len(data)] = data
    return fix_form1(s)


class Image:
    def __init__(self, path, write=True):
        if write and os.path.abspath(path) == os.path.abspath(paths.BIN):
            raise SystemExit("refusing to open the original disc for writing")
        self.f = open(path, "r+b" if write else "rb")

    def raw(self, lba):
        self.f.seek(lba * SECTOR)
        return bytearray(self.f.read(SECTOR))

    def put(self, lba, sector):
        self.f.seek(lba * SECTOR)
        self.f.write(sector)

    def user(self, lba):
        return bytes(self.raw(lba)[24:24 + 2048])

    def records(self):
        """{path: (lba, size)} for every file (ISO 9660); self.where[path] = (directory sector, record offset)."""
        out = {}
        self.where = {}
        pvd = self.user(16)
        root = pvd[156:156 + 34]

        def walk(rec, path):
            lba, size = struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]
            for k in range((size + 2047) // 2048):
                sec = self.user(lba + k)
                pos = 0
                while pos < 2048 and sec[pos]:
                    n = sec[pos]
                    r = sec[pos:pos + n]
                    name = r[33:33 + r[32]]
                    if name not in (b"\x00", b"\x01"):
                        full = path + "/" + name.decode("ascii").split(";")[0]
                        if r[25] & 2:
                            walk(r, full)
                        else:
                            out[full] = (struct.unpack_from("<I", r, 2)[0], struct.unpack_from("<I", r, 10)[0])
                            self.where[full] = (lba + k, pos)
                    pos += n
        walk(root, "")
        return out

    def write_changed(self, lba, new, old):
        """Write file data `new` at lba, rebuilding only the sectors whose 2048 data bytes differ from `old`
        (keeps each sector's original subheader flags)."""
        n = (len(new) + 2047) // 2048
        count = 0
        for k in range(n):
            a, b = new[k * 2048:(k + 1) * 2048], old[k * 2048:(k + 1) * 2048]
            if a == b:
                continue
            s = self.raw(lba + k)
            s[24:24 + 2048] = a.ljust(2048, b"\0")
            self.put(lba + k, fix_form1(s))
            count += 1
        return count


# New members take over the table entry of a file the game never reads (the search through BIND.TBL is a plain
# scan up to ZZZZ.ZZZ, so names need no order). PSBIND.SCR / BIND_ERR.TXT are the developers' build lists.
REUSE = {"SUBS.DAT": "PSBIND.SCR"}


def build(name, members=None, files=None, log=print, out_name=None):
    """members: {BIND member name: bytes}; files: {"/SLPS_014.85": bytes, ...} (whole disc files)."""
    out_dir = os.path.join(paths.ROOT, "test_" + name)
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, out_name or f"EvaYukai_{name}")
    out_bin = base + ".bin"
    shutil.copyfile(paths.BIN, out_bin)
    os.chmod(out_bin, 0o644)
    open(base + ".cue", "w").write(f'FILE "{os.path.basename(out_bin)}" BINARY\n  TRACK 01 MODE2/2352\n'
                                   f'    INDEX 01 00:00:00\n')
    img = Image(out_bin)
    recs = img.records()
    dat_lba, dat_size = recs["/EVA/BIND.DAT"]
    tbl_lba, tbl_size = recs["/EVA/BIND.TBL"]
    sec_lba, sec_size = recs["/SECRET.BIN"]
    old_dat = open(bind.DAT, "rb").read()
    old_tbl = open(bind.TBL, "rb").read()
    new_dat = bytearray(old_dat)
    new_tbl = bytearray(old_tbl)
    index = {n: k for k, (n, o, s) in enumerate(bind.entries(old_tbl))}
    ents = bind.entries(old_tbl)
    cursor = sec_lba                          # SECRET.BIN: 32 MB of zeros at the end of the disc, never read
    sec_end = sec_lba + (sec_size + 2047) // 2048
    ext = []
    for mname, data in sorted((members or {}).items()):
        if mname in index:
            k = index[mname]
        else:
            k = index[REUSE[mname]]
            b, e = mname.split(".")
            new_tbl[k * bind.REC:k * bind.REC + 11] = (b.ljust(8) + e.ljust(3)).encode("ascii")
            log(f"BIND {mname}: takes over the entry of {REUSE[mname]}")
        _, off, size = ents[k]
        if len(data) <= size:
            new_dat[off:off + len(data)] = data       # the rest of the old span stays as it was (never read)
            where = "in place"
        else:
            n = (len(data) + 2047) // 2048
            if cursor + n > sec_end:
                raise SystemExit(f"no room for {mname}")
            ext.append((cursor, bytes(data)))
            off = (cursor - dat_lba) * 2048       # the game seeks BIND.DAT start + offset, without a size check
            where = f"moved to sector {cursor}"
            cursor += n
        struct.pack_into(">II", new_tbl, k * bind.REC + 11, off, len(data))
        log(f"BIND {mname}: {len(data)} bytes {where}")
    n = img.write_changed(dat_lba, bytes(new_dat), old_dat)
    log(f"BIND.DAT: {n} sectors rewritten")
    n = img.write_changed(tbl_lba, bytes(new_tbl), old_tbl)
    log(f"BIND.TBL: {n} sectors rewritten")
    for lba, data in ext:
        nsec = (len(data) + 2047) // 2048
        for k in range(nsec):
            img.put(lba + k, make_sector(lba + k, data[k * 2048:(k + 1) * 2048], k == nsec - 1))
    for path, data in (files or {}).items():
        lba, size = recs[path]
        if (len(data) + 2047) // 2048 != (size + 2047) // 2048:
            raise SystemExit(f"{path} must keep its sector count")
        oldf = open(os.path.join(paths.DISCDIR, path.lstrip("/")), "rb").read()
        n = img.write_changed(lba, bytes(data).ljust(len(oldf), b"\0") if len(data) < len(oldf) else data, oldf)
        log(f"{path}: {n} sectors rewritten")
    img.f.close()
    return base + ".cue"


if __name__ == "__main__":
    name = sys.argv[1]
    members = {}
    if "--same" in sys.argv:              # every member rewritten unchanged: the image must equal the original
        members = dict(bind.read())
    print(build(name, members))
