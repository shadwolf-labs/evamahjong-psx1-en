# Technical notes - Shinseiki Evangelion: Eva to Yukai na Nakama-tachi (PS1, SLPS-01485)

First survey 2026-12-20 (from the Claude app, scripts in tools/survey/).

## Disc
- Volume ID SLPS_01485, 102,616 sectors, one MODE2/2352 data track.
- **Redump-verified 2026-12-20**: size 241,352,832, CRC32 17BD4DFD, MD5 2359f0d26eff8a503d17efb682ef0b17,
  SHA-1 b124519dd547cc2007d5b788b12d83eb3566fd4a = Redump "Shin Seiki Evangelion - Eva to Yukai na Nakamatachi
  (Japan)" (checked against the libretro mirror of the Redump DAT; redump.org's search pages return an error page
  to scripts).
- All files extracted to work/disc (tools/disc.py). LBAs: SYSTEM.CNF 23, SLPS_014.85 24, BIND.DAT 159,
  BIND.TBL 72181, FILE.LST 72207, FILESIZE.DAT 72208, GLOGO1.STR 72210, OPEN1.STR 74050, SECRET.BIN 86082.
- **SECRET.BIN is 32 MB of zeros** (all 16,384 sectors): free room at the end of the disc for anything that
  grows (as NULL.DAT in Patlabor).
- **FILESIZE.DAT** (90 bytes) = 6 records: name[10] + u32 BE size (AI5EXE 274,432; BINDDAT 147,500,505 =
  0x08CAADD9; BINDTBL 51,490; FILELST 66; FILESIZE 90; SLPS_01485). If BIND.DAT/TBL change size, this file
  probably has to be updated too (check whether the program reads it).
- Both STR movies are mixed Form 1 video + Form 2 audio sectors (XA), so they have sound; OPEN1 still to check
  for speech vs song.
- Files: SYSTEM.CNF, SLPS_014.85 (program, 274,432 bytes), SECRET.BIN (33,554,432 bytes, probably padding),
  \EVA\BIND.DAT (147,500,505 bytes, LBA 159), \EVA\BIND.TBL (51,490), \EVA\FILE.LST, \EVA\FILESIZE.DAT,
  \EVA\MOVIE\GLOGO1.STR (3.7 MB, logo) and \EVA\MOVIE\OPEN1.STR (24.6 MB, opening - check for speech vs song).
