# Decisions

User decisions of 2026-12-20 are in docs/PLAN.md ("Decisions made by the user"). Decisions taken
while working unattended go here, each with how to reverse it.

## 2026-12-21 (unattended, overnight)
1. **English font = two 6-px letters per character cell ("pair codes")**, like Patlabor/Yamato. Why: the game
   draws from the BIOS font in fixed 16-px cells shown at 3/4 width; a real variable-width font would mean
   rewriting the drawer. Pairs give 28 letters a line (Japanese: 14), stay inside the 64 KB script buffer
   (one byte per cell for the 128 commonest pairs) and need no table in RAM. Reverse: tools/exepatch.py is the
   only program change; drop it and write full-width letters instead (14 a line, scripts would overflow).
2. **Our code lives at RAM 0x800BE000-0x800BFFFF** (unused heap after the program's variables), loaded by a
   stub in the zero tail of the program file. Reverse: choose another region in exepatch.py (BLOCK).
3. **Grown script files go into SECRET.BIN** (32 MB of zeros at the end of the disc) with BIND.TBL repointed;
   BIND.DAT itself is never moved. Reverse: build_disc.py (one place).
4. **Script spreadsheet layout**: one row per text run (ID FILE:N, kind name/line, speaker, voice clip,
   Japanese, English, notes), plus Counts and Speakers sheets. English for the build comes from
   script/en/<FILE>.tsv (id, en; "\n" = new line). Reverse: tools/dump_script.py / insert.py.
5. **Long English lines get extra pages** (`\p` in script/en -> the game's own wait-for-key command 13 07 57 03),
   instead of a smaller font or cutting text. Tested in Redux (captures/page1). Reverse: insert.py (PAGE).
6. **Story routes drafted by four helpers in parallel** (one per route) from docs/translation_brief.md and
   docs/GLOSSARY.md; I check names/consistency afterwards. Reverse: retranslate any file in script/en.
7. **Glossary proposals** marked (?) in docs/GLOSSARY.md (Jean's surname spelling, "Andromeda cakes",
   ファースト = "Wondergirl", Toji without a fake accent, the game title "Eva and Pleasant Friends") - for the user.
8. **Monologue boxes with the speaker inside the text** (end monologues, NADIA:0) are written "Name: ..." on
   the first box of a speech, no indentation; continuation boxes have no name. Reverse: script/en rows.
9. **Box-name slips in the original kept** (TOP:150 shows the name box "Kazumi" for a line that is clearly
   Noriko's): translation only, so the name stays "Kazumi" unless the user says otherwise (listed in progress.md).

## 2026-12-21 - user decisions (replace the proposals above)
10. **Mahjong terms in plain English** (not romaji): Ready! / Win! / Self-draw! / Pong! / Chow! / Kong!, hands
    as their usual English names (Limit Hand, All Simples, Seven Pairs ...). Full list: docs/GLOSSARY.md.
    voices.tsv converted (158 rows). Reverse: GLOSSARY list + voices.tsv.
11. **Title in text: "Eva and Good Friends"**. 12. Rei = **"Wondergirl"** (Asuka). 13. **Shirotsugh Lhadatt**.
14. **TOP:150 name box fixed to "Noriko"** (the original shows "Kazumi" on Noriko's line) - replaces item 9.
15. **Japanese drawn in scene art gets translated too** (tournament flyer K_09, SJ1_12, SM1_15, SN1_13).

## 2026-12-21 (night 2, unattended)
16. **Voice subtitles: the title call** (TT odd clip = "I'm Rei Ayanami.") plays while the screen is still black,
    when nothing is drawn, so it is shown as the first card of the title clip (TT even) instead (voicesubs.pack).
    Reverse: remove the TT block at the top of the clip loop in tools/voicesubs.py.
17. **Match subtitles sit in the top band**, over the opponent's face-down tiles (no information there), as on the
    other screens. Reverse: voicesubs.BOTTOM.
18. **Call-prompt words** (PAI_ALL) fit in 28 px: ツモ shows **"Win"** like ロン (there is no room for
    "Self-draw"; only one of the two can be offered at a time). Voices keep "Self-draw!". Reverse: CALLS in
    tools/pics_en.py.
19. **Picture wording**: menu "Game Start / Options / Load Data / Story Mode / Free Match / Rules / Settings /
    Records / Characters / Character Voices"; save screens "Save Point" / "Load Data"; game over "Retry / Give
    Up"; route names "Jean's Story" etc.; cut-ins READY! / PONG! / CHOW! / WIN!. All in tools/pics_en.py.
20. **Rule names shortened** to end before the game's own ON / OFF column (x 100 / x 258, seen in the game):
    e.g. 裏ドラ "Hidden Bonus", 振聴罰符 "Dead Wait Penalty", 二翻縛り "Min. 2 Doubles", 西入 "West Round"; 普通
    (message speed) "Mid" (25 px). Reverse: RULE_L / RULE_R / KANKYOSP in tools/pics_en.py.
21. **Copyright lines on the title (BTITLE) left as they are** (legal notices, partly Japanese company names);
    on the last credits card (12) they are redrawn with テレビ東京 "TV Tokyo" and 総合ビジョン "Sogo Vision". Reverse:
    add BTITLE copyright to pics_en.
22. **Staff credits**: the Japanese is erased (filled in from the art) and the whole card's English is drawn on
    one black box centred on where the Japanese was; job titles pale blue, names white, Western name order.
    Names whose reading is uncertain are marked "(?)" in script/en/credits.tsv (not shown in the game) - for
    the user to confirm. Card 11 keeps the GAINAX logo and web address. Reverse: credits() in pics_en.py.
23. **Flyer** (ガイナ麻雀大会): "GAINA MAHJONG TOURNAMENT", "We'll grant you one wish!", small print translated on
    the dimmed backdrop (K_09); on the three hand-held flyers only the title and slogan (the small print is
    unreadable at that size). Reverse: k_09() / flyer() in pics_en.py.
24. **Location captions**: "Jean and Nadia's House", "Mahjong Tournament Hall" (+ "After Round 1", "Cafeteria"),
    "Okinawa Girls' Space High School" (+ "Locker Room", "School Grounds / ... The Next Day ..."),
    "Noriko's House", "Inside the Mahjong Tournament Hall". Reverse: CAPTIONS in pics_en.py.
25. **Win-screen hand names** (YAKU_SP): glossary names; where a 72-px cell is too narrow, short forms (list in
    GLOSSARY.md, e.g. "3 Hidden Triplets", "Concealed Draw", "Terminals & Honors"); リーチ一発 = "Ready, One-Shot".
    One unclear extra cell (x 240, y 192) left in Japanese - probably unused. Reverse: YAKU in pics_en.py.
26. **Versus-screen names** (T_NAME.B8, 480 wide): Jean, Kazumi, Rei, Noriko, Electra, Marie, Shinji, Nadia, Asuka,
    Misato, Ritsuko, Shirotsugh, Jung, Gendo. Reverse: T_NAMES in pics_en.py.
27. **Flyer behind ending cards**: the title replaced on M_05/05A/05C and J_02B; on J_02/02A (title under the credits
    box) only the visible bits erased; M_05B (flyer mostly under the box) left. Reverse: END_FLYER in pics_en.py.
28. DAMMY0-3 pictures: no script or program names them - unused, left as they are.
29. **Win-screen names**: 二盃口 "Two Double Runs" and ダブル役満 "Double Limit Hand" now use the full glossary name
    (both fit the 72-px cell at size 10); were "2 Double Runs" / "Double Limit". Reverse: YAKU in pics_en.py.
30. **Staff-name readings** (user, 2026-12-21: "most likely"): the 24 readings marked (?) in script/en/credits.tsv
    are kept as they are; the mark is only a note and is never drawn.
31. **Match screen** (user, 2026-12-21, from captures/review_match/index.html): round box "E1 / 11 left" (東南西北 ->
    E S W N, kanji numbers -> 1-9, 局 blank, 残 "left"); seat-wind stamps E / S in the red seal, all four turns;
    裏ドラ tag "Hidden" on its side. Reverse: round_box / seat_stamps / the tag lines in pai_all() in pics_en.py.
32. **Which atlas pieces can appear** was read from VS2.MES (command 04 1A = make sprite N from a rectangle; numbers
    are stored 6 bits per byte). Never sprites, so left as they are: YAKU_SP (240, 192) unclear cell, 十三不塔 at
    (160, 336), PAI_ALL 牌 (80, 168), チカン (224, 120). Sprites, so translated: カン (224, 104) and the big orange
    カン (216, 136) -> "Kong". Reverse: the "Left-hand call words" lines in pai_all().
33. **Seat-wind letters stay upright** in all four seats. The game turns the stamp to face each player (the kanji
    was drawn 4 ways), but a turned "E" reads as "3" or a backwards E (seen in captures/match8). Reverse:
    im.paste(cell.rotate(90 * c), ...) in seat_stamps() in pics_en.py.
34. **Flyer small print on the ending cards** (seen in the game on J_02B): J_02 / J_02A / J_02B "Place: Gaina Hall",
    "Mahjong tournament! / Everyone welcome!"; all four M_05 cards (same flyer, same place) also the date, the
    slogan "We'll grant you / one wish!" and "Prize: the winner of this tournament / gets one wish granted. /
    Organizer: GAINAX" (as on K_09). Short wording where the boxes are tiny. This replaces the "M_05B left" part
    of 27 (its title is now replaced too). Reverse: END_PRINT / M_FLYER in pics_en.py (and M_05B in END_FLYER).
35. **Menu-screen logo in English** (user, 2026-12-21, option A of captures/review_title): TITLE.B16's Japanese title
    painted out (rays redrawn from a model centred at 160,240) and redrawn as "Eva / and / Good Friends" in the
    original colours; 新世紀 -> "NEON GENESIS"; EVANGELION, the yellow burst and the tiles kept. Reverse: remove
    title() from pics_en.py.
36. **First title screen logo in English too** (user, 2026-12-21; replaces CLAUDE.md's "keep the logo art"):
    BTITLE's white lettering -> "NEON GENESIS EVANGELION" / "Eva and Good Friends" + the original heart; copyright
    lines unchanged (21). Credit line enlarged to size 12 (at 11 "shadwolf" read as "shadwoll"). Reverse: btitle().
37. **GitHub repository**: https://github.com/shadwolf-labs/evamahjong-psx1-en (user, 2026-12-21; replaces the
    proposed evayukai-psx1-en). Used only at release, when the user says the game is done.
38. **Opening movie subtitled** (user: "the intro video has speech that's not subtitled", 2026-12-21): Rei's
    monologue, white letters with a black outline in the bottom band (rows 186-221); mahjong words as in the
    glossary (Bonus tile, All Honors, Thirteen Orphans, Limit Hand, "Win!" for ron, Rei says "Ikari"). The movie's
    own Japanese title card at its end is covered by the English title (as BTITLE). Text: script/en/movies.tsv.
    Reverse: delete movies.tsv lines (or the MOVSLICE hook in voicesubs.exe_patch).
