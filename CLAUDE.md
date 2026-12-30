# Eva to Yukai na Nakama-tachi PSX translation - project guide

English fan translation of the Japanese PlayStation game *Shinseiki Evangelion: Eva to Yukai na Nakama-tachi*
(新世紀エヴァンゲリオン エヴァと愉快な仲間たち, "Eva and Pleasant Friends", Gainax 1998, SLPS-01485): a mahjong game with
a story - Shinji enters a mahjong tournament whose winner gets any wish; the Evangelion cast plus guests from
*Nadia: The Secret of Blue Water* (Nadia, Jean, Marie, King, Electra) and *Gunbuster* (Noriko, Kazumi, Jung,
Coach). Translation only, not a port: it stays a PlayStation game, released as an xdelta patch. Done the same
way as the finished PSX translations in `D:\Claude` (Yamato PSX, Macross Plus PSX, Macross VFX2) and the newest,
`..\Patlabor PSX`. Do NOT modify those projects; copy what we need.
**Same engine as `..\Evangelion 1 PSX`** (Girlfriend of Steel, the AI5 engine). This is the smaller of the two,
so the AI5 tools are built here first and copied there.

## The user
- Not a programmer. Plain English, explain any jargon. Short reports; say clearly what you need from them.
- Decisions: the options, what each means for the game, and a recommendation with reasons.
- When they must do something: one step at a time, wait for them to confirm.
- Never claim something works without proof (screenshots, test runs, memory checks); say what is a guess.
- Ask before anything that can't be undone (deleting, pushing to GitHub, publishing), and before downloading or
  installing new programs. Exception: once a new test disc is confirmed good, the older one it replaces may go.

## Ground rules
- Never modify, move or rename the original .bin/.cue. Every test disc is a new copy (test_*/ folders).
- Only translation-related changes to the game.
- GPU packets we make (display list, DrawOTag): never more than 16 words each, or a real console loses the rest (black
  box without letters, 1.0). Our emulators do not show this fault.
- Must work on a real PlayStation and at different CD speeds: no emulator-only tricks; respect timing and memory.
  Check every new drawing hook in DuckStation as well as PCSX-Redux.
- Names: Evangelion names as in the English releases of the TV series (Shinji Ikari, Asuka Langley Soryu,
  Rei Ayanami, Misato Katsuragi, Ritsuko Akagi, Gendo Ikari, Kozo Fuyutsuki, Ryoji Kaji, Maya Ibuki, Makoto
  Hyuga, Shigeru Aoba, Toji Suzuhara, Kensuke Aida, Hikari Horaki, Kaworu Nagisa, Pen Pen; NERV, SEELE, Angel,
  AT Field, Entry Plug, LCL, Unit-01 ...). Wording: the ADV Films English release (dub and subtitles, 1996-2004) - user's decision
  2026-12-20 (not Netflix). Shared notes: ..\EVANGELION_OVERVIEW.md. One name per thing everywhere, in docs/GLOSSARY.md; ask the user before settling an unclear one.
- Gunbuster names: exactly as in D:\Claude\Gunbuster PS2\docs\GLOSSARY.md (Noriko Takaya, Kazumi Amano, Jung
  Freud, Coach Ohta). Nadia names: the English release of *Nadia: The Secret of Blue Water* (Nadia, Jean, Marie,
  King, Electra, Gargoyle ...).
- Crossover names approved by the user (2026-12-20).
- Mahjong terms: standard English Riichi terms (riichi, ron, tsumo, pon, chii, kan, dora, yaku names in romaji
  with English where common) - the user decides the style; propose it with examples.
- Subtitle all voiced speech that has no on-screen text (movies, voices), not songs; no theme-song title card.
  Don't move subtitles; black box behind ours if they overlap the game's text. Staff credits burned into movies:
  English on a black box. Subtitles inside the TV-safe area.
- "Translation by shadwolf-labs" on the title screen (logo lettering now in English - user, 2026-12-21). Reviews: at most two scenes per viewing,
  a group's pending fixes reviewed together, jumps/states per scene, cutscenes first, feedback in REVIEW_LOG.md.
- Spoken audio (user, 2026-12-20): whenever what is said is in any doubt, run several Whisper models on it, one
  after another, including anime-trained ones (litagin/anime-whisper), and take the consensus. Never run more
  than ONE Whisper model for this project at a time. Other Evangelion (or other) projects may each be running
  one too: before starting a model, count the Whisper jobs already running on the PC (e.g. PowerShell
  `Get-CimInstance Win32_Process | ? CommandLine -match 'whisper'`); if 2 or more are running, wait until one
  ends. Never more than 2 at once on the PC - more slows the whole machine to a crawl.
