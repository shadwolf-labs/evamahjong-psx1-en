# Voice clips and subtitles (survey 2026-12-21)

1,848 clips (BIND *.VB = one raw SPU-ADPCM clip each, no header; 22,050 Hz, confirmed: Whisper large-v3 on
MA001-003 gives the on-screen script lines word for word). WAV: `python -X utf8 -I tools/vb2wav.py "GA*.VB"`.
Which script plays which group: counted from the 06..06 file-name strings in the .MES files.
Sample transcripts (Whisper large-v3, one model only so far): work/asr/sample1/ (not for git).

| Group | Clips | Played by | What | Text on screen? | Subtitles |
|---|---|---|---|---|---|
| MA / MB / MC / MD | 273 / 168 / 271 / 268 | SINZI / MISATO / TOP / NADIA (+ VS) | story lines | yes, the message box | no |
| SE, ANA_ | 39 / 5 | story scripts | ANA_01-05: hall announcement "The Gainax Mahjong Tournament round 1 (2, 3, semifinal, final) is about to begin..." | no | yes, 5 lines |
| GA-GN | 14 x 22 = 308 | VS2 (matches), CHARASE | per opponent (GA Shinji, GB Rei, GC Asuka, GD Misato, GE Nadia, GF Jean, GG Marie, GH Noriko, GI Jung, GJ Kazumi, GK Coach, GL Ritsuko, GM Gendo, GN Shirotsugh): riichi / pon / kan / chii / tsumo / ron calls, then reactions ("Just my luck...", "I can do it too!", "Um, isn't it my turn yet?") | calls: probably a picture (PAI_ALL); reactions: no | yes (reactions; calls if no picture shows) |
| GR | 157 (169 uses) | VS2 | lines between two players ("Sorry, Ayanami." / "What are you doing, you idiot Shinji!") | no | yes |
| YA-YD | 4 x 41 = 164 | CHARASE | yaku names called out (riichi, pinfu, tanyao, ittsu ...) | probably the yaku picture | check in a match |
| REI* | 9 | CHARASE | Rei's mahjong monologue (Character SE gallery) | no | yes |
| J* (JA-JS) | 96 | SYOKAI | character introductions read aloud | yes, the SYO*.B16 pictures (to be translated) | no |
| TT | 34 | START | title calls: "I'm Shinji Ikari." + "Neon Genesis Evangelion: Eva and Pleasant Friends" x 17 characters | the name: no | yes for the "I'm ..." lines (17); the game title is already on screen |
| V | 22 | every script (16) | short reactions ("Why me...", "Alright, let's go!", Pen Pen's "Wark!") | no | yes |
| M | 12 | ? | music / jingles, no speech (Whisper's "Thanks for watching" is its usual noise hallucination) | - | no |

About **540 short lines** need subtitles outside the story boxes, most of them during mahjong matches (G*, GR,
V). That needs a subtitle drawer that works on the match screen: not built yet; the match screen is not yet
reached in a scripted run (Free Play opponent select).
Per the Whisper rule, the final wording of these lines is to come from several models (large-v2, large-v3,
anime-whisper) one after another, with the consensus taken.
