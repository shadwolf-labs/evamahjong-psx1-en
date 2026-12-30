# Progress

## 2026-12-20 - survey (done from the Claude app, before Claude Code started)
- Finished: disc layout read, archive index (BIND.TBL) understood, script files located and sized, engine
  identified, effort estimated. Everything found is in NOTES.md; the survey scripts are in tools/survey/.
- Not done yet: Redump check, a full text dump, anything in an emulator.
- Next step: Phase 1 in docs/PLAN.md (start with "First steps" in CLAUDE_CODE_PROMPT.md).

## 2026-12-20 - Phase 1 started (Claude Code)
- Finished: disc checked against the Redump list - exact match. All disc files extracted to work/disc.
  SECRET.BIN found to be 32 MB of empty padding (room for growth). FILESIZE.DAT holds file sizes (see NOTES.md).
- Earlier projects reviewed. Copied from ..\Patlabor PSX\tools (generic ones): disc.py, cdsector.py (EDC/ECC),
  build_disc.py, redux.py + redux/, ds_run.ps1 (+ds_keys, capture_window), vcdiff.py (xdelta-compatible patch
  writer), release.py, paths.py, mips.py, mipsasm.py, sheet.py. paths.py and ds_run.ps1 now point at this disc.
  build_disc.py and release.py still speak Patlabor's DATA.DAT/NULL.DAT: adapt them to BIND.DAT/SECRET.BIN.
