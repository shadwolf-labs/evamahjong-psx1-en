# Survey scripts (2026-12-20)

Quick, throw-away scripts used for the first look at the disc from the Claude app. Kept so the findings in
NOTES.md can be re-checked; replace them with proper tools. Run with `python -X utf8 -I`.
- isols.py DISC            list the ISO9660 files (handles .bin MODE2/2352 and .iso)
- isocat.py DISC LBA SIZE OUT   copy one file out by sector + size
- tbl.py BIND.TBL [EXT]    summarise the BIND.TBL index (19-byte records)
- bget.py DISC BIND.TBL PATTERN OUTDIR BIND_DAT_LBA   extract BIND.DAT members by name pattern
- sj.py FILE [N]           print runs of plain Shift-JIS text found in a file