- Git: NOT used until the translation is finished; then init, commit and push as shadwolf-labs,
  344594856+shadwolf-labs@users.noreply.github.com. Never commit game data or anything extracted.
- C: is nearly full: keep big temporary files off it (or delete our own when done).
- Whole script in script/EvaYukai_script.xlsx (Japanese, English, where used) - not in git (game text).
- Release: xdelta patch against the Redump image (SLPS-01485), public repo
  https://github.com/shadwolf-labs/evamahjong-psx1-en (user, 2026-12-21), README with title-screen screenshots, v1.0 -
  only when the user says the game is done.
- Release README (user, 2026-12-20): never state that the game wasn't played to the end, or that anything
  wasn't reviewed, tested or seen. Say nothing about how much was played or reviewed.

## Every task
- At the end of every task, update docs/progress.md (finished, learned, didn't work, next step) without being asked.
- Working unattended: don't stop to ask. Take the option most consistent with docs/PLAN.md and the user's
  decisions (earlier projects' carry over unless they say otherwise), log it in docs/DECISIONS.md with how to
  reverse it, note anything only the user can decide in docs/progress.md, and move on.

## Folder layout (create it like ..\..\Patlabor PSX)
- `NOTES.md` technical findings (formats, addresses). Read first. `docs/PLAN.md` phases + open decisions;
  `docs/progress.md`; `docs/DECISIONS.md`; `docs/GLOSSARY.md`; `docs/translation_brief.md`; `REVIEW_LOG.md`.
- `tools/` our tools (Python 3 + Lua), copied from earlier projects and adapted. `tools/paths.py`: emulators etc.
  (shared from D:\Claude\Space Griffon\tools\ext) and the disc. `tools/redux.py` + `tools/redux/` scripted
  PCSX-Redux runs; `tools/ds_run.ps1` DuckStation runs. `tools/survey/` = the quick scripts used for the first
  survey (2026-12-20), kept so nothing has to be re-analysed (see NOTES.md).
- Not in git: `work/disc` (all disc files), `work/audio`, `captures/`, test discs.
- Run Python as `python -X utf8 -I tools/X.py`; tools that use Pillow run without -I. Redux needs `--bios us`.

## Release patches: keep the game's own data out (rule from the user, 2026-12-24)
**Why:** the old `tools/vcdiff.py` / `tools/release.py` only recognised unchanged data at the same offset or in whole
2048-byte sectors. When a file inside a packed archive changes size, everything after it shifts by a few bytes, nothing
lines up any more, and the patch carries the rest of the archive. Battle Orchestra's patch was 212 MB for 4.6 MB of
real changes. That hands out the game's original data, so it must not be released.

- **Make every release patch with `tools/smallpatch.py`** (Python 3 + numpy; its header explains it), not with the old
  matching in vcdiff.py / release.py. If release.py is used for the README and checksums, make it call smallpatch.py.
  `python -X utf8 tools/smallpatch.py make ORIGINAL TRANSLATED PATCH`
- **It needs the xdelta3 program to make the smallest patch** (on the PATH, or `xdelta3.exe` next to smallpatch.py). Without
  it the built-in search is used: also correct, but on some discs far bigger (Yamato PS2 game 1: one file 53 MB instead
  of 4 MB). Version 3.0.11 (github.com/jmacd/xdelta-gpl) was put in tools/ on 2026-12-24 with the user's OK. Never commit
  xdelta3.exe to the repo (it is listed in .git/info/exclude).
- It rebuilds the disc from the patch, compares it, and lists which disc files the new bytes are in. **Read that list.**
  Release only if it says YES, there is no WARNING, and the size makes sense for what was translated.
- **Never re-encode a movie** or put movie data in a patch. English over a movie is drawn by the game while the original
  movie plays; the movie files stay byte-identical. If that isn't possible, stop and ask the user.
- If a patch is much bigger than the text and pictures that changed, find out why before releasing. (Repacking an
  archive: keep every unchanged file's packed bytes exactly as they were.)
- Also apply the finished patch once with Delta Patcher to a copy of the original image and compare the checksum.
- If this game's patch is in `Downloads\claude\Small patches\plan.json`: the file on GitHub was replaced on 2026-12-24 with
  a small one of the same name and version (the translated disc and its checksums did not change). The bigger patch
  in this game's own release folder is out of date: don't upload it.
- READMEs on GitHub were edited directly on 2026-12-24 (an "Also known as" line): `git pull` before the next push.

## Redump (user's rule)
- **http://redump.org only** - https is refused. Check disc images against it over http (as
  Downloads\claude\Lodoss PCE\tools\verify_redump.py does); if redump.org is down, libretro's copy of
  the Redump database.