- FILE.LST says "AI5.EXE": the **AI5 engine** (Elf / Silky's), same as Girlfriend of Steel PS1.

## BIND.TBL / BIND.DAT (tools/bind.py: list / unpack to work/bind / check = identical rebuild)
- 19-byte records, sorted by name: name[8] + ext[3] (space padded), u32 BE offset, u32 BE size. 2,710 records.
  Members back to back in TBL order: no gaps, no alignment, no padding.
- How the game reads a member (SLPS_014.85): BIND.TBL is loaded to 0x80063468 (64 KB buffer), FILESIZE.DAT to
  0x80073468. Member lookup -> open "\EVA\BIND.DAT" (CdSearchFile, cached) at 0x8001743C -> seek (0x8001767C:
  CdPosToInt(file pos) + offset >> 11) -> read 10 sectors at a time (0x800176F4). No size check: an offset
  past the end of BIND.DAT reads whatever sectors are there -> grown members go into SECRET.BIN
  (tools/build_disc.py). FILESIZE.DAT is only used by the PC (development) file path.
- Types: VB 1,848 (92 MB - voice clips: SN1_, SS1_, SJ1_, SM1_, ... prefixes = speaker codes, guess) + VH 14,
  B16 602 (52 MB 16-bit pictures: per-opponent AF01..05 / BF.. / CF.. sets, AGARI, BTITLE, CHOSAKU, CONT_SEL,
  SAVE, LOAD ...), B8 105 + PAL 105, MES 16, SEQ 13 (music), PSBIND.SCR / BIND_ERR.TXT (build lists, no game
  text), SE.BIN/SE.TAG, ZZZZ.ZZZ.
- The MES scripts reference 2,146 ".vb" names. VB = one raw SPU-ADPCM clip, no header, 22,050 Hz (Whisper on
  MA001-003 = the on-screen lines word for word); tools/vb2wav.py. Story clips (MA/MB/MC/MD) have their text in
  the box; ~540 others play with no text (match reactions G*/GR, V, title calls TT, announcements ANA_, Rei's
  monologue REI*): docs/voices.md.
- Pictures with Japanese: about 205 of 707 (menus, save/load, character intros, credits, captions):
  docs/pictures.md.

## Text - AI5 .MES scripts (tools/mes.py: full parser + encoder, all 16 files re-encode identical)
Worked out from the interpreter in SLPS_014.85 (big function 0x80011EA4-0x80014E3C, script pointer at
0x638(sp); command table 0x800101A0 (bytes 0-6), 0x80010268 (0x0A-0x1A), sub-commands of 04 at 0x800101C0;
expression evaluator 0x80017EC0; parameter list 0x80016374; block skip 0x800162EC).
- Header: u16 LE = start of the code (2 + 2 x dictionary size); dictionary = up to 128 two-byte Shift-JIS codes.
  (The first survey read this as a count; it is an offset: SINZI 0x102 = 128 entries, MISATO 0xE0 = 111.)
- Text is inline: a byte >= 0x61 where a command is expected is a character: 0x80-0xFF = dictionary entry
  (b - 0x80); 0x61-0x7F + next byte = Shift-JIS with the first byte lowered by 0x20 (so only first bytes
  0x81-0x9F can be stored outside the dictionary). ％ (8193) = line break (skipped if already at line start);
  ＠ (8197) = special (0x8001626C). Any other code is drawn (0x80018614).
- Commands: see the docstring of tools/mes.py. Control flow is nested blocks 01 .. 00 (IF 0F, WHILE 04 10,
  procedure blocks in parameter lists); the engine skips a block by counting raw 01/00 bytes. There are NO jump
  offsets: text can change length freely. (Any code byte 00/01 inside a block would break skipping - our
  English codes never use 00/01 as a second byte.)
- Numbers in .MES expressions hold 6 bits per byte (the low 2 bits are not used): 07 x = x >> 2; 08 x y =
  (x >> 2) << 6 | y >> 2. Command 04 1A 1, N, x0, y0, x1, y1, 320 makes sprite N from that rectangle of the last
  loaded picture: VS2.MES lists every piece of YAKU_SP / PAI_ALL the match can draw (a piece that is never made a
  sprite can never appear). Decoder: tools/mesdec.py.
- Story scripts = procedures (12 N {..}) at the top, then chapters chosen by IF on a progress flag:
  NADIA `0f 2d 08 3b 13 3N 27 03` (chapters 0-5, 5 = ending + credits); MISATO flag bytes `3b 1f` (0, 1, 3, 4; 4 =
  ending). TEST ONLY way to see an ending: change chapter 0's number to 15 and the ending chapter's to 0, so a new
  game plays the ending (cutting straight to the credits hangs: the procedures are needed). Another route's script
  can be put in NADIA.MES's place to play it from Jean's menu slot. Tool: tools/test_end.py (2026-12-21).
- Script buffer: loaded at 0x800F0000 (pointer at 0x800523EC = 0x80052260 + 0x18C); 0x80100000 is the next
  (picture) buffer -> a .MES may be at most 65,536 bytes. TOP 61,834 / NADIA 59,603 / SINZI 59,330 /
  MISATO 46,458 now.
- Text only in the 4 story routes: SINZI (Shinji), MISATO, NADIA (Jean), TOP (Noriko; Top wo Nerae = Gunbuster):
  1,516 runs = 598 name boxes + 918 message boxes, 21,694 characters (script/EvaYukai_script.xlsx, sheet Counts).
  Japanese boxes: up to 3 lines of 14 characters. A name box is the run right after 0D 40 3C 03 30 03 (window
  0); message boxes after 0D 40 3C 03 31 03. Some boxes (e.g. NADIA:0, a monologue window) have the name inside
  the text.
- The other .MES (CHARASE character select, VS/VS2 matches, SYOKAI introductions, START, MAIN, KANKYO options,
  RULE, SAVE, TAISEN) have no text runs: their words are pictures (B16) and voice clips (VB). Quoted strings
  (06 .. 06) are only file names.
- Program (SLPS_014.85): ~3,400 two-byte characters incl. the memory-card title "エヴァと愉快な仲間達のセーブデータ".

- Pages: every Japanese message box ends with command `13 07 57 03` (wait for a key; the next text starts a
  fresh box). Putting the same 4 bytes inside a run gives a second page of the same box - tested in Redux
  (captures/page1, NADIA:1). tools/insert.py writes it where the English has `\p`.

## Related English work
- None found for this game.

## Text drawing and the English font (tools/pairs.py, tools/exepatch.py)
- Characters come from the BIOS font: Krom2RawAdd (B(0x51), stub 0x8002399C), called only at 0x800186BC in
  the drawer 0x80018614. 16x15 glyph squeezed to 13 rows (source rows 3+4 and 12+13 are ORed).
- The drawer writes 16-px cells into a 320-px-wide 16-bit buffer (window vars at 0x80052260: +0x34 left,
  +0x38 top, +0x3C right = 223, +0x40 bottom, +0x44/+0x48 current x/y, +0x54 = advance 0x10 | line height
  0x0D << 8). Story text: 14 cells a line (224 px), shown on screen 168 px wide (3/4): buffer columns 3, 7, 11,
  15 disappear. Japanese looks 12 px a character because of that.
- English: "pair codes" (first byte 0x82-0x9D, computed from the two letters, tools/pairs.py): GLYPH (our
  routine, called instead of Krom2RawAdd) builds the cell from two 8-px letters = X11 6x12 letters widened so
  the 3/4 squeeze shows them as 6 px. 28 letters a line, 3 lines a box. Checked in PCSX-Redux and DuckStation
  2026-12-21 (captures/first1, captures/ds_first1).
- Free RAM: 0x800BE000-0x800BFFFF. The program's variables end at 0x800BDB28 (startup clears 0x80052220-
  0x800BDB28; heap set by InitHeap but malloc is never called; no code addresses 0x800BDB28-0x800C8000). Zero
  in 25 RAM dumps (title, menus, character select, 7.5 min of Jean's story) and a write watch over
  0x800BDB28-0x800BFF00 saw no write. NOT yet watched during a mahjong match (to do).
- Loader: the last 0x5E0 bytes of the program file (RAM 0x80052220-0x800527FF) are zeros that startup clears
  anyway: our STUB + block sit there; the header entry point -> STUB, which copies the block to 0x800BE000,
  calls FlushCache and jumps to the original entry 0x8003D6BC. Only 96 bytes of that tail are left: more code
  later needs the program file to grow (it can't in place: the EVA directory is at LBA 158 right after it).

## Game flow (for test runs; PCSX-Redux plans in tools/redux/plans)
- Boot ~45 s to the opening movie; START skips it; START at the title -> main menu (Game Start / Options /
  Data Load). CIRCLE = confirm, CROSS = cancel. Game Start -> Story Mode (left) / Free Play (right).
- Story Mode with the default choice = Jean's route (NADIA.MES): tools/redux/plans/jean.lua goes from power-on
  to its first lines. Free Play: 2 or 4 players, then a free-moving hand cursor picks the player and opponents
  (opponents may need unlocking - not solved yet).

## Mahjong matches (reached 2026-12-21: Jean's route, Round 1 vs Ritsuko, 2 players; captures/match2)
- From power-on: Jean's route with CIRCLE every 4 s reaches the hall at ~11:40 (state captures/story2/end.sstate),
  the first match ~3 min later. Pressing CIRCLE alone plays (discards the drawn tile); hands end in draws.
- Free RAM 0x800BDB28-0x800BFFFF during ~8 min of match: 20 RAM dumps, only our own 32-byte glyph scratch
  buffer (0x800BE0E2-0x800BE0F1) changes; everything else stays as loaded / zero. (The write watch in that run
  did not arm: redux.py now adds -debugger automatically when a plan has a breakpoint.)
- Text on the match screen, all from PAI_ALL.B16: round box (東一局 / 南三局 "East 1 / South 3", 16巡 "turn
  16"), seat wind 東, banners 流局 テンパイ ノーテン, call words. Tile faces keep their kanji (normal in English
  riichi sets). Voice reactions (G*, GR) play here with no text: the subtitle drawer has to work on this screen.

## Pictures (tools/pics.py, tools/pictext.py, tools/pics_en.py; 212 replaced in test_pics3)
- B16 = 15-bit big-endian colour, 0 = transparent (opaque black stored as 0x0001); B8 = 8-bit with NAME.PAL.
  A replaced picture must keep its exact byte size (pics_en.py checks).
- Rules screen (RULE.B16): the game draws ON / OFF itself at x 100 (left column) and x 258 (right column), so
  the names must end before x 97 / x 255. Settings values (KANKYOSP) are cut out of a picture and drawn
  between the two red markers.
- In a match the call prompt uses a 40-px column of PAI_ALL (x 264-303, y 100-215), found in VRAM at (240,152);
  the left-hand call words of PAI_ALL are not loaded in a match.
- Staff credits (J_/M_/N_/S_ + card, 28 cards x 4 routes): white text (#f8f8f8) blended into the art (strokes
  #b0-#e0), no outline. Card 01 differs by route (J: Eva cast; M/N/S: Gunbuster cast). Cards 05, 05A, 06, 09,
  10 have bigger letters for the main names.
- T_NAME.B8 (versus-screen name stars) is 480 x 320, not the 320 width pics.py guessed (KNOWN in pics.py); 14 names in 160 x 64 cells, done and seen in the game (captures/vs2).
- Menus in Redux from power-on: START@48, START@61, RIGHT@70 + CIRCLE@72 = Options; options menu: Rules /
  Settings / Records (top), Characters / Character Voices (bottom); RIGHT/DOWN with YM_HOLD=10 move the cursor;
  Records opens at ~86 s, Characters ~84 s, Character Voices ~96 s. No button found that leaves Settings.
- DuckStation: key presses posted by ds_keys.ps1 did not reach the game in a background run (title screen
  stays); screenshots (F12) work.

## Movie subtitles - tools/moviesubs.py (2026-12-21)
- OPEN1.STR (80 s, 15 fps, 24-bit 320x240, 1201 frames) is Rei speaking (an episode-14-style monologue of
  mahjong terms), not a song: 18 lines, Whisper large-v3 + anime-whisper + large-v2 per line (work/asr/open1_*,
  clips work/audio/movie/lines). Its last frames (1162-1201, held after the end) show the Japanese title on black
  (rows 85-142), replaced by the English title card as on BTITLE. GLOGO1.STR: logo, no speech.
- Player (Sony library, as Patlabor/Yamato): strips 16 px (24 halfwords) x 240 uploaded by the decoder callback
  0x8001E5E8 with `jal LoadImage 0x80027764` at 0x8001E620 (rect 0x80099FBC, pixels a1, 48 bytes a row; buffers
  at VRAM (0,0)/(0,240), 480 halfwords wide). Decoder state 0x80099F98; 0x80099F88 = CdlLOC of the movie's start
  (OPEN1 = 16:29:25); 0x80099FE0 = frame number from the stream. Main loop: 0x8001E6D4 (StGetNext 0x8002DAFC,
  DecDCTvlc 0x800260AC, StFreeRing 0x8002DA0C).
- The GPU can't draw on 24-bit pictures: prepared 2-bit pictures (320 x rows; 0 movie, 1 black, 2 white) are
  copied into each strip before its upload. Hook: `jal MV` (resident stub in the never-called StoreImage
  0x800277C4) -> SUBS.DAT word +12 = MOVSLICE. Data after the voice part of SUBS.DAT (now ~90 KB of the 128 KB
  at 0x800C0000; untouched during the movie, checked in a RAM dump).
- Seen in Redux on test_pics14 (captures/open14): every line on time, the English title card, then the title.

## GPU packet size (1.0.1, 2026-12-29)
- A display-list packet may hold at most 16 words, the GPU's command buffer. While the GPU is busy (our black box) a real
  console loses the words beyond it; PCSX-Redux and DuckStation forgive this. 1.0 packed up to 252 words (84 rectangles)
  into one packet, so on an original PlayStation much of the text could be missing. EMIT now closes a packet after 15 words
  (5 rectangles). That needs one more word per 5 rectangles; EMIT silently drops letters when the packet space is full, so
  check the busiest text after any change.

## Story select and Misato's route (2026-12-29)
- Progress flags (numbers as in tools/mesdec.py): Jean 08 3b 13, Noriko 08 3b 17, Shinji 08 3b 1b, Misato 08 3b 1f. Misato = 1023 means
  locked. MAIN.MES (0x32b2) sets it to 0 once Jean = 5, Noriko = 5 and Shinji = 4, i.e. all three stories are finished.
- While locked the menu shows S_SEL1A-3A (three stories, small box), afterwards S_SEL1-4 (four stories).
- pictext.patch_fill = fill on patterned wallpaper with pieces of the same pattern; smooth_fill = fill on shaded boxes.