- Worth copying later when needed: Whisper tools (D:\Claude\Macross VFX2\tools\asr.py, asr_hf.py,
  asrmerge.py), PS-ADPCM (vag.py, vabx.py - for the VB/VH voice banks), TIM tools (timscan, tixput), Yamato's
  translation checks (tm.py, termcheck.py, lint.py), Macross Plus export_script.py (xlsx; Patlabor's copy is broken).
- Learned: no earlier project has anything on AI5/.MES/B16 - that is all new work here.
- Next step: BIND.DAT/TBL unpacker + identical rebuild; then the .MES decoder and a full script dump.

## 2026-12-21 - tools done, first English on screen (unattended)
- Finished:
  - tools/bind.py: archive unpack + identical rebuild.
  - tools/mes.py: complete script parser/encoder, worked out from the game's interpreter. All 16 scripts
    re-encode byte-identical.
  - tools/dump_script.py: script/EvaYukai_script.xlsx + script/ja/*.tsv. 1,516 text runs (598 name boxes,
    918 message boxes), 21,694 Japanese characters, all in the 4 story routes.
  - tools/pairs.py + exepatch.py: English font (two 6-px letters per cell, 28 a line).
  - tools/build_disc.py adapted to BIND.DAT/SECRET.BIN. An unchanged rebuild = the original image (md5).
  - tools/insert.py: English TSV -> scripts -> test disc.
  - Test disc test_first: the first 19 lines of Jean's route in (draft) English. Clean in PCSX-Redux AND
    DuckStation (captures/first1, captures/ds_first1).
- Learned:
  - The text buffer is shown at 3/4 width, so letters are drawn 8 px wide with two repeated columns.
  - Scripts are limited to 64 KB (the next buffer starts right after).
  - The program file can't grow in place (only 96 spare bytes left in its tail).
- Didn't work: the first survey's header reading (it's an offset, not a count). Free Play opponent select:
  Circle on a character didn't select it (maybe locked) - mahjong not reached yet.
- To check: free RAM during a mahjong match.

## 2026-12-21 (later) - pictures and voices surveyed, whole story translated (unattended)
- Finished:
  - Picture survey: all 707 pictures looked at; ~205 carry Japanese (menus, save/load, character intros,
    112 staff-credit pictures, 11 place captions ...). List: docs/pictures.md.
  - Voice survey: tools/vb2wav.py (VB clips -> WAV, 22,050 Hz, proven with Whisper against the script). Story
    clips have their text on screen; ~540 others don't (reactions during matches, title calls, hall
    announcements, Rei's monologue). List: docs/voices.md. Three Whisper models (large-v3, large-v2,
    anime-whisper) are being run on them one after another for the subtitle wording (work/asr/subs_*).
  - Pages: long English lines can continue on a second page of the same box (\p), using the game's own
    wait-for-key command. Proven in Redux (captures/page1). So the 3-line box is no hard limit.
  - tools/fit.py: checks every English line (28 letters, 3 lines a page, font characters).
  - docs/translation_brief.md and docs/GLOSSARY.md written.
  - **All four story routes drafted in English** (script/en: SINZI 441, MISATO 256, NADIA 430, TOP 389 =
    1,516 rows, fit check 0 problems, names consistent). Test disc test_story1 built (all scripts fit; TOP is
    the tightest at 63,086 of 65,536 bytes).
- For the user to decide (proposals in docs/GLOSSARY.md, marked (?)):
  1. Mahjong term style. Proposal: romaji terms as in English riichi play - "Riichi!", "Ron!", "Tsumo!",
     "Pon!", "Chii!", "Kan!", yaku as "Pinfu", "Tanyao", "Iipeikou", "Yakuman"; tenpai / noten; 流局 = "Draw".
     Alternative: English words ("Ready!", "Win!", "Self-draw!") - less standard.
  2. Game title in text: "Eva and Pleasant Friends"? (the logo art stays Japanese).
  3. Asuka's ファースト / 優等生 for Rei = "Wondergirl" (ADV) - OK?
  4. TOP:150: the original shows the name box "Kazumi" on a line that is clearly Noriko's. Kept as is
     (translation only) - or fix the name?
  5. In-art Japanese (the tournament flyer drawn in scene pictures): leave as art, or translate?
- Next step: check the English in the game (test_story1 runs), reach a mahjong match (free-RAM check, call
  pictures), then the pictures (menus first) and the subtitle drawer for the ~540 untexted voice lines.

## 2026-12-21 (night, continued)
- Finished:
  - English story checked in the game: Jean's route on test_story1 played 11 min in PCSX-Redux - English in every
    box, clean (captures/story2). Older test discs test_first / test_page1 deleted (replaced by test_story1).
  - **A mahjong match reached** (Jean vs Ritsuko, captures/match2). Free RAM stays untouched through ~8 min of
    match (20 RAM dumps; only our own glyph buffer changes). Match-screen text listed in NOTES.md.
  - tools/pics.py: `pack` (PNG -> B16) + `check`: all 602 B16 pictures round-trip byte-identical.
  - Voice clips without text: 537 clips through large-v3, large-v2 and anime-whisper (one at a time;
    tools/asr.py now takes the anime model folder), per-clip vote tools/clipvote.py -> work/asr/subs_vote.tsv;
    English draft script/en/voices.tsv (537 rows, fits, 18 marked "unsure"). Speakers per match group found
    (GA Shinji ... GN Shirotsugh - a Royal Space Force guest; see docs/voices.md / voices.tsv).
- Didn't work: the first anime-whisper batch (model folder must be given as --model_dir + name; fixed);
  write-watch in redux needed -debugger (now automatic).
- For the user (adds to the list above): 6. Shirotsugh (Royal Space Force) spelling - English release uses
  "Shirotsugh Lhadatt"; OK?
- **User decisions 2026-12-21:** mahjong terms in plain English (word list in GLOSSARY, voices.tsv converted);
  title in text "Eva and Good Friends"; "Wondergirl" OK; "Shirotsugh Lhadatt" OK; TOP:150 name box fixed to
  Noriko; Japanese in scene art to be translated too. Open list above is now settled.
- Next step: subtitle drawer for match voices (a second text window on the match screen), English menu
  pictures (TMOJI, S_SEL*, SAVE/LOAD), title-screen credit, then a full review build.

## 2026-12-21 (night 2)
- Finished:
  - **Voice subtitles work in matches** (PCSX-Redux, test_subs2 code put into a match save state): "Chow!",
    "Oh my. Ready! Sorry.", and over the call cut-ins "All right! Pong!", "Oh, that's my win. Thank you."
    (captures/msub1 f13383, f14163, f18603, f23403). **And in DuckStation**: the title call is drawn the same
    way (captures/ds_subs3 t125). Loads: SUBS.DAT is loaded once at boot by our hook (breakpoint log).
  - **English pictures** (tools/pics_en.py + tools/pictext.py; in the build via insert.py): main menu (TMOJI,
    TMOJI1), save-slot labels (S_L_MOJI, SAVELOAD "Free"), round banners (T_VS, 8-bit), 2/4 players (SEL2_4),
    after-match boxes (TEN_NEXT), story select (S_KET1-4, S_SEL*), game over (GAMEOVER, G_*), all save / load /
    memory-card screens (22), match call words and Draw / Ready / Not Ready banners (PAI_ALL), call cut-ins
    (EBS*, FBS*). Checked in the game: main menu and story select in English (captures/pics1, test_pics1).
- Learned: the call prompt uses a 40-px column of PAI_ALL (x 264-303) copied to video memory; the left-hand call
  words (カン / チカン / big orange カン) were not in video memory during a match - maybe unused.
- Open (for the user, later): the match round box 東一局 / 21巡 and seat-wind stamps (tile-like kanji, 1 cell
  each: "E1" style would be the only fit); the small vertical 裏ドラ tag (10 px wide). Left Japanese for now.
- Later the same night:
  - More English pictures: settings (KANKYO, KANKYO1, KANKYOSP values), rules (RULE, names shortened to end before
    the game's ON / OFF column - seen in the game, captures/pics2), character voices (SE_BG*, SE_SP cast list),
    free-match atlas (SELECT_C), records (TAISEN), title credit "Translation by shadwolf-labs" (BTITLE),
    copyright screen (CHOSAKU: Japanese half removed, the game's own English moved to the middle), 19 character
    profiles (SYO1-19, text in script/en/profiles.tsv), profile names / list / Play Voice (SYO_NAME, SYO_SEL,
    SYO_BG), 11 location captions, the dimmed flyer backdrop (K_09). test_pics2 = 85 pictures (before these last
    ones); options menu, Rules screen checked in the game.
  - Staff credits transcribed by a helper: script/en/credits.tsv (28 cards; card 01 differs: J shows the Eva
    cast, M/N/S the Gunbuster cast). 24 staff-name readings marked (?) - for the user / a later check.
  - Angled flyers (SJ1_12, SM1_15, SN1_13): automatic placement written; SM1_15 looks right, SN1_13's slogan and
    SJ1_12's title still need work (Japanese left / letters broken).
- Open: T_NAME.B8 decodes scrambled (probably an animated / interlaced format) - not touched; match round box
  東一局 / 巡 and 裏ドラ tag; left-hand call words in PAI_ALL (not loaded in a match); credits pictures not drawn yet.
- Next: fix SN1_13 / SJ1_12; draw the credits (English on a black box) from credits.tsv; build test_pics3 and
  check settings / records / characters / credits in the game (menu navigation: the RIGHT presses in pics2 did
  not move the options cursor - find the right timing); DuckStation check of a picture screen.

## 2026-12-21 (night 2, later)
- **Finished**: staff credits (all 112 pictures: Japanese erased, English on a black box; checked on contact
  sheets, not yet in the game - the ending needs a whole route), flyers (K_09 backdrop, 3 hand-held, 6 ending
  cards), 11 location captions, win-screen hand + player names (YAKU_SP; **seen in the game**, captures/yaku2:
  "Ready, One-Shot / All Triplets / 3 Hidden Triplets", Ritsuko / Jean), versus-screen name stars (T_NAME, width
  480 found; **seen in the game**, captures/vs2: "Round 1 - Jean vs Ritsuko").
- **Seen in the game (Redux) on test discs pics3-5**: main menu, options menu, Settings, Records, Characters list,
  a character profile, Character Voices, versus screen, match draw banners, win screen. DuckStation: title with
  "Translation by shadwolf-labs" (captures/ds_pics3); its menus not reached (key presses don't get through in a
  background run - see NOTES).
- Test discs now: test_pics5 (everything so far), test_story1, test_subs2 (older; can go once a match subtitle
  is seen on the newest disc). test_pics1-4 deleted (superseded and checked).
- **Learned**: credit text is blended into the art (strokes #b0-#e0), so letters are found as lined-up groups of
  near-white pixels and erased relative to the colour just around each word; T_NAME is 480 x 320.
- **For the user**: 24 staff-name readings marked (?) in script/en/credits.tsv (list in the report); the unclear
  extra win-screen cell; open items from before (round box 東一局 / 巡, seat-wind stamps, 裏ドラ tag on the
  match screen, left-hand call words).
- test_pics6 built (214 pictures, ending-flyer change included); boots to the English title and main menu
  (captures/pics6boot); test_pics5 deleted.
- **Next**: play a route to its ending
  to see the credits in the game; DuckStation menu check (needs the window in front or a controller binding).

## 2026-12-21 (night 2, after the user's review-page answers)
- **Review page** captures/review_match/index.html (win-screen short names, match-screen options, mock-ups).
  User: short names OK; 2A / 3A / 4A; staff readings: keep the most likely ones.
- **Done**: round box "E1 / 11 left" (pixel-drawn "left": the font can't fit 16 px), seat-wind stamps E / S
  (all four turns), 裏ドラ tag "Hidden" on its side, the two left-hand カン that are sprites -> "Kong",
  win screen "Two Double Runs" / "Double Limit Hand". **Seen in the game** (test_pics7, captures/match7): "E1 /
  29 left", the E stamp, Pong / Chow prompt.
- **Learned**: VS2.MES makes every drawable piece of YAKU_SP / PAI_ALL a numbered sprite (04 1A), so what can
  appear is known exactly (NOTES.md; tools/mesdec.py). Never drawn: the unclear win-screen cell, 十三不塔, 牌,
  チカン. Script numbers are 6 bits per byte.
- **Credits in the game**: test-only disc test_end2 (Jean's script plays chapter 5 = ending + credits on a new game;
  scratch build_end.py swaps two chapter tests). A first try (test_end1, cutting straight to the credits) hung:
  the script's own procedures at the top of the file are needed.
- Later: seat-wind letters kept upright in all seats (a turned E read as "3"; captures/match8 -> match9).
  Round-box numbers enlarged to match the E, "left" hand-drawn (pics8/9, seen in the game: "E2 / 30 left").
- **Staff credits seen in the game**, whole sequence, for two routes: Jean (test_end3, captures/end3) and Misato
  (test_endm, captures/endm4), all cards English on black boxes. Made with tools/test_end.py (TEST ONLY: plays
  a route's ending chapter from Jean's slot; Misato's chapter tests had to be pointed at Jean's flag).
- Ending flyer small print found in those runs and translated (DECISIONS 34): J_02 / J_02A / J_02B, all four M_05
  cards (date, place, slogan, prize text). Seen in the game on Jean's and Misato's endings.
- test_pics10 = everything; boots to the English title / menu (captures/pics10boot). test_pics6-9 and the
  test-only ending discs deleted. Kept: test_story1, test_subs2 (until a match voice subtitle is seen on a disc
  booted from power-on - match runs start from a save, so they don't re-test the program code).
- (Superseded below: N and S endings since run.) DuckStation menu check still blocked by key input
  (pictures are data only, no new drawing code; the subtitle hook was checked in DuckStation earlier).
- **Proven from power-on on test_pics10** (captures/sub10): story -> first match; voice subtitles in the match ("All
  right! Pong!", "Chow!") and on the win screen ("Mahjong Machine No. 64, pull yourself together!"), win screen
  "Full Hand", round box "E2 / 27 left", upright E stamps. test_story1 and test_subs2 deleted; test_pics10 is the
  only test disc.
- **All four endings' staff credits seen in the game, in English**: Jean (end3), Misato (endm4), Noriko (endn),
  Shinji (ends) - tools/test_end.py nadia|misato|noriko|shinji (Shinji's script has chapters 0-4, ending = 4).
  Test-only ending discs deleted.
- Still open: DuckStation menu check blocked by key input (pictures only, no new drawing code since the last
  DuckStation check).
- **Next**: full review build for the user (REVIEW_LOG.md), then the release steps when the user says it's done.
- 2026-12-21: user played test_pics10 in DuckStation: the menu screen (TITLE.B16) logo is still Japanese. Mock-ups
  in captures/review_title (A: English logo "Eva and Good Friends" + "NEON GENESIS", rays redrawn from a model
  centred at (160,240); B: small English line - cramped). User chose A: done in pics_en.py (TITLE.B16), test_pics11, seen in
  the game (captures/pics11boot). test_pics10 deleted.
- BTITLE logo in English too (user: yes; DECISIONS 36). test_pics12 = everything, seen booting through both
  screens (captures/pics12boot). test_pics11 can go once the user closes it in DuckStation.
- 2026-12-21: opening movie OPEN1.STR subtitled (tools/moviesubs.py, script/en/movies.tsv, DECISIONS 38) and its
  Japanese title card replaced. Seen in Redux (captures/open14). test_pics14 = everything. DuckStation: given to
  the user to watch (the automated DuckStation run would take over their window).

## 2026-12-21 - v1.0 released (user: "go ahead and release as v1.0")
- tools/release.py adapted (title = Redump name "...Nakamatachi (Japan)", Redump sums, insert/build_disc calls).
  Patch 9.5 MB, checked by applying it to the original; patched disc CRC32 A9EB0141, booted in Redux (opening
  subtitles, English title card, title screen).
- Before publishing: the Japanese columns of script/en/credits.tsv and movies.tsv moved to script/ja (not in git);
  credits.tsv got a "person" column instead (pics_en no longer reads Japanese); the movie title card takes its
  heart from BTITLE (work/pics) instead of an extracted movie frame. Rebuild checked identical before the heart
  change. Local paths with the PC user name replaced by relative ones.
- GitHub: https://github.com/shadwolf-labs/evamahjong-psx1-en (main, commit "English translation v1.0"), release
  v1.0 with Shin.Seiki.Evangelion.-.Eva.to.Yukai.na.Nakamatachi.Japan.English.1.0.xdelta (sha256 5d425935...).
- Redump re-check: redump.org answers scripts with its error page (http and https), so the start-of-project check
  against the libretro mirror of the Redump DAT stands (NOTES.md).
- Clean-up (user: "clean up any unneeded files, keep the patched game"): deleted test_pics14, captures/,
  work/movie_open1, work/audio, work/pics_en, work/release. Kept: the original .bin/.cue, "patched game/" (patched
  .bin/.cue, the .xdelta, checksums.txt), and work/disc, work/bind, work/pics, work/asr (needed to rebuild).

## 2026-12-29 - 1.0.1: subtitles on an original PlayStation (released, see the next entry)
- Same fault as a player reported for Macross VF-X 1.0 (black bar, letters missing). Cause and fix: NOTES.md "GPU packet size".
  Changed: tools/voicesubs.py. On the disc: 1 disc sector (86166, SUBS.DAT); everything else is byte-identical to 1.0.
- Checked: the old and new drawing code give the same rectangles for 471 texts, and nothing is dropped.
- Played in Beetle PSX changed to lose overflowing words as a console does (title call and menus: 160 screens (only the title call had a voice subtitle; match reactions not reached)): 1.0 lost 2,300
  words and 2 screens differed; 1.0.1 lost none and every screen is identical to 1.0 in a normal emulator.
- Not checked: a real console; PCSX-Redux and DuckStation with 1.0.1.
- New: patched game 1.0.1/ (disc), patched game 1.0.1/Shin.Seiki.Evangelion.-.Eva.to.Yukai.na.Nakamatachi.Japan.English.1.0.1.xdelta.

## 2026-12-29 (later) - 1.0.1: story select pictures redone (user: good; released 2026-12-29)
- User noticed four stories in the English menu against three in Japanese. S_SEL1A-3A wrongly listed Misato's Story; fixed.
  Smudges behind the text cleaned in all 11 S_SEL/S_KET pictures, and in SYO_BG (Play Voice button).
- Only those 12 pictures changed: 493 sectors differ from the first 1.0.1 disc. Patch rebuilds the disc exactly (MD5 299dd3c48425b990e11750f29e798569).
- Checked in Beetle PSX: locked menu, unlocked menu (test disc with the lock test switched off), confirm screens for Shinji
  and Misato, character profile. Not checked: unlocking by actually finishing the three stories; a real console.
- Files: "patched game 1.0.1 (story menu fixed)/" replaces "patched game 1.0.1/" (deleted). README.md has the new checksums.

## 2026-12-29 - local git history synced with GitHub
- 1.0.1 is published; local main was 2 commits behind and now matches GitHub (75148b2, tags v1.0 and v1.0.1). No files changed.
- Then uploaded the newer CLAUDE.md rules (release patches, Redump) and this note; .gitignore now covers every
  "patched game*" folder and the "Play Eva" .bat files.
