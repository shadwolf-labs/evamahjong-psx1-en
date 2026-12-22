"""Consensus per short clip from several Whisper runs (one NAME.srt per clip in each folder).
Each model's whole-clip text is compared with the others (punctuation ignored); the one closest to the rest wins.

  python -X utf8 -I tools/clipvote.py OUT.tsv DIR_A DIR_B [DIR_C ...]
OUT columns: clip, agree (0-1, mean similarity of the winner to the others), consensus, then each model's text.
"""
import difflib
import glob
import os
import re
import sys


def text(path):
    if not os.path.exists(path):
        return ""
    ls = open(path, encoding="utf-8").read().splitlines()
    return " ".join(l for l in ls if l.strip() and not l.strip().isdigit() and "-->" not in l).strip()


def norm(t):
    return re.sub(r"[\s、。,.!?！？…・ー〜~\"'「」]", "", t)


def sim(a, b):
    a, b = norm(a), norm(b)
    if not a and not b:
        return 1.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def main(a):
    out, dirs = a[0], a[1:]
    names = sorted({os.path.basename(f)[:-4] for d in dirs for f in glob.glob(os.path.join(d, "*.srt"))})
    rows, low = [], 0
    for n in names:
        ts = [text(os.path.join(d, n + ".srt")) for d in dirs]
        score = [sum(sim(t, u) for j, u in enumerate(ts) if j != i) / (len(ts) - 1) for i, t in enumerate(ts)]
        best = max(range(len(ts)), key=lambda i: (score[i], -len(ts[i])))
        low += score[best] < 0.7
        rows.append("\t".join([n, f"{score[best]:.2f}", ts[best], *ts]))
    head = "\t".join(["clip", "agree", "consensus", *[os.path.basename(d) for d in dirs]])
    open(out, "w", encoding="utf-8").write(head + "\n" + "\n".join(rows) + "\n")
    print(f"{out}: {len(rows)} clips, {low} with agreement < 0.7 (check those)")


if __name__ == "__main__":
    main(sys.argv[1:])
