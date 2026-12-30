# Neon Genesis Evangelion: Eva and Good Friends (PlayStation) — English Translation

An English fan translation of *Shinseiki Evangelion: Eva to Yukai na Nakama-tachi* (新世紀エヴァンゲリオン
エヴァと愉快な仲間たち, Gainax 1998, SLPS-01485) for the Sony PlayStation, by **shadwolf-labs**.

**Also known as:** Eva to Yukai na Nakama-tachi, Evangelion mahjong. **Platform:** PlayStation (PS1 / PSX).

Shinji enters a mahjong tournament whose winner gets any wish granted, against the Evangelion cast and guests
from *Nadia: The Secret of Blue Water* and *Gunbuster*.

**Current version: 1.0.1** (29 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![The main menu](screenshots/menu.png)

![The opening movie with English subtitles](screenshots/opening.png)
![A story scene](screenshots/story.png)

![A match, with the round box and seat winds in English](screenshots/match.png)
![The win screen, with a voice line subtitled](screenshots/win.png)

![The staff credits](screenshots/credits.png)

## Translated

- All story dialogue, in all four stories (Jean, Misato, Noriko and Shinji), with the speakers' names
- English subtitles for every voice the original game shows no text for: the reactions and calls in the
  matches, the title calls and the tournament announcements
- The opening movie: Rei's monologue as English subtitles, and the title card at its end
- Both title screens and the main menu (with a credit line), with the logo redrawn in English
- The menus, options, rule settings, records, character voices screen and the memory-card screens
- The character profiles
- The match screens: the tile calls, the round box, the seat winds, the scoring-pattern names on the win
  screen, the results and the game-over screens
- The story select screens, location captions and the Japanese written in the scene art (the tournament flyer)
- The staff credits at the end of every story, in English on a black box over the Japanese

Mahjong terms are in plain English ("Pong!", "Chow!", "Kong!", "Ready!", "Win!", "Self-draw!", bonus tiles,
Thirteen Orphans, Limit Hand ...). Evangelion names follow the ADV Films English release, Gunbuster names the
English release of *Gunbuster* (Noriko Takaya, Kazumi Amano, Jung Freud, Coach Ohta), and Nadia names the
English release of *Nadia: The Secret of Blue Water*.

## Patching

The game is one data track. Apply the patch to the `.bin`, keep the `.cue` as it is.

| Your copy (Redump) | Patch |
|---|---|
| `Shin Seiki Evangelion - Eva to Yukai na Nakamatachi (Japan).bin` (SLPS-01485) | `Shin.Seiki.Evangelion.-.Eva.to.Yukai.na.Nakamatachi.Japan.English.1.0.1.xdelta` |

Apply the patch with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher.
Keep the patched file's name as `Shin Seiki Evangelion - Eva to Yukai na Nakamatachi (Japan).bin` (or edit the
`.cue` to match). The patch refuses a file that is not the right dump.

Checksums before patching (Redump):

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| `.bin` | 241,352,832 | 17BD4DFD | 2359f0d26eff8a503d17efb682ef0b17 | b124519dd547cc2007d5b788b12d83eb3566fd4a |

After patching:

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| `.bin` (English 1.0.1) | 241,352,832 | C295A269 | 299dd3c48425b990e11750f29e798569 | 25328d4cc1691dbd48426a6a1a5cfeb020e0f04c |

The patched game is meant to run on a real PlayStation; it was tested in PCSX-Redux and DuckStation.

## Notes

- A few staff names in the ending credits have no reading given anywhere in the game; those use the most
  likely reading.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, numpy).
No game data is included in this repository. Put the Redump `.bin`/`.cue` in the project folder, then:

1. `python -X utf8 -I tools/disc.py extract "<the .bin>" work/disc` copies the disc's files out,
2. `python -X utf8 -I tools/bind.py unpack` unpacks the game's archive (BIND.DAT) to `work/bind/`,
3. `python -X utf8 tools/pics.py render` turns its pictures into PNG files in `work/pics/`,
4. `python -X utf8 tools/insert.py NAME` writes a test disc to `test_NAME/`, and
   `python -X utf8 tools/release.py VERSION` makes the patch.

[`NOTES.md`](NOTES.md) describes the game's formats (the AI5 engine's scripts, archive and pictures) and the
techniques used; the English text is in [`script/en`](script/en).

## Version history

- **1.0.1** (2026-12-29): fixes voice subtitles that could show only a black
  box with missing text on an original PlayStation. Apply this patch to the original Japanese disc, not to a disc
  already patched with 1.0.
- 1.0.1 also cleans up the story select menu (Misato's Story is no longer listed before it is unlocked; no smudges behind
  the text) and the Play Voice button in the character profiles.
- **1.0** (2026-12-21): first release.

## Credits

Translation, tools and testing by shadwolf-labs. Fonts: Cabin (SIL Open Font Licence) and the X11 misc-fixed
6x12 font (public domain), see [`tools/fonts`](tools/fonts).

*Neon Genesis Evangelion* © GAINAX / Project Eva. · TV Tokyo; *Nadia: The Secret of Blue Water* © NHK · Sogo
Vision · Toho; *Gunbuster* © GAINAX / Bandai Visual · Victor. This is an unofficial fan translation; it contains
no game data.
