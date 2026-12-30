"""English text for pictures: labels in the game's style (gradient fill, 1-px outline, optional shadow).

    from pictext import label, place, clear
    lab = label("Game Start", size=13, top=(0xF8,0xB0,0x20), bottom=(0xB8,0x70,0x00), outline=(0x18,0x08,0x00))
    place(im, lab, (x, y, w, h))            # centred in the box (shrunk to fit the width if needed)

Fonts (tools/fonts): CabinCondensed-Bold.ttf (default; SIL OFL). Supersampled, then thresholded so the letters stay
crisp on the PlayStation (no half-transparent edge pixels: B16 has only on/off transparency).
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {"cabin": os.path.join(HERE, "fonts", "CabinCondensed-Bold.ttf")}
SS = 4


def mask(text, size, font="cabin", spacing=0, maxw=None):
    """1-bit mask (L, 0/255) of the text at `size` px (ascent-based), shrunk until it fits maxw."""
    while True:
        f = ImageFont.truetype(FONTS[font], size * SS)
        asc, desc = f.getmetrics()
        w = int(sum(f.getlength(c) for c in text) + spacing * SS * max(len(text) - 1, 0)) + 4 * SS
        im = Image.new("L", (w, asc + desc + 2 * SS), 0)
        d = ImageDraw.Draw(im)
        x = 2 * SS
        for c in text:
            d.text((x, SS), c, font=f, fill=255)
            x += f.getlength(c) + spacing * SS
        small = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
        small = small.point(lambda v: 255 if v >= 110 else 0)
        bb = small.getbbox()
        small = small.crop(bb) if bb else small
        if maxw is None or small.width <= maxw or size <= 7:
            return small
        size -= 1


def label(text, size=13, top=(255, 255, 255), bottom=None, outline=(0, 0, 0), font="cabin", spacing=0,
          maxw=None, shadow=None):
    """RGBA label: gradient fill top->bottom, 1-px outline (8 directions), optional shadow colour (down-right)."""
    m = mask(text, size, font, spacing, maxw and (maxw - 2))
    W, H = m.width + 2 + (1 if shadow else 0), m.height + 2 + (1 if shadow else 0)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    big = Image.new("L", (W, H), 0)
    big.paste(m, (1, 1))
    if outline is not None:
        ol = big.filter(ImageFilter.MaxFilter(3))
        if shadow:
            sh = Image.new("L", (W, H), 0)
            sh.paste(ol, (1, 1))
            out.paste(Image.new("RGBA", (W, H), shadow + (255,)), (0, 0), sh)
        out.paste(Image.new("RGBA", (W, H), outline + (255,)), (0, 0), ol)
    bottom = bottom or top
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        t = 0 if H <= 3 else max(0, min(1, (y - 1) / (H - 3)))
        gd.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)) + (255,))
    out.paste(grad, (0, 0), big)
    return out


def place(im, lab, box, align="center", valign="center"):
    x, y, w, h = box
    if lab.width > w:
        lab = lab.resize((w, lab.height), Image.NEAREST)
    dx = {"left": 0, "center": (w - lab.width) // 2, "right": w - lab.width}[align]
    dy = {"top": 0, "center": (h - lab.height + 1) // 2, "bottom": h - lab.height}[valign]
    im.alpha_composite(lab, (x + dx, y + dy))


def clear(im, box, colour=None):
    """Clear a box to transparent, or fill it with a colour."""
    x, y, w, h = box
    im.paste(Image.new("RGBA", (w, h), (colour + (255,)) if colour else (0, 0, 0, 0)), (x, y))


def text_mask(im, box, test, grow=1):
    """Mask (L) of the pixels in `box` for which test((r, g, b)) is true, grown by `grow` px."""
    x, y, w, h = box
    m = Image.new("L", im.size, 0)
    px, mp = im.load(), m.load()
    for j in range(y, y + h):
        for i in range(x, x + w):
            p = px[i, j]
            if p[3] and test(p[:3]):
                mp[i, j] = 255
    for _ in range(grow):
        m = m.filter(ImageFilter.MaxFilter(3))
    return m


def inpaint(im, m):
    """Fill the masked pixels from their neighbours, from the edge inwards (onion peel; numpy only)."""
    import numpy as np
    a = np.array(im).astype(np.float64)
    hole = np.array(m) > 0
    known = ~hole
    H, W = hole.shape
    while hole.any():
        acc = np.zeros_like(a)
        cnt = np.zeros((H, W))
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if not dy and not dx:
                    continue
                sk = np.roll(np.roll(known, dy, 0), dx, 1)
                sa = np.roll(np.roll(a, dy, 0), dx, 1)
                wgt = 1.0 if (dx == 0 or dy == 0) else 0.7
                acc += sa * (sk[..., None] * wgt)
                cnt += sk * wgt
        edge = hole & (cnt > 0)
        if not edge.any():
            break
        a[edge] = acc[edge] / cnt[edge][:, None]
        known = known | edge
        hole = hole & ~edge
    out = Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8), "RGBA")
    return out


def erase(im, box, bgbox, tol=40, grow=1):
    """Remove text from `box` on a textured background: pixels whose colour is not within `tol` of a colour seen
    in the text-free sample `bgbox` are filled in from around them. Returns the new image."""
    import numpy as np
    a = np.array(im.convert("RGBA")).astype(int)
    x, y, w, h = bgbox
    bg = a[y:y + h, x:x + w, :3].reshape(-1, 3)
    bg = np.unique(bg // 4 * 4, axis=0)
    x, y, w, h = box
    reg = a[y:y + h, x:x + w, :3].reshape(-1, 1, 3)
    d = np.abs(reg - bg[None, :, :]).sum(2).min(1).reshape(h, w)
    m = Image.new("L", im.size, 0)
    sub = Image.fromarray(((d > tol) * 255).astype(np.uint8), "L")
    m.paste(sub, (x, y))
    for _ in range(grow):
        m = m.filter(ImageFilter.MaxFilter(3))
    clip = Image.new("L", im.size, 0)
    clip.paste(255, (x, y, x + w, y + h))
    from PIL import ImageChops
    m = ImageChops.multiply(m, clip)
    return inpaint(im, m)


def patch_fill(im, hole, source, r=4):
    """Fill `hole` (bool array) on a patterned background by copying whole little pieces of the same pattern from
    `source` (bool array of clean pixels), most-surrounded pixels first, so the pattern carries on (numpy only)."""
    import numpy as np
    a = np.array(im.convert("RGBA"))
    rgb = a[..., :3].astype(np.float64)
    hole = hole.copy()
    known = source.copy()
    H, W = hole.shape
    k = 2 * r + 1
    cand = [(y, x) for y in range(r, H - r) for x in range(r, W - r)
            if source[y - r:y + r + 1, x - r:x + r + 1].all()]
    pool = np.stack([rgb[y - r:y + r + 1, x - r:x + r + 1] for y, x in cand])
    pos = np.array(cand)
    conf = known.astype(np.float64)
    while hole.any():
        best, at = -1, None
        for y, x in zip(*np.nonzero(hole)):
            if not known[y - 1:y + 2, x - 1:x + 2].any():
                continue
            c = conf[y - r:y + r + 1, x - r:x + r + 1].sum()
            if c > best:
                best, at = c, (y, x)
        y, x = at
        sl = (slice(y - r, y + r + 1), slice(x - r, x + r + 1))
        kn = known[sl]
        d = ((pool[:, kn] - rgb[sl][kn]) ** 2).sum((1, 2)) / kn.sum()
        d = d + 1.5 * np.hypot(pos[:, 0] - y, pos[:, 1] - x)          # prefer nearby pieces
        q = pool[int(d.argmin())]
        put = hole[sl]
        rgb[sl][put] = q[put]
        conf[sl][put] = best / k ** 2
        known[sl] |= put
        hole[sl] &= ~put
    a[..., :3] = rgb.astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def smooth_fill(im, box, ink=None, tol=18, grow=1, deg=4):
    """Remove text from `box` on a plain shaded background: work out the shading from the text-free pixels and
    repaint only the text with it. `ink((r, g, b))` says which colours are text (else: whatever doesn't fit the
    shading). Nothing outside `box` changes, so keep the box inside the frame."""
    import numpy as np
    a = np.array(im.convert("RGBA"))
    x, y, w, h = box
    sub = a[y:y + h, x:x + w, :3].astype(np.float64)
    v, u = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
    A = np.stack([u ** i * v ** j for i in range(deg + 1) for j in range(deg + 1 - i)], -1).reshape(h * w, -1)
    flat = sub.reshape(-1, 3)
    ok = np.abs(flat - np.array(np.percentile(flat, 60, axis=0))).sum(1) < 90
    if ink:
        ok = ~np.array([bool(ink(tuple(c))) for c in flat.astype(int)])
    for _ in range(1 if ink else 12):
        fit = A @ np.linalg.lstsq(A[ok], flat[ok], rcond=None)[0]
        if not ink:
            ok = np.abs(fit - flat).sum(1) < tol
    m = Image.fromarray((~ok * 255).astype(np.uint8).reshape(h, w), "L")
    for _ in range(grow):
        m = m.filter(ImageFilter.MaxFilter(3))
    m = np.array(m) > 0
    sub[m] = np.clip(fit.reshape(h, w, 3), 0, 255)[m]
    a[y:y + h, x:x + w, :3] = sub.astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def bands(m, box, gap=2, axis=0):
    """Runs of rows (axis 0) or columns (axis 1) inside box that hold mask pixels: [(start, end)] (end exclusive)."""
    x, y, w, h = box
    px = m.load()
    if axis == 0:
        on = [any(px[i, j] for i in range(x, x + w)) for j in range(y, y + h)]
        base = y
    else:
        on = [any(px[i, j] for j in range(y, y + h)) for i in range(x, x + w)]
        base = x
    runs, start, last = [], None, None
    for k, v in enumerate(on):
        if v:
            if start is None:
                start = k
            elif k - last > gap + 1:
                runs.append((base + start, base + last + 1))
                start = k
            last = k
    if start is not None:
        runs.append((base + start, base + last + 1))
    return runs


def text_width(text, size, font="cabin"):
    f = ImageFont.truetype(FONTS[font], size * SS)
    return f.getlength(text) / SS


def wrap(text, size, width, font="cabin", indent=""):
    """Greedy word wrap by measured width; paragraphs split on '\\n' (each starts with `indent`)."""
    lines = []
    for para in text.split("\n"):
        line = indent
        for w in para.split():
            t = (line + " " + w) if line.strip() else (line + w)
            if text_width(t, size, font) <= width or not line.strip():
                line = t
            else:
                lines.append(line)
                line = w
        lines.append(line)
    return lines


def column_fill(im, m, reach=10):
    """Fill masked pixels with the median colour of the unmasked pixels in the same column within `reach` rows
    (for backgrounds of vertical stripes)."""
    px, mp = im.load(), m.load()
    out = im.copy()
    op = out.load()
    W, H = im.size
    for x in range(W):
        for y in range(H):
            if mp[x, y]:
                vals = [px[x, j] for j in range(max(0, y - reach), min(H, y + reach + 1)) if not mp[x, j]]
                if vals:
                    vals.sort(key=lambda p: p[0] + p[1] + p[2])
                    op[x, y] = vals[len(vals) // 2]
    return out
