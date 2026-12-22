"""AI5 pictures in BIND: B16 = raw 16-bit pixels (big-endian, PS1 15-bit BGR: bits 0-4 red, 5-9 green,
10-14 blue; 0 = transparent); B8 = 8-bit indexes + NAME.PAL (256 colours, same 16-bit format). No header:
the width is not stored (the scripts give it when drawing), so it is guessed here from the pixel count
(the width whose rows line up best).

  python -X utf8 tools/pics.py render [PATTERN]     -> work/pics/NAME.png (+ widths in work/pics/widths.tsv)
  python -X utf8 tools/pics.py check                -> every B16 survives render + pack unchanged
  python -X utf8 tools/pics.py sheets               -> work/pics/sheet_NN.png contact sheets (survey)
"""
import fnmatch
import glob
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

BIND = os.path.join(paths.ROOT, "work", "bind")
OUT = os.path.join(paths.ROOT, "work", "pics")
KNOWN = {"T_NAME.B8": 480}   # name -> width, when the guess is wrong (T_NAME: the versus-screen name stars)


def rgb(p):
    return ((p & 31) << 3, ((p >> 5) & 31) << 3, ((p >> 10) & 31) << 3)


def pack(png):
    """PNG (RGBA) -> B16 bytes. Alpha < 128 = transparent (0); opaque pure black becomes 0x0001, as the
    game's own pictures store it (0 would be transparent)."""
    from PIL import Image
    return pack_image(Image.open(png))


def pack_image(im):
    im = im.convert("RGBA")
    out = []
    for r, g, b, a in im.getdata():
        if a < 128:
            out.append(0)
            continue
        v = (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)
        out.append(v or 1)
    return struct.pack(">%dH" % len(out), *out)


def pack_b8(im, name):
    """Edited picture -> B8 bytes using the original palette NAME.PAL (each pixel -> nearest palette colour;
    transparent pixels -> a palette entry whose value is 0, if there is one)."""
    im = im.convert("RGBA")
    pal = struct.unpack(">256H", open(os.path.join(BIND, name[:-3] + ".PAL"), "rb").read()[:512])
    cols = [rgb(v) for v in pal]
    zero = [i for i, v in enumerate(pal) if v == 0]
    cache, out = {}, bytearray()
    for p in im.getdata():
        if p[3] < 128 and zero:
            out.append(zero[0])
            continue
        k = p[:3]
        if k not in cache:
            cache[k] = min(range(256), key=lambda i: (pal[i] == 0, sum((a - b) ** 2 for a, b in zip(cols[i], k))))
        out.append(cache[k])
    return bytes(out)


def pixels(name):
    d = open(os.path.join(BIND, name), "rb").read()
    if name.upper().endswith(".B16"):
        return list(struct.unpack(">%dH" % (len(d) // 2), d[:len(d) // 2 * 2]))
    pal = open(os.path.join(BIND, name[:-3] + ".PAL"), "rb").read()
    pal = struct.unpack(">256H", pal[:512])
    return [pal[b] for b in d]


def guess_width(px):
    n = len(px)
    best = None
    for w in range(16, min(n, 1024) + 1):
        if n % w:
            continue
        h = n // w
        if h < 8:
            continue
        step = max(1, n // 20000)
        cost = 0
        cnt = 0
        for i in range(0, n - w, step):
            a, b = px[i], px[i + w]
            cost += abs((a & 31) - (b & 31)) + abs((a >> 5 & 31) - (b >> 5 & 31)) + abs((a >> 10 & 31) - (b >> 10 & 31))
            cnt += 1
        cost /= max(cnt, 1)
        if best is None or cost < best[0]:
            best = (cost, w)
    return best[1] if best else 320


def render(name, width=None):
    from PIL import Image
    px = pixels(name)
    w = width or KNOWN.get(name) or (320 if len(px) % 320 == 0 and len(px) // 320 in (240, 256, 480) else guess_width(px))
    h = len(px) // w
    im = Image.new("RGBA", (w, h))
    im.putdata([rgb(p) + ((255,) if p else (0,)) for p in px[:w * h]])
    return im, w


def names(pat="*"):
    out = []
    for f in sorted(glob.glob(os.path.join(BIND, "*"))):
        n = os.path.basename(f)
        if n.upper().endswith((".B16", ".B8")) and fnmatch.fnmatch(n.upper(), pat.upper()):
            out.append(n)
    return out


def main(a):
    cmd = a[0] if a else "render"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "render":
        rows = []
        for n in names(a[1] if len(a) > 1 else "*"):
            im, w = render(n)
            im.save(os.path.join(OUT, n + ".png"))
            rows.append(f"{n}\t{w}\t{im.height}")
        open(os.path.join(OUT, "widths.tsv"), "w").write("name\twidth\theight\n" + "\n".join(rows) + "\n")
        print(len(rows), "pictures ->", OUT)
    elif cmd == "check":
        bad = 0
        for n in names("*.B16"):
            if pack(os.path.join(OUT, n + ".png")) != open(os.path.join(BIND, n), "rb").read():
                bad += 1
                print("differs:", n)
        print("B16 round trip:", "OK" if not bad else f"{bad} differ")
    elif cmd == "sheets":
        from PIL import Image, ImageDraw
        fs = sorted(glob.glob(os.path.join(OUT, "*.png")))
        fs = [f for f in fs if not os.path.basename(f).startswith("sheet_")]
        per, cols, tw, th = 30, 6, 210, 170
        for k in range(0, len(fs), per):
            sheet = Image.new("RGB", (cols * tw, ((min(per, len(fs) - k) + cols - 1) // cols) * th), (40, 40, 40))
            dr = ImageDraw.Draw(sheet)
            for i, f in enumerate(fs[k:k + per]):
                im = Image.open(f).convert("RGBA")
                bg = Image.new("RGBA", im.size, (255, 0, 255, 255))
                bg.alpha_composite(im)
                im = bg.convert("RGB")
                im.thumbnail((tw - 6, th - 18))
                x, y = (i % cols) * tw, (i // cols) * th
                sheet.paste(im, (x + 3, y + 15))
                dr.text((x + 3, y + 2), os.path.basename(f)[:-4], fill=(255, 255, 0))
            sheet.save(os.path.join(OUT, f"sheet_{k // per:02d}.png"))
        print((len(fs) + per - 1) // per, "sheets")


if __name__ == "__main__":
    main(sys.argv[1:])
