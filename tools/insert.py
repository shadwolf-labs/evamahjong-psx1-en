"""Put the English script into the game and build a test disc.

  python -X utf8 -I tools/insert.py NAME          -> test_NAME/EvaYukai_NAME.cue

English: script/en/<FILE>.tsv, columns id, en (header line first). Line breaks inside a box are written "\\n";
"\\p" starts a new page of the same box (the game's own wait-for-key command 13 07 57 03 is put there).
A text run with no English keeps its Japanese. A run keeps the Japanese run's final ％ (line break) if it had one.
Each .MES gets a new dictionary: its 128 most used character codes become one byte (tools/mes.py).
Limit: a .MES is loaded at 0x800F0000 and the next buffer starts at 0x80100000 -> at most 65,536 bytes.
"""
import os
import struct
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exepatch
import mes
import pairs
import voicesubs
import paths

EN = os.path.join(paths.ROOT, "script", "en")
MES_MAX = 0x10000
PAGE = bytes.fromhex("13 07 57 03")             # wait for a key (ends every Japanese message box)


def load_en(base):
    p = os.path.join(EN, base + ".tsv")
    out = {}
    if not os.path.exists(p):
        return out
    for ln in open(p, encoding="utf-8").read().splitlines()[1:]:
        if not ln.strip():
            continue
        parts = ln.split("\t")
        if len(parts) >= 2 and parts[1].strip():
            out[parts[0]] = parts[1].replace("\\n", "\n").replace("\\p", "\f")
    return out


def ja_codes(s):
    return [int.from_bytes(c.encode("cp932"), "big") for c in s]


def build_mes(path, en):
    base = os.path.basename(path).split(".")[0]
    m = mes.Mes(open(path, "rb").read())
    segs = []
    n = 0
    used = 0
    for k, v in m.segs:
        if k == "code":
            segs.append((k, v))
            continue
        key = f"{base}:{n}"
        if key in en:
            pages = en[key].split("\f")
            for i, pg in enumerate(pages):
                if i:
                    segs.append(("code", PAGE))
                segs.append(("codes", pairs.text_codes(pg, v.endswith("％") or i < len(pages) - 1)))
            used += 1
        else:
            segs.append(("codes", ja_codes(v)))
        n += 1
    freq = Counter(c for k, v in segs if k == "codes" for c in v)
    dic = [c for c, _ in freq.most_common(128)]
    idx = {c: i for i, c in enumerate(dic)}
    out = bytearray(struct.pack("<H", 2 + 2 * len(dic)))
    for c in dic:
        out += struct.pack(">H", c)
    for k, v in segs:
        if k == "code":
            out += v
            continue
        for c in v:
            if c in idx:
                out.append(0x80 + idx[c])
            else:
                hi, lo = c >> 8, c & 0xFF
                if not 0x81 <= hi <= 0x9F:
                    raise ValueError(f"{base}: code {c:04x} can't be stored outside the dictionary")
                out += bytes((hi - 0x20, lo))
    if len(out) > MES_MAX:
        raise SystemExit(f"{base}.MES is {len(out)} bytes: over the {MES_MAX}-byte script buffer")
    return bytes(out), used


def build_all(log=print):
    members = {}
    for f in mes.files():
        base = os.path.basename(f).split(".")[0]
        en = load_en(base)
        if not en:
            continue
        data, used = build_mes(f, en)
        mes.Mes(data)                         # must still parse
        members[os.path.basename(f)] = data
        log(f"{base}.MES: {used} English runs, {len(data)} bytes (was {os.path.getsize(f)})")
    exe, info = exepatch.build()
    log(f"program: {info}")
    if os.path.exists(voicesubs.TEXT):
        exe, n = voicesubs.exe_patch(exe)
        members["SUBS.DAT"] = voicesubs.pack(log)
        log(f"voice subtitle hooks: {n} bytes in MoveImage")
    import pics_en                      # English pictures (same size as the originals)
    pics = pics_en.build()
    members.update(pics)
    log(f"pictures: {len(pics)} replaced")
    return members, {"/SLPS_014.85": exe}


def main(a):
    import build_disc
    name = a[0] if a else "en"
    members, files = build_all()
    print(build_disc.build(name, members, files))


if __name__ == "__main__":
    main(sys.argv[1:])
