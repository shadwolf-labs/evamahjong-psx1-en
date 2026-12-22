# Translation brief (story script) - for helpers and for reference

Game: *Shinseiki Evangelion: Eva to Yukai na Nakama-tachi* ("Eva and Pleasant Friends", PS1, Gainax 1998). A
light-hearted mahjong game: a flyer announces the Gainax Mahjong Tournament ("the winner gets any one wish"), and
characters from Evangelion, *Nadia: The Secret of Blue Water* and *Gunbuster* (Aim for the Top!) enter it.
Four story routes, each a comedy with a heartfelt end: SINZI = Shinji (wants to win to make his father
acknowledge him), MISATO = Misato (enters with Kaji's encouragement, rivalry with Jung), NADIA = Jean (Nadia
acts strangely; Marie, King, Electra), TOP = Noriko (Gunbuster cast; wants to see Smith again). Matches happen
between scenes (not in the text). Every story line is voiced; the box is what they say.
Work folder: this project folder. Only write your own `script\en\FILE.tsv`.
No emulators, no disc builds, don't touch other files.

## Input
`script\ja\FILE.tsv` (FILE = SINZI, MISATO, NADIA, TOP), in story order. Columns:
`id<TAB>kind<TAB>speaker<TAB>voice<TAB>ja`.
- `kind` = `name` (the name box above the message: translate the name only) or `line` (the message box).
- `％` = a line break in the Japanese box (3 lines of 14 characters a box). Ignore it for meaning.
- `speaker` = the last name box shown (for lines). Some boxes have no name box (monologue, e.g. NADIA:0 has the
  name inside the text, and indented end monologues start with full-width spaces): translate naturally, no
  indentation.
- Combined name boxes (e.g. two speakers at once): "Shinji & Asuka", "Everyone".

## Output
`script\en\FILE.tsv`, UTF-8, first line `id<TAB>en`, then one row per id that has text: `id<TAB>English`.
- `\n` = new line, `\p` = new page of the same box (the player presses a button). A page holds **3 lines of at
  most 28 letters** (spaces and punctuation count). Break lines yourself at word boundaries.
- Aim for no more pages than needed: one page if it fits; two pages for a long line is fine; three only if
  unavoidable. Don't pad; don't cut meaning.
- Plain ASCII only: A-Z a-z 0-9 space . , ! ? ' " - : ; ( ) & / ~ * + % #. Write "..." for …… and ・・・,
  "--" for ――, plain quotes for 「」『』. Extra symbols available: … ♪ ♥ (use ♪ / ♥ where the Japanese has them).
  No accents, no curly quotes, no Japanese characters.
- Run `python -X utf8 -I tools\fit.py script\en\FILE.tsv` until it reports 0 problems.

## Names and terms (docs/GLOSSARY.md is the master list)
- Evangelion, ADV Films English wording: Shinji Ikari, Asuka Langley Soryu, Rei Ayanami, Misato Katsuragi,
  Ritsuko Akagi, Gendo Ikari, Ryoji Kaji, Toji Suzuhara, Pen Pen, NERV, Eva. Shinji calls Gendo 父さん =
  "Father". Asuka: バカシンジ = "Shinji, you idiot" / "Stupid Shinji"; ファースト = "Wondergirl" (ADV).
- Nadia: Nadia, Jean, Marie, King (Marie's lion cub), Electra, Sanson, Hanson, Gargoyle, Nautilus, Blue Water.
- Gunbuster: Noriko Takaya, Kazumi Amano (Noriko calls her お姉さま = "Onee-sama"), Jung Freud, Coach Ohta
  ("Coach"), Smith, Gunbuster, Okinawa Girls' Space High School, Top Squadron, Space Monsters.
- The tournament: ガイナックス麻雀大会 = the Gainax Mahjong Tournament; 第一回戦 = Round 1 / the first round;
  準決勝 = semifinal; 決勝 = final.
- Mahjong words in **plain English** (user 2026-12-21), list in docs/GLOSSARY.md: "Ready!" (riichi), "Win!"
  (ron), "Self-draw!" (tsumo), "Pong!" / "Chow!" / "Kong!", ready / not ready (tenpai / noten), Limit Hand
  (yakuman), Big Hand (haneman), hand names like All Simples, Seven Pairs. No romaji. Game title in text:
  "Eva and Good Friends". Royal Space Force guest: Shirotsugh (Lhadatt).
- Forms of address: drop -san/-kun/-chan as ADV did (Misato's "Shinji-kun" = "Shinji"), except Onee-sama.
  Misato's "加持君" = "Kaji". Titles: "Coach", "Captain", "Doctor Akagi" where formal.

## Voice
Natural, lively 1990s anime-dub English, concise to fit. Keep each character's voice: Shinji timid, apologetic;
Asuka loud, proud, bossy; Rei flat, short, odd; Misato breezy, teasing, beer-loving; Ritsuko dry and cool; Kaji
smooth and flirty; Gendo terse and cold; Toji brash, casual (Kansai dialect: casual English, no fake accent);
Nadia moody, sharp-tongued, vegetarian; Jean eager inventor, polite, a bit naive; Marie a bratty little kid;
Electra calm, mature; Noriko excitable, hard-working ("hard work and guts!"); Kazumi graceful; Jung brash,
competitive; Coach stern and terse. Comedy stays funny: adapt jokes and puns, don't explain them.

## When done
Report: lines translated, and any lines you were unsure of (id, Japanese, your choice) - short.
