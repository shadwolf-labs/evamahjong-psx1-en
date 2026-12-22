"""Dump every text run of the .MES scripts to script/ja/<FILE>.tsv and script/EvaYukai_script.xlsx.

  python -X utf8 tools/dump_script.py        (needs openpyxl, so no -I)

Row ID = FILE:N, N = number of the text run in the file (order of tools/mes.py segments) - the key the insert
step uses. Kind: "name" = speaker name box (the code just before ends with 0D 40 3C 03 30 03 = window 0),
"line" = message box. Voice = the .vb clip(s) started since the previous text run.
"""
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mes
import paths

OUT = os.path.join(paths.ROOT, "script")
NAMEBOX = bytes.fromhex("0d403c033003")


def rows():
    out = []
    for f in mes.files():
        base = os.path.basename(f).split(".")[0]
        m = mes.Mes(open(f, "rb").read())
        n = 0
        speaker = ""
        voice = []
        for i, (k, v) in enumerate(m.segs):
            if k == "code":
                voice += [x.decode() for x in re.findall(rb"\x06([^\x06]+\.vb)\x06", v, re.I)]
                continue
            prev = m.segs[i - 1][1] if i and m.segs[i - 1][0] == "code" else b""
            kind = "name" if prev.endswith(NAMEBOX) else "line"
            if kind == "name":
                speaker = v.rstrip("％")
            out.append(dict(id=f"{base}:{n}", file=base, kind=kind, speaker=speaker if kind == "line" else "",
                            voice=" ".join(voice), ja=v))
            voice = []
            n += 1
    return out


def main():
    rs = rows()
    os.makedirs(os.path.join(OUT, "ja"), exist_ok=True)
    by = {}
    for r in rs:
        by.setdefault(r["file"], []).append(r)
    for f, lst in by.items():
        with open(os.path.join(OUT, "ja", f + ".tsv"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("id\tkind\tspeaker\tvoice\tja\n")
            for r in lst:
                fh.write(f"{r['id']}\t{r['kind']}\t{r['speaker']}\t{r['voice']}\t{r['ja']}\n")
    import openpyxl
    from openpyxl.styles import Alignment, Font
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Script"
    head = ["ID", "File", "Kind", "Speaker", "Voice", "Japanese", "English", "Notes"]
    ws.append(head)
    for r in rs:
        ws.append([r["id"], r["file"], r["kind"], r["speaker"], r["voice"], r["ja"].replace("％", "\n"), "", ""])
    for c, w in zip("ABCDEFGH", (12, 8, 6, 12, 16, 40, 50, 30)):
        ws.column_dimensions[c].width = w
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.freeze_panes = "A2"
    # summary sheet
    s = wb.create_sheet("Counts")
    s.append(["File", "Text runs", "Name boxes", "Lines", "Characters (no ％)", "Voiced lines"])
    tot = [0, 0, 0, 0, 0]
    for f, lst in by.items():
        v = [len(lst), sum(r["kind"] == "name" for r in lst), sum(r["kind"] == "line" for r in lst),
             sum(len(r["ja"].replace("％", "")) for r in lst if r["kind"] == "line"),
             sum(bool(r["voice"]) for r in lst if r["kind"] == "name")]
        s.append([f] + v)
        tot = [a + b for a, b in zip(tot, v)]
    s.append(["TOTAL"] + tot)
    sp = wb.create_sheet("Speakers")
    sp.append(["Japanese name", "Name boxes", "English (glossary)"])
    for name, c in Counter(r["ja"].rstrip("％") for r in rs if r["kind"] == "name").most_common():
        sp.append([name, c, ""])
    path = os.path.join(OUT, "EvaYukai_script.xlsx")
    wb.save(path)
    print(f"{len(rs)} text runs -> {path}")
    for row in s.iter_rows(values_only=True):
        print(*row, sep="\t")


if __name__ == "__main__":
    main()
