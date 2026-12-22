"""Voice clips (BIND *.VB: one raw SPU-ADPCM clip each, 16-byte blocks, no header) -> WAV.
Decoder from D:\\Claude\\Macross VFX2\\tools\\vag.py. The rate is not stored; 22,050 Hz (checked by ear-free
means: Whisper on a line whose text is known, see NOTES.md).

  python -X utf8 -I tools/vb2wav.py PATTERN [OUTDIR] [RATE]     e.g. "MA00*.VB" -> work/audio/vb/*.wav
"""
import fnmatch
import glob
import os
import sys
import wave
import struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

F = [(0, 0), (60, 0), (115, -52), (98, -55), (122, -60)]


def decode(d):
    out = []
    s1 = s2 = 0
    for k in range(len(d) // 16):
        b = d[k * 16:k * 16 + 16]
        shift, filt = b[0] & 15, min(b[0] >> 4, 4)
        f0, f1 = F[filt]
        for i in range(28):
            n = (b[2 + i // 2] >> ((i & 1) * 4)) & 15
            if n >= 8:
                n -= 16
            v = (n << 12) >> shift
            v += (s1 * f0 + s2 * f1 + 32) >> 6
            v = max(-32768, min(32767, v))
            out.append(v)
            s2, s1 = s1, v
        if b[1] & 1 and k > 0:          # end flag
            break
    return out


def main(a):
    pat = a[0]
    out = a[1] if len(a) > 1 else os.path.join(paths.ROOT, "work", "audio", "vb")
    rate = int(a[2]) if len(a) > 2 else 22050
    os.makedirs(out, exist_ok=True)
    n = 0
    for f in sorted(glob.glob(os.path.join(paths.ROOT, "work", "bind", "*.VB"))):
        name = os.path.basename(f)
        if not fnmatch.fnmatch(name.upper(), pat.upper()):
            continue
        s = decode(open(f, "rb").read())
        with wave.open(os.path.join(out, name[:-3] + ".wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(struct.pack("<%dh" % len(s), *s))
        n += 1
    print(n, "clips ->", out)


if __name__ == "__main__":
    main(sys.argv[1:])
