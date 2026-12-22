"""Check that the English fits the boxes: at most 28 letters a line, 3 lines a page (pages split by \\p),
and that every character is in the English font. Name boxes: one line.

  python -X utf8 -I tools/fit.py [FILE ...]        (default: every script/en/*.tsv)   -> problems, exit 1 if any
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pairs
import paths

LINE, LINES = 28, 3


def check(path):
    bad = []
    lines = open(path, encoding="utf-8").read().splitlines()
    head = lines[0].split("\t")
    col = head.index("en") if "en" in head else 1           # voices.tsv: clip, speaker, en, note
    rows = [l.split("\t") for l in lines[1:] if l.strip()]
    for r in rows:
        if len(r) <= col or not r[col].strip():
            continue
        key, en = r[0], r[col]
        for pi, page in enumerate(en.split("\\p")):
            lines = page.split("\\n")
            if len(lines) > LINES:
                bad.append(f"{key}: page {pi + 1} has {len(lines)} lines")
            for ln in lines:
                c = pairs.clean(ln)
                if len(c) > LINE:
                    bad.append(f"{key}: {len(c)} letters: {ln}")
                miss = sorted(set(ch for ch in c if ch not in pairs.ALPHA))
                if miss:
                    bad.append(f"{key}: not in the font: {''.join(miss)}")
    return len(rows), bad


def main(a):
    files = a or sorted(glob.glob(os.path.join(paths.ROOT, "script", "en", "*.tsv")))
    total = 0
    for f in files:
        n, bad = check(f)
        print(f"{os.path.basename(f)}: {n} lines, {len(bad)} problems")
        for b in bad:
            print("  " + b)
        total += len(bad)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
