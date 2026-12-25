# Inazuma Eleven 1-2-3 (3DS) at 60 fps

Title ID `00040000000BB800`, product `CTR-P-AETJ`, internal name `BOLT123` (Level-5, 2012; the player's
copy is the Japanese game with a Spanish fan translation). One cartridge holds IE1, IE2 (both
versions) and IE3 (three versions), picked from a hexagon menu on the bottom screen.

Emulator: Azahar on the Retroid Pocket Duo, **New 3DS mode**. ROM: `roms/Inazuma Eleven 1-2-3.3ds`
(temporary copy, 2.2 GB). `code.bin` (extracted with `games3ds/tools/ctr.py code`) loads at
0x00100000: text 0x100000 (0x158FB0), rodata 0x259000, data 0x299000, bss 0x2B39A8-0x42F59C (the rest of that last page, 0x42F5A0-0x430000, is mapped and unused: flags and bench buffers go there; used: FLAG block 0x42F5A0+, MARM/INT_MAX/MSTEP 0x42F600-0x42F60B, BAN_AT 0x42F620-0x42F7A7, MATCHON 0x42F7AC (matches in 16:9 only), MENUON 0x42FA08 and WORLD 0x42FA0C (16:9 only), STEP_AT 0x42F7B0, BAN_SHOWN 0x42F7C0-0x42F93F, HGATE (once SAVE) 0x42FA10, INTERP120 INT 0x42FC00-0x42FF67, DIV/FINE/D2 0x42FF80-0x42FFBF, TOUCHED 0x42FFC8).
Ghidra export in `out/ie123/ghidra/` (`-processor ARM:LE:32:v6 -loader-baseAddr 0x00100000`, ~5 min,
only 4379 functions found and `refs.tsv` empty: disassemble with capstone when needed).

User data on the Retroid:
- Save: `/sdcard/Azahar/sdmc/Nintendo 3DS/0.../0.../title/00040000/000bb800/data/00000001/`
  (`ina1_save.dat` = IE1, Ep. 10, 13 h; `ina2B_save.dat` = IE2 early; `Menu.sav`).
  Backup taken 2026-12-11 before any work: a local backup.
- Azahar states: `/sdcard/Azahar/states/00040000000BB800.NN.cst`. **They load on the bench as is**
  (same format and Azahar version 2127.1) when the bench runs in New 3DS mode. Copies in
  `out/ie123/cst/`: 01 = VS screen Raimon-Zeus, 08/09/10 = FF final vs Zeus (2nd half/extra time).
- No cheats file and no mod for this title yet.
- Spanish translation (github.com/luishidalgoa/inazuma-eleven-123-spanish), **selective by the
  player's choice: Spanish text and subtitled in-game cutscenes, Japanese voices and Japanese
  openings**. The .3ds on the Retroid has an older one baked in (v3.0/v3.1 CROs; its archive.fa = that
  version with the `op00*` openings Japanese). Since 2026-12-15 **v3.2 is layered on top as a mod**:
  `notes/translation.py <japanese.3ds> <pack-1.0>` applies only archive.fa, the 4 CROs and
  `import/sItxInazuma1.itx` (no `sound/` files = no dub) and puts the Japanese `movie/op00*.moflex` and
  `movie/txt/op00*.dat` back inside archive.fa, plus the Japanese `movie/logo_l5.moflex` (v3.2's adds
  a translation notice + credits screen after the logo, ~10 s; the player asked to drop them) (Level-5 "B123" container, parser in that script);
  output `out/ie123/translation/romfs/`, pushed once with `--push` into `load/mods/<tid>/romfs/`.
  `build_mod.py` takes ina_main1/2.cro from that layer when it exists (all patched words matched v3.2
  unchanged), `--push` no longer deletes the whole mod folder (only `exefs/` and our files), and
  `install()` links the layer for bench boots. Needs the untranslated Japanese decrypted dump
  (player's, kept outside the repo) and `xdelta3` (brew). Pre-v3.2 mod kept in `out/ie123/mod_pre_v32/`.
  Pushed 2026-12-15 (bench cold boot: all mod words, 60/60 swaps, Spanish text); player check pending.
  **Boot opening (2026-12-15)**: the first opening is `movie/OP.moflex` (plays by itself after the
  Level-5 logo, ~VBlank 900 of a cold boot; identical in v3.2 and the Japanese dump). Its song credits are not
  in the video: they are the bottom-screen picture `menu/data_replace/title_movie_bg/ie99_title_movie_bg_b01.lzs`,
  which v3.2 (and v3.1 on the Retroid's ROM, byte-identical) redraws in Spanish ("Tema del opening, «¡Qué
  bien!»"). Japanese vs Spanish picture compared (`out/ie123/abshot/op_title_bg_before_after.png`, VBlank 1000):
  **the player chose to keep it Spanish**, so it is not in KEEP_JP (the video is the same file either way).
  `translation.py <jp.3ds> --keep-jp` re-applies the KEEP_JP files to the existing layer in place (no pack
  needed, the font fix untouched, idempotent). Other v3.2 changes left translated on purpose: the
  credits roll `menu/data_replace/staff_credit/*`, `menu/title.arc`, in-game cutscene `.dat` subtitles.

## Current status
- **Where the 16:9 stands (2026-12-25)**: done on the bench in the three games, overworld and matches, IE3 included (see "Inazuma Eleven 3 in
  16:9"). Half done: "Matches of IE3, half done". Nobody has seen IE3's on the Retroid. Good package: `ie123-16x9-ie3-c-20261225` (the speaker's
  portrait fixed; `-ie3-` and `-ie3-b-` have that fault). **Next step**: the player installs emulator and mods together and looks;
  then what "Not checked" of that section lists. `ie123-120` is merged up to 1b92d39. IE1/IE2 CROs did not change with IE3's work; the code.ips
  of the two WIDE builds did (pause panel), and so did `ina_main3ogre.cro` of the plain 120 build (one address, see that section).
  Files as built today (md5), emulator `wide-field` 81734a133:

  | File | md5 |
  |---|---|
  | `azahar-rf120-81734a133-ie3-16x9.apk` | f25369b7ce015cefbd7758ff2b7178ab |
  | `ie123-120fps-16x9-partidos/exefs/code.ips` | 33e5a6cb41989fea6743dfd0ead912b1 |
  | `ie123-120fps-16x9-partidos/widescreen.txt` | 4a5d50d17cee9d2e7769ce35af0e1e1f |
  | `ie123-120fps-16x9-partidos/romfs/cro/ina_main1.cro` | 74b5b630d03717bc374ca5c40b310264 |
  | `ie123-120fps-16x9-partidos/romfs/cro/ina_main2.cro` | 84db508a8f1d468554cc2726fd6cba84 |
  | `ie123-120fps-16x9-partidos/romfs/cro/ina_main3ogre.cro` | 9a935e4b0e947764e4b313bb68d5b6c1 |
  | `ie123-120fps-16x9/exefs/code.ips` | cb98886ef10acd0612afa26938368042 |
  | `ie123-120fps-16x9/widescreen.txt` | 6f80436766a80f163a21237f39f0b800 |
  | `ie123-120fps-16x9/romfs/cro/ina_main1.cro` | 162ee266ee5dcaf13bb8cc0e86dac842 |
  | `ie123-120fps-16x9/romfs/cro/ina_main2.cro` | 09528a2cde69498d28d925a638363097 |
  | `ie123-120fps-16x9/romfs/cro/ina_main3ogre.cro` | f43537c197aafa32a68241f4327dfd0e |

- **Street matches in 16:9 (2026-12-25): lightning, "DUELO" band and IE2's panel fill their displays; the scene after a conceded goal was
  measured and is not faster than the original.** Bench only; needs emulator `dc83ee771`. See "Effects and panel of a street match in 16:9".
### Start here (hand-over, 2026-12-25)
**Done, on the bench only**: the three games at 120 with the original's logic (field, scenes, menus, matches, duels, special moves), and at 60 except IE3's matches (30,
accepted). The last round compared IE3 with the original: passes, our shots, the goalkeeper, the stylus picture before a match of 11, encounters and their rate, shops, equipment, lists.
**Half done**: nothing in the code. **Not on the Retroid**: every fix from the seventh round (2026-12-23) on. The player has not approved installing these builds.
**Next step**
1. Ask the player, then install the plain 120 build on the Retroid under the switch `external/ie123-120fps` (never `build_mod.py --push`).
2. The 16:9 builds have been rebuilt with everything above (emulator `wide-field` 81734a133) and boot in the three games, IE3 in 16:9 too. Install
   them together with their emulator, when the player says so.
3. Open question for the player: whether the default 60 build's IE1 and IE2 matches should use the original logic too, as the 120 build does.
4. What nobody has checked: the list at the end of "Matches of IE3, second round".

**Build the mods** (from the repo root; result in `out/ie123/<IE_MOD_OUT>/00040000000BB800`)
```bash
IE_HZ120=1 IE_INTERP120=1 IE_MOD_OUT=mod120 .venv/bin/python games3ds/ie123/notes/build_mod.py
IE_MOD_OUT=mod .venv/bin/python games3ds/ie123/notes/build_mod.py
```
They need `roms/Inazuma Eleven 1-2-3.3ds` (decrypted), `out/ie123/code.bin` (`games3ds/tools/ctr.py code <rom> out/ie123/code.bin`) and, for the player's Spanish text,
`out/ie123/translation/romfs` (`translation.py`; without it the Japanese files are the base and the result differs). md5 of today's files, to check a rebuild:
| File | 120 | 60 |
|---|---|---|
| `code.ips` | 7acffe7b57961e3a80b21954594517e8 | 63b79d6b6fae753952a446cf6d12a15e |
| `ina_main1.cro` | cbda58347f98f67b4c69e33f59a61e98 | bcceed61f87b32d7dbbbe7fe91205092 |
| `ina_main2.cro` | f5953b3385b318b73ce4672573c200aa | 5ed2cc566fb2d8db89e95d1b6afff664 |
| `ina_main3ogre.cro` | 39772c6546606604d5acb27df3196980 (6edfba5a... before the class of `INTRO_2` was put right) | 81f106c3a8915dd95d75ccb1e659e1a6 |

**Rebuild the bench.** `out/` is not in git: everything below has to be made again on another computer.
1. `.venv` and the two cores in `out/azahar/`: `docs/3DS.md`; matches need the rf core ("120 Hz bench", patch described there, ~25 min to build).
2. A save folder `out/ie123/save_ie2_1212` (an Azahar user folder with the player's IE1 and IE2 saves; saves are never in git). IE3 starts a new game and needs none of its own.
3. The environment, from `games3ds/ie123/notes`:
```bash
export IE_HZ120=1 IE_INTERP120=1 EMU3DS_CORE=rf BENCH_CPU=100 PYTHONUNBUFFERED=1 P=../../../.venv/bin/python S=$PWD/../../../out/ie123/bench6
mkdir -p $S ../../../out/ie123/hz120
```
   `EMU3DS_VBLANK_MULT=1` = the original (`--orig` in run3.py), `2` = the 120 build; 60 build = `env -u IE_HZ120 -u IE_INTERP120`. The patch is written into memory when a state is loaded, so
   one state serves all builds. `IE_SAVEDIR=<folder under out/ie123>`: one copy per process running at the same time.
4. The states, all of the game without the mod (words "original" in what boot3.py prints):
```bash
export EMU3DS_VBLANK_MULT=1
$P boot3.py ogre --orig --field --save $S/f3_ogre.st                  # also spark, bomb: a new game up to the first field, 5-7 minutes
export IE_SAVEDIR=modtest/b3_ogre_orig                                # save folder that boot3.py made
$P team3.py $S/f3_ogre.st $S/t4.st 2,3,10,15 60                       # four starters
$P startmatch3.py $S/t4.st 0x66 $S/t4m.st "-*900"                     # 4 against 4, before the kick-off
$P team3.py $S/f3_ogre.st $S/t11.st 2,3,4,5,6,7,8,9,10,11,12,13,14,15 60    # 15 players
$P startmatch3.py $S/t11.st 6 $S/m11.st "-*1500"                      # stylus picture of a match of 11
$P run3.py $S/m11.st 1500 "-*20,touch:160:120*8,-*1472" --orig --save $S/m11b.st
$P run3.py $S/m11b.st 900 "-*20,touch:160:120*8,-*300,touch:160:120*8,-*564" --orig --save $S/m11c.st                            # formation
$P run3.py $S/m11c.st 1400 "-*20,touch:290:228*8,-*400,touch:290:228*8,-*400,touch:160:225*8,-*556" --orig --save $S/m11d.st    # before the kick-off
$P screen3.py $S/t11.st 66 2 $S/shop.st                               # shop number 2; 5d -1 = equipment
```
   Run from zero on 2026-12-25 up to `t4m.st` and the equipment screen: 20474 words "original" (6 more are the same in both), match opened. The other lines are
   the ones that made today's states, not run again. A sheet of the boot is left in `out/ie123/modtest/b3_<version>.png`: look there first if a script lands elsewhere.
5. Compare: `tour.py` (menus), `run3.py` with `--watch` and `--at` (matches), `encount3.py` (encounters), `regress.py` (old words against new), `boot3.py` and `modboot.py` (cold boot of a
   built mod). Kick-off of the 4 against 4: `-*20,touch:160:225*8,-*172,touch:160:225*8`, then a pass: `-*107,touch:71:26*6`. A 3D scene at 120 takes minutes on the bench: run it in the background.

### By topic
- **Inazuma Eleven 3 (2026-12-24): field, story scenes, dialogs and the pause menu at 60 and at 120; matches, duels and special moves at 120
  with the original logic. Bench only, not on the Retroid.** One file (`ina_main3ogre.cro`) serves its three versions. **Limit accepted
  for now: in the 60 build matches stay at the original 30.** See "Inazuma Eleven 3" and "Matches of IE3".
- **Two small faults fixed (2026-12-25), not on the Retroid**: at 120 the encounter dice came every 61 refreshes instead of 62 (three games);
  in IE3 a held button repeated every 7 instead of 8 (60 and 120). Passes, shots, goalkeeper, 11 a side, shops, equipment and a special move
  in Bomber compared with the original. See "Matches of IE3, second round".
- **Fault of the 120 build in the three games, fixed (2026-12-24), not on the Retroid**: the prompt and the buttons of a duel pulsed four times too
  slowly (112 refreshes instead of 28). See "Matches of IE3", "Pulses of a duel".
- **Faults of the first two games found on the way (2026-12-24), not on the Retroid**: a character's hop in a scene ended at once at 120
  (IE1, IE2, one byte each); in IE2's menus the glow of the chosen row and the repeat of a held touch ran too fast, at 60 too. So
  `ina_main2.cro` changes in **both** builds and `ina_main1.cro` in the 120 one. See "Inazuma Eleven 3", "Changes in IE1 and IE2".
- **Two bugs of the 120 mod in matches, fixed (2026-12-23), not on the Retroid yet**: the touch prompt before a match did nothing and the
  special moves menu of a duel was scattered. Not the 16:9: the plain 120 mod has both. See "120 Hz, seventh round" and "eighth round".
- **Overworld in 16:9 on the top display, map on the bottom one in 4:3 (2026-12-23): full version, installed on the Retroid**
  (`IE_HZ120=1 IE_INTERP120=1 IE_WIDE=1`, mod `mod120w`; needs Azahar branch `wide-field`, 27fae50e0). Seen there: IE1 clubhouse
  area, a dialog and the pause menu, 120 FPS on the counter. Player check pending. See "Overworld in 16:9: full version".
- **Matches in 16:9 (2026-12-24): a third switch**, `external/ie123-120fps-16x9-partidos` (`IE_WIDE=1 IE_WIDEMATCH=1`), needs the
  emulator of branch `wide-field` with `match_flag`. On the Retroid with 16880c705. Two faults the player saw there are fixed in the
  emulator only, `f40d8b0f7` (mod files unchanged, not on the Retroid yet): the panel fills the 4:3 display and the duel's values keep
  their shape. See "Matches in 16:9: panel and duel values".
- **Overworld in 16:9, two faults the player saw on the Retroid, fixed (2026-12-24), not on the Retroid yet**: characters near the ends
  appeared late, and the bag and the X menu stayed at their 4:3 place. Both 16:9 mods changed (two CROs and `widescreen.txt`) and the
  emulator too (`wide-field` c29a32469): **install both together**. The plain `mod120` is byte for byte the same. See "Overworld in 16:9:
  characters at the ends, bag and pause menu".
- **Blinking marks 4 times too fast at 120, and still pictures stretched in 16:9, fixed (2026-12-24), not on the Retroid yet**: all three
  120 mods changed, the plain one too, and the emulator (`wide-field` 86b71c3d8). See "Sheets that a screen steps itself" and "Still
  pictures in 16:9".
- **Mods on the Retroid are now switches** (game > Mods, External mods): `external/ie123-120fps` and `external/ie123-120fps-16x9`
  (on), one at a time; both off = the original game. The translation is the base folder. **Do not use `build_mod.py --push`** with
  this layout: it writes code.ips and CROs in the base folder, under the switches.
- **120 Hz, opt-in build (2026-12-22/23)** (`IE_HZ120=1 IE_INTERP120=1`, mod `mod120`). The player played the fifth-round build: matches
  much better; left were a line that throbs in the first pass, the way into a duel at 30, menus at 60, drops around fades. **Fixed in the
  sixth round (2026-12-23)** except the drops, which are the game's own loading; see "120 Hz, sixth round". On the Retroid
  since 2026-12-23 (checksums match). **The touch before a story match did not answer: fixed in the seventh round, that build is not on the Retroid yet.** The default 60 fps build has the same words as before.
- **Where it stands (2026-12-16)**: IE1 and IE2 at a real 60 fps at the original speed (field, story scenes,
  matches, duels, special moves, menus, title screens, game selector), with the Spanish v3.2 translation layered
  as a mod; pre-match/pre-duel dialogs still at 30; IE3 not started. Session log below, newest last.
  Session 2 (2026-12-11): patch v0 = IE1 field at 60 fps at the
  original speed (walking, followers, idle, dialogs, random encounters), gated: matches, menus,
  IE2 and IE3 stay at the original 30. Built as an Azahar mod (`notes/build_mod.py`), verified on
  the bench by booting with the mod (`notes/modboot.py`: all words load, 59/60 new images in the
  field). **Pushed to the Retroid and confirmed by the player (2026-12-11)**: open field, dialogs,
  entering buildings, talking to people all perfect at 60; matches and menus at 30 (expected, gated).
  Menus are a candidate next step after the matches (same `patch60.py` and cave space, so not in
  parallel with the match work). Details under "second session".
  Session 3 (2026-12-11, matches, part 1): **cave space solved** (`patch60.POOL` 0x231154-0x235B1C, corrected to 0x23116C in session 4,
  18.9 KB of proven-dead code.bin; `layout()` spills caves there when the text padding is full) and
  the match engine mapped (ball, players, timers, clock, touch input). No match patch yet; the built
  mod is byte-identical to v0. Details under "third session".
  Session 4 (2026-12-11, matches, part 2): **IE1 live match play at 60 on the bench** (mod v1).
  Not a DS-style rescale: the match logic still runs once per 2 VBlanks exactly as the original (AI,
  RNG, clock, duels, touch: original vs patched logic state identical frame by frame,
  `notes/matchab.py`), and the passes in between only render, with ball, players and camera shown
  at the midpoint of the last two logic updates (the renderer draws from the newest replay-ring
  entry). Bench: 60/60 new images per second in live play; duels, special moves, kick-offs stay 30.
  Mod rebuilt (`IE_MATCH60=0` rebuilds v0 byte for byte). Not yet tried on the Retroid. Details under
  "fourth session".
  IE2 field (2026-12-11, side session): **IE1 field fix ported to IE2** (`notes/ie2_field.py`, both
  IE2 versions share `ina_main2.cro`). Bench (`states/ie2field.st`): 60/60 new images per second
  walking, walk 304 vs 308 per VBlank (-1.3 %, same as IE1). Encounter timers subtract the engine
  delta like IE1 (code read, not measured: no encounters at Raimon's entrance); dialog text not
  measured (no NPC in reach). In the mod (`build_mod.py` writes `romfs/cro/ina_main2.cro` too).
  Pushed to the Retroid as `out/ie123/mod_v0_ie2/` = the confirmed v0 mod + patched ina_main2.cro
  (FIELD hook to v0's cave 0x258FCC; no match/cutscene work), so the player can test IE2. Cold boot of
  that mod reached the IE1 field fine; the IE2 field was not reached in the cold boot (menu picked IE1),
  only on the bench. User check pending. Details under "IE2 field".
  Session 5 (2026-12-11, special-move cutscenes): **IE1 special-move 3D cutscenes at real 60 Hz logic**
  on top of the field-only build (`IE_MATCH60=0`, the one on the Retroid). No interpolation: the
  Event3D screen's managers step by the engine delta; the patch only opens the gate while the
  special move's animation plays, and keeps the match clock at 1 tick per 2 VBlanks. Loading stays
  at 30 (it advances per main-loop pass). Bench: 60/60 images, picture matching the original within
  2 VBlanks, clock identical during the 60 part; total length 5-10 VBlanks shorter (of ~380-430)
  because of exit drift in the event scripts. Live play, field unchanged. Mod built, cold boot passes.
  The MATCH60 midpoint mode is dropped (black screen at cold boot, POOL). Details under "fifth session".
  Session 6 (2026-12-11, live play at real 60 Hz, in progress): **cave space inside ina_main1** by packing
  functions in place (`notes/compact.py`, no POOL); **LIVE60**: the match logic runs every VBlank in live
  play with the clock, per-player timers and movement (players, ball) rescaled; bench: clock identical,
  ball path identical for ~85 VBlanks, players' distance per second within 1 % over 4 s. RNG rolls and a
  few counters still per update (2x). Cold boot reaches a random-encounter match. **LIVE60 tested on
  device 2026-12-12 (build 00:51): boots and plays well**. Fallback build
  without LIVE60: `out/ie123/mod_safe`.
  Details under "sixth session".
  Session 7 (2026-12-12): **IE1 duels at real 60 Hz** (DUEL, R_B4DD38) and **AI decision rate fixed** (THINK,
  replaces the 6b R_AABFE4 gate and the [mgr+0xB54] 10 -> 20 word). Bench: duel intro 13 vs 14 VBlanks, prompt
  at 60/60, special-move path (prompt -> state 5 -> Event3D) within 2 VBlanks; AI thinks identical to the
  original for the first 240 VBlanks. Cold boot to an encounter mini-match passes. **IE2 matches not started**:
  no IE2 match state on the bench at first; later the same day bench IE2 match states were made from a new
  save and the IE2 match engine was mapped (hand-over in "seventh session, part 2"). Not pushed (the parent session
  pushes), nothing committed. Details under "seventh session".
  Session 8 (2026-12-13): **IE2 matches at real 60 Hz** (`notes/ie2_match.py`, in the mod): live play, duels and
  special-move cutscenes, port of LIVE/DUEL/DEC/TICK/TAIL/banners/THINK/DEC_SITES/STEP2/EVENT3D with caves in
  ina_main2 freed by `compact.py` (CRO 2). Bench (`ie2_duel.st`): clock identical, players walked 10.0 vs 10.4 px
  in 120 VBlanks, position gap 0.3 px; duel phases within 1 VBlank, prompt at 60; Event3D at 60 and 7 VBlanks
  shorter (same exit drift as IE1). Cold boot of the built mod to an IE2 encounter: all 1897 ina_main2 words
  "mod", 1050 match updates at 60 Hz, 60/60 swaps. Not pushed, not committed. Details under "eighth session".
  Session 9 (2026-12-13): **IE2 goal celebration fixed** (player report): end countdown of the states that share
  the live branch now subtracts DEC, in IE2 and IE1. Details under "ninth session".
  Session 10 (2026-12-13): **IE1 and IE2 menus at 60** (pause menu, its submenus, team/special-move/item/save...
  screens): hook on the adventure screen-manager dispatcher with a whitelist of main-screen vtables; menu
  animations already step by the engine delta. **Button auto-repeat made real-time** (it counted updates: 2x at 60).
  Title screens, the hexagon game selector and the pre-match/pre-duel scenes are NOT done (analysis and hand-over
  in "tenth session"). Mod built, cold boots checked. Not pushed, not committed.
  Session 11 (2026-12-13): **hexagon game selector and IE1/IE2 title screens at 60** (HEX60 code.bin, TITLE60 in
  patch60.py / ie2_match.py): bench 1:1 with the original timelines, 2x images/swaps; mod rebuilt, cold boots IE1
  and IE2 checked (see "eleventh session"). Pre-match/pre-duel scenes mapped, left at 30 (nothing visible to gain in
  the dialog; the panel/banner/buttons need a LIVE-style port: "eleventh session, part 2"). Not committed.
  Session 12 (2026-12-14, player report after playing IE2 at 60): **story-event pacing fixed** (IE2 and IE1):
  (1) event walkers whose first step slid along an obstacle were taken as "stuck" and their scripted walk ended at
  once (the team stood still, then the script hid them: "too far apart", "team suddenly disappears"): the actor move
  check compares a per-update step length, now doubled at 60 (IE2 0xAE34D8, IE1 0xB4D5C8); (2) the screen fader steps
  once per update, so every fade in the field/story scenes ran 2x: FADE60 skips it on odd VBlanks while the engine
  delta is 1 (hooks TFADE + AFADE in both games). IE2 pre-match stadium flyover and goal shot now at 60 (CAM3D:
  EVENT3D gate keyed on the camera anim), its conversation stays at 30; story script VM at 30 Hz with a doubled delta
  in both games (VM30: scenes no longer run ahead of the original, except map loads and the message window opening); the special-move clash left open. Mod
  built, cold-booted (IE1, IE2) and pushed to the Retroid; not committed. Details in "twelfth session".
  Session 13 (2026-12-15): **regression fixed**: IE2 special moves froze between animations (VM30 stepped the match's
  special-move script at 30); VM30 now applies only in the adventure phase. Details in "thirteenth session".
  Duel text (2026-12-15, side session): **duel panel names and condition text fit** with the v3.2 translation (its
  known defect "el duelo sigue recortando los nombres"), IE1 and IE2: TEXTW (proportional advance for Latin text in
  fixed-pitch boxes) + NAMEK (small font for the two team names). Bench before/after on `enc.st` (IE1) and
  `out/ie123/ie2_enc.st` (IE2). Pushed 2026-12-15 20:58 (md5 checked). **IE1 fixed with the v3.2 CROs** (cold boot
  to a duel: "Magos del machaque" fits). **IE2 NOT fixed with v3.2**: v3.2 rewrote IE2's layout loop (its own caves),
  so TEXTW's site is never reached; the IE2 hooks are inert there (bench fix only on the old v3.1 CRO). Next: redo
  IE2 on the v3.2 code. Details in "duel text". Player check of IE1 pending.
  **IE2 duel text with v3.2 fixed (2026-12-15, second side session)**: v3.2's text mode draws each glyph at its
  absolute x/y while the panel draws every glyph's sprite slot at its grid origin (+10 px per letter, names past 14
  glyphs one line down). CELL/GAP/CONDK + PANEL in `ie2_match.py`, only for the panel's three calls. Bench
  `ie2modenc.st`: "Raimon", "Los Plantaplanchas" on one line, "¡Mete el primer gol!" with natural spacing. Details in
  "duel text", "IE2 v3.2 fix".
  **Status/pause-menu letter gaps (player report 2026-12-15 22:00), measured 2026-12-16**: the screenshots are IE2; the
  gaps come from v3.2's font data (word-piece ligature glyphs with blank columns inside, fixed cells and wrong charW for
  its codes >= 0x88, digit left bearings), not from the mod's layout code. No code change kept. **Font fix done
  2026-12-16 outside the repo** (`../ie123-traduccion-fixes/`, README "Sesión 3"; `fixfonts.py` -> `bcfnt.respace`):
  pixel-only, FONT12 only. It squeezes the inner holes of v3.2's word pieces and centres the fullwidth '1'. That fixes
  the menu labels and "219P"/"1746P"; "Sis tema" (a gap between two pieces) and the status names ("Mar k", FONT8
  layout) are left as they are. archive.fa is rewritten but not yet on the Retroid.
  **Follow-up 2026-12-16 (code, not built/pushed)**: FLOOR hook (IE2 0xA1FC50/0xA1FC68, IE1 0xAB856C/0xAB8584, `bl`
  over the two `vcvt.s32.f32` of the slot-relative draw position, FPSCR RMode toward minus infinity for one `vcvtr`)
  levels "Arietes Maníacos" (the glyphs past slot 14 no longer land 1 px lower) and evens 1 px jitter where v3.2
  text runs past its slots (`out/ie123/abshot/ie2v32_status_floor.png`: IE2 before/after, IE1 with the patch).
  LIGW tried again with v3.2's FONT8 widths and bearings made Latin-like (`bcfnt.fix_widths`, not wired in
  fixfonts.py): "Kevin"/"Tod" right, "Jack" still "Ja dk" (`ie2v32_status_ligw_try2.png`); hook left commented out,
  so the names stay as v3.2 has them. "Sis tema": three font variants tried (piece advance = ink end, = ink end + 1,
  ink centred in the advance); none fixes it without breaking "Inventario"/"Estrategias": the menu writer's x is not
  a plain sum of charW. Left as is. IE2 title-menu aliasing (player report, 2026-12-16): not a font and not v3.2: a 1-bit-alpha picture
  (`btn_font` texture in `inazuma2/data_iz/a_title/title_b.arc`), identical in v3.1. Redrawn smooth outside the repo
  (`../ie123-traduccion-fixes/`, README "Sesión 4", `tools/titlemenu.py`). Details in "duel text", "Player
  report 2026-12-15 22:00".
  **120 Hz study (2026-12-19, side session)**: bench core with a 120 Hz emulated VBlank (azahar-rf libretro, docs/3DS.md
  "120 Hz bench", `notes/hz120.py`). With the 60 fps mod at 120 Hz everything runs exactly 2x (the game never reads
  real time; heap byte-identical per VBlank), the emulated CPU keeps up in the field and live play; loads/boot/movies
  follow real time. Plan per system and the device route in "120 Hz".
  **120 Hz build (night of 2026-12-19)**: opt-in flags `IE_HZ120=1 IE_FINE120=1`, `IE_MOD_OUT=mod120 build_mod.py`
  -> `out/ie123/mod120/` (default build byte-identical to before: patch60 listing and IE2 words checked against
  HEAD). Whole game at its normal speed on a 120 Hz display (VSync divider, auto-detects 60/120); the IE1 and IE2
  field at a true 120 fps (1 px every 1/120 s, game state = 60 Hz after the same real time). Cold-booted on the
  bench at mult 1 and 2: all 6701 IE2 words applied from the built files, same walk as the forced-word runs.
  Device: needs the azahar-rf fork APK (`out/azahar/azahar-rf120.apk`, reads `load/mods/<tid>/refresh`), not tried
  on the Retroid, nothing pushed or committed. Matches, special moves, menus stay 60 fps logic.
  **Interpolated 120 (2026-12-19, replaces fine mode after the player saw broken followers and a too-fast walk
  cycle)**: `IE_HZ120=1 IE_INTERP120=1` keeps the 60 fps logic and adds a draw-only pass with midpoint camera and
  sprite positions (details in "120 Hz", "60 Hz logic + interpolated render"). IE1 field measured on the bench
  (1 px every 1/120 s, walk cycle at 60 Hz speed, logic = 60 Hz run). **IE2 field ported the same evening**
  (ie2_match `*_2` caves, same measurements, cold boot into the IE2 field with the fork core OK), **then IE2 live
  play** (IE1's MLOG caves ported: 120/120 new images, ball/camera/sprites every VBlank, logic = 60 Hz run).
  IE2 duels untested; special moves, cutscenes and menus not interpolated yet (60 shown twice). Not pushed, not
  committed.
  **IE1 matches interpolated (2026-12-19, side session)**: live play and duels (MLOG: S passes skip the match logic,
  midpoints of the newest replay-ring entry + match camera on L passes, MSTEP for per-pass draw counters; "120 Hz",
  "IE1 matches"). Bench (rf core, `live_rf.st` / `duel_rf.st`): bottom screen new image every VBlank, ball/camera/
  sprite nodes move every 1/120 s, logic after the same real time = the 60 Hz run (one-update load offset). Rebuilt
  `IE_HZ120=1 IE_INTERP120=1 IE_MOD_OUT=mod120` and cold-booted with the fork core: 9114/9114 words, encounter after
  3257 VBlanks, 1748 match updates at 60, back on the field at 60 swaps / 60 VBlanks. Special-move cutscenes, story 3D
  scenes, menus, title, hexagon menu stay 60 shown twice (plan for Event3D in "120 Hz"). Not pushed, not committed.
- **Next steps** (one per session):
  0. **User test on the Retroid, 2026-12-13** (mod pushed 2026-12-13 09:51: IE1 complete + IE2 matches):
     - IE2 matches look and play fine (live play, duels, special moves).
     - **Bug, IE2: the celebration after a goal ran too fast. FIXED on the bench in session 9** (see "ninth
       session"): state 0x2B shares the live branch and ends on a per-update countdown [proc+0x10]; now DEC.
       State: `out/ie123/cst/ie2_celebration_mod60.cst` (Retroid slot 02), saved with the mod active (A/B method
       in "ninth session"). Player check of the new build on the Retroid pending; IE1 got the same fix, unmeasured.
     - At 30 (not done yet, recorded for later):
       IE1 pause menu; IE1 and IE2 dialogs and scenes before a match or duel; IE2 menus other than the pause
       menu. **The IE2 pause menu already runs at 60** (unlike IE1's), which is a lead for the IE1 pause menu.
       **Session 10**: IE1/IE2 menus done (player check pending). Still at 30: pre-match/pre-duel scenes, the IE1/IE2
       title screens and the hexagon game selector (player asked for these two too, 2026-12-13). Next sessions,
       one each, from the hand-over in "tenth session".
     **After session 8**: the player tries IE2 matches on the Retroid (live play feel, duels, special moves).
     Open in IE2: ball object not found for the A/B (`matchab.py` IE2 columns have no ball), IE2 clock 0x8593A88
     stays 0 in the "first goal" mini-match (no clock there, same in the original), walked +4 % vs IE1's ~1 %
     (not chased), `compact_check.py` not ported to IE2 (the A/B and the cold boot exercise the packed functions).
     **After session 7**: (a) the player tries duels and the AI feel on the Retroid (build from `build_mod.py`);
     (b) IE2 matches and duels: states and the first address map are ready ("seventh session, part 2",
     hand-over table): port LIVE60/DUEL/THINK/R_B4DD38 to ina_main2 in a fresh session; (c) open in IE1:
     touch drag / command-tap windows, goal-replay length (see 6b), duel result latency (2 updates after the
     touch release, now 2 VBlanks instead of 4).
  1. Done: user tested v0 on the Retroid (field perfect). Menus run at 30 (field update stops).
  2. Open issue: field event in `loaded.st` (press A every 45 VBlanks from frame 20): after the
     dialog closes (~205 in both builds) the team gathers at the clubhouse door and vanishes at
     ~305 in the original but ~275 patched. Probably a script wait or fade counted in updates; no
     1-per-update counter was found in heap/bss/linear heap (check halfword fields of the script
     VM, or watch the NPC visibility flag). Story events on the field likely all have this.
     **Session 12: it was the screen fader (one step per update, 2x at 60). With FADE60 the fade-out/in run at the
     original pace (0x20 per 2 VBlanks in both) and the map images come 8-13 VBlanks early instead of 29 (input read
     one VBlank earlier + the dialog close).**
  3. Matches, IE1: **live play done on the bench (session 4)**, not by rescaling (see "fourth
     session"). Left: (a) **user check on the Retroid** (smoothness of players/ball/camera, touch
     drag feel, duels); (b) duels, special-move cutscenes, kick-offs, throw-ins, goal scenes still
     run at 30 (gated: only the live-play branch sets FLAG); the same "logic at 30 + interpolate the
     replay-ring entry" idea could cover them only where the screen is drawn from the ring; 3D
     cutscene anims step inside the logic (delta forced to 2), so they would need their own work;
     (c) the pitch scroll moves in uneven 3/1 px steps per VBlank (camera is whole pixels, the pitch
     scrolls ~4/3 px per camera px): a sub-pixel camera would need the BG scroll path (0xAB51F0,
     0xAC18B4) to take a fractional camera.
  4. Special-move cutscenes: done on the bench (session 5), user check on the Retroid pending.
     Residual: total length 5-10 VBlanks short. The third event script context (0x1563E880, frame
     counter +0x164 by delta, per-command timer +0x168) drifts 2-5 frames ahead and moves to its
     next command ([+0x11C]) earlier, and the script releases the anim (0xACC0F4 from the command at
     0xAE0280) ~8 VBlanks early in `auto/00900.st`. Likely sub-update rounding of waits (`[rec+0x10]
     -= [ctx+0x174]`, 0xADFB10) and the start phase; not a 2x counter.
  5. IE2 field: done on the bench (see "IE2 field"); left: user check on the Retroid (walking,
     dialog text speed, random encounters outdoors). IE2 matches/menus stay 30 (gated).
     IE3 (`ina_main3ogre.cro`): same route as IE2 (instruction patterns of the IE1 sites, own map
     address from `notes/cros.py`).
  6. Next target for real 60: match live play. The match logic 0xB7B3AC is fixed-step (per-update
     counters 0x8622C60/D24/D28, players and ball move a fixed step per update, AI rolls per update),
     so real 60 means a DS-style rescale of speeds, timers and AI rates (see third/fourth sessions).
     **Hand-over for that session (from session 5):** order agreed with the parent session:
     (1) new cave space first. PAD is full (GATE+FIELD+EVENT3D, IE2 reuses FIELD at GATE+0x18);
     POOL black-screened at cold boot. Either prove a candidate never executed AND never read (exec
     traps `execboot.py`/`execwatch.py` + debug-core read watch on the whole range) across cold boot,
     field, a match, a cutscene, with a cold boot that reaches a match; or free space inside
     ina_main1.cro by rewriting functions in place more compactly (the romfs CRO is replaced
     wholesale, so no dead-code proof is needed; EVENT3D shows the method: leftover `nop`s from the
     port, tail call -> `bl` + existing epilogue, answers in flags). (2) rescale live play step by
     step (movement, ball, clock 0xB37C80 + per-update counters, timers, AI rolls, touch/input
     windows), each measured with `matchab.py` against the original (`axis: steps` idea: original
     update k vs patched update 2k). (3) after each stable step: cold boot (`modboot.py
     "mash:A:3600" <st>`; a boot that reaches a match is still to be scripted), GAME.md, report; no
     push, no commit. The Event3D EVENT3D cave already alternates FLAG 2/3; live play will need its
     own FLAG setter (the old MATCH hook site 0xB7BB24 nop).
- 2026-12-11, first session. Bench set up, no patch yet.
- **Bench**: `notes/ie.py` `make_emu(state, new3ds=True)` (savedir `out/ie123/save` with the player's
  save installed; Old 3DS mode fails `kernel/memory.cpp` assertion on the player's .cst states). Runs
  ~250 fps in the field. The software renderer does **not draw the player models in matches** (names,
  pitch, ball and HUD only); field characters and the 3D special-move cutscenes do render.
- **Measured pacing** (per-VBlank framebuffer changes, `notes/pace.py`; 1 = new image):
  | Scene | Top screen | Bottom screen | swap counter 0x2B3B00 |
  |---|---|---|---|
  | Overworld, walking (`walk.st`, Old 3DS) | map, rarely | **30 fps** (1010...) | +2 every 2 VBlanks |
  | Match, live play (`duel1.st`) | HUD, rarely | ~45-51/60 changes | +2 every 2 VBlanks |
  | Special-move cutscene (top screen 3D) | **30 fps** (1010...) | black | +2 every 2 VBlanks |
- **The game loop is 30 Hz everywhere**, not only in cutscenes: VBlank counter `0x2B3AFC` (+1 per
  VBlank), `0x2B3B00` / `0x2DB410` = VBlank count at the last buffer swap (+2 every 2 VBlanks), and
  `0x14AE5A8C` (linear heap) a logic update counter, +1 every 2 VBlanks in both play and cutscene.
  Display list pointers 0x2A0BB4/0x2A0BF4/... and flags 0x2B3AF4/0x2B3AF8 flip every 2 VBlanks.
- In the cutscene, animation frames advance **2.0 per update** (floats at 0x1569D420, ints at
  0x1563E4E4 in that state), others 0.5: the assets are authored in 60 fps units and the engine
  steps 2 per 30 Hz update. A 60 Hz loop would need step 1 (good sign: no interpolation needed).
- Dead ends: `cSysFPS` (RTTI "7cSysFPS", vtable 0x292068, object at heap 0x08DB9C60) is a static
  stats object; `0x330C24` is 1 in play / 2 in cutscene but forcing it to 1 changes nothing.
  0x3AC04C is the cutscene camera matrix (written by the lookAt builder at 0x148B3C, every frame).
- **Frame loop found** (code.bin, sb = 0x2DB23C):
  - `0x15C464` frame driver: spins until `nngxGetVSyncCount(0x402)` (0x1BFC84) differs from
    `[sb+0x1D4]`, calls the frame `0x14FF30`, stores the new count; also counts down a halfword at
    `[0x2DB23C+0xE8]` and when it goes negative sets `[sb+0x1E4]` = 0.
  - `0x14FF30` frame: toggles parity `[sb+0xFC]` (0x2DB338, via 0x15875C), presents the previous
    buffers (`0x104480`, skipped when `[sb+0x1E4]` == 0x402), ..., then **`bl nngxWaitVSync(0x402)`
    at 0x14FF74 unless `[sb+0x1E4]` == 0x402**. That second wait is what makes everything 30 fps.
  - `nngxWaitVSync` = 0x1BF950, GX state base 0x2B39A8 (+0x154 top VBlank count = 0x2B3AFC, +0x158
    = 0x2B3B00); interrupt callbacks at 0x10EE24/0x10EE68.
  - `[sb+0x1E4]` (0x2DB420) is always 0 in play and cutscenes. Forcing 0x402 is NOT a 60 Hz mode:
    it also skips presenting (0x104480) and the image stays at 30.
- **NOP at 0x14FF74 (`E320F000`) = 60 fps everywhere, at 2x speed** (measured on the overworld:
  every VBlank a new image and a swap; after 30 frames the team is where the original is after 60).
  Game logic is fixed-step, so a real 60 needs the DS-style rescale, or a gate that only drops the
  wait during cutscenes and halves the cutscene steps (cutscene anims step 2.0 per update in 60 fps
  units, so 1.0 per update at 60 is the natural value).
- Live match play is **30 fps too**: `notes/matchdiff.py duel1.st 16 60` shows the whole pitch
  (bottom screen) redrawn only on swap VBlanks; the extra "changes" counted earlier were a single
  pixel at (359,0). So the whole game is 30 fps; the player had felt it as fluid.
- **2026-12-11, user decision: make the WHOLE game 60 fps** (overworld, matches, cutscenes), not only
  the special-move cutscenes. Be careful with:
  - random encounter logic (encounter chance / step counters must not double; same rate per
    distance walked and per real second as the original),
  - controlling the players inside matches (touch/stylus input, response). The player says vanilla
    controls never felt 100% responsive; check whether input is read once per update and whether
    any input timer/window counts in updates (it must last the same real time at 60).
- Plan for the next session:
  1. Base: NOP `0x14FF74` (or a gated cave: drop the wait only in scenes already rescaled, keep 30
     elsewhere, like WoS's gated limiter). Delivery as an Azahar mod (`code.ips`, see ORAS
     `notes/build_mod.py`) since code.bin hooks don't work as plain Gateway cheats on the JIT.
  2. Find where the engine steps time: cutscene anims step 2.0 per update in 60 fps units, so there
     is likely a global "frames per update" (2) somewhere; if one value drives anims, camera and
     movement, setting it to 1 may fix most systems at once (check this FIRST, before per-system work).
  3. Per system, measure with the bench (`axis: steps` idea: original update k vs patched update 2k):
     overworld walk/run, NPCs, encounter counter, match player/ball movement, match clock, AI,
     duel timing windows, cutscenes, menus/text, sound sync.
  4. Code that lives in CROs (0xAF58DC wrote a cutscene anim int): list loaded CROs like ORAS.

- **2026-12-11, second session (60 fps work).**
  - **Each game is a CRO**: romfs `/cro/ina_main1.cro` (IE1, 0x202000), `ina_main2.cro` (IE2),
    `ina_main3ogre.cro` (IE3), `ina_menu.cro` (hexagon menu). Loaded IE1 maps at **0x00A89000**
    (header magic "FIXD", code 0xA89180+0x1B2E80), same address in Old/New 3DS states. It is the DS
    game ported (NNS names, `fx32` 20.12 fixed point everywhere, DS paths `/data_iz/...`). IE2/IE3
    need their own patches. `notes/cros.py <state>` lists loaded CROs; `notes/cdis.py` disassembles
    code.bin and a dump of ina_main1 (`out/ie123/ina_main1.mem`, made from `auto/00300.st`).
  - **Engine delta**: `ina_main1` main loop (0xC18B70..) stores `[0x08609B80]` = VBlanks since the
    last update (`nngxGetVSyncCount` via thunk 0xA8A980). Normally 2, 3-6 on load hitches. At
    0xC18BDC: `if delta <= 1` it calls the old DS `OS_WaitVBlankIntr` (thunk 0xA892A8 -> code.bin
    0x14A8AC = `bx lr`, a stub) and sets delta += 1. So with the NOP at 0x14FF74 delta is still 2:
    that is the 2x speed. **Patch 0xC18BE4 `bhi` -> `b` (0x8A00003D -> 0xEA00003D)** lets delta be 1.
  - Systems that scale by delta are already right at 60 with delta 1: the 3D anim players
    (0xB3F598 / 0xA8EB3C / 0xC177BC `frame += speed * steps`, steps = delta), cutscene anims.
  - Most game logic is **fixed-step per update** (the DS code). Some systems have their own
    "steps" value: the field system stores `[field+0x1888] = delta > 0 ? 2 : 0` at 0xAD90FC
    (`movgt r0,#2`), and walking speed = `[obj+0x9C] * steps`, capped by (distance to the
    look-ahead target - 0x11) at 0xAD87FC. Patch: 0xAD90FC `movgt r0,#1` (0xC3A00001) and the cap
    halved (0xAD87FC `cmp r6,r0,asr #1` = 0xE15600C0, 0xAD8800 `movgt r6,r0,asr #1` = 0xC1A060C0).
    Measured (`walk.st`, RIGHT then UP, `notes/trace.py`): player 304 per VBlank vs 308 original
    (-1.3 %); the start ramp (+100..320 per update) is still 2x faster (a few frames).
  - The match engine is fixed-step: per-update counters 0x8622C60/0x8622D24/0x8622D28 (+1) and
    0x8639EE0 (+12) run 2x with the patch.
  - 50 places in ina_main1 load the delta address (literal 0x08609B80): candidates for the other
    "steps" values.
  - Cave space: code.bin text has only 0x50 bytes of padding (0x258FB0-0x259000); no zero runs in
    text or ina_main1. Today's caves use 0x34 of it. More caves will need dead code or a bigger CRO.
  - **Patch v0 = gated limiter** (`notes/patch60.py`, single source; `apply(emu)` for the bench):
    GATE hook at 0x14FF74 skips the second VSync wait while FLAG (0x42F5A0, free bss tail) > 0 and
    decrements it; the FIELD cave (0xAD90FC `blgt`, from the CRO into code.bin) sets steps = 1 and
    FLAG = 2. So the IE1 field (walking, idle, dialogs on the field) runs at 60 and everything else
    (matches, menus, IE2/IE3, loading) keeps the original 30 by itself. Measured: field 60/60 new
    images per second (`notes/pace60.py walk.st 120 RIGHT --old`); `zeus_play.st` match counters
    identical to the original frame by frame.
  - **Random encounters are already real time**: CSubPlayScreenEncount (0xB93780, object e.g.
    0x15646FD0 in walk.st) keeps two timers `[+0xE0]` (roll timer, reset to
    `RPG_ENCOUNT_TIME*2` or random) and `[+0xE4]` (`RPG_ENCOUNT_TIME*30`), both decremented by the
    engine delta `[0x08609B80]` (x2/x4 with some abilities) while walking; when +0xE0 < 0 it rolls
    `rand(100) < rate`. With delta = 1 at 60 they drop 1 per VBlank in both builds (measured,
    `trace.py walk.st ... 0x156470B0 0x156470B4`): same rate per second and per distance. No patch.
  - Field dialog text prints at the same speed (5 chars per 10 VBlanks in both); the patched box
    starts ~4 VBlanks earlier (input read every VBlank).
  - Followers walk on a distance-based position trail (0xB4CF94, ring of 96 at field+0x13C0, index
    at 0x149C0F6C): fine at 60.
  - Mod: `notes/build_mod.py [--push]` writes `out/ie123/mod/00040000000BB800/` (exefs/code.ips +
    romfs/cro/ina_main1.cro). `notes/modboot.py "<drive script>" [state]` boots it in
    `out/ie123/modtest/save` and reports whether each patched word is in RAM: all words load
    (code.ips and the romfs CRO override both work).
  - Bench tools added: `notes/ab.py` (original vs patched sheet, default patch `ab.P60`),
    `notes/trace.py` (original vs patched RAM words per frame, key ranges "KEY@a-b;..."),
    `notes/hook.py callers <state> <skip> <func> <frames> [reg]` (LR + register logger cave in
    the text padding, buffer at 0x415E00), `notes/watchk.py` (watchpoint with held keys),
    `notes/findpos.py` (monotonic words while walking).

- **2026-12-11, third session (matches, part 1: cave space and match map).**
  - Cave space: `notes/deadcode.py` lists functions (push-prologue, extended back over leaf preambles
    that fall into them) with no branch/adr/pointer reference from code.bin, ina_main1 (relocated
    dump + runtime data segment 0x86097A0) or static.crs exports (1129 code.bin functions are exported
    to the CROs by name, so they are never dead). ina_main1 has almost none (0x31C bytes): the first
    scan without the preamble rule found 233 "dead" functions, 70 of which ran. code.bin: 110.
    `notes/execwatch.py` (from a state) and `notes/execboot.py` (from power-on, A every 60 frames:
    reaches the IE3 new-game name entry) turn every candidate's first word into `bl TRAP` (TRAP at
    0x258FF0 stores LR at 0x42FF00 and spins) and loop until clean. Hits are in
    `out/ie123/exec_hits2*.txt` (25 code.bin functions ran: boot, menu, field). Clean runs: boot to
    IE3 name entry (2400 frames), menu, walk/loaded/t2/enc (Old 3DS), match0/match1, zeus_play,
    zeus_ko, duel1, duel2, auto/00300 + 00900 (cutscenes), auto/03000. Biggest surviving block:
    **0x231154-0x235B1C (0x49C8 bytes)** = `patch60.POOL`. **Wrong start, fixed in session 4:
    0x231154-0x23116B is the literal pool of the live function before it (loaded by 0x230D80..0x230EB4,
    runs at boot); POOL is 0x23116C-0x235B1C.** The preamble rule extended the first dead function
    back over that pool; bench tests from states never ran that function, the mod boot crashed. Bench check: all current caves moved to
    POOL still give the field 60 swaps per 60 VBlanks with FLAG = 2.
  - Match map (zeus_play.st): match process 0xB84FCC -> 0xB7B3AC (state byte [proc+0xC]; live play
    = 0xB7BAB4 branch: 0xB37768 manager update, 0xA97B80, 0xB63894). Manager object 0x0862210C is
    huge (fields past +0x15593). Ball = 0x863AD60 (update 0xA9F2E4, a manager method; r4 = ball;
    ball physics controller at [manager+0xB3C] with vtable methods +0x18..+0x28; +0x28 = setter
    0xC19798 that copies pos to prev at +0xC; 0xC19258 clamps to the pitch). Positions fx32 x, y,
    height at +0, +4, +8. Players follow at stride 0x188 (timer list in "Next steps" 3c).
  - Counter scan (±1 per update, 20 updates of zeus_play, 0x8600000-0x8660000): 3 match counters
    and ~18 per-player halfwords/words; per-player ones share code sites, so the timer patch count
    is probably tens of sites, not hundreds.

- **2026-12-11, fourth session (matches, part 2: IE1 live play at 60).**
  - Why not the planned rescale: the match is a whole DS soccer engine (22 players with steering,
    accel, turn blending, AI rolls per update, sprite anims, timers, touch path following, duels).
    Halving speeds would change AI/RNG rates and every "updates until X" prediction. Instead
    (like `fof`): **logic at 30, render at 60 with interpolation**.
  - Match process update 0xB84FCC: `bl 0xB7B3AC` (all match logic) at 0xB84FF4, then render pass
    0xB79FA4 (sprite manager 0xB383B8, ring readers, camera -> BG), then, only if the logic returned
    nonzero, tail call 0xA9B890 (more per-update player logic). 0xB85718, 0xB4DD38, 0xB7B0E8, 0xB7BD30
    also run every pass; no RAM in 0x8600000-0x8660000 changes on skipped passes (`notes/skipchg.py`).
  - **The renderer draws from the replay ring** (0xB63894 records every update; manager 0x0862210C:
    +0xC1C newest index, +0xC18 count (max 90), +0xC20 replay offset; ball records 0x2C bytes at
    +0xEF4 (+0 x, +4 y, +8 height, +0xC/+0x10 = ball+0x18/+0x1C, +0x14 = ball+0x30 height copy,
    +0x22 spin u16, ...), player records 0x28 bytes at +0x1E6C + (index*22 + i)*0x28 = copy of
    player+0xC0..+0xE8; flags 8 bytes at +0xC24). Readers every pass: 0xB58608 (x110 = 22 x 5),
    0xAC1058/0xAC10B4/0xAC10DC (x22), 0xAC11xx (ball sprite path 0xAC0B30 -> camera 0xB58C68).
    Ball entry for display: 0xB668BC(mgr, 1).
  - Camera: **0x08609BA8 / 0x08609BAC** (ints, pixels; screen = (world fx32 >> 12) - camera), written by
    the logic at 0xAC6ED0 (end of 0xB7B3AC). The pitch scroll follows it at ~4/3 px per px.
  - Players: 22 objects from the list at [manager+0xB40]+8 (0x863ADC0 + k*0x188, one gap), the ball
    0x863AD60 is not in that list. Fields: +0xC0 x, +0xC4 y, +0xC8 height, +0xCC/+0xD0 sprite anim
    counter/frame (fx32, -= step per call of 0xAE9F94), +0xD8 facing u16, +0xDB dir 0-7, +0xDE kind,
    +0xF8 speed, +0xFC state u16, +0x100 timer. Movement: 0xAB0328 -> 0xA94E18 (speed toward
    0xAA392C target, accel >= 0x266/0x1000 of max 0xB6A370, heading blended with sin/cos table
    0x27B822, new pos = old + speed*sin/cos at 0xA95680).
  - Sprite anims (0xB383B8, from the render pass with r1 = "logic ran") step by [obj+0xFC] = engine
    delta when the logic ran, else 0 (0xB38408/0xB38460): at 60 they must get the flag on skipped
    passes too (SPRITES hook) or they run at half speed. They now advance 1 per VBlank; frames with an
    odd duration end 1 VBlank earlier than the original's 2-step rounding (authored 60 fps timing).
  - Input: keys/touch are read and dispatched to handler objects inside the main loop
    (0xC17E40-0xC1808C, skipped natively when r4 != 0), before the delta (0xC18B80). Dispatching on
    every pass made the logic see touches/presses 1 update earlier or differently; skipping that
    block on passes whose logic will be skipped (INPUT) makes the logic's input identical.
  - **Patch (patch60.py, MATCH60, default on)**, all in IE1:
    - MATCH 0xB7BB24 (nop at the end of the live-play branch): FLAG = 2 (this scene runs at 60).
    - LOGIC 0xB84FF4: ACC (0x42F5A4) += delta; < 2 -> skip the logic (return 0, SKIP 0x42F5A8 = 1);
      else run 0xB7B3AC with the delta seen as 2, then if the real delta was 1 and a ring entry was
      recorded: newest ring entry (ball x/y/h/h2/spin, players x/y/h/facing) and camera = midpoint
      of the last two updates, true values in SAVE (0x42FA10, layout `S_*` in patch60). Positions
      that jump 64+ px between updates are not interpolated. NEXT (0x42F5AC) = 1 when live play ran.
    - PASS 0xC18B80 (each main-loop pass, before the delta): put the true values back (so midpoints
      never stay on screen when the match process stops, and never reach the logic).
    - INPUT 0xC17E68 (`cmp r4, #0`): skip reading/dispatching input when NEXT is set (and clear it).
    - SPRITES 0xB7A030: the sprite manager's "logic ran" argument |= SKIP.
    - Display order: run pass = midpoint(k-1, k), skipped pass = k: everything moves every VBlank,
      one VBlank behind the logic. Pitch scroll steps are uneven (3/1 px) because the camera is
      whole pixels.
  - Validation (bench): VALIDATION

- **IE2 field (side session, 2026-12-11).** `ina_main2.cro` maps at **0x009EC000** (size 0x29F000,
  so it overlaps IE1's 0xA89000 range: IE1 words must never be written into an IE2 state or CRO and
  vice versa; `ie2_field.apply()` writes only patch60's code.bin words plus the IE2 words). Same DS
  engine; the IE1 sites were found in the CRO file by exact instruction sequences:
  main-loop clamp `ldr r0,[r5]; cmp r0,#1; bhi` at **0xBF3DE0** (delta word **0x08566468**), field
  update `movgt r0,#2` at **0xA4366C** (steps at field+0x18E8, IE1 +0x1888), walk cap
  `cmp r6,r0; movgt r6,r0` after `sub r0,#0x11; cmp r0,#0x11` at **0xA432B4/0xA432B8** (IE1 shape)
  and a second IE2-only walk path at **0xA42A50/0xA42A54** (same steps word; both halved). The FIELD
  hook is a `blgt` from ina_main2 to the existing code.bin FIELD cave (0x258FCC): no new cave space.
  Encounter timers (+0xE0/+0xE4, IE2 code 0xB376AC..0xB377B0) subtract `[0x08566468]` like IE1.
  Player x/y in `ie2field.st`: 0x149C4A40 / 0x149C4A48 (fx32).
  `notes/ie2_field.py pace <state> <n> <keys> [--old] [--orig]` = pace60 for IE2.

- **2026-12-11, fifth session (special-move 3D cutscenes at real 60, on top of v0 = `IE_MATCH60=0`).**
  - The cutscene is the screen `iz1_CMainPlayScreenEvent3D` (vtable 0xC33E80, update = slot +0x1C
    0xB8E0A4). The match logic does NOT run during it (match counters frozen). Its managers
    (0x86098E0, 0x8609900, anim manager [0x86098C0] via 0xB3F598, 0x8609920, 0x86099A0) all step by
    the engine delta, so the 3D anims, camera and effects are right at 60 with delta 1 (forced FLAG: the
    picture matched the original frame for frame, only shifted).
  - Per-update things found: (1) the match clock tick 0xB37C80 (clock 0x8639EE0 += [mgr+0xB50] = 12,
    countdowns, [mgr+0xBD8]--) is the tail of the update; (2) loading: anim entries (0x1C bytes at
    [[0x86098C0]+0xC], state +0xD: 1 loading, 2 loaded, 3 playing) and then the anim resource itself
    (bound into the player at entry[+0x10]+0x910 by 0xB55A60/0xB51818 ~12 updates after state 3) are
    polled once per main-loop pass, so at 60 loading ends in half the VBlanks (cutscene 20 VBlanks early).
  - Patch (patch60 `REWRITES["EVENT3D"]` + cave `event3d` = GATE + 0x2C): the update's tail
    0xB8E158-0xB8E1A8 (3 nops in it) is rewritten in place; it reads the speed of anim entry 0's player
    ([[[0x86098C0]+0xC]+0x10]+0x948, 0 until bound). Only when nonzero: FLAG alternates 2/3 (parity) and
    the clock tick runs every other update. GATE, FIELD and EVENT3D share one cave + literal: PAD is full.
  - Measured (`notes/cut.py`, `cutcmp.py`, `cutanim.py`): `auto/00300.st` "Entrada tormenta": loading
    identical, animation 60/60 matching the original image within 2 VBlanks, clock identical during
    the 60 part; ends ~5 VBlanks early. `auto/00900.st` "Disparo con rebotes": same, clock identical
    to frame 540, but the Event3D exit tail after the anim is ~10 VBlanks shorter (open, "Next steps" 4).
  - Bench: cutscene frames render ~3 fps in software; run long measurements in the background.
    Cold boot with the mod: `modboot.py "mash:A:3600" <out.st>` reaches the IE1 field (all words "mod").

- **2026-12-11, sixth session (IE1 live play at real 60 Hz, LIVE60; in progress).**
  - **Cave space inside ina_main1** (`notes/compact.py`): the port left 8475 `nop` words in ina_main1 text
    (~34 KB). `compact(lo, hi)` packs a function in place: nops dropped, b/bl/blx/adr/ldr-literal/vldr
    re-encoded; literal pools, words the CRO loader relocates (they differ between `ina_main1.cro` and the
    loaded dump) and jump tables stay put; addresses referenced from outside (branches, pointers, e.g.
    `ldr pc, [pc, r0, lsl #2]` switch tables) are anchors; a run is packed only if it ends in an
    unconditional terminator, so the freed words at its end are never reached. ~1000 functions, 0x385C
    bytes, but scattered: ~107 blocks of >= 32 bytes, the biggest 0xB8. `patch60.layout()` puts a cave
    hooked from ina_main1 in the smallest block that fits (never in a function that has a hook or word
    patch) and `patches()` adds that function's packed words. Checked (`notes/compact_check.py`, all ~1000
    functions packed at once): field identical, matches/duels identical except one CPU-time counter word
    (0x2B7FB0, fewer instructions run). Note: the CRO is an alias of a heap buffer (0x8659000 = 0xA89000),
    so RAM compares must skip 0x8659000-0x881D000.
  - Ghidra export of ina_main1 (5907 functions; function starts from push prologues and bl targets, created
    by `notes/MakeFuncs.java`): `out/ie123/ghidra_m1/fn/<ADDR>.c`, regenerated by `notes/ghidra_m1.py` (~5 min).
  - Cold boot into a match: `modboot.py "mash:A:3600,enc:20000,mash:A:2400,touch:160:217*8,-*400,mash:A:400,tap:50:220:600"`
    (field, random encounter after ~850 VBlanks, "Empezar" on the prep screen, a short encounter mini-match
    that ends in ~450 VBlanks with the taps). Reports words and match updates at 60. Result with the
    final session-6 mod: every word "mod", encounter after 846 VBlanks, 919 match updates all at 60 Hz,
    back on the field at 59-60 swaps per 60 VBlanks (~11 min on the bench).
  - Regressions (session 6 build): IE1 field 60/60 (`pace60.py walk.st`), IE2 field 60/60, duel prompt
    `duel1.st` stays 30, special-move cutscene identical, live play 60/60 new images (`pacetap.py`).
  - LIVE60 (`patch60.py`, env `IE_LIVE60`, default on; `IE_MATCH60` midpoint mode now default off): the
    match logic runs every VBlank in live play. LIVE cave (one CRO block, 0x58 bytes): at 0xB7BB24 (end of
    the live-play branch) FLAG = 2 and LPAR (0x42F5A4) flips; DEC entry at 0xB7B3C4 (first call of every
    0xB7B3AC update) sets DEC (0x42F5A8) = 1 if FLAG is 0 (30 Hz) else LPAR, so DEC is 1 on exactly one
    update per 2 VBlanks; TICK entry at 0xB7B424 runs the clock tick 0xB37C80 only when DEC is 1 (clock
    0x8639EE0 identical to the original per VBlank). **Per-update timers**: `DEC_SITES` turns `sub rX, rY, #1`
    into `bl<cond>` a 5-word cave `ldr ip, =DEC; ldr ip, [ip]; sub rX, rY, ip; bx lr` (flags kept): player
    +0x100 (0xA93CBC) and +0x108 (0xA952A4). TAIL: the tail call `b 0xA9B890` at 0xB8505C (per-player
    countdowns +0xFE, +0xD2/+0xD4, +0x104, +0x106, +0x118, +0x102, +0x10A) only on DEC updates.
    [mgr+0xB54] threshold 10 -> 20 (0xB37B6C).
  - **Movement (step 1)**: one value scales every player's max speed: `LOGIC_MOVE_STEP` mgr+0x155E4 (0xE00,
    stored at 0xAB0974), and the ball's dt mgr+0x155E8 (0x166, 0xAB09D0; the ball controller
    [mgr+0xB3C] keeps a copy at +8 and adds it to the ball's time +0x44; ball position and height are
    closed-form in that time, so gravity and arcs stay right). The DEC cave keeps the originals in SCALE
    (0x42F5B0/B4, first value seen at a 30 Hz update) and writes them halved on 60 Hz updates, original on
    30 Hz ones (so kick-offs, duels etc. keep the original steps). **Step 2** (`IE_LIVE_STEP2`, default on,
    static word patches): accel 0x266 -> 0x133 (literals 0xAA3A94, 0xA957A4), braking 0x7B -> 0x3D
    (0xAA98C4), sharp turn speed x0.75 -> x0.875 and heading 0x71C -> 0x390 per update (0xA955B0..C8),
    rolling ball decel 0x800 -> 0x400 (0xC196C8), ball spin >>5 -> >>6 (0xC1978C), AI cycle mgr+0x15594
    31 -> 62 updates (0xAA1E8C). These static ones also apply to the few match states that stay at 30.
  - Measured (`live.py zeus_play.st 240`, original vs LIVE60 at the same VBlank): clock identical; ball
    x/y/height **identical** for the first ~85 VBlanks (then the play diverges); mean distance walked by
    the 22 players 113.6 vs 114.3 px after 240 VBlanks (step 1 only: 117.1; no rescale: ~1.75x). Players
    run ~10 % ahead in the first 70 VBlanks (start ramp, not found yet). Special-move cutscene
    (`cut.py auto/00300.st 300 450 --patch`) frame pattern identical with and without LIVE60.
  - **Session 6b (after the first Retroid push)**: more DEC_SITES: stamina counter (0xA957F4), state-9
    phase +0x115 (0xAA24A8), mgr+0x15572 timeout (0xB378A4), dribble phase (0xA975FC). **RNG**: the
    gameplay RNG 0xB6BCAC is NOT rolled every update: ~120 rolls per 1200 VBlanks, event-driven
    (`notes/rngcount.py <state> <frames> [--patch] [--func addr]`, LR logger in POOL, bench only). The
    biggest source is the per-update decision 0xAABFE4 (rand(100) + rand(30) in 0xAA9A20), tried every
    update by the player-state handler 0xA9A028 while player+0x17C & 0x40: `DEC_CALLS` skips the call
    (returns 0 = "not now", the original's failed-roll path) on non-DEC updates. Rolls in zeus_play
    1200 VBlanks: original 35, LIVE60 without the gate 222, with it 61; zeus_ko 32 / 110. The rest of the
    gap is time spent in that state: 0xA9A028 runs 346 vs 127 times (2.7x, 2x expected) in zeus_ko, so
    something that ends that state still counts per update (next lead: what clears +0x17C & 0x40,
    0xA93D38, or the state change 0xB6D564 from 0xA9A028; watchpoint on player+0x17C).
    "Start-run excess" is not a scale error: at constant speed the steps match exactly (1.8 px per 2
    VBlanks vs 0.9 per VBlank); after ~35 VBlanks players take different decisions (stop vs keep running).
    Not done: touch drag / command taps (no updates-counted window found statically; needs a player's
    feel on the Retroid); goal replay length (the ring is 90 entries recorded every update and is also
    the renderer's source, so 3 s needs a bigger ring or 2-update entries: not cheap).
    Checks of the 6b build (`build_mod.py`, 2026-12-12): cold boot to an encounter mini-match, every word
    "mod", 906 match updates all at 60 Hz, back on the field; IE1 field 60/60, IE2 field 60/60, live play
    60/60 (`pacetap.py zeus_play.st`), duel prompt `duel1.st` still 30 (gated). `live.py zeus_play.st 240`:
    walked 113.1 vs 114.3, ball 382 vs 369, clock identical.
  - **Hand-over (next session)**, plan agreed (2026-12-12):
    1. IE1: the 0xA9A028-state time (lead above), then **duels at 60**: the duel prompt / duel animations
       (`duel1.st`, `duel2.st`) are a different match state and stay at 30 (no FLAG). Same recipe: find the
       duel state's update in 0xB7B3AC (state byte [proc+0xC]), set FLAG there with a LIVE-like cave, check
       which of its timers/anims step by the engine delta (fine at 60) and which per update (DEC sites),
       measure original vs patched with a matchab/live-style A/B, then cold boot (`modboot.py` script above:
       the encounter mini-match starts with a duel prompt "Toca el icono para regatear").
    2. IE2 matches and duels (`ina_main2.cro`, maps at 0x9EC000, overlaps IE1): port the IE1 sites by exact
       instruction sequences (see "IE2 field" and Lessons), with their own DEC/LIVE caves; compact.py and
       cdis need an ina_main2 dump (`out/ie123/ina_main2.cro` exists; the loaded dump and the relocated-word
       check must come from an IE2 state, e.g. `ie2field.st`). The IE2 save has no random duels yet:
       advance the story on the bench with an input script on a **copy** of the save in `out/` (never the
       user's files) until a match or duel; if that costs too much, write down what is needed.
  - Static catalogue of the remaining per-update sites (explorer agent, not all verified at runtime):
    `notes/live_catalogue.md` (RNG 0xB6BCAC rolls per update, stamina +0x94 0xA957EC, phase +0x115
    0xAA24A8, mgr+0x15572 timeout 0xB378A0, dribble phase 0xA975F8, 0xB7BD30/0xB7B0E8 counters).
  - `notes/live.py <state> <frames>`: original vs LIVE60 at the same VBlank (counters, clock, camera, ball,
    mean distance walked by the players and by the ball).

- **2026-12-12, seventh session (IE1 duels at 60, AI decision rate; IE2 matches blocked on a state).**
  - **Duels** are state 11 of the match process (0xB84FCC object, 0x15647F58 in duel1/duel2/zeus/auto states;
    [proc+0xC] state, [+0xD] sub): sub 10/11 = intro with the "Roba el balon!" banner, sub 12 = command prompt
    (0xB7E4F4 waits for both commands, then 0xA9D5A0 resolves the duel once), sub 14/15 = special-move setup;
    then state 5 (Event3D loading, ~20 VBlanks, stays at 30 like the cutscene loading) and state 0 (Event3D
    cutscene, already at 60 by EVENT3D). A plain duel goes 11/12 -> 4 (live play) directly. State 4 = live play.
    [vtable+0x5C] = 0xB53CFC is "screen fade running" (0x8645540 fade table), not a duel flag.
  - **DUEL** (LIVE_HOOKS): at 0xB7B4D4 (`ldrb r0, [r4, #0xd]`, head of state 11's sub switch) FLAG = 2 and LPAR
    flips, like LIVE. The duel's only per-update timer was the banner: **R_B4DD38** (DEC_CALLS) runs
    0xB4DD38(0x8614AF0) = 2D banner/text layer manager (48 entries of 0x48 at +0x24: delay +8, move timer +0x34
    with velocity +0x38/+0x3C, lifetime +0xA, anim +7, all per update; found with a watchpoint on the entry's
    +0x34, decrement at 0xB4DF40) on DEC updates only, from the match process (0xB8500C), every state.
    Banners keep 30 Hz steps (fine, 2D overlay).
    `notes/duelab.py <state> <frames> "<script>"` (phases original vs patched, new images per phase):
    duel1.st with taps every 90: intro 11/10+11/11 = 14 VBlanks original, 13 patched (was 7 before R_B4DD38);
    prompt 60/60 new images; the prompt ends 2 updates after the touch release in both (4 vs 2 VBlanks: faster
    response, no timed window in the prompt). `auto/00300.st` (Zeus "Entrada tormenta"): prompt -> state 5 at
    70 vs 68, state 5 21 vs 19 VBlanks, Event3D at 60. Axel has 3 PT in duel1/duel2, so the player's own
    special-move duel was not driven (tapping the lightning icon at (160,218) opens the list, "Robo rapido"
    at (70,218) answers "No tienes suficientes PT").
  - **AI decision rate (the 6b lead)**: the 0xA9A028 state is not a timer. The manager update 0xB37768 has an
    AI "think" section 0xB37AF0-0xB37B94: the priority player [mgr+0xB4D] or, round robin from [mgr+0xB4C], the
    first player with the re-think flag +0x117 runs 0xA93058 -> 0xA93178 (next action; 0xA9A028 -> 0xAABFE4 for
    the CPU team). **One decision per update**, so at 60 Hz teams decided twice as often. 0xAABFE4 is not only a
    roll (pass/shot/dribble choices, states 0x1A/0x1B); skipping it (6b R_AABFE4) made players re-think on the
    next update (143 re-entries 1 VBlank apart, rolls still 87 vs 32 in zeus_ko). **THINK** (LIVE_HOOKS, at
    0xB37AF0 `add r7, r4, #0xB00`): the whole section runs on DEC updates only; [mgr+0xB54] (priority think
    every 10 counted updates) then counts DEC updates, so 0xB37B6C goes back to the original 10. +0x117 is
    only cleared by the state setter 0xB6D564, so no request is lost, only delayed <= 1 VBlank (= the
    original's 2-VBlank quantization). Measured (0xA93178 calls, cumulative): zeus_play original 11/25/40/55/
    85/111 at 30/60/90/120/180/240 VBlanks, patched 11/25/40/55/85/112; zeus_ko identical to 120, 60 vs 57 at
    180, then the matches diverge (zeus_ko 480: 157 vs 94, a stoppage in the patched run). 0xAABFE4 rolls in
    zeus_ko 1200 VBlanks: original 32, LIVE60 6b 87, now 23. `live.py zeus_play.st 240`: ball identical to ~120,
    walked 114.3 vs 106.6 px (6b: 113.1 vs 114.3; the play diverges after ~120).
    Tools: `notes/statedur.py <state> <frames>` (episodes and mean length of each player state +0xFC, both
    builds), call/transition loggers as in `rngcount.py` (LR logger in POOL, bench only).
    Possession changes reset a whole team to state 2 (0xA9D338 from 0xB693C8): a different number of them
    between builds is play divergence, not a rate error.
  - Cold boot (`modboot.py` encounter script of session 6): every word "mod", encounter after 846 VBlanks,
    461 match updates all at 60 Hz (this time a "score a goal" mini-match, lost 0-1 at 14:34, after the duel
    prompt "Toca el balon para regatear"), back on the field at 59 swaps per 60 VBlanks.
  - Regressions (session 7 build): IE1 field 60/60 (`pace60.py walk.st 120 UP --old`), IE2 field 60/60, live play
    60/60 for 5/5 s (`pacetap.py zeus_play.st 300`); `duelab.py auto/00300.st 450`: Event3D 333 VBlanks at
    ~60 new images; back to state 1 at 420 vs 436 in the original = 4 VBlanks from the duel/state-5 path plus
    the known Event3D exit drift (next steps 4).
  - **IE2 matches: not started, blocked on a state.** `encounter.py` random walk from `ie2field.st` for 15000
    VBlanks: no encounter (scratch state `out/ie123/ie2enc.st`). Advancing the IE2 story on the bench by
    script (navigation + dialogs) was judged too costly. `notes/port2.py` (exact instruction patterns without
    the port's nops; `FUZZY=1` also drops immediates) finds only some IE1 match sites in ina_main2: R_B4DD38
    -> 0xB25FA4, T_STAM -> 0xB02510, T_DRIB -> 0x9FAB18, rolling-ball words -> 0xBF49D0/0xBF4A94, AI cycle
    0xAA1E8C -> 0xA07190, THINK -> 0xAC7C8C (fuzzy), main loop -> 0xBF3DE0 (fuzzy, = the known IE2 site).
    The rest of IE2's match engine is recompiled with other struct offsets and registers: each site needs a
    manual port (match process, state switch, DEC/LIVE/TICK/TAIL, player timers, movement words) plus cave
    space in ina_main2 (compact.py on an IE2 dump). **States needed (Azahar .cst from the Retroid, IE2, cheats
    off, the mod's IE2 field build is fine):** (1) live play just after a kick-off, (2) a duel command prompt
    (ideally one where the player's character has enough TP for a special move), (3) a moment right before a
    special-move cutscene; a random encounter or any story match works. Copy them to `out/ie123/cst/`.

- **2026-12-12, seventh session, part 2: IE2 unblocked, bench states made; HAND-OVER for the IE2 match port.**
  - The player advanced IE2 until random encounters fire; bench copy of that save: `out/ie123/save_ie2_1212/`
    (same layout as `out/ie123/save`). **`IE_SAVEDIR=save_ie2_1212`** makes `ie.make_emu` (and so drive.py,
    encounter.py, autoplay.py, every tool) use it. Never use the player's own files.
  - Path to the IE2 field (New 3DS, deterministic): `drive.py boot` "mash:A:1100,-*100" (credits), then A
    pulses until the hexagon menu (`states/ie2_menu.st` = menu shown), touch IE2 Ventisca Eterna at (265,60)
    twice ("touch:265:60*6,-*60,touch:265:60*6"), "mash:A:2400" -> Raimon's entrance (`out/ie123/ie2_f1.st`);
    `encounter.py` (now make_emu-based) found an encounter after 3935 VBlanks; "mash:A:2400,touch:160:217*8,
    -*400" (Empezar) -> `states/ie2_ko.st`. A cold boot of the mod to the IE2 field still has to be scripted
    in `modboot.py` from these steps (its `mash` pulses at i%20<2 like drive.py).
  - Bench states (New 3DS, cheats off, IE2 encounter mini-match "Mete el primer gol", Raimon vs "Los Virtuosos
    del Gol"): `ie2_ko.st` = live play right after the kick-off (state 4); `ie2_duel.st` (autoplay frame 300
    from ie2_ko, taps (50,220) every 90 VBlanks with phase (300+f)%90 < 6) = live play, then from frame ~125
    a duel (state 11 sub 10/11/12), state 5 at ~160, Event3D special-move cutscene ~180-343, back to 4.
    `out/ie123/auto2/` has more autoplay states every 300 VBlanks (cutscenes near 1050, 2100, 2700, 3200).
  - **IE2 match engine = same design as IE1** (state byte [proc+0xC], sub [proc+0xD], same state numbers:
    4 live play, 11 duel with sub 10/11/12, 5 Event3D loading, 0 Event3D, 1 after it). Map so far
    (ina_main2 as loaded, dumped to `out/ie123/ina_main2.mem` 0x9EC000-0xC38000; **`CRO=2 cdis.py`**
    disassembles it; `hook.callers` must also run with CRO=2, it copies the hooked word from cdis):
    | IE1 | IE2 | what |
    |---|---|---|
    | 0xB84FCC | **0xB25F64** | match process (r0 = proc, 0x15656858 in ie2_ko/ie2_duel) |
    | 0xB7B3AC | **0xAA6200** | match logic (called at 0xB25F8C) |
    | 0xB7B3C4 `bl 0xB824B8` | **0xAA621C** `bl 0xB20774` | first call of every update: DEC entry |
    | 0xB7B424 `bl 0xB37C80` | **0xAA627C** `bl 0xB05D78` | clock tick (live play only): TICK |
    | 0x0862210C | **0x0857FAF8** | match manager (MGR) |
    | 0x8639EE0 / 0x86398E0 | 0x8593A88 / 0x8593968 | match flags (+0x1A, +0x6E) / (+0x60) |
    | 0xB8500C `bl 0xB4DD38(0x8614AF0)` | **0xB25FA4** `bl 0xAE4ED0(0x8571DF0)` | banner manager: R_B4DD38 |
    | 0xB37AF0 | 0xAC7C8C (fuzzy port2) | AI think section: THINK (verify) |
    | state switch 0xB7B428 | 0xAA6280: `sub r0,#4; ldrlo pc` table at 0xAA62A4 | state 4 -> **0xAA66D0** (live, also 0x23/0x29/0x2B/0x3C), 5 -> 0xAA68E0, 11 -> **0xAA6358** (`bl 0xB21A94`, duel: DUEL hook), default 0xAA697C |
    | TAIL 0xB8505C (`b 0xA9B890` per-player countdowns) | not in 0xB25F64's tail: the IE2 process ends with `b 0xB05F10(MGR, 1)` when state 4; find the countdown function (+0xFE etc.) by watchpoint |
    Other port2 hits: T_STAM -> 0xB02510, T_DRIB -> 0x9FAB18, rolling ball 0xBF49D0/0xBF4A94, AI cycle
    0xA07190, main loop 0xBF3DE0 (known). Still to find: LIVE site (end of the live branch at 0xAA66D0..),
    T_P100/T_P108/T_P115/T_M572, the movement step words (mgr+0x155E4/E8 in IE1: look for the same 0xE00/0x166
    constants stored by IE2's match init), STEP2 words, EVENT3D for IE2's Event3D screen. Cave space: run
    `compact.py` on ina_main2 (needs the IE2 dump and the IE2 file `out/ie123/ina_main2.cro`), or reuse
    code.bin caves where hooks can `bl` far (CRO -> code.bin works). FLAG/LPAR/DEC/SCALE in code.bin bss are
    shared (only one game runs at a time). Method and checks as in IE1 (duelab.py, live.py/matchab.py need
    IE2 addresses: MGR, player table [MGR+0xB40]? verify, ball 0x863AD60 -> find in IE2).

- **2026-12-13, eighth session: IE2 matches at real 60 Hz (live play, duels, special-move cutscenes).**
  - `notes/ie2_match.py` (default on, `IE_IE2MATCH=0` leaves it out; `build_mod.py` adds its words to
    ina_main2.cro; `apply(emu)` on the bench writes patch60's code.bin part + ie2_field + the match words; the word
    lists are cached in `out/ie123/ie2_match.{cro,bench}.json`, keyed by the sources' mtimes). Same design as IE1;
    FLAG/LPAR/DEC shared in code.bin bss, IE2's original steps kept in SCALE2 = FLAG + 0x18.
  - IE2 sites (IE1 -> IE2): LIVE 0xB7BB24 -> **0xAA6750** (nop at the end of the live branch; the same cave is the
    DUEL entry at **0xAA6358** `mov r0, r4` before `bl 0xB21A94` = the whole state 11, so it ends with `mov r0, r4`);
    DEC 0xAA621C (`bl 0xB20774`); TICK 0xAA627C (`bl 0xB05D78`); TAIL **0xB25FFC** `b 0xB05F10(mgr, 1)` (IE2's
    per-player countdowns, called only in state 4); banners 0xB25FA4 -> 0xAE4ED0; THINK **0xAC7C8C** (skip to
    0xAC7D30; priority mgr+0xB8D, round robin +0xB8C, counter +0xB94 vs 10 at 0xAC7D08). Move step **mgr+0x11904**
    (0xE00), ball dt **mgr+0x11908** (0x166), ball controller **[mgr+0xB7C]** (+8 = dt copy, +4 = ball object
    0x859E268). DEC_SITES: T_P100 0x9F71CC (`subgt r0, r3, #1`, [[p+0xEC]+0x20]), T_P108 0x9F8B84, T_STAM 0xB02510,
    T_P115 0xA0782C, T_M572 0xAC795C (mgr+0x1187C), T_DRIB 0x9FAB18. STEP2 words: accel literals 0xA09190 /
    0x9F90A8, braking 0xA0F6D8, sharp turn 0x9F8E00-0x9F8E18 (register r1), rolling ball 0xBF49D0/0xBF4A94, AI
    cycle 0xA07190. EVENT3D: iz2_CMainPlayScreenEvent3D update 0xB2F82C (vtable 0xC16E8C), tail 0xB2F8E0-0xB2F930
    rewritten like IE1 (r5 = 0x08566188 anim manager, same +0xC/+0x10/+0x948 chain: speed nonzero ~VBlank 260-332
    of ie2_duel.st), `bl` to patch60's EVENT3D cave in code.bin. Static site search by an explorer agent (table in
    the session notes), checked by disassembly.
  - IE2 match structs: mgr offsets are IE1 + 0x40 around 0xB40-0xBA0 (player table **[mgr+0xB80]**, players at
    [t+8+4i], 0 for empty slots: the encounter mini-matches are 4 v 4). The player struct (0xFC bytes,
    0x8594DE8 + 0xFC*i, by 0xB1871C) keeps its data in sub-structs: [p+0xE8] = 0x20-byte entries, **x/y at +0/+4**,
    anim timer +0xC, anim frame +0x10 (the anim step 0xA580C4 subtracts the engine delta [obj+0xFC], fine at 60);
    [p+0xEC] holds the timers. Clock 0x8593A88 (0 and frozen in "Mete el primer gol").
  - Cave space: `compact.py` now takes CRO 2 (`compact.load(2)`, regions start at each `push {.., lr}`, no Ghidra
    export needed; data segment 0x8566068+0x3664 dumped to `out/ie123/ina_main2_data.mem` from ie2_ko.st): 138
    functions, 0x1CC8 bytes free, the largest block 0xC8. ina_main2 has `ldr pc, [pc, rX, lsl #2]` jump tables
    (IE1 used `add pc`); compact refuses those regions (reads pc).
  - Tools: `matchab.py`/`live.py`/`duelab.py` take `IE_GAME=2` (with `IE_SAVEDIR=save_ie2_1212`; duelab
    `--proc 0x15656858`): IE2 columns clk = mgr+0xB94, 9ee0 = clock 0x8593A88, players as above, no ball/camera.
    `modboot.py --ie2` = cold boot with a copy of save_ie2_1212 (script in its docstring), checks every IE2 word.
  - Measured (`live.py ie2_duel.st 120 "60-65:touch:50:220"`): clock identical on even VBlanks (patched ticks 1
    VBlank earlier on odd ones: DEC phase), walked 10.0 vs 10.4 px, gap 0.3 px. `duelab.py ie2_duel.st 420` (taps
    every 90 at the autoplay phase): live 1-123 both (bottom 122 vs 62 new images), duel 11/10-12 within 1 VBlank,
    prompt 21 VBlanks both (21 vs 10 new images), state 5 18 vs 20, Event3D 151 vs 158 VBlanks (75 vs 45 new top
    images), back to live at 336 vs 347.
  - Checks: cold boot of the built mod to an IE2 encounter (`modboot.py --ie2`): all 1897 ina_main2 words "mod",
    encounter after 1035 VBlanks, 1050 match updates at 60 Hz, 60/60 swaps at the end. IE2 field 120/120 new
    bottom images in 120 VBlanks with the match words on. IE1 regression (same mod): cold boot to an encounter, all
    1848 IE1/code.bin words "mod", encounter after 846 VBlanks (as in session 7), 922 match updates at 60 Hz, back on
    the field at 59 swaps per 60 VBlanks.
  - Note: the bench takes minutes per tool start when the word lists are not cached (now cached); a 0xFC/+0x30
    "state" that looked like 2x was another player's anim frame (0x20-byte entries), not a rate bug.

- **2026-12-13, ninth session: IE2 goal celebration too fast (player report) fixed.**
  - Scene: after a goal, the match process goes Event3D (state 0, the "GOAL 1-0" 3D scene) -> 1 -> 5 -> **0x2B**
    (celebration, bottom screen) -> 5 -> 0x65 -> result screen. State 0x2B (like 0x23/0x29/0x3C) goes through the
    live branch of 0xAA6200, so LIVE set FLAG and it ran at 60 Hz updates. It ends on a countdown **[proc+0x10]**
    with `sub r0, r0, #1` per update in 0xB217DC (state dispatch: 0x23 -> 0xB21818, 0x29/0x2B -> 0xB219F0; the end
    writes state 5 at 0xB21A40, found by a watchpoint on proc+0xC). Fix: both are DEC_SITES (`T_PR10A`/`T_PR10B`)
    in ie2_match.py. IE1 has the same function at **0xB83048** (0xB83080, 0xB83234): same two DEC_SITES in patch60.
  - A/B from the player's mod-on state (`ie2_celebration_mod60.cst`): "orig" = load, write back the original of
    every word of the **old** word list (copy of `out/ie123/ie2_match.bench.json` taken before the edit), restore
    mgr+0x11904/0x11908 from SCALE2, FLAG = 0; "mod" = the same, then `ie2_match.apply`. Script kept in the session
    scratchpad only (pattern is short, rewrite it). Results (VBlanks): state 0x2B 74 orig / **73** fixed / 45
    before the fix; new bottom images in it 38 / 65. Event3D part 200 vs 188 (the known exit drift, session 5).
  - Cold boot of the rebuilt mod to an IE2 encounter: all 2148 ina_main2 words "mod", encounter after 1035
    VBlanks, 994 match updates at 60 Hz; last 60 VBlanks 51 swaps (60 in session 8, the match had gone elsewhere
    by then; not chased). IE1 cold boot (`"mash:A:3600,enc:20000,mash:A:2400,touch:160:217*8,-*400,mash:A:400,tap:50:220:600"`; without the
    Empezar touch it stays on the field): every word "mod" incl. 0xB83080/0xB83234, encounter after 4937 VBlanks, 950
    match updates at 60 Hz, 60/60 swaps.
  - Not measured: IE1 celebration (no IE1 bench state near a goal) and state 0x23/0x3C (what they are is unknown:
    probably kick-off/throw-in/half-time waits).

- **2026-12-13, tenth session: IE1/IE2 menus at 60; auto-repeat real-time; title, hexagon and pre-match analysed.**
  - **Why IE2's pause menu was at 60 and IE1's not.** The main loop (IE1 0xC1815C) calls, for each phase manager in
    its list, `mgr->vt[0x1C](0 = main screen, 1 = sub screen)`. Managers seen: 0x8615F64 and 0x8615EEC (always) and
    the phase manager: adventure 0x15646F20 (vt 0xC33FEC, dispatcher **0xB926BC**: runs [mgr+0x2C] main /
    [mgr+0x30] sub screen, `vt+0x18` then `vt+0x1C`), play 0x15647EE0 (vt 0xC32B38) in matches, a title manager on
    the title screen. In the field the sub screen is CSubAdventureScreen (the field: its FIELD hook sets FLAG); the
    pause menu replaces it with CSubAdventureScreenCmdMenu and the field update stops, so FLAG runs out. In IE2 the
    field keeps updating under the pause menu, so FIELD kept the gate open there. Full-screen menus (team change =
    CMainMenuScreenCharaSelect, etc.) replace the main screen ([mgr+0x2C]) instead of CMainAdventureScreenMap.
  - Class names: every screen class has a GetName stub `add r0, pc, #0; bx lr` followed by "iz1_C..."; the vtable
    pointer in objects is the address of the GetName slot (literal pointing at the stub). Event3D's update is at
    vt+0x1C (session 5 calls that slot "+0x1C" from 0xC33E84).
  - **Fix (MENU60, `IE_MENU60=0` turns it off)**: HOOKS["ADV"] at the dispatcher entry (IE1 0xB926BC, IE2 0xB3624C,
    same bytes; `cmp r1, #0` -> `b cave`, the cave repeats it and branches back): FLAG = 2 when the main screen's
    vtable is in a table: CMainAdventureScreenMap (field, pause menu, submenus) and the CMainMenuScreen* classes
    (ADV_VT1 in patch60.py, ADV_VT2 in ie2_match.py; wireless/tournament/movie screens left out). Story 3D scenes
    and mini-games of the adventure phase are not listed and stay at 30 as before. Vtable slots in the CRO cannot be
    patched: relocations rewrite them at load.
  - Measured (`menucmp.py`, first VBlank of each image orig/patched; `period.py`):
    | Scene | Result |
    |---|---|
    | IE1 pause menu open/close, submenu, Plantilla > Cambios, back (`walk.st`) | FLAG 2 every VBlank; slide/transition frames 1:1 (e.g. 275/275 ... 339/339 while scrolling the team list); each load after a press ends ~10 VBlanks sooner (top screen 41 vs 30, team screen 145 vs 135) |
    | IE1 Supertécnicas screen (3D model idle, `ie1_team.st` + DOWN DOWN A) | period 80 VBlanks in both, 40 -> 80 distinct images: real 60 at the original speed |
    | IE2 pause menu > Equipo (`ie2_f1.st`, save_ie2_1212) | FLAG 2, transitions 1:1, loads ~10 VBlanks sooner (88 vs 78) |
    | Static menu screens | identical (the bottom-screen pixel (359,0) toggles on each swap: tools mask it) |
    Loads finish sooner because the loaders advance once per main-loop pass (as Event3D, session 5); here the gate
    is not held at 30 during loads (no loader-busy signal found yet). Candidate if the player notices: code.bin bss
    0x2B4F04/0x2B4F58 count down by 4 per update during the IE1 pause-menu load.
  - **Auto-repeat** (held D-pad/buttons): main loop IE1 0xC17EC8 / IE2 0xBF3034, a halfword per button
    (IE1 0x8645578, IE2 0x85A2820), +1 per update, repeat bit (0x8609B8A / 0x8566472) when > 16, then 14: first
    repeat 17 updates after the press, then every 4. At 60 it was 2x (17 and 4 VBlanks). Now: + engine delta capped
    at 3 (`usat`), press sets it, repeat when > 33, back to 26 + delta (the loop's 0xFFFF mask is dropped to free a
    word). Measured, holding DOWN: original repeats at VBlank 3, 37, 45, 53...; patched 2, 36, 44, 52... (IE1 pause
    menu and IE2 field, input read one VBlank earlier). At 30 with load hitches (IE1 title) 69 vs 71: the cap keeps a
    long load from firing a repeat at once (without it: an extra repeat 10 VBlanks after the press). Affects every
    scene (matches too), in the real-time direction.
  - **Not done, hand-over** (each a session of its own):
    - **Pre-match / pre-duel scenes** (IE1 `enc.st`: main CMainPlayScreenEventDummy; `match0.st`: CMainPlayScreen +
      CSubPlayScreenActionMini "Condición para ganar / Empezar"). They belong to the play manager and the match
      process: with the gate forced open (`menucmp.py --force`) `enc.st` still draws a new image every 2 VBlanks
      at the original speed (offset ~11 VBlanks from the shorter load): the match logic outside live play/duels
      runs once per 2 passes, so FLAG alone gives nothing. Needs the LIVE60 treatment per match-process state (the
      event-script states before kick-off and before a duel): run them every VBlank with DEC on their per-update
      counters, like session 9's T_PR10A/B. Map the states first (state byte per VBlank, Lessons).
    - **Title screens** (IE1 `ie1_title.st`, save_ie2_1212, New 3DS): title manager (instance 0x15662520) uses the
      generic dispatcher 0xAC6360 (same bytes as 0xB926BC; IE2 0xA2F0B0), shared by the play manager and others,
      so a whitelist cave there must check the title screen vtables. Forced gate: the logo intro runs 2x (orig
      images 58, 116, 150, 210, 316 -> 49, 78, 95, 125, 171), menu cursor responses are 1:1. So the title needs
      the logo sequence's per-update counter found (`menuscan.py`) and DEC-ed, or the gate opened only after the
      logo intro.
    - **Hexagon game selector** (`ina_menu.cro`, maps at 0x00CA1000, 0x1A000 bytes, `states/ie2_menu.st`): forced
      gate = exactly 2x (patched VBlank f shows original 2f). Fixed-step, no delta in its loop found; per-update
      counters 0x08126600, 0x08126B70 (+1 per update) are written from code.bin (debug-core watch: blocks at
      0x1084FC and 0x169E94). Needs its own map: what drives the hexagon/logo animation, then halve per-update
      steps while a menu-specific FLAG setter keeps the gate open.
  - Bench note: `hook.assemble` runs the assembler in a subprocess; once the core is loaded, every fork takes
    seconds (huge mapped address space), so computing `patch60.patches()` after `make_emu` took minutes and looked
    like a hang (high system time). Compute patch words first (new tools do).
  - Cold boots of the built mod (`modboot.py`): IE1 `"mash:A:3600,-*60,X*3,-*120,A*3,-*60,A*3,-*200"` (field, pause
    menu, Plantilla > Cambios): all 2630 words "mod", last 60 VBlanks 60 swaps, FLAG 2. IE2 (`--ie2`, the documented
    script to the field + `"-*60,X*3,-*100,A*3,-*80,A*3,-*150"`, ends on the Equipo screen): all 2819 ina_main2
    words "mod", 60 swaps in 60 VBlanks, FLAG 2. Not pushed, not committed: player check on the Retroid pending
    (menus, holding a direction in menus and on the field, loading feel).

- **2026-12-13, eleventh session: hexagon game selector (ina_menu.cro) at 60.**
  - Map: the menu runs from the code.bin scene update **0x1763DC** (only the hexagon menu runs it; called through
    ina_menu's vt+0x24 0xCADC9C): [vt+0x50] (ina_menu per-state code), the code.bin **script VM 0x21BB48** (the menu
    logic: wait counter [ctx+0x25C] and script variables count updates, e.g. command 0x161340 "var += n"), 0x108374
    (counter 0x08126600), the **layout animation step 0x1633AC** (two lists [mgr+0x154]/[mgr+0x158], each entry
    0x1B1818 with dt in s0 = constant 1.0: frame += dt / [0x2A2738 = 60.0] * 60) and 0x14DD40. None of these run in
    the IE1/IE2 field, menus, matches or the IE1 title (LR logs).
  - Input: the script sees presses as edges made by the input task 0x15D2A0 -> 0x1BB3EC (current 0x2DD1AC vs previous
    0x2DD8D4; trigger words 0x2DD1B4/B8/C4/C8). With the script on every other update, presses were lost.
  - Fix (HEX60, `IE_HEX60=0` = off, code.bin only): 0x1633AC rewritten in place as one loop over both lists, dt from
    HSTEP (FLAG+0x24): 1.0 when the script ran this update, 0.5 otherwise; the freed words of the rewrite hold the
    HEX cave, called from the scene update in place of `ldr r0,[r8]` before the script VM call (scene 0x1763DC packed
    with compact.py, new code.bin mode COMPACT_CRO=0; the VM call made `blne`). The cave: FLAG == 2 at entry means
    the gate did not run (the game itself is at 60 while it loads, frame mode 0x402): script every update, dt 1.0,
    no input skip; otherwise HPAR (FLAG+0x20) alternates, the script runs on HPAR 1, and HNEXT (FLAG+0x28) = 1 after
    a script update makes the next update skip the input read (input cave in the freed tail of the packed scene,
    hook 0x15D2B4 `bl 0x1BB3EC`; the skip is consumed). FLAG = 2. code.bin's first page 0x100000-0x100FFF must not
    be patched: emu3ds finds the page table by it (an earlier input cave in the packed boot function 0x1005A4 broke
    `modboot`). (Session 12: emu3ds now matches only the page's first 0x400 bytes, so states saved with that early
    build load; keep caves out of 0x100000-0x1003FF.)
  - Bench (`menucmp.py ie2_menu.st --game 0`, save_ie2_1212): idle 300 VBlanks: every original top image at the same
    VBlank (patched 1 earlier), 60 vs 30 new images/s, the logo switch in step; D-pad (RIGHT/RIGHT/DOWN/LEFT): every
    original bottom image at the same VBlank (26/26 ... 264/264), 66 vs 34 images; touch IE2 twice: same up to the
    selection (148/148), the game's first image at 375 vs 377 (the load-time fix above; before it 448 vs 379).
  - Cold boot (`modboot.py "mash:A:1100,-*100,mash:A:1500" --ie2`): boots, hexagon 60 swaps / 60 HPAR flips per 60
    VBlanks, all 195 HEX words in memory, IE2 field reached, 2819 ina_main2 words "mod".
  - **Retroid**: holds an EARLIER HEX60 build (pushed on request ~20:10, code.ips 710 bytes: input cave in the
    packed boot function, slow game load after the selector; never cold-booted). The final build (HEX60 + TITLE60,
    code.ips 1315 bytes) passed both cold boots (end of part 2) but the Retroid was not connected: push it with
    `build_mod.py --push` before the player tests.
- **2026-12-13, eleventh session, part 2: IE1 and IE2 title screens at 60** (TITLE60, `IE_TITLE60=0` = off).
  - IE1: title manager 0x15662520 (ie1_title.st), main screen [mgr+0x2C] iz1_CMainTitleScreenInit (vtable 0xC3359C):
    state byte +0xC (0-3 intro, 4 idle menu, 5 fade-out after a choice, then the next screen), idle countdown to the
    attract demo [screen+0x28] (-1 per update in state 4, 0xB13B2C). Generic phase dispatcher 0xAC6360 (r1 = 0 main
    screen, 1 sub screen), fader method 0xAC6310 -> 0xB53B74 per screen per update. Logo layout list 0xB04ED4 steps
    with a constant dt 1.0 (literal 0xB04EFC).
    Fix: HOOKS TITLE (0xAC6360, main-screen call): title screen and state != 5 -> HPAR flips (1 at 30), FLAG = 2;
    TDT (0xB04EFC): dt 0.5 when DELTA is 1; TFADE (0xAC6320): on HPAR 0 updates with the title open, skip the fader
    step and undo the state-4 countdown (once: the method runs per screen). State 5 (per-update fade-out) stays at 30.
  - IE2: same objects, other code (only the dispatcher 0xA2F0B0 matches). Main screen iz2_CMainTitleScreenInit
    (vtable 0xC164AC), but the logo/sparkle sequence is timed by the SUB screen (0x15653190 in ie2_title.st: frame
    counter +0x1C, sub-state +0x20, step +0x1E that waits on the fader 0x085A27E8 + 8 * screen, 0xAEA7E0 per update)
    and the logo manager (main screen iz2_CMainLogoScreenDCBmp 0xC161B8) keeps updating under the title. Fix
    (ie2_match.py): TITLE (0xA2F0B0): main call as IE1 plus the countdown undo; sub screen and logo-manager calls
    return 0 on HPAR 0 updates; TFADE (0xA2F070, `bl 0xAEA7E0` in 0xA2F060): fader skipped on HPAR 0 updates while
    the title or logo screen is the main screen. The generic layout step 0x163F38 is not involved (dt 0.5 there
    changed nothing).
  - Bench (`menucmp.py`, save_ie2_1212): IE1 `ie1_title.st` idle + `DOWN/DOWN/UP/A` on Continuar: every original top
    image 1-2 VBlanks earlier (shorter load: 58/57, 116/114 ... 302/301, 311/310), bottom 146/144 (cursor), 294/293
    (A), 321/320; 60 vs 30 swaps; demo countdown identical (899/869/.../749 at 60-VBlank marks). IE2 `ie2_title.st`
    idle 400 VBlanks + A, DOWN, A: every image at the original VBlank minus 1-2 (106/105 ... 400/399; after A
    306/304, 330/329, 368/369, 412/411, 440/440); 59-60 vs 30 swaps. Before the sub-screen/fader fix the IE2 logo
    sequence ran up to 2x (222/163, 264/184).
  - Cold boots of the final build: IE1 `"mash:A:3600,-*60,X*3,-*120,A*3,-*60,A*3,-*200"`: every word "mod", 60 swaps,
    FLAG 2; IE2 `--ie2 "mash:A:1100,-*100,mash:A:1500,-*60,X*3,-*100,A*3,-*80,A*3,-*150"` (passes the hexagon and
    the IE2 title, ends on Equipo): 3734 ina_main2 words "mod", 59 swaps, FLAG 2.
  - Open: IE1 bottom fade-in at the start of the title (3 images at 57/58/59 vs 58/60/62) is still 2x (not the
    0xB53B74 fader; cosmetic, 6 VBlanks).
  - **Pre-match / pre-duel scenes (IE1 `enc.st`, `match0.st`), mapped, left at 30.** Play manager 0x15647EE0,
    update 0xAEFC28 -> generic dispatcher (call at 0xAEFC30). enc.st phases (VBlanks, A at 200): 1-222 main
    CMainPlayScreenEventDummy (0xC34AE8), no sub screen = the field dialog; 222 sub CSubPlayScreenPlayerIntro; 234
    main CMainPlayScreen (0xC34F04, then 0xC346BC) = "Condicion para ganar" panel sliding in (top) and the DUELO
    banner (bottom); 256 sub CSubPlayScreenActionMini = Escapar/Empezar/Menu (match0.st). With the gate forced open:
    the dialog keeps the original VBlanks (offset of the shorter load) but gives no new image (static field, text in
    steps), the panel slides 2x (top 308..338 every 2 VBlanks -> 266..281 every VBlank), the ActionMini buttons'
    pulse (6 images, the only moving part of match0.st) has period 14 instead of 28 (`period.py match0.st --force`).
    The current build already keeps all of it at the original timing (enc.st: every image at the original VBlank
    minus the load offset; match0.st: period 28 = 28). PRE60 (`IE_PRE60=1`, off by default) opens the gate for the
    dialog only: 60 swaps, not one more image, and it would also open it in dialogs during a match (the match
    process DEC/steps follow FLAG), so it stays off. Making the panel/banner/buttons smooth needs their per-update
    steps found (menuscan on enc.st 262-340: 0x149BE638, 0x0861306C, 0x086121B2/0x086124A4 +1 runs; the layout
    step 0x171860's dt literal 0x171888 is not it) and halved under a gate setter for CMainPlayScreen: a session of
    its own, IE2 after IE1.

- **2026-12-14, twelfth session: story-event pacing (player report after playing IE2 at 60 on the Retroid).**
  - Player states (Retroid slots 01-03, saved with the 2026-12-13 20:07 build, mod on): copies in `out/ie123/cst/`
    `ie2_1214_0{1,2,3}.cst`; clean bench states made with the new `notes/cst2st.py` (any build: compares code.bin
    text/rodata with `out/ie123/code.bin` and ina_main2 with a dump of a clean state, writes the originals back: 116 +
    2818 words differed = mod on): `ie2_s01.st` (pre-match formation screen of a mini-match), `ie2_s02.st` (team at the
    Deerfield statue terminal, dialog), `ie2_s03.st` (Inazuma Caravan, dialog before arriving at Parliament),
    `ie2_s03b.st` (= s03 + mash A 600: bus fade-out, Parliament pan), `ie2_s03c.st` (= s03b + 440: Parliament square,
    the team about to walk in). That 20:07 build had a cave in code.bin's first page, which broke emu3ds' page-table
    search: emu3ds now matches only the first 0x400 bytes of the page.
  - New tools: `abshot.py <state> "<script>" v1,v2,.. [--game 1|2] [--old] [--tag t]` original | patched screenshots
    at the same VBlanks (out/ie123/abshot/); `abdump.py <state> "<script>" lo-hi,... --tag t` per-VBlank memory dumps
    of both builds into numpy (`abdump.load(tag)`), for position/flag timelines.
  - **Bug 1, walkers stuck (slot 03 "the team should be further ahead, they talk from too far apart"; slot 02 "the
    team suddenly disappears"; followers lagging).** IE2 field actors: 24 entries of 0xD4 at 0x149C63D0 in s03c
    (+0x2C mode, +0x2D state: 1 wait, 2 walk (0xA42A00), 3, 4; +0x30 target, +0x84 position x/y/z fx32, +0x78 previous,
    +0xA0 speed, +0xA4 flags (0x08/0x10 set = hidden/frozen by the script, 0xA43A68 sets, 0xAE9620 clears), +0x5C id).
    Per-actor update loop 0xA43654 (field, delta): steps [field+0x18E8] (FIELD hook = 1). The script starts a walk at
    0xA42844 (state 2, target, speed); 0xA42A00 moves by speed * steps through the move check **0xAE3350**: when the
    step collides/slides (0xA3D23C nonzero, or actor +0xB9 bit 1) the step length (0xAE3140) is compared with
    [field+0x14] (shorter = "stuck", returns 4), 0xC8 and 0x5DC. Half-length steps at 60 fell under the threshold, the
    walk returned "done" on its first update (watch: state 2 at 0xA42870 then 0 at 0xAE31D0 in the same VBlank) and
    the script went on (next dialog, then flags 0x18 = hidden). Fix: `lsl r0, r0, #1` after the length (IE2
    0xAE34D8/DC in ie2_field.py, IE1 0xB4D5C8/CC in patch60 WORDS, found by the same 6-word pattern). Bench s03c: every
    walker now walks (actor 0: 22528 -> 14432, 704 per 8 VBlanks in both builds, ends within 88-146 units of the
    original); s02: the team walks off screen as in the original (before: stood still until ~1100, then vanished).
  - **Bug 2, fades 2x.** The screen fader (IE2 0xAEA7E0, state 0x085A27E8 + 8 * screen; IE1 0xB53B74, 0x08645540)
    steps once per update; called from the base phase manager's method (IE2 0xA2F060 / IE1 0xAC6310, hook TFADE from
    session 11) and from the adventure manager's copy (IE2 0xB36028 -> call 0xB36038, IE1 0xB924A4 -> 0xB924B4).
    FADE60 (`IE_FADE60=0` = off): both calls skip the step on odd VBlank counts (0x2B3AFC) while the engine delta is 1;
    the title keeps its HPAR rule. IE1 TFADE's non-title path branches into the AFADE cave (no room for a bigger
    TFADE: `layout()` now substitutes `@@<HOOK>@@` with an earlier hook's cave address). Bench: IE2 bus fade-out
    (s03b) black at VBlank 21 in both (before 11), IE1 `loaded.st` clubhouse fade 0x20 per 2 VBlanks in both, map
    images 8-13 VBlanks early instead of 29. Still shorter: the black hold during map loads (loaders advance per
    main-loop pass, as in sessions 5/10): IE2 s03b reaches the Parliament pan 39 VBlanks early (48 before).
  - **IE2 pre-match (player item 2): stadium flyover done, conversation left at 30.** `ie2_s01.st` is the formation
    screen; after B a short pitch shot, then "Saca el lapiz tactil" (passed by touching the bottom screen), then the
    flyover. `ie2_pre.st` = `ie2_s01.st` + `-*10,B*3,-*150,touch:160:120*4` (original build): main screen EventDummy,
    then **iz2_CMainPlayScreenEvent3D** (vtable 0xC16E8C) from VBlank 34 to 525 = the 3D stadium flyover (three camera
    segments), then EventDummy again with the conversation over a still pitch image (bottom screen, from 530). Match
    process 0x15656858 stays state 0 sub 0xD throughout.
    - Cause: the flyover runs in the same Event3D update 0xB2F82C as the special moves, but binds no anim entry, so
      the EVENT3D gate (anim entry 0 speed) never opened. `menucmp --force` showed the camera paced by the delta
      (conversation 518 vs 530 with everything forced, the 12 early = loading).
    - Fix **CAM3D** (`ie2_match.py`, `IE_CAM3D=0` = old rule): the rewrite reads the camera anim player
      [0x08566268] (r4 at that point; object 0x149C60A0): gate open while +0x1E4 (speed) != 0 and +0x1EC == 0.
      +0x1D8 segment index, +0x1DC current frame, +0x1E0 end frame, +0x1EC set at each segment end (flyover 203, 359,
      515; special move 311/314-326). Without the +0x1EC test the special move ran its tail (camera still playing
      after the character anim) at 60 and returned to live play 19 VBlanks early (with taps during the cutscene).
    - Measured `menucmp.py ie2_pre.st "-*700" --game 2`: top 236 images original, 469 patched, all 236 shared, each
      1 VBlank early; 30 vs 60 new top images per second over 60-480; the conversation's first image at 530 in both.
      Special move `duelab.py ie2_duel.st 420 "60-65:touch:50:220;150-155:touch:50:220"`: Event3D 179-338 vs
      178-337 (160 VBlanks both), live play 348 vs 347, 45 vs 78 new top images. Taps during the cutscene (240, 330)
      change its end in both builds (original 353, patched 339 new rule / 357 old rule): input-dependent, not pacing.
    - **Goal shot** (player report after the push: "the goal shot with only the ball going in runs at 30"): same
      Event3D screen, also camera-only. `ie2_goal.st` (= `cst2st.py ie2_celebration_mod60.cst --match`, starts inside
      it): camera segment 2 (end 0x3E000) plays VBlank 1-23 with no anim entry, +0x1EC set 23-35, then the "GOAL"
      anim (entry 0 + camera, 72-188), then state 1 -> 5 -> 0x2B celebration. `menucmp.py ie2_goal.st "-*300" --game 2`:
      CAM3D on 32 vs 19 new top images in the first 60 VBlanks (old rule 19 vs 19, i.e. 30), all 78 originals shared,
      then +2 VBlanks late (old rule -1..-4); celebration bottom images 212/214, 256/256. Covered by the pushed build;
      the start of the shot is not in the state (the player's state was saved inside it).
    - The conversation after the flyover (EventDummy, text over a still image) stays at 30: only the text typing
      would gain, and the text printer steps per update. Same for IE1's pre-match (session 11).
  - **Car-park scene (`ie2_s03c.st`) ran ahead at 60: fixed with VM30 (both games).** Side-by-side video in
    `out/ie123/video/parking_s03c.webp` (left original, right patch, bottom screen, VBlank 1-420, A mashed). No input:
    the walk is identical but 12 VBlanks early (the black map-load hold, known); the first box appears at 192 vs 214
    and its text at 211 vs 238 (text typing itself is the same, 1 step per 2 VBlanks). The other ~10-15 VBlanks come
    from the IE2 event script VM: a linked list of 0x2C-byte commands (status at +8: 0x1000100 running ->
    0x2010100 done; here at 0x156BDFAC..0x156BE2C4), executed by **0xA4A7CC-0xA4A904** (r7 = context, r6 = command;
    loops while [r6+0xA] != 0). Its waits are real time (`sub` of the delta [ctx+0x178] at 0xA4A8D8, e.g. the 28-unit
    countdown at 0x156BE144: 28 VBlanks orig / 29 patch), but every command that yields costs one update: commands
    0x156BE0BC/0E8/114 take 2 updates = 4 VBlanks each in the original and 3 updates = 3 VBlanks at 60; the script
    start, the box opening (11 vs 6 VBlanks after the countdown) and box-to-text (24 vs 19) lose the same way. With A
    mashed, the patch reaches each line earlier and ends one line ahead by VBlank 300. 
    - **Fix VM30** (`IE_VM30=0` = off). The VM's per-update step (IE2 block 0xA4FF18-0xA4FF58 inside a larger function: copies the
      delta [0x08566468] to [ctx+0x178], adds it to [ctx+0x168], walks the list with 0xAE28E8; IE1 **0xB4B268**,
      same block at 0xB4B27C with [ctx+0x174]/[ctx+0x164], delta 0x08609B80). Hook on its `ldr r0, =delta`: while the
      delta is 1, odd VBlanks leave through the function's exit (IE2 0xA50018; IE1 0xB4B368 with r0 = 1 "still
      running"), even ones run it with delta 2 (VMD = FLAG + 0x2C holds it for the original `ldr r0, [r0]`). The VM
      then steps exactly as at 30 (car park: command completions 161/163/167/171/175/203 orig vs 148/150/154/158/162/190,
      the same intervals, offset = the map load).
    - Measured, no input, `ie2_s03c.st`: first box 214 orig / 198 patch (192 before), its text 238 / 217 (211 before).
      Left: the map load (12-13) and the message window opening (box to text 24 vs 19 VBlanks: not a VM command, no
      per-update counter found in heap/bss; ~5 VBlanks per box). A pressed every 90 VBlanks: `ie2_s02.st` line/box
      events 36/34, 48/45, 224/221, 396/394, 576/574, 756/754; `ie2_s03.st` 2 early each; `ie2_s03b.st` boxes 72/52
      (47 before), 164/142 (125), 408/385 (368), 654/618 (596). One press on an even (330) and an odd (331) VBlank
      once the line is typed: next line 3 VBlanks later in the patch both times (4 / 5 in the original): no lost
      presses. IE1 `loaded.st` (A every 45 from 20, `menucmp --game 1 --old`): top images 292/285 ... 472/467 (5-7
      early; 292/279 ... 472/461 without VM30). IE2 field walk (`ie2field.st`, Old 3DS, RIGHT 60 then UP 60): 12504 /
      17728 vs 12520 / 17448, identical with VM30 off.
    - Rebuilt (code.ips 1315 bytes) and cold-booted: IE1 every word "mod" incl. 0xB4B27C, 60 swaps / 60 VBlanks, FLAG 2;
      IE2 all 3929 ina_main2 words "mod", 59 swaps, FLAG 2. **Pushed** to the Retroid (this build, VM30 + CAM3D).
  - **Special-move vs special-move clash looks accelerated (player item 3): open**, no state. Likely another
    per-update step in the match-process state that shows the two names colliding (find it with `duelab.py`-style
    state listing + `menuscan.py` once a state exists).
  - Regressions (bench): IE2 field walk (`ie2field.st`, RIGHT 60 then UP 60): 12504 vs 12520 right, 17575 vs 17448 up
    (+0.7 %), end positions within 32 units; IE1 and IE2 field 60/60 new images walking; IE1 pause menu (`walk.st` X, A)
    and IE2 pause menu (`ie2field.st`): every image in the original order, 1-9 VBlanks early (shorter loads; the IE1 top
    screen now 41/37, 47/39 instead of 41/30); IE1 title idle 330 and IE2 title idle 400 (save_ie2_1212): all images
    shared, constant -4 VBlanks (no drift).
  - Cold boots of the built mod (code.ips 1315 bytes, scripts of session 11): IE1 every word "mod" (incl. 0xB4D5C8/CC,
    TFADE 0xAC6320, AFADE 0xB924B4), 60 swaps / 60 VBlanks, FLAG 2; IE2 (`--ie2`, through the hexagon and the title to
    the Equipo screen) all 3659 ina_main2 words "mod", 59 swaps, FLAG 2.
  - **Pushed** (after CAM3D, rebuilt: code.ips 1315 bytes; IE2 cold boot again all 3659 words "mod", 59 swaps, FLAG 2;
    IE1 code unchanged since its cold boot). The player re-checks slot 02/03 style scenes (team walks,
    fades), followers, and walking along walls. Not committed.

- **Thirteenth session (2026-12-15): IE2 special moves froze between animations (regression of session 12, fixed).** Installed on the Retroid 2026-12-15 (`build_mod.py --push`, md5 checked; previous mod backed up locally in `out/ie123/retroid-backup-20261215/`). Waiting for the player's report.
  - Player report after the session-12 push: "the special moves, fine before, now freeze between animations while the
    sound goes on". Reproduced on the bench: `ie2_duel.st` with taps `60-65:touch:50:220;150-155:touch:50:220`
    (without taps the duel never reaches the special move), per-VBlank probe of the match state, the camera player
    ([0x08566268] +0x1E4 speed, +0x1EC segment ended), the delta and FLAG. Original: Event3D 179-337, +0x1EC set
    314-326. Session-12 build: Event3D 178-**370**, +0x1EC set 312-**359**, the tail at 30 and then 13 VBlanks with no
    new image (the freeze). Restoring single hook words on the bench: VM30 off -> Event3D 178-336 (cause); TFADE off
    -> unchanged.
  - Cause: the special-move scene is run by the same event script VM (IE2 0xA4FF18 block) as the story scenes.
    Stepping it at 30 while the match runs at 60 made it miss what it waits for at the end of a camera segment, so
    the next segment started late (it ended through a slower path). Making VM30 cadence-proof (run when 2 VBlanks
    passed since the last run, instead of even VBlanks) did not change it (Event3D still 178-370): the VM must keep
    the match's own per-update stepping.
  - Fix: VM30 only in the adventure phase (field, story scenes). AFADE (the adventure phase manager's fader call,
    once per adventure update) stamps ADVVB = FLAG + 0x30 with the VBlank count; VM30 runs at 30 only while
    VBlank - ADVVB <= 3, otherwise the VM gets delta 1 as before session 12. IE1 the same (its TFADE enters AFADE's
    cave past the 4-instruction stamp: `@@AFADE@@+16`). VM30's skip exit is now a direct `bne` (same CRO), so the IE1
    cave fits (code.bin/ina_main1 cave space is full: VM30 92 bytes in a 96-byte block). `cst2st.py` zeroes FLAG ..
    FLAG+0x34.
  - Measured: `ie2_duel.st` (taps as above) Event3D 178-336, +0x1EC 312-325 (original 179-337, 314-326); car park
    `ie2_s03c.st` (no input) first box 198, text 217 (as with VM30 in session 12); IE1 `loaded.st` (A every 45 from 20)
    top images 292/287 ... 472/469 (session 12: 292/285 ... 472/467). Bench note: the loading before a special move has
    lag frames (delta 3-8) whose position varies between runs, so compare durations (camera on -> +0x1EC), not
    absolute VBlanks.

- **2026-12-15, duel text (side session): team names cut in the duel panel ("Condicion para ganar").**
  - The "duel" is the random-encounter mini-match: top-screen panel with the condition text and two team-name boxes.
    With the translation every Latin letter took a full-width cell ("R a i m o n"), so "Los Virtuosos del Gol" wrapped
    and was cut ("Los Virtuo / del Gol") and "!Metele un gol al equipo rival!" ran off the box.
  - Text layout function: IE1 0xAB7D24 (IE2 0xA1F408), method +8 of the text manager vtable (r0 = manager, r1 unused
    style literal, r2 = ignored by the original, r3 = per-item style, stack: string, ..., buffer, box width/height in
    px). Manager fields: +0x14 letter spacing, +0x18 line spacing, +0x24 font (0 big, 1 small), +0x28 pitch override.
    Per character: advance sl = fixed pitch sb when sb > 0 (font table 0x264094 / style +8 / mgr+0x28; 10 here),
    else the glyph width (0xA897E0 -> code.bin 0x223D48) through the original proportional path (w / scale - 2).
    Wraps when x + sl > box width. Glyph widths (font 0 and 1, same units): i 2-3, l 2, r 4, u 6, a/e/o/s/space 7.
  - The fan translation patches this function (caves at the end of ina_main1, e.g. 0xC20EC4/0xC20ED8/0xC20FA0): its
    variable width only runs when the caller passes r2 = -1 (-2 = fixed 8), and only the callers it patched pass it.
    Passing r2 = -1 at the duel calls changed nothing (sb = 10 still wins). Its -1 formula moves each glyph inside its
    cell but keeps the cell (the uneven "Centr o campista ex cepcional" gaps in other screens come from there).
  - Patch (patch60 `TEXTW`/`NAMEK`, ie2_match twins, `IE_TEXTW=0` = off): TEXTW on `movgt sl, sb` (IE1 0xAB834C, IE2
    0xA1FA30): for bytes < 0x88 (ASCII and the translation's 0x81-0x87 two-byte Latin glyphs such as e-acute 0x83A0)
    except '/', digits and ':', sl = width + 1 (font 0) or width / 2 + 1 (font 1), capped at sb. NAMEK replaces the
    `blx ip` of the two name calls (IE1 0xBB5E50/0xBB5EF8 r2 = 0x31A/0x330, IE2 0xB6781C/0xB678C8) with a cave that
    sets font 1 and pitch 10 on the manager for the call and restores both (FLAG + 0x40..0x4C); IE2's callers leave
    the pitch 0, which sent font 1 down the squeezed original path ("Vrtuosos").
  - Bench (`abshot.py enc.st "-*199,A*3,-*218" 420 --game 1 --old`; IE2 `out/ie123/ie2_enc.st`, IE_SAVEDIR=
    save_ie2_1212, no input, VBlank 200): IE1 "Raimon" / "Pies ligeros" and the whole condition sentence in their boxes;
    IE2 "Los Virtuosos del Gol" whole in the right box with room to spare. Gaps tried: +1 natural, +2/+3 too wide;
    font 1 without the pitch override = too tight. Mod built on the v3.2 CROs (all original words matched).
  - **v3.2 (IE2) differs**: the translation's v3.2 ina_main2 branches out of this function at 0xA1F584 (`bne
    0xBFD710`: sb = 0, then 0xA1F640) and 0xA1F59C (font 0: `beq 0xBFD760`, r2 = -4 marker), changes 0xA1FB0C
    (`subge` -> `subeq sl, #2`) and patches callers (e.g. near 0xB0C99C, via 0xBFD770). In a cold-boot state with
    the mod (`ie2modenc.st`, scratch; IE_SAVEDIR=save_ie2_1212) the name calls go through NAMEK (lr 0xAC0C4C) but
    0xA1FA2C is never executed: the glyph loop runs elsewhere. Redo IE2 from a disassembly of the v3.2 file
    (`out/ie123/translation/romfs/cro/ina_main2.cro`, caves ~0xBFD700+); the bench dumps `ina_main1/2.mem` are
    v3.1 (IE1's v3.2 function was unchanged where TEXTW hooks, the cold boot proves it).
    The player reports v3.2 itself fixed the blog and the X-menu objective text but looks more aliased/blurry and
    sometimes drops the last letters (v3.2's font `import/sItxInazuma1.itx` and layout, not this patch). Player's
    IE2 save of 2026-12-15 20:40 copied to `out/ie123/save_ie2_1215` (IE_SAVEDIR) for that check.
  - **IE2 v3.2 findings (first pass; fixed in "IE2 v3.2 fix" below)**: loaded v3.2 ina_main2 dumped from a mod cold-boot state to
    `out/ie123/ina_main2_v32.mem` (mod words included). The glyph loop is the same (0xA1FA2C runs, our TEXTW `b` at
    0xA1FA30 is there) but these boxes arrive with sb <= 0: v3.2's 0xA1F584 -> 0xBFD710 sets sb = 0 and jumps to
    0xA1F640, past the pitch override (mgr+0x28), when the text-mode word [base - (0xFFF110AC - 0x24)] is nonzero.
    So TEXTW's fixed-pitch branch never fires and NAMEK's pitch 10 is ignored. Per-glyph log at the join 0xA1FB1C
    (`PAD=0x42FC00 CRO=2 lrlog.py <state> 0xA1FB1C 60 "-*60" "<reg seq>"`; r2 marker [sp+0xAC], r6 x, sl, char):
    the left name (r2 0x396) and the condition text (r2 0x17?) are full-width SJIS (lead 0x81-0x83), advances sl
    3-9 from the glyph width (sl == 1 path: sl = r0), x steps 9/9/4: the wide look comes from the full-width glyphs
    (letter centered in a wide cell) and/or v3.2's own handling, not from the fixed pitch. NAMEK does switch the font
    (names render small) but the gaps stay. Next: see how v3.2's variable-width (-1) branch narrows full-width Latin
    (0xBFD658..0xBFD6B4: sl = cell - (4*cell - 3*w)/8, glyph moved right), and either pass r2 = -1 at the IE2 name and
    condition calls (literal 0x396/0x3AC sites 0xB6780C/0xB678B8, condition caller lr 0xB5F88C) or hook the join to
    use sl = w + 1 and no recentering for lead bytes 0x81-0x83. Bench: `out/ie123/ie2modenc.st` (mod cold boot at the encounter, v3.2 CROs loaded) = modboot
    `--ie2 "...,enc:20000" <out>` (IE2 cold-boot script in modboot's docstring), IE_SAVEDIR=save_ie2_1212.
    `lrlog.py` now takes `PAD=` (cave outside the mod's code.bin PAD; hook.callers allows it).
  - **IE2 v3.2 fix (2026-12-15, second side session)**. Per-glyph log at the join 0xA1FB1C (scratch logger: char,
    sl, r6, slot [sp+0x38], marker, x0 [sp+0xD0], width [sp+0xE8]) showed the layout was already proportional
    (x steps = width + 1) yet the screen showed ~19 px per letter. Halving sl moved letters by only half the x change:
    screen step = dx + 10. Cause: every glyph gets its own sprite slot ([sp+0x38], grid of W/8 columns, entries of
    0x20 at r7) and the panel draws each slot at its grid origin, 8 units = 10 px apart. The original passes the
    position relative to the slot (r3 = 1.25 * (x - 8 * column), y = 1.25 * (y - 8 * row), 0xA1FC1C..0xA1FC6C), but
    v3.2's text mode ([base+0xEEF78] = 1: sb = 0, advance = raw glyph width, all unscaled) takes the absolute x/y
    (`moveq r3, r6` / `streq r8, [sp, #4]` at 0xA1FC80). So every letter got +10 px, and a name of more than 14
    glyphs (name box 112 units = 14 slots per row) went on in slot row 1 = one line down ("Los Plant / cha" was
    really "Los Plantaplan" + "chas" one row lower, at the continuing x). Callers: names lr 0xAC0C4C (NAMEK), the
    condition via 0xB0C8E8 (generic text-box routine, layout call 0xB0C9B0, r2 marker 0xB17) called from the panel
    function at 0xB67768; 0xB5F888 (r2 0x222) is another text, not the condition.
    Patch (`ie2_match.py`): PANEL = FLAG + 0x50, set by NAMEK (1, `namek_src(..., panel)`; IE1's cave is unchanged
    without the argument) and CONDK (2, hook on the `bl 0xB0C8E8` at 0xB67768, lr kept in PANEL + 4 because the
    callee reads stack arguments). CELL (0xA1FC7C, `cmp r1, #1`): in mode 1 with PANEL set, x = r6 - 10 * column,
    y = r8 - 10 * row, condition + 6 px margin (v3.2's leading narrow '¡' (0x83AC, width 2) sat on the box border;
    IE1 has the same, left alone). GAP (0xA1FA48, `cmp sl, #1`): in mode 1 with PANEL set and font 1, advance =
    width - 1 (font 1 widths carry 2 px of bearing: 3 px gaps against 1-2 px in the condition's font 0). Other
    mode-1 text is untouched (dialogs etc. may not draw by slot origin). Bench before/after:
    `out/ie123/abshot/ie2v32_panel_150.png` / `_400.png` (left current mod, right fix; script
    `shots.py`-style single run with all `bench_patches()` words written over `ie2modenc.st`).
    Not covered: a condition long enough to need two lines, and boxes with more glyphs than slots (the layout stops
    at the last slot: 0xA1FBC4 `bhi` to the end), not seen here.
  - **Player report 2026-12-15 22:00 (Retroid screenshots `out/ie123/retroid_shots/`), measured 2026-12-16: the screens
    are IE2, not IE1** (Caravana Inazuma, "Menu / Jugadores", team level 15). IE1 with v3.2 shows its own wording
    ("Ordenes / Plantilla", "Nivel / Jug") and no defect on the bench (`out/ie123/ie1v32_menu.st`). IE2 bench:
    `out/ie123/ie2v32_menu.st` (mod cold boot with the v3.2 CROs and the player's save, `IE_SAVESRC=save_ie2_1215
    modboot.py --ie2 "mash:A:1100,-*100,mash:A:1500,-*60,X*3,-*150"`): pause menu open + team status on the top screen,
    reproduces every reported gap. **None of it is the layout code; it is v3.2's font data.** Findings:
    - Top-screen status (layout function, logged with `notes/glyphlog.py`, IE2 draw step 0xA1FCB4): text is not in
      v3.2's mode 1 (the duel CELL bug does not apply): draw x = 1.25 * (x - 8 * column), same as the original.
      Names: v3.2 encodes its Latin letters and two-letter ligatures as codes >= 0x88 ("Mark" = Ｍ + 0x99DA "ar" + ｋ,
      "Jack" = 0xE66A "Ja" + 0xE253 "c" + 0xE04E "k") and its cave 0xBFD644/0xBFD7F4 (IE1 0xC20EC4) sends codes >= 0x88
      to a fixed cell (0xBFD658: font 1 = 8 units = 10 px) while single Latin letters get round(charW / 1.25). So
      after a ligature the next letter sits too far ("Mar k", "Ja ck", "To d"). Tried (LIGW, hook on 0xA1FB14 / IE1
      0xAB8430 sending >= 0x88 outside the -1 mode to the width path): "Kevin" and "Tod" right, but "Jack" overlapped
      ("Ja dk") because v3.2's own charW for those glyphs is wrong too ('c' 0xE253 charW 5 for 5 px of ink, Latin glyphs
      have ink + 2) and "Mar k" stays (0x99DA "ar" charW 10 for 9 px). Reverted; before/after in
      `out/ie123/abshot/ie2v32_status_ligw_try.png`. The "slant" of "Arietes Maniacos": its 16 glyphs overflow the 14
      slot columns, the last two go to slot row 1 and land 1 px lower (y = trunc(1.25 * (2 - 8)) = -7 + 10 px row
      origin, against 2 for row 0); "Titulo" measures level (bottoms all at the same row: the lowercase x-height reads
      as a slope when upscaled).
    - Pause menu labels and the Pasion/Amistad numbers are not drawn by the layout function but by code.bin's text
      writer 0x206654 (called every VBlank from 0x250398; GetGlyph via vtable +0x40, width from 0x223D48). The labels
      are proportional, and the gaps are INSIDE v3.2's word-piece glyphs: "Datos" = Ｄ + U+6979 "at" + U+8FE5 "os", and
      the "at" bitmap (FONT12) has 4 blank columns between a and t; "Jugadores" = U+8EEB + U+7B98 + U+8CCD ("re", blank
      columns between r and e) + U+5F0A "s". Same in the v3.2 and v3.1 sheets (not caused by fixfonts.py).
      Numbers ("1746P", "219P") use the writer's fixed-width mode ([writer+0x48], cell [writer+0x38], glyph centered as
      (W - charW) / 2 + left): v3.2's negative left bearings (U+FF11 '1': left -5, charW 4) cancel the centering, so each
      digit is left-aligned in a 9 px cell and the narrow '1' leaves a hole ("1 746P", "21 9P").
    - So the fix belongs with the font fix (`fixfonts.py`, outside the repo, archive.fa FONT12/FONT8): squeeze the
      inner blank columns of v3.2's word-piece glyphs and set their charW/glyphW to ink + 2 (the Latin rule), and give
      the fullwidth digits left = (charW - ink) / 2 style metrics for the fixed cells (check the proportional uses of
      digits: "Jugadores 13", dialogs). Needs the list of codes v3.2 repurposed (a blank-column heuristic also catches
      real kanji such as 川, 儿, 宀): take it from the translation's text tables or by diffing against the untranslated
      Japanese font. Done 2026-12-16 outside the repo (see Current status). Two attempts made things worse:
      changing charW (v3.2 applies its own per-pair offsets: "Inve ntario") and touching FONT8 (its pieces sit in
      fixed cells).
    - Tools: `notes/glyphlog.py` (per-glyph log at the layout draw step, `--ie2`, `--patch` = current sources' words
      over the state, `--shot`; cave in the dead code.bin POOL 0x235000 because a cave in the ring's own bss page made
      the JIT recompile on every store = the run hangs), `notes/memdump.py` (CRO dump as loaded: `out/ie123/
      ina_main1_v32.mem` = IE1 v3.2 + mod), `modboot.py` takes `IE_SAVESRC=<save dir under out/ie123>`. Fonts in RAM:
      `out/ie123/font/tools/fontram.py` with ver "layer" (the fixed sheets); blanking them blanks every text, menus
      included (all of it is font-drawn).
  - Not covered (other renderers, TEXTW does not touch them): letter-spaced names in the pause/status menus ("Ma rk",
    "1 3 1 8 8 P") and the DUELO banner's player tags; the translation's -1 mode gaps. A session of its own.

## Inazuma Eleven 3 (2026-12-24, bench only)
`notes/ie3.py` holds every word; `build_mod.py` puts them in `romfs/cro/ina_main3ogre.cro` (`IE_IE3=0` leaves the file out). 120 build
20479 words with matches, 60 build 2213 (most are functions packed by `compact.py` to make room). In the 60 build the gate keeps matches at 30.

**Order of work (the player's choice, 2026-12-24)**: 60 and 120 together, one area at a time (field, dialogs, menus and title, matches, duels,
special moves): each site gets its 60 and its 120 value in the same pass, from `ie3.py`, and both rates are tested before the next area. The
60 build stays correct on its own: the 120 one is built on it and it is the fallback. The Ogre first, states made there; Spark and Bomber run
the same CRO, so a short check of a field, a menu and a match in each is enough. Exception: the match hooks only matter at 120 (pictures in
between, logic at the original 30), so the 60 build has none.

**One CRO, three versions.** Spark, Bomber and Ogre all load `ina_main3ogre` at 0x939000 (size 0x352000, code 0x939180-0xBD4F48, data
0x87EB000, bss 0x87EF034). It is IE2's engine recompiled: `align3.py` aligns the two (243482 words, 22431 literals, cached), so an IE2 cave
is translated address by address; `MANUAL` in ie3.py has the few the alignment misses.

**Addresses**: delta 0x87EB378; camera manager 0x87EB120; node manager 0x87EB260; match camera 0x87EB3DC/3E0; match manager = heap object,
pointer at [0x87EB0FC] (fixed address in IE2); main loop 0xBC8554 (delta test), 0xBC84B4 (forced delta), 0xBC76A4 (auto-repeat); 2D layers
0x87F7790; event animations 0x87EB140; fader 0xAA2D94, its data 0x8811080; text window 0x87FB378; adventure manager vt 0xBF83C8, dispatcher
0xA287A0, object [0x87EB4CC]; title manager vt 0xBF6F64, dispatcher 0x964DAC; field update 0x97EEF4; object of the player list = heap, glow
counter at +0x8BC4.

**What differed from IE2**
- The script VM has three copies of its update: 0x981550, **0x992270** (the field scenes of IE3 run here) and 0x996D20. With only the first
  hooked a scene ran 34 refreshes ahead at 120. IE2 has the other two as well (0xA54A90, 0xA560AC), never seen running.
- A hop (script command 0x3067, height [obj+0x30], 0x969FEC) with 0 steps in the pass ends at once, so four gestures of 14 refreshes took 2
  at 120 and the scene ran 50 ahead. Found by listing when each script command starts and ends in both builds.
- Menu counters of one step per update: glow of the chosen row (`mod 15`, period 30 refreshes, was 15 and 7.5) and the wait and repeat of a
  held touch (7, 10, 15 or 30 updates, then every 5). `pace_hooks` in ie2_match.py, for IE2 and IE3; `IE_PACE=0` turns it off.

**Measured** (original / 60 / 120, in refreshes of 1/60 s)
| Place | Result |
|---|---|
| Field, walking | new pictures/s 22-30 / 36-60 / 120 while the camera moves (66-110 counted the start and walls, see "Matches of IE3"); same place at the end within 3 %, 60 and 120 end in the same place |
| Scene with two dialogs, A | boxes on at 166, 452 / 162, 448 / 160, 446; text grows at the original speed |
| The same by touch, taps of 6 and of 40 | one box per tap in the three; 4-6 sooner than the original |
| Pause menu: 20 presses over players, objects, strategies, data, resources, save | same final picture after every press; answers 1-3 sooner |
| Spark and Bomber, first field: about 4 s of walking | bottom screen 30 / 60 / 82-107 new pictures/s; legs within 3 % of the original, 60 and 120 end in the same spot |
| Spark and Bomber, pause menu, 10 presses | same final picture (at most 0.42 % of it differs, moving things); answers 1-4 sooner |
| Player list, page arrow held 6-60 | same page after each |
| Glow of the chosen row | rises every 30 / 30 / 30 |
| Title | 5 new pictures/s in the three: almost a still picture |
| Cold boot of the built mod | 120: all words in RAM in the three versions; Ogre from the selector to the field with a new game. 60: Spark up to its title |

**Stays at the original rate**: matches in the 60 build; title, logo and name entry (still pictures; the hooks of IE2's title are not ported).
The glow steps 30 times a second also at 120.

**Not checked**: the hold delays of a touch in IE3's own screens (none of those opened uses one; the shared code was measured on IE2's technique
list); a purchase carried to the end with a technique; other fields than the first of each
version; a scene in Spark and Bomber; the fades against the original frame by frame; anything on the Retroid. For matches, see below.

**For 16:9 (not started)**: the field is on the bottom screen and the map on the top one, as in IE1 and IE2; bag at the top right corner,
pause menu at the left, points panel at the bottom right.

### Matches of IE3 (2026-12-24, 120 build only)
**Opening one by program** (no walking, no save): `team3.py <field state> <out> 2,3,10 60` gives the first field a team, then `startmatch3.py <state>
0x66 <out> "<script>"`. States of the first field of Ogre, Spark and Bomber all take it.
- Map screen = [[0x87EB4CC]+0x2C] (vt 0xBF8420), state byte +0xC, switch at 0xA2BED8: 0xD walking, **0xB random encounter** (set at 0xA29C2C by the
  encounter update 0xA299D8, `rand(100) < rate` at 0xA29BBC), 0xC battle after a countdown (needs a map event; refused on this map), 0xA leaves for the match.
- Map info 0x8800374: +0x5A0 bits 1 encounters on, 2 allowed; +0x5A1 rate; +0x5BB0 rival table (5, then seven pairs of id and weight, a record of
  `rpgencountf.dat`; a map without encounters has none, so the script writes record 0). Seven equal ids give a single rival and the clock never starts.
- Players: manager 0x8805F54, squad +0x40C (16 u16), starters of a street match 0x8806420 (4 u16); "a player joins" 0xA98A98(manager, team,
  id, place, level, 0, 0); owned records [0x87EB390], lookup 0xAC0CB0(id). The player who leads the squad list is the one on the pitch.
- Id 0x66 = first goal wins. "Empezar" at touch (160,225), then a tap where to kick. The duel comes about 330 refreshes later. Player 2 (Nathan) at
  level 60 has a dribble move: lightning (160,217), move (60,222). The hero (0x9A6) and ids 3, 9 and 10 have none there, so the lightning does nothing, also in the original.
- The starters need a place too: bytes +0xA..+0xD of 0x8806420 = 1, 2, 3, 4 (0xAB4528 skips a starter whose place is 0). Without them only one
  of the four is loaded, in the original as well. `team3.py` writes them since 2026-12-25: 4 against 4.

**The port** (`MATCH120`, `MATCH_SUBS`, `EVENT3D` in ie3.py). IE2's caves with addresses translated. What differs: the match manager is a pointer
[0x87EB0FC]; newest replay entry +0x1E8 (IE2 +0xC70; recorder 0xAB0514); line owner in the process +0x30 (+0x28); the player's work block
+0x88 (+0xEC), its position block +0x84 (+0xE8); CNTA counts in r2; the 3D event update 0xA1DA40 calls 0xA42700 and 0xA42860 (match clock: [manager+0x598]
+= 12 per update, 30 = one second), IE2 only one routine. Its literals are checked when it is assembled: a wrong offset stopped the clock during
duel scenes without any other sign.

**Pulses of a duel (three games)**. The sheets of the 2D layer (IE1 0xB4DD38, IE2 0xAE4ED0, IE3 0xA9C860) take a quarter of a step per picture since
STD/STE ("Sheets that a screen steps itself"). The match process calls that routine once per update only (R_B4DD38 / R_BANNER), so in a duel they took a
quarter per update. Now that call marks WHOLE (0x42F7B4) and STQ gives the whole step. Period of the pulsing pixels, original / before / now:
IE1 28 / over 100 / 28; IE2 28 / over 100 / 28; IE3 text 28 / 112 / 28, buttons 26 / 104 / 26.

**Measured** (original against 120; refreshes of 1/60 s)
| What | Result |
|---|---|
| Play, The Ogre, 4 runs with different touches, one with a drag | 167, 153, 144 and 142 updates (players, ball, camera): all equal, 0 shift; 30 -> 120 new pictures/s |
| Play, Spark and Bomber, about 10 s each, up to a duel | 70 and 71 updates of ball and camera: all equal; 30 -> 120 |
| Match clock | stops for the duel at 343 in both; end of a duel scene after 71 steps in both (3 original runs); special move 144 / 145 |
| Duel scene, special move | 30 -> 112-118 and 119-120 new pictures/s; same winner; scenes 2-8 shorter in all, in the loads (originals vary by 1-7) |
| Whole match | duel, shot, goal 0-1, notice, back to the field: same in both; ends about 21 earlier of 700 (loads) |
| Way into a duel | 120 until play stops, then only the load holds the picture (as the original) |
| Special moves menu | whole, slides in at 120 |
| Drag on a player, tap on the pitch | obeyed the same, same path; the start of the line goes 215 pictures without a swing and rests while the player rests |
| Final matrices (`gpulog.py`) | play: 25 objects, 0 uneven; special move 1 % uneven (original 4 %: the camera's own shake) |
| Touch bit 0x4000 of the stylus picture, taps of 4, 8 and 30 | one per tap in both |
| Field, camera moving | 704 of 704 pictures new; those without a new one are the player against a wall: nothing was missing |
| IE1 and IE2 outside duels, old words against new | same pictures (240, 240 and the 179 before the duel) |
| Built mods | 60 build byte for byte as before; 120 cold boot: all words in RAM in Ogre, Spark, Bomber (20479), IE1 (25589) and IE2 (26222) |

**Stays at the original rate**: pulses, gauges and sprite frames of a duel (30 steps a second).
**Not checked**: see the second round below.
**Tools**: `team3.py`, `startmatch3.py`, `run3.py`.
**Lesson**: a rule "a share per picture" must know who calls: compare the period of what blinks in every screen, not only in the one that was fixed.

### Matches of IE3, second round (2026-12-25, 120 build)
**A later save** was tried and is not accepted: the game offers "Continue" and then says the data is damaged, in Bomber and, renamed, in The Ogre. Its
own checksums are right, but its layout is another edition's (block 0x5A28 instead of 0x59C0, header 8 bytes longer). Not converted. All below is
with the bench team of 4 or 15 players.

**Opening places**: 11 a side = `startmatch3.py <state with 15 players> 6 ...` (games.dat ids 3-0xD are 11 a side, 0x65... street matches): stylus picture,
way into the stadium, formation, kick-off. Id 6 follows a script (dialogs, a team tactic, a goal), so there is little free play in it. Players and ball are placed with
`run3.py --at clock:addr=value`: positions 0x88241D4+0x20*i (0-3 ours, 4-7 rivals in 4 against 4; x, y in 1/4096), ball 0x880CA40. Shops, equipment:
`screen3.py`. Bomber duel with a move: starters 2,3,4,10, the second one (id 3) placed next to the rival with the ball, lightning (160,217), move (70,217).

**The original does not repeat itself**: the same state and touches give two versions of a match, apart from update 56 on. A difference counts only against several
runs of the original; a run equal to one of them is strong evidence.

**Measured** (original against 120; refreshes of 1/60 s)
| What | Result |
|---|---|
| Pass to a player, to a space; two players dragged | 157, 165 and 146 updates, all equal; 30 -> 120 new pictures/s |
| Our shot, prompt and strength bar | same prompts, 115 updates, equal up to the original's own fork; scene 30 -> 112-120 |
| Special shot (Ogre) | same order of scenes, 119-120 |
| Goalkeeper prompt, save, the goal after it | play up to it equal to a run of the original for 158 updates; same result |
| Special move in Bomber | match equal; every picture of the original's scene is in the 120 one (difference 0.0), about 6 earlier from first to last: the load |
| 11 a side: stylus picture | taps of 4 and 30 accepted in both, on release |
| 11 a side: way in, dialogs, team tactic, special move | same order, 119-120 |
| 11 a side: match menu (formation, pick, back) | 191 pictures compared, all present |
| Text windows | letters at the same pace (74 refreshes); the window is ready 7 or 8 refreshes earlier (states of one pass each) |
| Player list with 15, holds, swap, info pages | 329 of 345 pictures present; the rest during page changes with a load |
| Bag, formation, records | 506 of 508 |
| Shop: amount held, list held, purchase and giving it; shop of techniques | 290 of 295; 106 of 106 |
| Equipment: change of player, list, options | 239 of 243; the 3D figure 30 -> 90-106 |
| Encounters, walking 1800 refreshes, rate 1 | 28 dice each; battle at 504 / 503 (rate 25), 164 / 166 (rate 100) |

**Fault: encounter dice (three games, 120 only)**. The timer [map screen+0xE0] is even and fires below 0, so with steps of 2 at -2; steps of 1 fired it at -1: every 61
refreshes, not 62. `cmp r0, #0` -> `cmn r0, #1` at IE1 0xB9392C, IE2 0xB376CC, IE3 0xA29B94. Measured after it: IE3 121, 183, 245... in both; IE2 7, 69, 131 in both.
**Fault: held button in IE3 (60 and 120)**: first repeat after 33 and then every 7; now 34 and 8 (0xBC76A4-0xBC76C4), as the original and as IE1 and IE2.

**Files**: `code.ips` of both builds and the 60 build's IE1 and IE2 files byte for byte as before. The 120 build's IE1 and IE2 files: one word, but `compact.py` then places the
caves elsewhere (2750 and 949 bytes). Old and new words give the same pictures in an IE1 match and an IE2 screen (252 and 328); in an IE1 scene and the IE2 field they
differ no more than the old words run twice.
Cold boot of the 120 build: all words in RAM in Ogre and Bomber (20480), IE1 (25470) and IE2 (26193, save loaded).

**Not checked**: the T and ST icons (they answer nothing in the scripted match: before the kick-off in both, before "Continue" and before the kick in the original); free play 11 a side; penalties,
fouls; a special move in Spark; the encounter dice in IE1 (same code as IE2, no field state in this bench's format); the Retroid.
**Tools**: `encount3.py`, `screen3.py`, `tour.py`.

### Changes in IE1 and IE2
- IE1 0xAC9A7C and IE2 0xA32914 (120 build only): the hop above. One byte each.
- IE2, both builds: five glows and five held-touch counters (`PULSE2`, `DELAY2`, `HOLD2`). Hold counter of the technique list after 20, 40 and
  60 refreshes held: original 7, 17, 27; 60 build 8, 18, 28; 120 build 9, 19, 29; before the fix at 120: 17, 37, 57.
- The new caves moved packed functions, so 4181 (120) and 3313 (60) bytes of `ina_main2.cro` differ. Compared with the words before
  (`regress.py`): a scene at 120 576/576 equal pictures; field at 120, live match at 120 and at 60: no more different than the old words run
  twice, and the same match clock.
- `code.ips` of both builds and IE1's file of the 60 build are byte for byte the same as before.
- Not checked: a hop on screen in IE1 or IE2; whether IE1's lists have the same fault (its code has no such counter; the 30-update wait at
  0xBC69E8 was not looked at).

## The speaker's portrait behind the name plate in 16:9 (2026-12-25, FIXED, emulator unchanged)
Seen by the player in story dialogs: the portrait stands under the name plate. **Only in the two 16:9 mods** and only since IE3 got its pause panel (commit
9444134, packages `ie123-16x9-ie3*-20261225`); the original, the plain 120 mod and the package before (`...-final`) are right.
- Cause: `LABP` (code.bin 0x1A0730) moves the pictures of the left players of the pause panel 32 px. It knew them by a width of 64 and an x of 17 to 19; IE3
  needed 20, and the portrait of a dialog is a picture of that kind there too, so it was moved to the right, under the plate.
- Fix: it acts only while `MENUON` holds a code.bin address, which the world mark writes only under the team panel (IE1/IE2 `WORLD`, IE3 the VBlank count).
- Only `code.ips` of the two 16:9 mods changes (25 words).
- To see it: IE2, talk to a story character (plain townspeople have no portrait). Dialog object: argument of 0xA373CC; +0x5C and +0x138 = left and right portrait
  (+0xCE phase, +0xCF on), +0x39 the plate's side. Copying one over the other puts the same face at the right or at both sides.

| Checked on cold boots of the fixed mods (bench, software renderer) | |
|---|---|
| IE2, talk with a face at the left, at the right, at both sides, sliding in | placed as in the original |
| IE2 with the overworld-only 16:9 mod, talk and pause | right |
| IE1, story dialog after loading the save (3 lines) | face left of the plate |
| IE3 (The Ogre), new game to the first field, 3 dialogs with a face | face left of the plate |
| Pause panel in the three games, every step while it opens and closes | faces in their frames, in IE2 as in the build before |
| IE2, from the talk into the match | right |

A face at the RIGHT (the player said "the right side"), with the faulty build, the original and the fixed one: a new speaker sliding in there, the same without sliding,
another expression, both sides at once: the same place in the three. The faulty build moves only the left speaker's face, to the right, and the plate covers its
right part. The first delivery (mods of `ie123-zip-final-20261224`, core built just before 86b71c3d8) is right at both sides. The box does not slide out: it is gone within 8 steps.

**Not checked**: the Retroid; a real scene with a speaker at the right or with two (only the copied face); Spark and Bomber (same code); a dialog in a match.
**Lesson**: a cave in code.bin that knows a piece by its size and place needs the state too (which menu is open): the same drawer serves every screen. And moving a
state from one build to another (`ov3.to`) missed a page of code.bin: judge a change of code.ips from a cold boot.

## Inazuma Eleven 3 in 16:9 (2026-12-25, `IE_WIDE=1 IE_WIDEMATCH=1`)
**What was needed** (`ie3.py`)
- `WORLD_3`, last thing ADV3 does: `patch60.world_text` with main 0xBF8420, sub 0xBF6CC0 (map) or 0xBF9F54 (pause panel), count of windows 0x8823FF4.
  Under the pause panel MENUON points to VBL_COUNT and not to WORLD: by that LABT knows it is IE3 (its number of players starts at x 335, not 322).
- Culls of the world's characters 0xAABA00/04. `MATCHW_2` with 0xBF7A18 (play) and **0xBF8D70** (look at the teams). Touches 0xA06CA0, 0xA06CE8, 0xA06D00,
  0xAE6DD4; "no last point" 0x9F39A4-B0 and 0xAE211C-28; sprites 0xAA8F1C-28; marks and arrows 0x95D398, 0x95E524, 0x95E8D4, 0x95EA04, 0x95EB8C.
- Shared: LABP takes portraits at x 20, LABT keeps the word "players" whole (IE2's was overlapped too). `widescreen.txt`: `menu_left` up to x 190 and
  `menu_left_low = 0 0 145 240`, a new area of the emulator (81734a133): IE3's submenus are wider and reach beside the points, and one draw
  holds the text of several rows. An older emulator ignores the line and leaves those rows where they were.
- **`align3.py` was wrong for a class**: IE2 0xC179E4 is IE3 0xBF8D70 (18 equal methods), not 0xBF726C. `INTRO_2` of the plain 120 build used it as well; it is
  now in `MANUAL`. Pace of the way into a street match, original / before / after: the band settles in about 30 steps in all.

**Measured on the bench** (New 3DS mode, emulator core of 81734a133)
| What | Result |
|---|---|
| Cold boot, new game of The Ogre up to the first field | 21294 of 21294 words of the mod in RAM; scenes, dialogs and fades in 16:9 |
| The Ogre: walk, map, sign, goal, bag, pause menu and its four submenus, players' list, shop and back | right |
| Street match: bolt, banner, look at the teams, play, 3 duels, two 3D scenes, a shot to block | right; panel whole in 4:3 |
| Match of 11: look at the teams, kick-off, dialog over the pitch | right |
| Touch at x -30 / 345 / 160 (3DS px) | kept as -33 / 284 / 128 (DS px) |
| Spark and Bomber: field, pause menu, street match up to a duel; leaving a match and back to the field | right |
| IE1 match, IE2 match, IE2 field: delivered build and emulator against the new ones, 150 pictures each | 0 different |
| IE1 and IE2 pause panel; cold boot of IE2 with a save | right |
| APK in a local Android emulator | installs, opens the game, 0 crashes in a minute |

**Second round (2026-12-25), points left unchecked**
- Special move in a duel (Bomber), the way back to the pitch, winning, results and back to the field: same order as the original, in 16:9.
- Goal of the rivals: shot, goal, count, "lost", back to the field with its notice: right. Our shot saved: right. Our own goal: not seen after three
  ways of shooting (always saved); it is the same scene as theirs.
- Banner in the corner at the start of a street match: fixed (five constants, 0xAE30F0..0xAE3630: it waits at tile 64, not 32). Of 250 pictures
  only the 7 with the fault change. IE2 never showed it: its slide starts before the fade.
- Fields: walked end to end in the forest of Bomber and the town of Spark, and all round the first street of The Ogre: map, dialogs and menu right.
- A door: see the third round.
- Build of this round: only `ie123-120fps-16x9-partidos/romfs/cro/ina_main3ogre.cro` changes, md5 9a935e4b0e947764e4b313bb68d5b6c1.
**Third round (2026-12-25): later maps and still pictures**
- **Any map by program**: `map3.py`. The exits of a map are at the map info 0x8800374 + 0x4494, stride 0x78 (name +0x2E, arrival +0x50); 0xA68F78 tells whether
  the player is inside one. Making it answer 10 for half a second takes the player through the first exit, wherever its name leads.
- 14 places at 120 and in 16:9, 750 steps each (walk in four directions, pause menu): mr02b02, mr02b08, mr09b01, mr10b01, mr16i10/i13, mr16i21, mr20b01, mr20b04,
  mr20i01, mr26b01, mr26b02, mr34b01/b11, mr88b01, mr88b40. Several exits and stairs were crossed on foot on the way. World, map, names, characters and menu right. New
  pictures walking: 60 of 60 steps (original 15 to 30). Three of them (mr20b01, mr10b01, mr09b01) against the original: same place at every stop.
- **Still pictures**: all go through 0x9742AC (manager, slot, name), as 0xA3A014 in IE2. The opening of The Ogre uses it six times. Real ones and forced ones (title
  `pdn_t01`, photo `c3t0101`, referee `gmdn_f02`, result `gmdn_v00`): none stretched; the referee's strip reaches both edges, a photo keeps its shape.

**Matches of IE3, half done (2026-12-25; stopped for the portrait bug)**
- Seen right at 120 and in 16:9: a goal of ours (the rivals' keeper, player 4 of 0x88241D4 + 0x20*i, moved away), celebration, win and results, same steps as the
  original; a rival's special move and goal 11 a side, a blocked shot with its move; free play and duels 11 a side (match id 5) against the original; end of the
  first half with its band. The T and ST icons answer nothing before the pass in both. Half time: write [0x87EB0FC]+0x598, 0x88092E0 and 0x88092E4 (30 = a second).
- **Real story scene with faces at the right (IE2, new game: the street before the first field)**: left face, right face and both at once, with the plate
  changing sides, against the original: same places, both on their own side. The house scenes before it and the story photo (kept in 4:3) are right too.
- The film of a new game of IE2 ends in black for ever on the bench **in the unmodded game too** (7000 steps); START skips it. Not a fault of the mod.
- Special moves: one in Bomber (duel, choice, 3D scene, return, win) and one in Spark (street match 0x66, the rival's, then the duel for the shot): right.
- **A foul of IE3 by program**: 11 a side, a duel in defence, right-hand option (sliding tackle), with the dice fixed for 260 steps: generators 0x87EF040 and
  0x87EF058 (state, multiplier +8, increment +0x10, 64 bits each) with multiplier 0 and state and increment high word = v * 0xFFFFFFFF; v 0.001 to 0.04 is
  a foul, 0.5 a win. Moving ball (0x880CA40), our nearest player and the rival to (298, 650) during the first 40 steps makes it a **penalty**.
  In 16:9 against the original: fall, fade, referee's band to both edges, the word, fade, look at the teams with its two buttons, the choice of where to
  dive, kick, save in 3D, back to the pitch with its dialog. Same order and same places; every fade covers the whole width.
- **Half time of IE3**: talk, fade, statistics, fade, band of substitutions, look at the teams; same as the original (both wait for a touch at the band).
- **Foul and half time of IE2** (first 11 a side match of the player's field): same trick, generators 0x85696D8 and 0x85696F0, v 0.01 in any duel; half time by
  writing the clock 0x8593A88 / 0x8593A8C (30 = 1 s; the half ends some 31 minutes in). Foul fade looked at every 4 steps: whole width, band to both edges,
  the word crosses from edge to edge. "Descanso" is a closed box that does not reach the edges of the original's 4:3 picture either. Talk with faces at both
  sides, statistics, second-half look at the teams: right. The stray letters in the names of the formation screen are in the original too.
- Not checked: a penalty of ours, a penalty in IE2, a shoot-out, a move of ours in Spark, offside in a real match, the end of a match of 11.

**Not checked**: the Retroid; the lists of the submenus one by one; the other maps; Spark and Bomber from a new game (they were still in the opening film).
**Lessons**: the state of a selector carries the mod's CRO it booted with: make it again for each build. A translated vtable must be compared by its
methods. In the bench the 16:9 picture has 225 lines, so a touch at game y needs y * 0.9375.

## Plan: Inazuma Eleven 3 in 16:9 (2026-12-25, DONE, kept for its table of addresses)
For somebody who starts from zero. Nothing of this is in any build: `ie3.py` strips `bl @@MATCHW_2@@`, and with IE3 running the flags stay stale, so
the emulator leaves its layout alone. The emulator should need no change: it only follows flags and the lines of `widescreen.txt`.

**Order**: 1 world flag, 2 characters at the ends, 3 map and pause panel in 4:3, 4 bag and pause menu at the sides, 5 match flag, 6 match sprites and
touches, 7 look at fades, pictures, panel and duel texts. The Ogre first; then one field, one menu and one match in Spark and Bomber (same CRO).
Commit after each step.

**Sites** (IE2 -> IE3 by `align3.py`; read the instruction in both before writing a word: only the translation was done)
| What | IE2 | IE3 |
|---|---|---|
| Adventure dispatcher's return, where WORLD is stamped (hook `ADV`) | 0xB36250 | done: end of cave ADV3 (0xA287A4), `WORLD_3` |
| vt map screen, main / sub | 0xC17188 / 0xC15EBC | 0xBF8420 / 0xBF6CC0 |
| vt pause panel (sub) | 0xC185E0 | 0xBF9F54, done |
| Count of open menu windows (MENUON points to it) | 0x85B2D7C | 0x8823FF4, right: 1 with the menu open |
| Characters' cull at the sides, two words | 0xAF1A34 / 38 | 0xAABA00 / 04 |
| vt match Action / Formation (`MATCHW`) | 0xC169B4 / 0xC179E4 | 0xBF7A18 / 0xBF8D70 |
| Match sprites' cull | 0xAEF0B0 | 0xAA8F1C |
| Touch held, x with sign | 0xB26E94, 0xB26ED8, 0xB26EE4 | none, 0xA06CE8, 0xA06CF4 |
| "No last point" | 0xAA5294-A0 | none: three words `cmp #0; strlt; stmlt`, find by pattern |
| Touch in Formation | 0xB6016C | 0xAE6DD4 (leave 0xAE6DE0 as it is: see the lesson on `ldrsh` in "Matches in 16:9") |
| Marks and arrows kept in 0-255 | rest of the `WIDEM` words in `ie2_match.py` | translate each one |

**Pitfalls**
- LABT / LABS / LABP (map and panel in 4:3, code.bin) act on what IE1 and IE2 draw: IE3 may use other sheets and positions. Look first.
- The bag's place and the menu's areas (`field_right`, `menu_left`, `menu_right`) are one set of lines for the three games: IE3 needs to fit the
  same areas, or the emulator needs lines per game.
- The match manager is on the heap ([0x87EB0FC]); IE2's is fixed.
- IE3's CRO overlaps the addresses of IE1 and IE2: never put its words on a state of another game.
- Room for caves is short: `place()` fails with "no room"; it now uses leftover blocks of packed functions.
- A state carries the code it was made with: put the new words over it, or make the state again.
- Fades and pictures: the emulator's rules (`wide_screen_policy.h`, `field_effect_policy.h`) are by shape, not by game: check photos, notices, the
  bolt before a street match, the blur behind a notice and the match panel in IE3 before writing anything.

**Commands** (from the root of the checkout; `.venv` and `roms` as in the README)
- Build: `IE_HZ120=1 IE_INTERP120=1 IE_WIDE=1 IE_WIDEMATCH=1 IE_MOD_OUT=q120wm .venv/bin/python games3ds/ie123/notes/build_mod.py` (without the two
  WIDE switches: the plain 120 mod; with `IE_WIDE=1` alone: overworld only). Result in `out/ie123/<name>/`.
- State of a first field: `boot3.py ogre --field --save <state>`; give it a team and open a match: `team3.py`, `startmatch3.py` ("Matches of IE3").
- Boot of the built mod: `boot3.py ogre --boot --save sel.st`, then `boot3.py ogre --from sel.st`; expected: 20479 words "mod".
- Bench core: branch `wide-field` of the emulator, target `citra_libretro`; its path in `EMU3DS_CORE`. APK: delete `src/android/app/.cxx`, then
  `./gradlew assembleVanillaRelease` in `src/android` with JDK 21.

## Overworld in 16:9: full version (2026-12-23, `IE_WIDE=1`)
**Mod.** WORLD 0x42FA0C = `VBL_COUNT|1` while the world is on, 0 when it is off, stale in matches (VBL_COUNT 0x2B3AFC). Written at the
adventure dispatcher's return (IE1 0xB926C0, IE2 0xB36250): main vt IE1 0xC34044 / IE2 0xC17188 with sub vt map 0xC33024 / 0xC15EBC
or pause panel 0xC3503C / 0xC185E0. Menus after the pause menu use other screens, so they stay as they were.
`widescreen.txt`: `field = bottom`, `field_flag = <WORLD> <VBL_COUNT>`, `field_map = 4:3`.
**4:3 drawing of the map and the panel**, in code.bin (shared by IE1 and IE2), only while WORLD is fresh (`patch60.LABELS`):
- LABT 0x1A14BC: x of the texts (sign, goal, player names and numbers). The goal is squeezed to 0.92.
- LABS 0x21B7EC: sprites. The map is drawn x1.25 (current matrix, MTX 0x2DD12C) so it fills 4:3, the backdrop is left out; the
  panel's cells and box are drawn in pieces so their frames stay whole.
- LABP 0x1A0730: portraits.
**Emulator** (`wide-field`): `field_screen_policy.h` decides from the stamp of the buffer that is shown, so the swap has no in-between
frame; touches go to where the world is shown; `widescreen.txt` is also read from an enabled external mod.

**Measured.** Bench: IE1 and IE2 field, IE1 clubhouse, IE2 caravan dialog, pause menu and back in both; an encounter into its duel in
both, IE1 match and formation screen keep the normal layout; bag icon by touch in both; longest goals of the scripts (306 / 336 px)
fit; without IE_WIDE the build is byte-identical to the sixth round. Azahar policy tests: 228 assertions pass.
Retroid: IE1 from a cold boot, saves unchanged. **Not measured**: IE2 on the Retroid, a door crossing, other maps, matches there.

**Matches in 16:9**: see the next section.

## Matches in 16:9: full version (2026-12-24, `IE_WIDE=1 IE_WIDEMATCH=1`, mod `mod120wm`)
Live play, duels and the look at the teams before a kick-off are on the 16:9 display, more pitch at both sides; scoreboard and duel
panel are whole on the 4:3 one. Everything else (3D scenes, goals, line-ups, dialogs, results, menus, penalties) is as it was.
- **Flag**: MATCHON 0x42F7AC, a VBlank stamp like WORLD. `MATCHW`, called from INTRO on every pass of the play manager (r0; main screen
  at +0x2C), stamps it while the main screen's vtable is CMainPlayScreenAction (IE1 0xC339B4, IE2 0xC169B4) or Formation (0xC346BC,
  0xC179E4), writes 0 with any other, leaves it while the pointer is null. Another phase does not run it, so the stamp goes stale.
- **widescreen.txt**: `match_flag = 0042F7AC 002B3AFC` besides the three lines of the world. The emulator (branch `wide-field`) tags each
  buffer as none / world / match: a match's top picture is never cropped, and touches go on past the sides (x -53 to 372 on 16:9). The
  world still clamps them to 0-319. Without the line the emulator does what it did, so the two older mods are not affected.
- **Touch** (`TOUCH_WORDS`, `TOUCH_WORDS1`, `ie2_match.WORDS`): x read with sign in the Action screen of both games (IE2 0xB26E94, 0xB26ED8,
  0xB26EE4) and in Formation when players are moved (IE1 0xBAF02C, IE2 0xB6016C); "no last point" is == -1 (IE2 0xAA5294-A0).
- **Sprites at the sides** (`CULL_WORDS1`, and the same in `ie2_match.WORDS`): the match skips players, ball, names and cursors outside
  x 0-255 (DS pixels) in one function, IE1 0xB58C3C / IE2 0xAEF0B0: players were missing in the new strips and vanished when moved
  there. It now skips past -48 and 300 (16:9 shows -42.7 to 298.7). Marks over a player and arrows to players out of sight were kept in
  0-255: now in -40 to 296. Drawing only.
- **Do not make 0xBAF118 (IE1) / 0xB60178 (IE2) signed**: `ldrsh r0,[r6]; str; ldrh r0,[r6,#2]; str` ran on the bench with y = x, so
  Empezar did not answer. With `ldrh` it is right. That x is only looked up among the buttons, where a negative one finds nothing anyway.
  Why the recompiler does that is not known; same registers in a row is what the failing place has and the others do not.
- **Checked on the bench** (final files, software renderer, New/Old 3DS as the states were): cold boot to the IE2 stylus prompt, one tap
  starts the match. IE1 live play, 120 VBlanks without touches: the heap 0x08500000-0x08700000 is that of the mod without it but for 4
  fixed words, 60 new pictures in 60 runs (a run is 2 VBlanks). Touches held at x -40, -30, -1, 10, 160, 330 and 358 reach both games
  as such; a goal kick was taken with a tap at (-30, 30). Special move, IE1: fades to black, full screen, black, wide pitch.
- **Whole matches on the bench**: IE2 from the cold boot (goal, half time, second half, end, back to the overworld in 16:9) and an IE1
  friendly from a state (the same, 1-1). The side sprites were added when both were at the second half: the words went over the states,
  and the cold boot was repeated with the final files up to the start of the match. Every change of display was in black. Side sprites:
  200 VBlanks of IE1 without touches differ from the mod without them only in code and one sprite's animation counters.
- **Not tested**: the device, Vulkan, real speed, penalties, IE1 from a cold boot (no early save).
- **Goal kicks** (restart kind 6, IE1 0xA9B21C, IE2 0x9FE500) only take a tap outside the area and forward; anything else beeps.
- **Bench**: `out/wide/bot.py` (not in git) plays matches by itself and logs the screens, the flag and how each picture is composed.

## Overworld in 16:9: characters at the ends, bag and pause menu (2026-12-24, emulator `c29a32469`)
**Characters.** The routine that draws a billboard (characters, their shadows and marks) skips it when its screen x, in DS pixels, is
outside -16..271; the 16:9 picture shows -42.7..298.7. IE1 0xABBCF0 / 0xABBCF4 (in 0xABBB9C), IE2 0xAF1A34 / 0xAF1A38: now -64..319
(`WORLD_CULL1`, `ie2_match.py`). Drawing only: in both games, walking and running (B held) for 900-1100 VBlanks each, the pictures differ from the
original only in the outer 43 columns of 400, and at the end the heap differs only in the two code words and, in one IE1 walk, in six words of that
routine's own scratch (0x8655A7C-0x8655AB0, used by nothing else). The same routine draws the players of an IE1 match, so
those near the ends are no longer missing there either. The limits above and below need no change (tried: nothing more is seen).
Doors and objects in 3D are never culled by the sides.

**Bag and pause menu.** Flat pieces over the world, in 320x240 pixels: the bag (IE1 280..312 x 0..34, IE2 288..320 x 10..43) and, with the
menu open, the orders (0..148 x 10..160) and the points (146..314 x 196..234). Dialogs, notices and fades stay centred. No piece slides
in from the side: the menu appears in place. New lines of `widescreen.txt`: `field_right`, `menu_left`, `menu_right` = areas
(`x0 y0 x1 y1`), `field_menu` = MENUON. A flat piece inside an area is moved to that side of the wide picture, same size and margin
(`field_edge_policy.h`); a touch where it is seen is told to the game where the game has it, and one at its old place falls beside it.
- **MENUON 0x42FA08** holds an *address*, 0 while the world is off: that of the game's count of open menu windows (IE1 0x8655B14, IE2
  0x85B2D7C), which the emulator reads when a picture is drawn. A copy of the count, or the pause panel's vtable alone, comes 2-3 pictures
  late when the menu opens. While the pause panel is up it points to WORLD (never 0), as IE2 still draws one picture of the menu
  after the count is 0.

**Checked on the bench**: opening and closing with no picture at the old place, both games; every entry of the menu, its close mark and the
bag, touched in the middle and at the edges, do what they did at the old place, and the old place does nothing of theirs (with the menu
open it counts as outside, which closes it, as in the original); 4:3 display: 18-20 pictures of the menu cycle identical, both
games; live play and a duel give the same pictures as before (but for the players at the ends in IE1); touches to x -52..371 in matches; IE2
stylus prompt with one tap. Work: the same pictures are repeated with and without the change, and the bench's time per VBlank is the
same within its noise (before and after: IE1 41.6 and 41.3 ms, IE2 30.0 and 29.2 ms, three runs each). **Not tested**: the device, Vulkan, real speed.
- **Bench** (not in git): `ov.py` puts a new build's CRO words over an older state (a state carries the code it was made with), `btn.py`
  (taps), `flat.py` (pictures of a script), `walkcmp.py` / `walkdif.py` (walks), `cost.py` (time per VBlank).

## Effects and panel of a street match in 16:9 (2026-12-25, emulator `dc83ee771`)
Seen by the player on the Retroid in the match met while walking; both reproduced on the bench (IE1 and IE2). No change in the mod's words.
- **The lightning that covers the world left the scene in sight at both sides.** It is six flat pieces of one 8x16 texture, none as wide as
  the screen: each kept its 4:3 shape. `field_effect_policy.h`: a plain flat piece as high as the screen that reaches past a side (1.03 or
  more) marks its texture; every flat draw with it is stretched until 3 pictures go by without one. The bolt swings back to 1.02 in the
  middle: a texture already marked renews itself without that limit (else one picture in 4:3 came out).
- **The dark blur behind a notice (IE2) covered only the 4:3 middle** (the player's state of slot 1). It is one 128x128 texture drawn in the four
  quarters of the screen. `NoteQuarter`: the same texture of up to 128x128 in two corners is a backdrop, and is stretched; a photo in quarters
  has another texture in each, and stays as it was. The very first quarter of the first picture is not known yet.
- **"DUELO" band**: two 512x64 pieces side by side, put back at the start when the second one's end reaches the 4:3 edge: a gap at one side
  of the wide picture. `NoteBand` adds another copy there.
- **IE2's panel had black bars above and below**: its backdrop is four quarters of a 16x16 texture, each one shrunk on its own. A plain quarter
  of the screen in a corner is backdrop (`match_layout_policy.h`, `IsBackdropTile`). `MATCHON` was right all along.
- **Length of what follows a conceded goal: not changed, it is as the original.** Same state (3D scene of the goalkeeper) with the words of
  each build, VBlanks at 60 Hz from there to the end of the match:

  | | original | 60 | 120 | 120 + 16:9 |
  |---|---|---|---|---|
  | IE2, first run | 907 | 905 | 892 | 892 |
  | IE1 | 661 | 659 | 650 | 651 |

  Picture against picture the 3D scene runs at the original's speed (offset constant, 2 to 5 VBlanks); IE2's defeat banner is full for 200
  VBlanks in all four. The 1.6 % less at 120 is in the waits between scenes.
- Same pictures and time as the emulator before in 150 VBlanks of a 3D scene of each game, in 4:3 and in 16:9.
- Merges of `ie123-120` (0a44d4e, then 610cabf): IE2's caves needed leftover blocks of packed functions (`place()`), IE3 has no 16:9 yet.
- Bench (not in git): `out/wide/sm.py` opens a street match by program from the overworld (IE2: state byte of the map screen = 0xB; IE1: its
  encounter timer to -1 and walk) and plays, loses or repeats it with another build's words; `RNGV` fixes the random numbers (how IE1's
  goalkeeper was made to miss).
- **The player's two states** (IE2, mod with matches in 16:9): slot 1, the notice, wrong with the emulator before and right with this one; slot 2, a
  street match before the kick-off, bars on the panel before and none now. On the bench the scene of slot 1 does not go on after its notice, with
  the original's words and the old emulator too; on the Retroid it did (slot 2 is later). The bench itself dies when play starts in slot 2, with
  the original's words and the old emulator too; cause not found.
- **Not checked**: the Retroid, how the blur comes and goes, fades of fouls and half time, a street match that goes on after a conceded goal, IE3.

## Still pictures in 16:9 (2026-12-24, emulator `86b71c3d8`, no change in the mod)
Seen by the player on the Retroid: the referee's picture, chapter titles, notices and story photos stretched, and the ground of an IE2 pitch
deformed. One cause: a flat draw as wide as the bottom screen was taken for a fade and stretched, whatever it showed.
- **Rule** (`wide_screen_policy.h`): only plain colour (no texture, or one up to 16x16) is stretched. A textured draw reaching just to
  the sides keeps its shape: a whole picture gets black sides (they follow its fade), a strip has its end columns repeated outwards, so the
  referee's stripes go on to the edges. One that reaches further than the sides (the grass) is part of the world.
- **All script pictures go through one function**: IE1 0xAD0A28, IE2 0xA3A014 (r1 slot, r2 name): notices, photos, titles `pdn_t01`-`pdn_t10`,
  foul and offside `gmdn_f00`-`gmdn_f03`, results `gmdn_v00`-`gmdn_v02`, start of a match `mbdn_u02`. On the bench any of them can be
  shown near the start of the game by changing the name (`pic_hook.py`, `qb.sh`, not in git).
- **Checked on the bench**: title, foul and offside in both games (forced), an opening notice (IE1), a story photo (IE2), a real foul in an IE1 match
  with its label and fades, the player's state with the ground; 2500 VBlanks of a match of each game; 4:3 display: 0 of 150 (IE1) and 0 of 120 (IE2)
  pictures differ from c29a32469; same time per VBlank (IE1 150 ms both, IE2 184 ms both). **Not tested**: the device, a Vulkan picture,
  every picture of the story, a real foul in IE2.
- **Revision inside an APK**: `scm_rev.cpp` is written when CMake configures, not on each build, so 16880c705 carries bd9cdd3 and c29a32469 carries
  a94bc54 (the code is right, the text is old). Delete `src/android/app/.cxx` before a release build and compare
  `strings lib/arm64-v8a/*.so` with the commit.

## Sheets that a screen steps itself (2026-12-24, all 120 builds: `mod120` changes too)
Seen by the player: the mark on the map of towns blinks too fast. An animated sheet goes on by the dt given to code.bin 0x1B1818, a constant
1.0; some screens step theirs while they draw, so on every pass: 0.5 a VBlank in the original, 2 at 120 (4x). STA/STB (sixth round) only
had the two lists of the main loop. Left were:
- code.bin 0x16D774, one element of the DS-like layer, called by its drawing IE1 0xB4DD38 (stub 0xA8A3B8) / IE2 0xAE4ED0 (stub 0x9ED478);
- 0x1B1818 itself (stubs IE1 0xA89F40, IE2 0x9ED390) from CSubAdventureScreen (the icons on the field map), the X menu, the quit menu, the
  title, the name entry and the credits.
**Fix**: STE/STF and STD (`IE_STEPS120=0` = off): a quarter per pass at 120, half at 60. STA uses STD now, and TDT is gone (STD does its work).
**Measured** (dt asked per VBlank, by caller, `rt.sh`): field, X menu and map of towns in IE1, field and quit menu in IE2: original and new are the same number for
every caller (for example 6.0 / 24.0 before / 6.0). Counters in memory at another rate than the original's (`ramf.py`): only the VBlank count, buffer
swaps and a ring of draw requests (manager [0x2A1548] +0x3F8), in the field, map, X menu and its first two entries, and a match, both games.
Cold boots to the field: IE1 and IE2 with `mod120wm`, IE2 with `mod120`. **Not tested**: the credits and the name entry, IE2's map of
towns with places to choose, the Retroid.
- **Map of towns** = screen 0x5E, CMainMenuScreenGlobalMap (vtable IE1 0xC345A8, IE2 0xC17858). To open it anywhere: manager
  CAdventureScreenManager (pointer table IE1 0x8645598, IE2 0x85A2840; index +0xC, next main id at +0x16 + 6 * index); IE1's places at 0x861C84C.
- **Cave room**: the last resort of `layout()` now is what is left at the end of the blocks taken.

## Matches in 16:9: panel and duel values (2026-12-24, emulator `f40d8b0f7`, no change in the mod)
Seen by the player on the Retroid, both games: the panel on the 4:3 display kept the 5:3 of the 3DS top screen, with bands; the values
at the top of a duel were stretched on the 16:9 display.
- **Panel**: a match's top picture was fitted whole in its place. Now it is laid out for the shape of the place
  (`match_layout_policy.h`, only while the scene is a match): the picture fills the place, every flat piece is scaled back so that it
  keeps its shape (0.8 in height for 4:3) about the middle, quad by quad; the scoreboard of a duel and what lies on it stay at the top
  edge; backdrops and fades that cover everything are stretched. A place wider than 5:3 narrows the pieces instead.
- **Duel values**: numbers, labels, element chart and the red and blue band are ONE quad as wide as the screen (IE1 texture 512x64,
  IE2 256x32), so it was taken for a full-screen fade and left stretched. It is now narrowed like the other flat pieces, and its end
  columns are repeated to the sides to go on with the band. It was the only such piece among all bottom-screen draws of four runs of
  900-1900 VBlanks (live play, way in and out of duels, duels); 3D scenes (special moves) had none in 250-500 VBlanks per game.
- **Checked on the bench** (software renderer, display shapes 16:9 over 4:3): live play and duels (1-1, 1-3, 2-3) in both games; touches
  held at x -52 to 371 and y 3 to 236 reach the HID shared memory within a pixel in both games, and one on the lower display reaches
  nothing; the IE2 stylus prompt from a cold boot starts the match with one tap; a match of each game goes
  on to its end, the results and the overworld in 16:9. Old and new emulator give the same pictures outside matches (IE1
  overworld, 160 different pictures; IE2 results and a dialog) and in an IE1 match with `mod120w` and `mod120`.
- **Not tested**: Vulkan (the APK runs and loads a duel in the Android emulator without a crash, but no picture of the game is
  seen there), the device, real speed. At 1x the narrowed panel loses some one-pixel lines (the top line of the IE2 clock); not seen at higher
  resolutions.
- **Bench** (not in git): `out/wide/duo.py` (pictures in the device's shapes), `edge.py` (touches), `same.py` (old against new).

## Matches in 16:9: feasibility (2026-12-23, bench only, `IE_WIDEMATCH=1`, IE1 touches only; not in any installed build)
**Verdict: feasible.** With `field = bottom` alone (no `field_flag`, so always on) the pitch is widened as the world is.
- **Picture**: IE1 `match1`, `zeus_ko`, `zeus_play`, `duel1`; IE2 `ie2_ko`, `ie2_duel`: more pitch at both sides, with the players that
  are there; hand icon, Empezar / Menu and duel buttons keep their shape and place. Scoreboard and duel panel are whole on the 4:3 display.
- **Touch**: in the middle 320 px it lands where the finger is. At the new sides the emulator clamped it to the edge. Sending x < 0 and
  x > 319 instead (`emu_window.cpp` without the clamp, `hid.cpp` through s16) is right at the right side at once; the left one needs
  x read with sign: `patch60.TOUCH_WORDS` (HID to DS x 0x14B954/68/7C; IE1 match 0xB85C10, 0xB85C1C, 0xB85C88; "no last point"
  0xB7AB04-10, from < 0 to == -1) and our own LTIP. Lines drawn to x = 5, 12 and 392 of 400 end under the finger.
- By touch on the wide display: Empezar starts, duel buttons answer (IE1 and IE2), lines are drawn.
- **Special moves and goals** are on the original top screen: with the swap always on they go to the 4:3 display. They need the swap off.
**Left for the real thing**: a flag for live play and duels, off in special moves, goals and menus (both ends seen in black in the IE2
sample, so the change should not show); the same touch words in IE2 (its match code differs, no byte match for two of the three places);
commit the emulator's side, only while a match is on; check the overworld does not get x out of 0-319.
**Not measured**: Retroid, speed, a whole match, the match menu, whether seeing more pitch changes how it plays.

## Overworld in 16:9: feasibility (2026-12-23, bench only, branch `ie123-widefield`; nothing built into the mod)
**Verdict: worth doing.** The world is real 3D through one clean projection, the scenery is never culled by the sides, and it
goes on past the 4:3 edges. Prototype: azahar-rf-framegen branch `wide-field` (`field = bottom` in `widescreen.txt`).

**How the field is drawn** (`gpulog.py`, now with viewport, blend and depth of each draw)
- Both screens go to one 240x512 buffer (VRAM 0x180C4E00), viewport corner y = 112; top 240x400, then bottom 240x320.
- Field: 409 draws in IE1 `walk.st`, 534 in IE2 `ie2field.st`, all with the projection in c86-c89, turned:
  (0, 7.116, 0, 0) (-5.337, 0, 0, 0) (0, 0, 1.002, 1.002) (0, 0, -1, 0) = 16 degrees high, 4:3, near 1, far 513. View in c90-c92.
- Flat (orthographic, w = 1), after it: the bag (2 draws), dialogs and choices, pause menu, fades.
- Aspect source: NW4C `setPerspective(camera, fovy, aspect, near, far)` **0x1FE4A4** (code.bin, both games), one caller per game:
  LR 0xC13128 (IE1), 0xBED738 (IE2), aspect in fx32. Seen: 1.3333 in the field, its story dialogs and the pause menu, 1.6665 in
  matches and before them. The projection itself is written by 0x1F6C24 (updater; aspect at [obj+0x1C]+0xC) on every pass.
- **Sides**: the scenery is not culled. Same draws and vertices with the aspect x1, x1.333 and x2.5 (IE1 419/6433, IE2 536/6701 at the end
  of a 90 VBlank walk). **True of the 3D scenery only**: characters are skipped past the 4:3 sides (nobody was there in that walk).

**Two ways to widen, same scene**: `widefield.py game` (aspect x 4/3 in the game) and `widefield.py core` (the emulator recognises
the matrix). The emulator's is the better one: it also keeps the bag and dialogs in shape and centred, leaves full-screen fades
full, and touches no game code (the padding and pool are the 120 mod's).

**Measured**
- Heap 0x08000000-0x08A00000 identical with and without (IE1 RIGHT, IE2 DOWN, an IE2 choice, IE1 street, IE1 entering the
  clubhouse). One original run of the clubhouse differed from three other original runs: host load timing; the wide run equals those three.
- With mod120: IE2 field 120 VBlanks and a new picture on each of the 60 runs looked at (every other VBlank); IE1 only at 60
  VBlanks a second (60/60 new pictures). IE1 at 120 with it: not measured.
- Empty areas (clear colour 0x7B7B7B): walks through IE1's clubhouse area and street and IE2's Raimon entrance, one sample every
  6-8 VBlanks: 3 of 71 playing samples in IE1 with over 1 % of the new side bands empty (worst 11 %, a street corner whose end the
  original shows too), 0 of 37 in IE2. Interiors have black around them, as the original has below: in the clubhouse, a strip at the right.
- Not measured: other maps (a few of dozens), the Retroid, the Vulkan renderer (the bench is the software one), GPU cost.

**Full version**
1. Emulator: factor 3/4 for the bottom screen while a flag is on; show that screen on the 16:9 display and the other on the 4:3 one;
   the swap must happen with the frame that has the new content (transfers of both screens), not when the flag changes.
2. Mod: the flag, from the adventure dispatcher (hook ADV: IE1 0xB926BC, IE2 0xB3624C), on when main = CMainAdventureScreenMap and
   sub = **CSubAdventureScreen**; the pause menu has CSubAdventureScreenCmdMenu. Manager IE1 0x15646F20 (vt 0xC33FEC), IE2 0x156557C0
   (vt 0xC17130), [+0x2C] main, [+0x30] sub. The manager keeps those pointers during matches: set the flag only when it is dispatched
   and let it run out, as FLAG does.
3. Story dialogs in the world use the same screens and projection: they would be wide too. Keeping them as they are needs another
   signal (not looked for); swapping for every dialog would be worse.
4. Touch: display x -> 160 + (u - 0.5) * 426.7 in guest pixels, clamped to 0-319. Right in the middle 3/4 (bag and dialogs
   included); on the new sides a touch lands on the edge. Read from the numbers, not tried.
5. Map: the top screen's 256-wide map fits a centred 4:3 crop, but the place name (from x = 2) and the goal bar lose their first
   40 pixels. Show it whole with thin bars, or move those two in the mod.
Swapping render targets in the game instead: worse. Both screens share the buffer, the 3DS targets are 400 and 320 wide, and all of
it would be game code in two CROs next to the 120 mod.

## 120 Hz, eighth round (2026-12-23, special moves menu of a duel scattered, IE1 and IE2)

Reported in IE1 with "120 fps + 16:9" on; the plain 120 build does the same (0 pixels of difference), the original is right.
**Cause**: BAN (`IE_INTRO120`, sixth round) shows the 48 elements of the 2D layer manager half way and puts the true places back before each
update. The touch on the lightning swaps the elements outside that update, and BAN then wrote the old elements' places over the new ones.
**Fix**: BAN remembers what it left in each element (BAN_SHOWN) and restores only those still holding it; any other place is the game's.

Checked on the bench at 120 VBlanks/s before the merge with the seventh round (with an equal touch fix of its own, dropped for TOUCHED): IE1 club house ->
friendly -> stylus picture by touch -> kick-off -> duel -> menu open, back, open, move used; encounter -> Escapar -> overworld; IE2 menu open and back.
Final files of the merge: `mod120w` cold boot, the player's IE2 save, talk, stylus picture, one 100 ms touch, the match starts; lightning button in an IE1
duel right, also after going back; `mod120` cold boot to the IE2 field.
Not checked: IE2 encounter from the overworld and back, a match played to the end, the Retroid.

**Lessons**: a saved place may only be put back if nobody moved it since. A bench run without the mod's `refresh` file runs at 60 VBlanks/s, with no
draw-only passes: check HALF (0x42FFAC) first. `ie2_match`'s cache now has every `IE_*` switch in its key: an IE2 bisect could silently
get the previous build.

## 120 Hz, seventh round (2026-12-23, "take out your stylus" took no touch)

**Fault** (player, on the Retroid, IE2; IE1 has it too): the full-screen "take out your stylus" picture before a story match never answered with
the 120 mod on, so the match could not start. **Cause: INPUTI.** The text window keeps a mark of the last touch (IE1 0x861C738, IE2
0x8579D84). An ordinary dialog reads it on the same pass; this picture waits for bit 0x4000 of the pressed keys, which the key reader
(IE1 0xAD0F4C, IE2 0xA3A554) sets on the *next* update if the mark is still there. INPUTI wiped the mark on the draw-only pass in between (the
third round's fix for presses that counted twice), so the bit never came. **Fix**: the draw-only pass still wipes the mark but keeps it
in TOUCHED (0x42FFC8), and it is put back right before the next read.

Measured with `notes/tap120.py` at that picture (IE2, bench, answer in 1/60 s after the touch; every start inside an update tried gives the same):
| touch | original | 60 build | 120, sixth round | 120 now |
|---|---|---|---|---|
| 33 ms | none | - | none | 23-24.5 |
| 67 ms | 31-32 | 31-32 | none | 25-26.5 |
| 200 ms | 39-40 | 39-40 | none | 33-34.5 |
| 500 ms | 57-58 | - | none | 51-52.5 |

IE1: no state at that picture; checked that the bit follows a touch in a dialog (original yes, sixth round never, now yes).
The sixth round's files as installed, cold boot at a 120 Hz refresh, the player's IE2 save: stuck at the picture, touches of 83, 200 and 667 ms
ignored, the same as on the Retroid (77 touches there, 41-669 ms, both screens unchanged). The game keeps running: it only waits for the bit.
Built mod, cold boot at a 120 Hz refresh: IE2 from the player's save, talking, the picture, one 100 ms touch, the match starts; IE1 reaches the
field and walks. Touch in dialogs still counts once (`press.py --touch`: boxes at IE1 6.5, 86.5 and IE2 7, 87; original 10, 90 and 11, 91).
Logic (`exact30.py`): IE1 play 151 updates and duel 26, all equal; IE2 44 equal, then the known double update on the way out of a duel, which
the sixth round's build has at the same place. 60 build: same words. `code.ips` is the sixth round's.
Not checked: the picture itself in IE1, IE3, the 16:9 build (it has the same fault until it is rebuilt from this), the Retroid.
In the table "-" = not measured, "none" = no answer within 1 s.

Why the bench missed it: its prompts (VS, "Empezar", icon, dialogs) read touches elsewhere, and dialogs were tested with A or by the mark.

## 120 Hz, sixth round (2026-12-23, after playing the fifth: way into a duel, menus, throbbing line)
The player: matches much better; the frame rate falls to 60 in the fade around collisions and special moves; a line already drawn throbs in the first
pass when players collide; the first dialogs and the duel animation at 30; menus at 60.

| What | Cause | Fix |
|---|---|---|
| A finished line throbs while play is stopped | LSCR/LTIP/LSTART went on halving a camera step that is not taken when MARM is 0 | full step when MARM is 0 (IE1 and IE2, shared text) |
| Dialog before a duel or match, VS banner and portraits at 30 | the play manager's screens never asked for a refresh, and move a whole step per update | INTRO/INTD/INTM/BAN*/BANT: ask for 120 and draw the 2D layers and portraits on the way between two updates (`IE_INTRO120=0`, `IE_INTRODLG=0` turn them off) |
| Menus at 60 | ADV asked for a refresh, but not for the fine countdowns | ADVFINE (`IE_MENU120=0`) |
| Lightning of the VS picture 4 times too fast | the main loop steps two lists of animated sheets by a constant 1.0 per pass (0x163F38, 0x171790) | STQ/STA/STB: share of a step by the time of the pass (`IE_STEPS120=0`); hooks on the CRO's jump stubs, IE1 0xA8AA80/88, IE2 0x9EDB58/60 |

**Measured** (bench), original -> before -> now:
- Line: 15 of 29 pictures off -> 0.
- IE1 way into a duel: 30 -> 30 -> 120 pictures/s; portraits go in steps of 5 px instead of 20. Order of states of the 2D layers and screens equal to the
  original, constant offsets inside each stretch; only loads are shorter (they vary by 5 VBlanks between runs).
- IE2 VS presentation: all 12 pictures of the original at a constant -10 VBlanks, 36 distinct ones (lightning was 4x too fast).
- IE1 pause menu and its screens: 46 -> 86 -> 146 changes of the picture for the same keys, same speed.
- **Fades: not a fault.** The build is at 120 in the fade. Then the game loads and stops (0.17 s and 0.10 s, the same in the original), which a
  counter shows as 60-90. With the emulated CPU at 200 % the first stop is 0.10 s and the second one is gone (400 % is no better): a setting of the
  emulator, not of the mod.
- **Logic** (`exact30.py`): IE1 play 101 updates, with lines into a duel 149, duel 41; IE2 play 80: equal. IE2 out of a duel: the first two updates come
  in the same 1/60 s (nothing is skipped); the build without this round's changes does it too.
- A in dialogs: IE1 1.5 and 82, IE2 1.5 and 81.5, as before. IE2 play (`relmove.py`): no swings.
- Cold boots of the built mod into a match: IE1 24 684 and IE2 23 068 words, all in memory; IE2 waiting at the dribble prompt: 237 buffer swaps in
  239 VBlanks at 120. `code.ips` is the fifth round's, byte for byte, so IE3 and the selector get the same shared code.
- Default 60 build: same words (md5).

**Stays at 60**: the hexagon game selector (`ina_menu.cro`, not touched by the 120 build). Sprite frames as before. The idle breathing of characters in the IE2 field
repeats every 19 VBlanks (60 build 20, original 22): old rounding of short timers, not from this round.

**Translation clash found by build_mod.py**: with more caves, `compact.py` had begun to pack functions that the Spanish translation also changes. One
clash stops the build, but a jump of the translation into the middle of a packed function (IE2 0xB07800) would not. Those six functions are
now never packed (`compact.TRANSLATED`); the list belongs to v3.2 and must be made again for another version. The fifth-round build had packed none of them.

**Not verified**: anything on the Retroid; the IE2 shot prompt and the goalkeeper prompt.
**Tool**: `menus120.py` (changes and first appearance of every picture of a menu).

## 120 Hz, fifth round (2026-12-23, matches on the Retroid: lines, prompts at 30, drops around duels)
The player: "the ball carrier sometimes stops too long, the lines run at 60 or so, something else is missing, and the frame rate drops between play
and special moves". Two recordings of the Retroid (build of the fourth round) showed the line and its arrow moving every fourth picture in whole
pixels, and one of three duels at 30 pictures from start to end.

**Causes and fixes** (120 build only)
| What | Cause | Fix |
|---|---|---|
| Line drawn from a player, arrow | placed 30 times a second, and its end where the last stored point is (points only every 8 px) | LSCR, LSTART, LTIP: scroll and player of the picture; the end follows the stylus (picture only, the stored points are the game's) |
| Players, shadows, ball, cursors, names, plates | the two sprite routines cut the place to whole DS pixels, twice | FRAY/FRAX, FRBY/FRBX: a place with a fraction is drawn as it is. HMID marks interpolated values with their lowest bit |
| Sprites lying on the pitch (dust, IE2's big plate) | world place minus the camera's whole pixels | WSPR, WSPB: the scroll of the picture (WCAM) |
| Shot prompt at 30 | match process state 13 (a shot in the way) had no mark, only 4 (play) and 11 (duel between players) did; 15 (goalkeeper) and 5 (the fade before a 3D scene) neither | DUEL / MSTATE mark every state of the match process (IE1 0xB7B428, IE2 0xAA6280) |
| Fades in 8 steps | the level (0..16) changes every 1/30 s | FADEW + FADE_WORDS: the pictures in between go on in quarters of a step; same start and length |
| IE2 fades around duels 4 times too fast | TFADE stepped on draw-only passes too (AFADE, its copy for the field, did not) | same rule as AFADE |

**Measured** (bench), original -> fourth round -> now:
- Line: its start against the player changes by more than 0.6 px on 127 of 433 pictures -> 1 of 474. End of the line while drawing: still on 84 % of
  the pictures -> 13 % (IE1), 75 % -> 52 % (IE2: the stylus itself is read 60 times a second).
- Players: move on 41 % of the pictures in steps of 1-2 px -> 94-96 % in steps of about 0.3 px. Dust: still 75 % of the time the pitch moves -> 0-18 %.
  IE2 plate: moves on 26 % of the pictures -> 96 %. Camera of the pitch: 415 moving pictures, none still in between.
- Shot prompt (IE1): 30 pictures/s -> 30 -> 120. Fade before the scene (0.35 s): 31 -> 31 -> 117, 0.33 s. First fade after the scene: 30 -> 98 -> 120.
- Fades: 8 levels -> 8 -> 32, first to last level 14/60 s before a scene in the original and now. IE2 fades into a duel: out 9 and in 10 VBlanks in
  the original, 2 and 3 in the fourth round's code, 7.5 and 10 now.
- **What stays at 30, and why**: the first 0.7 s (IE1) or 1.3 s (IE2) of a 3D scene and about 0.2 s after it. That is loading behind a black screen: the loader takes one step per
  pass, in the original too, and the fade is full for all of it (42/60 s in the original, 41.5 now). No black gap is longer than the original's; the
  black before a duel screen is shorter (IE1 18 -> 8 VBlanks, IE2 23 -> 14: the new screen is set up one step per pass). A counter that averages over a second shows these as 40-60.
- The numbers inside a match that stay at the original's pace on purpose: sprite frames, bounce of the markers, colour pulses, clock, gauges.
  They do not move against anything.
- **The ball carrier**: not a fault of the build. Same touches, same 1500 VBlanks: line made at 62.0 / 61.5, first move 82 / 81.5, end of the lines 539 / 539,
  1195 / 1194.5, 1311 / 1310.5; stands still 20, 17, 16, 16 and 31 VBlanks in the original and 20, 17, 16, 16 and 31.5 in the build. The original stops the
  carrier for 16-31/60 s when lines follow each other or a rival comes near.
- **Logic** (`exact30.py`, now also with drawn lines and carrying the ball, which earlier rounds hardly covered): IE1 play 151 updates, duel 26, a whole shot from play
  to the 3D scene 46, lines 44 (then the clock is one update apart in a 3D scene); IE2 play 201, lines 46: equal. One start state parts
  after 4 updates: the mod is put in half way through an animation step (player +0xCC is 0x10 off from the first picture and stays so).
- Cold boots of the built mod: every word present in IE1 and IE2 (17 435). A in dialogs: one press opens one box (IE1 1.5 and 82, IE2 1.5 and 81.5;
  the IE1 dialog state needs `--old3ds`).
- Special moves as in the fourth round (`relmove.py`, same counts as the installed build on the same state).

**Not verified**: anything on the Retroid; players and lines as pictures (the bench's renderer does not draw them, judged from what is sent to the GPU);
state 15 (goalkeeper prompt) and state 13 in IE2 (same hook, no saved state). On one recording the pitch moved every second picture for about 10
pictures; the bench does not reproduce it (perhaps missed passes).

**Tools**: `carry.py` (plays the original with lines, or `--shoot`, and saves the touches), `linelog.py` / `linecheck.py` (a line against its player),
`quadlog.py` (every sprite of both screens: how often it moves, longest step), `transitions.py` (pictures a second, refresh, black, per process state).

**Lessons**: put the mod's first passes right before timing anything (`transitions.py` without it: a duel 28/60 s early that was not). A cave for a
code.bin hook must not land in a game's CRO: the other game jumps into garbage. One picture counter is not enough: list the process states that
occur in play and check that each one is covered.

## 120 Hz, fourth round (2026-12-23, blurry sideways running and special moves on the Retroid)
**Cause: CALC, a saving of ours.** To make draw-only (S) passes cheaper the build skipped the call at IE1 0xC18438 / IE2 0xBF3628 on them. That
call rebuilds the scene's list of draws with every model x view and bone matrix in it (double-buffered). Without it an S pass sent the list
of the pass before again, byte for byte, under the new camera: camera at 120, characters, shadows, ball and scenery matrices at 60. In a
special move the view matrix moved -0.273 on every picture and the models -0.547, 0, -0.547, 0. Characters came and went by up to
8 px there and about 1 px (5 on the device) when running sideways. **CALC is gone** from both games.
**Second one: SLIDE.** Event3D can also move up to two models itself, a constant step per update (IE1 0xAC7FF4, IE2 0xA30DD8): a stage that slides
under characters who run on the spot. It went at 60. SLIDE (IE1 0xAC8110, IE2 0xA30EF4) holds half a step on L and gives it on S, like ANIM. The same
function can also turn a model (flag 0x200, IE1 0xAC819C, IE2 0xA30F80): left at 60, no scene that uses it was found.

**Measured** (bench). Matrix steps sent to the GPU that go long, short, long, short (`gpulog.py`), before -> after:
| | before | after |
|---|---|---|
| IE1 field, right | 24 118 of 50 570 | 0 |
| IE2 field, right | 31 620 of 66 300 | 0 |
| IE1 special move, 60 pictures | 304 314 of 409 405 | 0 of 409 893 |
| IE2 special move, 120 pictures | 16 650 of 2 197 732 without CALC, the sliding stage | 133 of 2 201 540 (463 of 948 427 in the 60 build) |

Blocks of the final picture that come and go (`relmove.py`), before -> after: IE1 special move 857 -> 56 (60 build 44); IE2 422 -> 48 (60 build 33 in
half the pictures); running right IE1 196 -> 0, IE2 486 -> 33 (scenery at the edge of the screen; the 60 build has them too); left IE1 80 -> 4.
- Eight running directions in both games: 0 uneven, but for the two passes where the player hits something and stops (the whole scene, camera included).
- Matches (IE1 and IE2 play, IE1 and IE2 duels, players, ball, pitch, shadows): 0 uneven. They were right before too.
- Whole special moves from the duel to the end, IE1 and IE2: nothing held at 60. What is left is the camera's own shake, under 0.1 px, everything together.
- **Room in 1/120 s**: at 85 % of the emulated clock both fields and both special moves still send all 120 pictures; at 70 % they begin to miss some. At 70 %
  and 55 % no picture had scenery and camera of different moments: a missed pass is shown late, then the next step is double. The old build had
  that mismatch on half of its pictures with CPU to spare. The host's speed (the Retroid's own) cannot be measured here.
- Logic: `exact30.py` IE1 play and duel, IE2 play, all updates equal to the original. A in dialogs as in the third round (`press.py`: IE1 1.5 and 82, IE2 1.5 and 81.5).
- Cold boots of the built `mod120`: IE1 11 695 and IE2 11 823 words, all present; walking from there at 120: scenery and camera of the same moment
  on 94 of 94 pictures in both.
- Default 60 build: same words (md5).

**Why the tests of the earlier rounds passed**: they counted new pictures (one is new if only the camera moved), compared positions and animation
counters in the game's memory (right, but calculated into matrices later) and logged billboard matrices before that calculation. `cmpimg.py`'s comparison was on
S pictures; the wrong ones came out one pass later.
**Tools**: `gpulog.py` (reads the command lists: every matrix of every draw, also match players, which the software renderer does not draw; judges evenness),
`relmove.py` (the same question on the final pictures). `IE_WORDS1` / `IE_WORDS2` = words file of another build, for before/after.
**Lessons**: judge what reaches the GPU or the screen, not the state it comes from. Always compare character against background. A state saved with
an older build keeps that build's hooks at sites the new one no longer patches: the old CALC branch landed in the middle of a new cave (scene frozen in
IE1, hang in IE2); `even120.words` puts that site back.

## 120 Hz, third round (2026-12-22, after the player's first try)
Build as below (`IE_HZ120=1 IE_INTERP120=1 IE_MOD_OUT=mod120 build_mod.py`). Works on a 60 Hz screen too.

**Matches: the original logic, drawn in between (M30)**. LIVE60 runs the match engine at 60 with halved steps. That is close, not
equal: 42 IE1 matches of 20 s per build, same starts, random numbers and touches (`fidelity.py`), 60 build against the original:
rivals 3.6 % slower (+-2.1), running 5 % less of the time, 13 % more random rolls (+-8), our side has the ball more often (4.2 against
1.8 % of the time, +-2.1). All else within the noise. So the 60 build is a little easier, if anything.
- The 120 build therefore no longer uses it. In live play and duels one update of delta 2 runs per 1/30 s with the original constants, and
  the passes in between only draw: 1/4, 2/4, 3/4 of the way and the state itself (1/2 and itself on a 60 Hz screen). D2N/D2M place
  the passes in quarters, KF is the part of what is left that a picture adds, HMID and the H* hooks apply it. Other match
  states keep the 30 Hz pace.
- The picture reaches each state up to 25 ms later than the original shows it (first quarter at once, all of it 3 pictures later).
- Proof, update by update (`exact30.py`: players, ball, random numbers, clock, stamina, phase) and word by word (`memdiff.py`):
  see "Measured" here.
- Effects that step in the logic (sprite frames, duel prompts and gauges, clock) are at the original's 30.
- **Do not load an emulator state made inside a match with an older build**: LIVE60 halves two step sizes in memory and M30 never
  puts them back (players would move at half speed until the match ends). In-game saves are fine.

**Double characters when running**: every pass scales each field character by its depth from the camera, rounded to 1/176. The draw-only
pass saw the camera of another instant, so sprite and shadow changed size on every picture (about 1.2 pixels at x4.5). SIZE (IE1
0xC15378, IE2 0xBF00BC) keeps the size on those passes. Swings (moved and came back in the next picture) over 110 pictures, before ->
after, `spr120.py`: IE1 down 382 -> 4, down-left 298 -> 2, down-right 281 -> 7, up-right 62 -> 14; IE2 up 917 -> 5, down 558 -> 6,
up-right 158 -> 7, down-right 60 -> 4. Left, right and straight up in IE1 had none. Up-left keeps 32 (IE1) and 85 (IE2), as at 60.

**IE1 goal shot**: EVENT3D asked for the speed of animation entry 0; the shot plays another entry. It now asks the cutscene camera's
animation, as IE2 does. In the 60 build too, 6 words: 00B8E16C E5941000, 00B8E170 E5D121EC, 00B8E174 E3520000, 00B8E178 059111E4,
00B8E17C 13A01000, 00B8E180 E320F000. New top pictures per 20/60 s in the shot: original 10, old 60 build 10, new 60 build 20,
120 build 39-40.

**What runs at what**, per game, new pictures a second:
| | 60 build | 120 build |
|---|---|---|
| Field: camera, player, followers, others | 60 | 120 (IE1, IE2) |
| Live play: players, ball, pitch, camera | 60, logic close to the original | 120, original logic (IE1, IE2) |
| Special moves, ball going in, GOAL lettering | 60 | 120 (IE1, IE2) |
| Pre-match stadium flight | 60 | 120 (IE2; IE1 not measured) |
| Celebration after a goal | 60 | 2D parts 30, as the original |
| Duel prompt, gauges, numbers | 60 | 30, as the original |
| Pause menu and its screens, titles, selector, fades, dialog text | 60 | 60 |
| Sprite frames (legs, faces) | the original's rate | the original's rate |
| Kick-off and other match phases outside play, pre-match and pre-duel dialogs, loads | 30 | 30 |
| Story 3D scenes | 60 (IE2 checked) | 60 or 120 by scene; IE1 not measured |

**Measured** (bench, nothing on the Retroid):
- `exact30.py`, 120 build against the original, every update equal: IE1 play from 5 seeds, one duel, one knock-out start; IE2
  knock-out start 3 seeds; also at 60 Hz (4 runs). Four more runs are equal through play and duels and part only in a 3D scene (state 0xD):
  match clock +-1-2 ticks, or in IE2 extra random rolls made by scene effects, with the players standing.
- `memdiff.py` at the same match clock: 1 of 65 536 IE1 words differs (the engine delta), 11 of 89 088 in IE2 (delta and drawing).
- Pictures between updates are exactly at 1/4, 2/4 and 3/4; jumps are shown at once.
- Goal shot 38-40 new top pictures per 20/60 s; IE2 goal lettering 40; special move camera 53.5/54.5 VBlanks a segment (original 54/54).
- Cold boots at 60 Hz: all words present (IE1 11 114, IE2 11 258), an encounter reached and played in both.
  With the A-press fix (IE1 11 168, IE2 11 317 words, all present) booted again up to the field.
- Long play at 120 after a cold boot, 30 s with touches: IE1 4 live phases, 2 duels, 4 scenes; IE2 4 live phases, 4 duels, 3 scenes. After
  loading a state run one VBlank before `nodraw`, or the core may say "unmapped guest address".

**One press of A counted twice in dialogs (120 only, IE1 and IE2)**: the text window keeps its own copy of the keys pressed on the last
input read (IE1 0xAD0F4C: window 0x86187AC +0x3F68 pressed, +0x3F6A repeat, +0x3F8C touched; IE2 0xA3A554: 0x8575DF0 +0x3F6E, +0x3F70,
+0x3F94) and looks at it on every pass (IE1 0xB45D50). A draw-only pass reads no input, so the old press was still there: a press
while the text was being written completed it and closed it 1/120 s later. INPUTI now clears those words on draw-only passes.
Measured with `press.py`: a press every 40/60 s, new boxes opened at (1/60 s after the first press):
| | IE1 | IE2 |
|---|---|---|
| original | 5, 85, 165 | 5, 85 |
| 60 build | 3, 83, 163 | 3, 83 |
| 120 before | 2, **42.5**, 82.5 | 1.5, **42**, 82 |
| 120 now | 2, 82, 162 | 1.5, 81.5 |
Same for presses of 33, 83 and 200 ms starting at each 1/120 s of a 1/30 s step, and for touch (the original loses touches of
33 ms; both builds take them). The text comes out at the same speed in all three. Duel command by touch: 66 ms taps
answer after 5.5-6 (original and 60 build 7-8), 33 ms taps count at every phase (lost in the other two), 16 ms never do. The pause menu has no draw-only passes (delta 1 on each):
cursor, key repeat and A move it as in the original.

**The 60 build's match difference (open: the player decides)**. The 120 build's files also run on a 60 Hz screen. There its matches
are the original's update by update, and the field is the 60 build's picture by picture (IE1 and IE2, 80 pictures of running with
turns: camera, characters and bottom screen 0 off; an IE2 dialog is within 1/60 s). So those files fix the 60 build with no new
code. The default was left as it is because the change costs something: duel prompt, gauges and celebration step at 30 there (60 in
the default), and the default was already confirmed on the device. To switch: make `IE_HZ120=1 IE_INTERP120=1` the default.
IE2's 60 build was not compared over many matches.

**Tools**: `exact30.py` (is the logic the original's, update by update), `memdiff.py` (every data word at the same match clock), `fidelity.py`
(averages over many matches), `press.py` (answers per press), `spr120.py` (sub-pixel swings of field characters), `ab120.py ... --report quarters`, `ie.nodraw` (no
drawing, 2-5x faster).
**Lessons**: the bench draws at x1, so a swing of a quarter of a DS pixel is invisible there and plain on the device: log the
matrices. Interpolating the original logic beats rescaling it: it can be proved equal, a rescaled one only looks close. Equal
A pass that skips the input must also hide the last input: screens copy it. Equal
positions are not enough: IE2's per-player countdowns ran 4 times too fast for 50 updates before anything moved differently.

## 120 Hz, second round (2026-12-22)
(Matches were changed again afterwards: third round.)
Build: `IE_HZ120=1 IE_INTERP120=1 IE_MOD_OUT=mod120 build_mod.py`. Logic at 60, a draw-only pass in between (S), and the
update passes (L) show the state half an update back. IE1 and IE2 share the sources (`patch60.py`, ported by `ie2_match.py`).

**Why the first build looked wrong** (bench, `ab120.py`, emulated CPU clock lowered with `BENCH_CPU`):
- With CPU to spare it was exact (0 of ~5000 object pictures off, fields of both games). But an IE1 field pass took 84 % of
  1/120 s of emulated CPU on average, 90 % at most, in a nearly empty place. One missed VBlank gave a double step and
  switched the midpoint off: at 70 % CPU 112 of 119 pictures were new and the camera moved 0, 232, 696, 0, 464 instead of
  232 each time; at 45 %, 85 of 119. On the device emulated CPU time follows host time, so it varies: this explains the doubled,
  dragging image, but it is an inference, not measured there.
- In matches the midpoints were rounded to whole DS pixels: slow players stood still on half of the pictures and shifted up
  to 1 px against the pitch.

**What changed**
- *Placement by time* (D2T_A/B/C): a pass is placed by the system tick of the last VBlank, in halves of 1/60 s, so a late pass still
  shows the right moment. After 30 passes in a row of 2 halves (a 60 Hz display) it shows true states, no midpoints.
- *Cheaper passes*: CALC (the first layout calculation is skipped on S; **wrong, removed in the fourth round**), EYE (no right eye with the 3D slider at 0). IE1 field:
  S 45 % (max 55), L 75 % (max 81); IE2: S 54 % (max 61), L 81 % (max 88).
- *Matches* (HMID and the H* hooks): what the pitch view places is averaged with what is on screen, at the setters, in 1/4096 px. Nothing
  is put back and the logic never sees a midpoint. The replay ring and the camera are no longer touched.
- *3D animations* (ANIM, one hook at 0xC177BC, every skeleton and cutscene camera): half of a step is held back on L and given on S.
  EV120 opens the 120 gate in Event3D.
  Traps: `obj+0x42` holds ANIM's mark, so IE2's gate (CAM3D) must read the ended flag as a byte; when the animation ends EV120
  clears both fine countdowns, because what follows counts passes.

**Measured** (`ab120.py <case> --report pace|ideal|new`; `ideal` = every object against the 60 Hz run)
- Fields IE1/IE2: camera, player, followers, others 0 off at 100 % and 75 % CPU; drawn background even at 100 % (mean 0.02 px)
  and in IE1 at 60 %; IE2 at 60 % holds a picture and catches up (2 px).
- Live play IE1/IE2, 100 % and 65 % CPU: a new bottom picture on every VBlank while the camera moves; players, shadows, ball
  and pitch 0 off, except one picture on jumps of 24+ px (repositioning) and the first after a load. S pictures = the 60 Hz state.
  IE1 duel: same while the camera moves; when only the prompt or a sprite's legs move, 60.
- Special moves (`ev120.py`), IE1 and IE2, 100 % CPU: 47 of 47 new top pictures; skeletons and cutscene camera 0 off. IE2 pre-match
  stadium flight: 88 of 89, camera 0 off.
- IE2 story dialogs (two of the player's states): S = L while standing; one character started to walk 1/60 s early; text and
  sprite frames at 60. Game selector and title: same picture at the same real time.
- Cold boots of the built mod at 60 Hz: IE1 11591 and IE2 11584 words present; both reached a random encounter and played it. Played on
  at 120 with taps: IE2 5838 VBlanks with 4 special moves, IE1 1698 with duels and 2 special moves, no wild memory access.
- 60 build: `patch60.py` and `ie2_match.py` print the same words as before (md5 compared after every change).

**Stays at 60** (each picture shown twice): sprite frames (legs, faces: drawn at far fewer than 60 a second anyway), dialog text, menus,
titles, game selector, fades, the prompts and gauges of a duel, 2D effects. At 30 as in the 60 build: pre-match and pre-duel
dialogs, loads. In matches, effects that read the camera themselves (0xAB51F0; code read, not measured) show the true position: up to half a step (1-2 px)
off the players on L pictures.

**Known differences**: the exit of an IE2 special move came 8/60 s sooner than at 60 (64 against 73 frames after the saved moment); the part
that plays has the same length.

**Cutscenes are the tightest scene**: an IE1 special move run without the clock option set (the core's own default) dropped to one picture per
1/60 s (true states, right speed), and went back to 120 with the clock given as 100 %, 120 %, 150 % or 200 %; why was not looked into.

**Not verified**: anything on the Retroid (see the CPU note: if passes do not fit there, scenes fall back to 60 true states, not to a double
image); IE1 story scenes, area changes, crowded towns; an 11-a-side match to the end; goal celebrations at 120.
If the Retroid still misses pictures, raise the game's emulated CPU clock to 150-200 % first.

**IE3**: not started, not even at 60, so no 120 yet. 18 of the 55 IE1/IE2 patch sites are found word for word in `ina_main3ogre.cro` (IE2: 25 of 55,
the rest were found by hand), so it is the same engine and feasible, but it needs its own 60 port first (as IE2 did); the 120 part
is then the `*_2` table of `ie2_match.py` again.

**Tools**: `even120.py` (one state at 60 and 120, `ideal`/`pace`/`news`), `ab120.py` (batch), `ev120.py` (cutscenes), `prof120.py` (time inside a pass),
`cmpimg.py`, `track120.py`. Stock-core and device states load in the rf core once bytes 12-32 of the header hold its revision
(`rfstate.py`); then `cst2st.py` under `EMU3DS_CORE=rf`.
**Lessons**: a bench state made with an older build of the mod ran wild at the duel prompt (`duel_rf.st`, writes to unmapped memory, also with no
new words): remake states after a change, and count "unmapped" in azahar.log before blaming a patch. One corner pixel changes on every
buffer swap: count a picture as new only above a few pixels.

## 120 Hz (2026-12-19: study, then a bench build of step 0 + the field at 120; the shipped 60 fps build unchanged)
- **Abandoned (2026-12-19, evening; taken up again 2026-12-22, see "120 Hz, second round").** The player tried the interpolated build (`IE_INTERP120`) on the Retroid:
  it looked almost the same as 60, and some sprites showed a doubled, dragging image. Decision: the game stays at
  60 fps. The default 60 fps build was pushed back to the Retroid, the `refresh` file was removed and md5s were
  checked. The 120 Hz code stays in the notes behind opt-in flags (default build byte-identical), for reference only.
  Device measurement afterwards (IE2 field, RF 120 app): the emulator presented 120 frames/s, all 8.3 ms apart
  (`dumpsys SurfaceFlinger --latency` on the SurfaceView layer), display mode 120 Hz, so the chain works; the
  limit is the method (walk cycles stay 60, followers sometimes not interpolated: the 24/15 node cap and the
  0x4000 jump limit are the likely causes). Draw cost is that of a real 120 (the whole scene is redrawn on S
  passes). If revisited: lift the node cap, check the followers' catch-up moves.
- **On the Retroid (2026-12-19 08:55)**: "Azahar RF 120" APK installed next to azahar-rf; `out/ie123/mod120` (code.ips + ina_main1/2.cro, auto-detects 60/120) pushed to the shared `/sdcard/Azahar/load/mods/00040000000BB800/` with a `refresh` file (`2`), md5 checked. Previous device files backed up in `out/retroid_backup_20261219/`. **Player check 2026-12-19: field at 120 Hz, but animations broken: Mark's walk cycle
  plays too fast, followers broken** (sent to the 120 Hz session to fix).
**Built (night of 2026-12-19), opt-in flags, default off** (`IE_HZ120=1`, `IE_FINE120=1`; `build_mod.py` with
`IE_MOD_OUT=mod120` writes it to `out/ie123/mod120/` so the normal `out/ie123/mod/` stays the 60 fps build):
- **Step 0, VSync divider (`IE_HZ120`, `patch60.REWRITES["DIV120"]`)**: code.bin's two GSP VBlank handlers
  (0x10EE24 top, 0x10EE68 bottom) bump the VSync counters [0x2B39A8+0x154/0x158] that every nngxWaitVSync /
  nngxGetVSyncCount is built on (watchpoint: the only writers). Rewritten in place as one routine (35 words, no cave):
  svcGetSystemTick per VBlank; when the previous VBlank of that screen was < 0.76 of a 60 Hz frame ago (= a 120 Hz
  display) every other VBlank is hidden from the game (no counter bump, no user callback). At 60 Hz nothing changes.
  Auto-detecting, so the same build is right on a 60 Hz and a 120 Hz emulated display. State in the bss tail: DIV
  0x42FF80 (per screen: last tick, parity), FINE 0x42FF90/98 (fine-mode countdowns).
  Measured (azahar-rf core, `field_rf.st`, walk RIGHT/UP): mult 2 = field screen 30 new images per 60 VBlanks
  (= 60/s), engine delta 1, heap after 480 VBlanks = the mult 1 heap after 240 except 3 words. So the whole
  current mod runs at its normal speed on a 120 Hz display (each image shown twice).
- **Fine mode (`IE_FINE120`, needs `IE_HZ120`)**: a converted scene sets FINE (4) on each update; while it is
  set the divider hides nothing, so on a 120 Hz display the scene updates 120 times a second (the gate is already
  open: FLAG = 2). To keep every delta consumer (timers, sprite anims, 3D anim players, tweens, encounter timers,
  play time) right without touching ~50 sites (out/ie123/hz120/delta_sites.md), the nngxGetVSyncCount thunk
  (IE1 0xA8A980, IE2 0x9ED648) returns a *virtual* count to the main loop's delta read (lr 0xC18B84 / 0xBF3D80): it
  advances by D2 = the real delta halved with carry when the game sees 120 VBlanks/s (0,1,0,1..., HALF), else the
  real delta, so the loop itself stores D2 as the engine delta (1/60 s units; D2 words at 0x42FFA0: D2, carry,
  last tick, HALF, MASK, OFS = virtual - real count). (First tried: repointing the 46/61 literal pools of the delta
  to a D2 word. Works on the bench, impossible in the mod: the CRO file's pools are 0 and filled by relocation at
  load.) What should move every 1/120 s is done with HALF: the field steps are 1 on every update (FIELD120, `bl`
  instead of `movgt r0,#2`), the walk step and cap are halved again (WALK120 at 0xAD87FC; IE2 0xA432B4 and the
  second walk path 0xA42A50), the actor stuck check doubles again (STUCK120 0xB4D5C8, IE2 0xAE34D8); AFADE/VM30 step
  once per 4 VBlank counts (MASK) instead of 2, and take the count rule on delta 0 as well as 1 (`bhi` instead of
  `bne`): D2's 1s fall on counts of one parity, so with `bne` the VM never passed `tst` and the 0 updates ran it
  with no time: a story scene (IE1 clubhouse, "Silvia: Mark!") stood still at 120. TDT (sub-screen layout dt) is
  0.25 per update while HALF. IE2 in `ie2_match.py` (`D2_2`, `FIELD120_2`, ...). Only the field (IE1 and IE2)
  sets FINE today: menus, matches, cutscenes, title stay at 60 through the divider.
  **Readers of the field steps word** ([field+0x1888], literal pools `=0x1888`; 2 at 30, 1 in the 60 fps mod, would
  be 0.5 at 120 so it stays 1 and each reader is handled): the player's walk 0xAD87D4 (WALK120, halved), the second
  walk path 0xAD8A0C (speed * steps capped by distance: the party followers) MOVE2 0xAD8A24 halved while HALF (IE2:
  WALK120_2B 0xA42A50 already), and the per-actor countdown `[obj+0x2E] -= steps` 0xAD934C CDOWN = D2 while HALF
  (IE2 CDOWN_2 0xA43908, `ldr r2, [sb]`). Retroid report 2026-12-19 (build without MOVE2/CDOWN): free roam at 120 but
  followers broken and Mark's walk cycle too fast. Bench (`field_rf.st` RIGHT, D-pad, circle pad and RIGHT+B; each
  120 Hz image matched to the 60 Hz run's poses, `notes/frames120.py` + `notes/pose120.py`): followers were out of step before
  MOVE2/CDOWN (match error 14-18, jumping) and follow the 60 Hz pose sequence after (10-13, monotonic); Mark's walk
  cycle advances one 60 Hz pose per 1/60 s in both builds, so the "too fast" leg animation is not reproduced on the
  bench yet (next: retest on the Retroid with this build; if it remains, record it there).
  Cave space: ina_main1 blocks are nearly full; `layout()` now takes cave-only HOOKS entries (addr None) chained with
  `@@name@@` (the D2 cave is 3 parts).
  Measured (`notes/scroll120.py`, field scroll per VBlank by phase correlation): IE1 walk at mult 1 = 2 px every
  1/60 s, fine at mult 2 = 1 px every 1/120 s on all 240 VBlanks (smooth, same speed); heap after the same real
  time = the 60 Hz heap except a 4bpp icon's anim phase (0x813Cxxx) and 4 words. IE2 (`field_m2boot.st`, LEFT): 1 px
  every 1/120 s, same place at the same real time as at 60. At mult 1 the build gives the same game state as the
  divider-only build (only the CRO code mirror in the heap differs) and the same IE2 scroll as the shipped mod.
  Cold boot of the built files (`modboot.py`, own save copies): IE2 at mult 1 and 2 and IE1 at mult 2, every word
  applied (6701 / 5507), same walk as the forced-word runs; IE1 again with the fork's libretro core and the
  `refresh` file only (no env var: the device path): all words, field reached, FLAG 2; rebuilt after the scene fix
  (5624 IE1 words) and booted the same way: field after the clubhouse scene, HALF -1, MASK 3 (fine mode found 120). Story scene from that boot
  (IE1 clubhouse, idle): at 120 the camera, Silvia's walk and the dialog follow the 60 Hz run; text reveal at the
  same speed; the scene runs ~0.3 s ahead after 3 s (probably the start-of-walk ramp, below).
- **Device**: the azahar-rf fork (docs/3DS.md "azahar-rf fork (external refresh)", APK `out/azahar/azahar-rf120.apk`,
  "Azahar RF 120", installs next to azahar-rf) reads `load/mods/<tid>/refresh` (`2`). Install = `out/ie123/mod120/
  00040000000BB800` + a `refresh` file with `2` next to `exefs/`. On the stock azahar-rf (60 Hz) the same build
  behaves as the 60 fps mod (auto-detect). `build_mod.py` writes that `refresh` file in IE_HZ120 builds. Not tried on
  the Retroid.
- **Not converted (60 Hz logic on a 120 Hz display, correct speed)**: matches (LIVE60/DUEL/THINK), special moves
  (EVENT3D), story 3D scenes, menus, title, hexagon menu. Small gaps in fine mode: the start-of-walk ramp
  (+100..320 per update; already 2x in the 60 fps mod, 4x here; writer not found: 0xAD8630 only sets the speed)
  for a few frames; IE2 story events at 120 not tried (same VM30/AFADE edits as IE1).

- **60 Hz logic + interpolated render (2026-12-19, side session; IE1 field done on the bench, replaces fine mode)**.
  **Built as `IE_HZ120=1 IE_INTERP120=1`** (patch60 `INTERP` block; IE_FINE120 still selects the old fine mode and wins).
  Design: D2 virtual count as in fine mode (engine delta 0, 1, 0, 1 at 120; MASK = 2 at 120, 1 at 60). L pass (delta
  1) = the normal 60 fps update; S pass (delta 0 while HALF) = INPUTI skips input (0xC17E68) and the whole loop runs
  with delta 0 (field mover 0 steps; the field update still rebuilds the picture). FIELDI (the FIELD entry 0xAD90FC)
  also sets both FINE countdowns (divider shows every VBlank) and a marker; MID (0xC18250, `bl 0xB5B5C8`) on a marked
  L pass while HALF writes the midpoint of the last two updates into the camera entry (+0x68 eye, +0x74 target) and
  the billboard node positions ([[0x86099E0]+0x28] list, +0xC/+0x10/+0x14, up to 24 nodes), saving the true values
  in INT (0x42FC00); RESTI (called first thing in D2B, the main-loop delta read) puts them back. Moves over 0x4000
  per 1/60 s are not interpolated. So L shows mid(k-1, k), S shows k (1/120 s of display lag). AF0/VM0 (delta != 1
  paths of AFADE/VM30) and TDT do not step on S passes; on L the 30 Hz count rule tests bit 1 (MASK 2).
  Measured (rf core mult 2, `field_rf.st`, `--force-words`, walk RIGHT): bottom screen shifts 1 px on all 120 of
  120 VBlanks (60 Hz run: 2 px per VBlank with a few 0s); the player crop stays put on screen (characters move with
  the camera: nodes interpolated); walk cycle at 60 Hz speed (pose120: matched 60 Hz frame +1 per 1/60 s). Heap
  after the same real time (120 VBlanks at mult 1 vs 240 at mult 2): 342 words differ vs 3215 for the plain 120
  build (game sees 60): the only interp-specific ones are 126 words of 4bpp sprite graphics at 0x0813C000-0x0813FFFF
  (written by 0x1B6700 from 0xB71FA4, a locked copy/decode of sprite frames): after stopping, the player sprite
  shows a standing frame where the 60 Hz run still shows a walk frame and the NPC idle bob is one frame apart.
  Actor/logic words are identical. Built: `IE_HZ120=1 IE_INTERP120=1 IE_MOD_OUT=mod120 build_mod.py`. Cold boot with the fork core
  (`EMU3DS_CORE=<repo>/out/azahar/azahar_rf_ext_libretro.dylib`, `refresh` = 2, `modboot.py "mash:A:3600,RIGHT*240"`):
  IE1 field reached, 7097/7097 words "mod", 60 buffer swaps in 60 VBlanks, FLAG 2. Not tested yet: NPC talk / story
  scripts (VM0) and fades at 120 (IE1 and IE2), matches and cutscenes (60 shown twice).
  **IE2 field (2026-12-19, side session)**: `ie2_match.py` INTERP120 block, the IE1 caves rebuilt from
  `patch60.HOOKS` sources (names + `_2`, `@@name@@` chains now handled by ie2_match `_patches`, cave-only entries
  with addr None) with ina_main2's addresses. Sites (main-loop call sequence matched against IE1, helpers
  byte-identical, positions checked in RAM on `field_m2boot.st`): INPUTI_2 0xBF2FBC (`cmp r4, #0`), MID_2 0xBF33F4
  (`bl 0xAF20FC` = IE1's 0xB5B5C8 camera build, same code), camera manager [0x8566168] (same entry layout),
  billboard/sprite nodes [[0x85662A8]+0x28] (+0x20 next, +0xC position; node setter 0xA2303C = IE1 0xABB770, 15
  nodes in the state), FIELDI_2 on FIELD_HOOK 0xA4366C (ie2_field no longer hooks it in FINE/INTERP builds), D2_2
  (one cave, `bl RESTI_2` first, MASK = 2 at 120), AF0_2 (fader 0xAEA7E0) / VM0_2 (VM exit 0xA50018, returns 1)
  with AFADE/VM30 edited as in IE1 (MASK). IE2 has no TDT. RESTI_2 does not chain to IE1's match RESTM. Same INT /
  D2 bss words as IE1. Measured (rf core, `field_m2boot.st`, LEFT, `--force-words --ie2`; the player walks
  VBlanks 2-44 at mult 1 and stops on an obstacle, so measure there): camera eye and the player node move 156
  units on every VBlank at mult 2 (312 per 1/60 s at mult 1), bottom screen 1 px on 57 of the first 58 walking
  VBlanks (then the stop ramp); mult 1 scroll identical to the shipped words (`IE_HZ120=0`; its 0s are the phase
  correlation, not the mod); player position at VBlank 2k (mult 2) = VBlank k (mult 1) all the way. Walk cycle
  (frames120 `--ie2`, crop on the party): the S images (odd VBlanks) match 60 Hz frames 6, 7, ... 45, +1 per 1/60
  s (err 7.0); L images (midpoint positions) mostly +1 (err 11.4). Heap 0x08000000+0x800000 after the same real
  time (120 VBlanks mult 1 vs 240 mult 2): 4 words differ, all pass-phase values (0x856654C, 0x8577D78, two
  counters off by 1); no actor/logic word, and unlike IE1 no sprite-graphics words. Rebuilt mod120 (IE2 7960
  words); cold boot with the fork core (`modboot.py --ie2`, its docstring script up to the field, then
  `LEFT*240`): IE2 field reached (Entrada del Raimon), 7960/7960 IE2 words "mod", 60 buffer swaps in 60 VBlanks,
  FLAG 2. Default build unchanged: `IE_HZ120=0 patch60.py | md5` = c7f11da6..., IE2 default words identical to
  the pre-change files (5031 words).
  **IE2 matches (2026-12-19, same side session; IE1 MLOG design ported)**: ie2_match INTERP120 block, caves
  RESTM_2 MW_2 MMC_2 MMP_2 MMB_2 MMID_2 MLOG2_2 MLOGL_2 MLOGS_2 BLINK_2 RIPD_2 RIPF_2 MLOG_2 from patch60's sources
  with per-cave substitutions that must each match (`_I2_SUBS`, asserts: patch60 is edited by the IE1 session).
  IE2 sites: match process 0xB25F64 (IE1 0xB84FCC, same shape) calls the logic 0xAA6200 at **0xB25F8C** (MLOG),
  then the banners 0xAE4ED0, 0xAA5B14 (duel command blink, **BLINK 0xAA5B64** nop, counter [0x8567880+8]),
  0xAA6D60 (touch ripples, **RIPD 0xAA6EC8**, **RIPF 0xAA6EE0**), render pass 0xAA467C(proc, result), TAIL. Replay
  ring recorder 0xAFBB08 (IE1 0xB63894): newest index **mgr+0xC70** (IE1 +0xC1C), count +0xC6C, ball records 0x2C
  at **mgr+0xF48** (same fields), players **22 x 0x20 per entry at mgr+0x1EC0** (copy of the first 0x20 bytes of
  [player+0xE8]; IE1 22 x 0x28 at +0x1E6C, entry stride 0x2C0 vs 0x370). Match camera **0x085664BC** (x, y px; IE1
  0x08609BA8; readers 0xAEF0DC / 0xAF5F54 identical to IE1 0xB58C68 / 0xB5E9D8; 0x8566488 is a pointer, not it).
  States (rf core, booted with the mod120 build at mult 1, `IE_SAVEDIR=modtest/save_ie2`):
  `out/ie123/hz120/match2_rf.st` (IE2 encounter Raimon vs Los Plantaplanchas, formation screen before "Empezar";
  `modboot.py --ie2` script up to `enc:20000,mash:A:2400`, encounter after 1436 VBlanks) and `live2_rf.st` (live
  play: "touch:160:217*8,-*420" from it). Tool: an IE2 copy of `notes/match120.py` (constants MGR/CAM/DELTA, ring
  +0xC70/+0xF48, nodes [0x85662A8], words from ie2_match.bench_patches; kept in the session scratchpad, not in
  the repo). Measured (`live2_rf.st`, 150/60 s, "-*4,touch:120:60*4" = kick): mult 2 delta 1010..., FLAG 2,
  bottom screen new image on 120/120 VBlanks; ball -1,-1 px on every VBlank (60 Hz: -1,-2 per 1/60 s), camera
  and the 10 sprite nodes move on alternate-or-every VBlank by half the 60 Hz step. The state loads with one extra
  update at mult 2 (delta 2 at VBlank 1, as IE1's live_rf.st): ring index 17 vs 16 after 30/60 s idle. Logic
  compared with that update aligned (mult 1 one step longer, the touch one step later): idle 31 vs 30 steps = 1
  word differs (the engine delta); kick 151 vs 150 = 78 words: 75 of 4bpp sprite graphics at 0x08136xxx (one anim
  phase apart, as IE1's 0x0813Cxxx), the delta and 2 words at 0x085A2xxx; ring, players and ball identical.
  Rebuilt mod120 with them: cold boot with the fork core into the IE2 field, 10400/10400 IE2 words "mod", 60
  buffer swaps in 60 VBlanks, FLAG 2; default md5 and default IE2 words unchanged.
  Not measured: duels (same MLOG path: the duel runs inside 0xAA6200 state 11), special-move cutscenes (EVENT3D,
  60 shown twice), menus (60 shown twice), IE2 story events at 120 (AF0_2/VM0_2 untested).
  **IE1 matches (2026-12-19, side session "interp120 IE1 scenes")**: live play and duels (the match logic 0xB7B3AC
  runs once per update, not by the delta). patch60 caves (INTERP block, `IE_HZ120=1 IE_INTERP120=1`, with LIVE60):
  MLOG on the match process's `bl 0xB7B3AC` (0xB84FF4). **S pass** (delta 0 while HALF, MLOGS): logic skipped, DEC 0
  (banners R_B4DD38 and TAIL skipped), FLAG re-armed to 2 (the next L still counts as a 60 Hz update: DEC = LPAR),
  result **0**: the render pass b79fa4 then calls the sprite manager b383b8 with "ran" 0, which only sets a pause bit
  ([0x86099E0]+0x40) and skips the player anim step 0xAC2CF8; sprite node positions still refresh (measured). With
  result 1 the player anims stepped on S too: 0xAC2CF8 steps by ([+0xFC] = delta) << 12 + 0.5, or a default step
  when [+0xFC] is 0 (= delta 0), so player anim timer/frame (+0xCC/+0xD0, ring record +0xC/+0x10) ran ahead (found
  by a watchpoint on player 0 +0xCC: writers 0xAC2D9C and 0xB6DB88). **L pass** (MLOGL/MLOG2): match camera CAM
  saved (MPCAM 0x42FDB0) and the logic run; after a 60 Hz match update (FLAG 2) both FINE countdowns are set; while
  HALF and a new replay-ring entry was recorded, MMID/MMB/MMP/MMC write the midpoint of this update and the last one
  into the newest ring entry (ball x/y/height and the sprites' height copy +0x14; the 22 players' x/y/height; ball
  jumps of 64+ px not interpolated) and CAM (whole pixels; limit 64 px), using helper MW (header + true values into
  SAVE 0x42FA10 as groups `address, n, values`, 0 ends; 492 of 496 bytes). RESTM (called from RESTI when no field
  restore is pending) writes them back at the next delta read. Input: INPUTI (S passes skip input, also touch).
  Measured (`notes/match120.py`, rf core, `out/ie123/hz120/live_rf.st` = live play from `match_rf.st` after "Empezar"
  at mult 1, script "-*4,touch:120:60*4" = kick, 150/60 s): mult 2 = delta 0101..., FLAG 2 throughout, **bottom screen
  new image on 120/120 VBlanks**; ball (ring), camera and the 10 sprite nodes move on every VBlank by half the 60 Hz
  step (ball -1,-3 px per 1/60 s -> -1,-2 / -1,-1 per 1/120 s). Heap after the same real time: 133 words differ: one
  extra logic update at mult 2 (ring entry 75 vs 74, the 22 player objects 0x0863ADC0 + i*0x188, a counter: the
  state loads with a delta-2 pass at mult 2, a load transient), and 42 words of 4bpp sprite graphics at 0x0813Cxxx
  (as in the field). Ring entries 0-74 identical (positions, anims). With the S result 1: 1512 words (anims).
  **Duels** (state 11: DUEL sets FLAG 2, so the same MLOG path; `out/ie123/hz120/duel_rf.st` = live play 48 VBlanks
  before the AI starts a duel, no input: intro sub 10/11, then the command prompt sub 12 waits): at mult 2 FLAG 2
  throughout, bottom 117-118/120 new images (the duel intro load is real-time paced: delta 0000310 there vs one 2 at
  mult 1). Two more per-pass counters ran 2x on S passes because their functions run every pass and also draw:
  the command blink in 0xB7B0E8 ([0x0860AE28+8] += 1, effect 0xAC2C14 every 16 counts; watchpoint on the stock core
  `duel1.st`: writer 0xB7B170, one +1 per update) and the touch ripples in 0xB7BD30 (4 entries at proc+0xA4, delay
  +0xC, frame +0xE). MSTEP (0x42FDB8: 1 on L, 0 on S, written by MLOGL/MLOGS) feeds BLINK (on the nop at 0xB7B138:
  skip the blink block on S; a step of 0 would call 0xAC2C14 twice when the count wraps), RIPD (0xB7BE44 `subne`) and
  RIPF (0xB7BE5C `add`). After that the heap after the same real time differs only by the ~2-update phase of the
  duel intro load (blink count 0xD vs 0xF, was 0xE vs 0x3 = 2x before the fix; the prompt palette flash it drives;
  tick-stamped words at 0x08CDxxxx; one counter 0x0863A144).
  **Not interpolated (shown at 60, each image twice, through the divider)**: special-move cutscenes (Event3D), story
  3D scenes, menus, title, hexagon menu. Menus/title/hexagon step by the delta or a constant dt per update, so a
  draw-only pass at delta 0 only redraws the same image: no visible gain without a fine (half-dt) step, which is
  120 Hz logic, not this design. Event3D (plan, not built): its managers step by the delta, so a delta-0 S pass
  keeps the logic; the anim frame of the bound anim object ([[0x86098C0]+0xC]+0x10, player at +0x910) is **+0x934,
  fx32, +0x400 per 1/60 s** (stock core `out/ie123/auto/00300.st`, left command tap every 90 VBlanks, speed
  nonzero from VBlank 168). An S pass would set every bound anim's frame to frame + step/2 before the update
  (pose evaluated at the midpoint, S shows k + 1/2) and RESTI puts it back; the EVENT3D cave's clock parity (FLAG
  2/3) and tick must not run on S passes, and Event3D must set FINE while playing. Needs an rf state in a cutscene
  (from `duel_rf.st`: pick a special move in the prompt).
  Earlier notes of this task: Goal: on a 120 Hz
  display the logic stays exactly the shipped 60 fps mod (one update per 1/60 s) and the pass in between only draws, with
  positions/camera at the midpoint of the last two updates (MATCH60 idea; the player asked for everything except match
  touch input). Planned pass type from the existing D2 virtual count: D2 = 1 -> logic pass (L), D2 = 0 while HALF ->
  draw-only pass (S). Findings so far (bench: stock core, `states/walk.st` Old 3DS, 60 fps words forced, a bench cave
  skipping input + screen dispatch on alternate VBlanks; probes in the session scratchpad, not kept):
  - **IE1 main-loop pass** (0xC17B14): input block 0xC17E40-0xC1808C (keys, then each phase manager's vt+0x14 at 0xC18040
    -> 0xAC6270 -> the screen's vt+0xC: the field's input handler 0xB96C0C, which already writes actor state = logic);
    screen dispatch loop 0xC18150-0xC181F0 (`blx` at **0xC1816C / 0xC181D4**: manager vt+0x1C 0xB926BC -> screen vt+0x1C;
    the field screen update is **0xB953D8**, which calls the actor mover 0xAD90E4); two more managers at 0xC18224 /
    0xC1823C ([0x8609C20+0x2C/+0x28], not the field: skipping them changes nothing on the field); render section
    0xC18240-0xC18300 (0xB5B5C8 camera build + lookAt every pass, then the draw managers 0xA8CAC8, 0xAD3880, 0xA91F20,
    0xAB9B38, 0xAB6418, 0xABBB8C, camera 4 switch 0xB38144, 0xAD3774, ... 0xB380DC); DS-2D compose (0x17A948 per screen
    and layer), nngxWaitVSync, then the delta read 0xC18B80. INPUT skip = the MATCH60 site 0xC17E68 (`orrs ip, flag, r4`).
  - Skipping input + screen dispatch on alternate passes gives a valid picture, nothing moves, and the logic is untouched;
    the skipped pass does the same GPU work as a logic pass (watchpoints on the linear-heap command/uniform area: same
    writers; nngx calls 0x1BE000-0x1C3000 counted: identical), **but its image is identical to the previous one**, even
    after moving the field camera, model nodes or DS display registers in that pass. So what the field picture shows is
    fixed by something the logic pass writes, still to be found (last probe: words that change on logic passes only).
  - What it is NOT: the camera manager [0x86098A0] (walk.st 0x149BDD80; entry = +[+0x5F0]*0x130, +0x68 eye, +0x74
    target fx32; 0xB5B5C8 copies it to +0x40, to 0x3AC240 and through lookAt 0x148B3C into the native camera floats, e.g.
    0x1400C810): writing it in a draw-only pass changes those floats but not the image. The DS BG scroll registers
    (emulated IO at 0x2DE6E0 engine A, DISPCNT 0x10F0D = mode 5 with 3D BG0; 0x2DF6E0 engine B) never move while
    walking. The DS G3 command entry 0x14993C (and 0x149AA0) is an empty stub: the port draws natively. Model list
    [0x8609920] (+0xC count, +0x14 entries of 0x1C, entry +0x10 node, node +0x54/+0x58/+0x5C position fx32, copied by
    0xC122B0 into the native node at [node+0x44]+0x130 floats): 10 static nodes in walk.st, not the characters. The field
    actors (field +0x30 + i*0xD0, 24, +0xA0 bit 0 = used, +0x80/+0x84/+0x88 position) are not read at all in a draw-only
    pass. The 16-bit words that move while walking at 0x14F6CBxx are the sound sequencer ("msqe"), not graphics.
  - **What works: the S pass = input skipped + the field screen update 0xB953D8 run with delta 0** (r1 = 0, so the mover
    does 0 steps). The picture is rebuilt by the field update itself (a "swap" inside it, never found as a separate
    function), so skipping the dispatch freezes the image. With delta 0 nothing moves on S and the logic after the L
    passes is unchanged (scroll per pass S0 L2). Proof the image follows state: adding 0x130 to the actors' +0x80 before
    S gives S2 L0; adding 0x130 to camera entry +0x68 (eye) and +0x74 (target) AFTER the dispatch (hook `bl` at
    0xC18250, then `b 0xB5B5C8`) shifts the S image by 2 px. So the midpoint can be written after the field update.
  - Render-facing state and writers (debug-core write watch): camera entry above, written in the field update at
    0xB96454 (camera follow, lr 0xB96488) and recomputed by 0xB5B5C8/0xB5B908/0xC13154. Billboard/sprite nodes (the
    characters): linked list [[0x86099E0]+0x28], node +0xC/+0x10/+0x14 position, +0x20 next (walk.st: 13 nodes at
    0x149F2500, stride 0x24), written by 0xC152D4 inside 0xC14EB8 (called at 0xB964FC as c14eb8([0x8609A20], delta)),
    read at draw by 0xABBD24 (from 0xABBB8C/0xABBB94). Field update tail order: 0xB96454 camera, b55ac4(cam, player
    pos), b335e0, b330f4, b38168, b56cf4, b55fd8, c14eb8, b07d30, b33060, b32e90, b94354, b976c0, then b38144 -> G3
    stubs -> ab1994([0x860ABA0+0x18]) -> b380dc.
  - Delta-0 risks on S: AFADE (`cmp r1,#1; bne fade`) steps the fader at delta 0; VM30 stores VMD = 0 and runs the VM
    with no time; TFADE/TDT and smoothing (b55ac4) still to check; compare the heap against the 60 Hz run.
  - Display order planned: L shows mid(k-1, k), S shows k (1/120 s lag): on L, after the dispatch (0xC18250) save the
    true camera entry + node positions, write the midpoint, and restore before the next pass.

Question: can the 60 fps mod become a real 120 Hz one (logic stepping 120 times a second at the original speed) on
azahar-rf, whose built-in mods can run the emulated display at 2x60 Hz (`refresh = 2`, as its Ocarina of Time 3D
"120 FPS" mod does)?
- **Bench**: azahar-rf's libretro core with the multiplier forced by env (docs/3DS.md, "120 Hz bench";
  `EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=2` for any tool). States from the stock core do not load in it; states made by
  cold boot with the mod (`modboot.py` under those env vars): `out/ie123/hz120/field_rf.st` (IE1 field, clubhouse area,
  booted at 60), `match_rf.st` (IE1 encounter vs "Ídolos del béisbol", formation screen before "Empezar", booted at 60),
  `field_m2boot.st` (IE2 field, Raimon's entrance, booted at 120; the A mashing picked IE2 because the hexagon menu ran
  2x). They load only in a boot with the mod installed (`IE_SAVEDIR=modtest/save` / `modtest/save_hz120`; the rf
  core puts the boot's own code back after a state load). Tool: `notes/hz120.py <state> <frames> "<script>"
  [--ram START:LEN]`: same state and inputs at mult 1 and 2, new images per 60 VBlanks, engine delta histogram, and
  guest RAM compared at the end.
- **Measured with the current mod at 120 Hz VBlank** (x axis = VBlanks; one VBlank = 1/120 s at mult 2):

  | Scene | mult 1 (60 Hz) | mult 2 (120 Hz) | Meaning |
  |---|---|---|---|
  | IE1 field, walk RIGHT then UP, 240 VBlanks | field screen 59-60/60 new images, delta 1 on 239/240 | identical | the update fits in 1/120 s; **heap (16 MB) byte-identical after 240 VBlanks**: the game never reads real time here, so everything runs exactly 2x per second |
  | IE1 match, kick-off then live play (LIVE60), 900 VBlanks | after the kick-off: 60/60 images, delta 1 | same from VBlank ~66 | live play fits in 1/120 s on the emulated CPU; the kick-off load (gated 30, delta 4-5 at 60) takes 7-10 VBlanks at 120 = real-time paced, so the 120 run is ~6 VBlanks behind (593 heap words differ, all from that offset) |
  | Cold boot, no input, 2400 VBlanks | Level-5 logo, loading | every image reached at ~1.97x the VBlank count | boot/logo/loading/opening video follow real time: already right at 120 |
  | Cold boot, mashing A, 3600 / 7200 VBlanks | IE1 field at 3600 | IE2 field at 7200 (hexagon menu 2x, other choice) | menus 2x per second |
  | IE2 field (`field_m2boot.st`), LEFT then UP, 300 VBlanks | top 20/12/10/3/4 per 60, field screen 60/60, delta 1 on all 300 | images identical per VBlank | same as IE1; the mult 2 delta/RAM reads failed on the bench (emu3ds's page-table scan picked a stale table after the load, see `hz120.py` `mapped()`), so for IE2 only the images are compared |

  So with the 60 fps mod on a 120 Hz display **everything the mod made 60 Hz, and everything that steps by the engine
  delta, runs exactly twice as fast in real time** (field, followers, menus, title, hexagon menu, FADE60, VM30,
  LIVE60/DUEL/THINK/TICK/DEC, Event3D 3D anims, encounter timers), and the still-30 scenes (pre-match dialogs) too: the
  original limiter waits 2 VBlanks per update, now 1/60 s. Loads, the boot and the movies (moflex) follow real time.
  Audio is DSP-driven (real time): music at normal speed, so voice/effect cues fire 2x as often. Emulated CPU: no
  missed VBlank in field or live play (268 MHz tick accounting, same on the device with CPU clock 100 %); heavier
  scenes (special-move Event3D, 11-a-side story matches) not measured yet. The device must also emulate 120 VBlanks/s.
- **Why it is not "halve again"**: the game's time unit is the VBlank: the engine delta `[0x08609B80]` is an integer
  count of VBlanks, and the 60 fps work relied on "delta 1 = 1/60 s". At 120 Hz the smallest delta, 1, is 1/120 s, but
  every consumer still reads it as 1/60 s. So the systems that were free at 60 (stepped by the delta) now need work
  too, not only the per-update ones.
- **Plan, step 0 (needed before anything at 120)**: a *VSync divider*. Hook the main loop's VSync count (thunk
  0xA8A980 = `nngxGetVSyncCount`, IE2's twin, and code.bin's own VBlank count 0x2B3AFC readers: FADE60/VM30 parity)
  so the game sees count/2, and make the GATE wait 2 real VSyncs per wait (4 per update for 30 Hz scenes, 2 for 60).
  Then a 120 Hz display runs the current mod exactly as today (60 Hz logic, each image shown twice). Small: GATE cave
  + 2 thunks (IE1/IE2) + code.bin; same caves. This is also the safe fallback for every system not done yet.
- **Plan, per system** (opt-in "fine" mode: the gate opens every real VSync and the delta is 1 = 1/120 s only while a
  converted scene runs; everything else keeps the divider):

  | System (hook) | At 120 it needs | Effort |
  |---|---|---|
  | GATE / FLAG | 3 levels: wait 4 (30 Hz scene), 2 (60), 1 (120) real VSyncs; FLAG per scene = level | small |
  | Engine delta consumers (3D anim players 0xB3F598/0xA8EB3C/0xC177BC `frame += speed*steps`, Event3D managers, sprite anims [obj+0xFC], menu anims) | fx32 frame counters: `speed*steps` then `asr #1` while fine (the delta stays 1). Integer counters (sprite anim timers, menu anim frames, encounter timers [+0xE0]/[+0xE4]) cannot take 1/2: subtract on every other VBlank (a parity like DEC), i.e. 60 Hz steps for those | medium: ~50 sites read the delta in ina_main1, same in ina_main2; each one classified (fx32 or integer) |
  | FIELD (steps 0xAD90FC, cap 0xAD87FC, IE2 twin) | walking speed `[obj+0x9C]*steps` halved (`asr #1` after the multiply), cap `asr #2`, start ramp (+100..320 per update) halved; followers are distance-based (free) | small, but useless alone: the player's sprite anim, camera, NPC scripts, fades and the encounter timers must follow (see "Field at 120" below) |
  | FADE60 (TFADE/AFADE) | fader steps on 1 VBlank of 4 (or fader step halved) | small |
  | VM30 (script VM, both games) | VM on 1 VBlank of 4 with delta 4 (waits stay real time) | small (same cave, other mask) |
  | Auto-repeat (0xC17EC8) | already "+ engine delta": thresholds 33/26 -> 67/52 VBlanks while fine | small |
  | Actor "stuck" step check (IE2 0xAE34D8, IE1 0xB4D5C8) | step length doubled at 60 -> x4 | small |
  | LIVE60 / DUEL / THINK (match logic every VBlank) | DEC becomes "1 update in 4"; LOGIC_MOVE_STEP and ball dt `asr #2` instead of `#1`; STEP2 words again (accel /4 -> /8 or by sqrt, braking, sharp-turn factors 0.875 -> ~0.935, heading step /2, rolling ball 0x400 -> 0x200, spin >>6 -> >>7, AI cycle 62 -> 124); all DEC_SITES/DEC_CALLS keep working with the new DEC; RNG rolls per update and the integer counters already found are the risk: each one re-validated with `matchab.py`/`live.py` (axis: VBlanks x2) | large (a session per game, like sessions 6 and 8) |
  | TICK (match clock) | ticks on 1 update of 4 | small (part of LIVE) |
  | EVENT3D / CAM3D (special-move cutscenes, IE2 flyover) | managers step by delta (see consumers row); match clock 1 in 4; the event-script exit drift seen at 60 grows | medium |
  | MENU60, TITLE60, HEX60 | menu anims by delta (consumers row); HEX60's script-VM parity (HPAR) 1 in 4; title timelines re-checked with `menucmp.py` | medium |
  | TEXTW / NAMEK / CELL / FLOOR (layout) | none (not time-based) | none |
  | Dialog text speed (field, 5 chars per 10 VBlanks) | not located; per-update or per-delta, to find | unknown |
  | Pre-match/pre-duel scenes (30 today) | divider keeps them at 30 | none |

  Where an integer counter cannot be halved and the 60 Hz step would show (an anim that visibly steps every other
  image), the fallback is 60 Hz logic + render interpolation (drawn position = midpoint of the last two updates), the
  MATCH60 idea of session 4; it needs the renderer's source of positions per system and caves for the saved values.
  Expect the whole conversion to cost about what the 60 fps work did (sessions 2-13), with less discovery (the sites
  are known) but more classification (the delta consumers).
- **Field at 120, first win?** Not cheap: on the field the player and NPCs are sprites whose anim timers step by the
  integer delta, the encounter timers count VBlanks, the fader and the script VM run per update; making only the
  walking speed 120 would give a smooth glide with 2x-speed leg animation, 2x encounters and 2x fades. The real first
  win is step 0 (the divider), which only makes the current mod correct on a 120 Hz display; then the field as one
  session (FIELD + sprite anims + encounter + FADE + VM + text speed), measured with `hz120.py` against the divider
  build (same picture every 2 VBlanks = right speed).
- **Device route** (azahar-rf applies `refresh = 2` only to built-in mods, i.e. folders in its APK under
  `src/android/app/src/main/assets/bundled_mods/<tid>/<mod>/` with a `mod.ini`; the Mods screen ticks them per game):
  1. **APK with an IE entry and no code** (smallest): `bundled_mods/00040000000BB800/fps120/mod.ini` with `refresh = 2`,
     `exheader = <sha256 of the game's extended header>` (and optionally `code_hash`), no `code.ips`. The loader
     (`src/core/loader/ncch.cpp`) applies the external code patch from `load/mods/00040000000BB800/exefs/code.ips`
     first and a built-in one on top, and a built-in mod with no IPS still counts as active (`mod.active`), so its
     refresh is used. Our mod stays where it is today (exefs/code.ips + romfs CROs + the translation layer). Needs our
     own APK build of azahar-rf (Android SDK/NDK, the fork's gradle build, signing with our own key = installed as
     a separate app or replacing the player's after uninstalling, settings/states kept only if the package id is the
     same) and re-doing it on every azahar-rf update. The `exheader` hash must be computed from the player's ROM (the
     Spanish translation does not touch exefs, so the cartridge's header).
  (Note: azahar-rf's Mods screen lists only built-in mods and *imported* external mods, i.e. folders in
  `load/mods/<tid>/external/<id>/` added with its import button and ticked per game (setting `external_mods`). Ours
  sits "loose" in `load/mods/<tid>/` (classic Azahar layout): always applied, not listed (the screen only says
  unmanaged files were found). Neither kind has a `refresh` field.)
  2. **Frontend change: honour `refresh` for external mods** (e.g. a `mod.ini` or a `refresh` file in
     `load/mods/<tid>/`): a small patch in `FileSys::BundledMods::Begin` / the loader, proposed upstream to
     rfandango; then the stock azahar-rf APK runs our external mod at 120 with no APK of ours. Best long-term route,
     depends on the fork's author.
  3. **Profiling build of azahar-rf** (`-DENABLE_PROFILING=ON`, gradle's profiling build type): only there the
     `debug.azahar.vblank_mult` property is read (`Common::TraceMarkers::RefreshMultiplier`, clamped 1-4), and
     `adb shell setprop debug.azahar.vblank_mult 2` sets it without root, for any game, our external mod included.
     Quickest device test if such an APK is at hand; slower (trace markers), not for playing. Not published:
     each release (checked up to 9fa3232b1-rc / b4888ba34-rc, 2026-12-17) ships one release APK only. Built with
     the fork's `tools/android-profiling/build-install.sh` (`vanillaProfile` variant, same package id as release,
     documented in `tools/android-profiling/README.md` as installing over release with its data kept, but that
     assumes the author's signing key: ours would need the release uninstalled first; the data folder /sdcard/Azahar
     with saves, states and load/mods is outside the app and stays). The fork re-reads its `debug.azahar.*`
     switches while running (`Common::TraceMarkers::RefreshSettings`), so `setprop` takes effect without a restart. The release APK
     ignores the property (checked in the source: the only other source of the multiplier is the built-in mods,
     unpacked from the APK into the app's private `filesDir`, out of reach without root).
  4. Moving our whole mod into the APK as a built-in mod is not possible as is: built-in mods carry a code patch only
     (and .bss), not romfs, and ours replaces CROs (romfs) and the translation layer.
  Testing on the Retroid needs step 0 at least (without it the game runs 2x).

## States (`states/`, not in git, cheats off)
| State | Where |
|---|---|
| `boot1500.st`, `menu.st` | Old 3DS: opening / game selection menu |
| `loaded.st`, `t2.st`, `walk.st` | Old 3DS: IE1 overworld, clubhouse area (`walk.st` near Raimon's field) |
| `enc.st`, `match0.st`, `match1.st` | Old 3DS: random encounter "Pies ligeros" (pre-match / kick-off) |
| `zeus_ko.st`, `zeus_play.st` | New 3DS: from `.09.cst`, extra-time kick-off / just started |
| `duel1.st`, `duel2.st` | New 3DS: duel Axel vs Ares (command prompt) |
| `ie2field.st` | Old 3DS: IE2 (Ventisca) field, Raimon's entrance, from `menu.st` + the player's IE2 save |
| `ie1_menu.st`, `ie1_team.st` | Old 3DS (from `walk.st`): IE1 pause menu open / Plantilla submenu open (session 10) |
| `ie1_title.st` | New 3DS, save `save_ie2_1212`: IE1 title screen just after START (logo intro, menu) |
| `ie2_title.st` | New 3DS, save `save_ie2_1212`: IE2 title logo intro (from `ie2_menu.st`: touch IE2 twice, START x3; session 11) |
| `ie2_s01.st`, `ie2_s02.st`, `ie2_s03.st`, `ie2_s03b.st`, `ie2_s03c.st` | New 3DS, from the player's Retroid states of 2026-12-14 (`cst2st.py`): IE2 mini-match formation screen / statue terminal event / caravan event and its Parliament part (session 12) |
| `ie2_pre.st` (`ie2_s01b.st` = the same + 600, scratch) | New 3DS: IE2 pre-match right after the stylus prompt, stadium flyover from VBlank 34 (session 12) |
| `ie2_goal.st` | New 3DS: IE2 goal scene (Event3D) near the end of the ball-into-goal shot, then GOAL anim and celebration (from `ie2_celebration_mod60.cst`, session 12) |
| `out/ie123/ie2v32_menu.st`, `out/ie123/ie1v32_menu.st` | New 3DS, mod cold boots with the v3.2 CROs: IE2 (save `save_ie2_1215`) caravan, pause menu open + team status; IE1 (save `save`) field, pause menu open (2026-12-16) |
| `ie2_menu.st`, `ie2_ko.st`, `ie2_duel.st` | New 3DS, save `save_ie2_1212` (IE_SAVEDIR): hexagon menu / IE2 encounter live play after kick-off / live play then duel + special-move cutscene (see "seventh session, part 2") |

Code patches on the bench: `notes/patchpace.py <state> <n> <keys> 0xADDR=0xWORD [--old] [--shot tag]`
writes them right after load_state (before the JIT compiles them).
`out/ie123/auto/00300.st` (tackle "Entrada tormenta" cutscene starts ~60 frames in) and `00900.st`
(shot "Disparo con rebotes" ~40 frames in) come from `notes/autoplay.py duel1.st 6000`.

## Tools (notes/)
- IE3 and both later games: `align3.py` (IE2 -> IE3 address map), `port3.py` (pattern site finder), `dis3.py <1|2|3> <addr> <n>` (disassembler,
  `lit`, `to` queries), `vt3.py` (class name -> vtable), `run3.py` (one build: pictures/s, delta, watch), `tour3.py` (a key script in the three
  builds, pictures compared), `cyc3.py` (counters that go round once per update, patched or not), `regress.py` (two sets of words, picture by
  picture), `boot3.py` (cold boot of the built mod into a version of IE3).
- 16:9 overworld: `widefield.py core|game <state> <tag> <0|1 or K> "<script>" <frames>` pictures of the bottom screen widened by the
  emulator or by the game, and the heap's md5.
- `drive.py <state|boot> <out|-> "<KEYS*n,mash:K:n,touch:X:Y*n>" [shot_every]` (env OLD3DS=1 for
  the Old 3DS states). Touch coordinates are bottom-screen pixels (320x240).
- `encounter.py` random-walk until the screen changes; `autoplay.py` lets a match run tapping the
  left command button every 90 frames and saves a state every 300 frames.
- `deadcode.py [code|m1]` static dead-code candidates; `execwatch.py <state> <n> <keys|tap>` /
  `execboot.py <n> [--a-every N]` runtime traps on them (`sweep()` loops until clean).
- Matches (session 4): `matchab.py <state> <frames> "<a-b:touch:X:Y[:X2:Y2];a-b:KEYS>"` original vs
  patched match logic state (counters, ball, 22 players, camera) frame by frame, `SHOW=<col>` prints a
  column; `pacetap.py <state> <frames>` new images per second while the match plays itself;
  `skipchg.py <state> <from> <to>` RAM changed on skipped passes; `ramcmp.py <state> <frames>` whole
  RAM range original vs patched; `mscan.py <state> <updates>` per-update counters grouped by player;
  `corr.py <state> <addr> [n] [--tol t]` RAM words that follow a value linearly (render copies).
  `IE_MATCH60=0` in the environment = patch v0 (field only) for every tool and `build_mod.py`.
- Live play at 60 (session 6): `live.py` (original vs LIVE60 per VBlank, EXTRA=addr:type columns),
  `compact.py` / `compact_check.py` (cave space in ina_main1), `ghidra_m1.py` (decompile ina_main1),
  `live_catalogue.md` (per-update sites still to do). `IE_LIVE60=0` = build without live play at 60.
- Special-move cutscenes (session 5): `cut.py <state> <phase> <frames> [--patch] [--npy --tag t] [--rows
  --w addr,...] [--force a-b]` replays an autoplay state with its taps (phase = the state's frame),
  `cutcmp.py <tagA> <tagB>` best-matching frame of A for each frame of B, `cutanim.py` Event3D anim
  entries (state, frame), `cutcall.py` LR logger during a replay, `cutdump.py` memory dumps at frames,
  `cscan.py`/`cscan2.py` per-update counter scans, `refs.py <addr>` static branches/literals to it.
- Duels and AI rate (session 7): `duelab.py <state> <frames> "<script>"` match-process phases (state/sub,
  VBlanks, new images) original vs patched; `statedur.py <state> <frames>` player-state episodes both builds;
  `port2.py [radius]` (env FUZZY=1) IE1 match sites -> ina_main2 by instruction pattern.
- IE2 matches (session 8): `ie2_match.py` (patch), `IE_GAME=2` for matchab/live/duelab, `modboot.py --ie2`.
- Menus (session 10): `menucmp.py <state> "<KEYS*n,...>" [--game 0|1|2] [--force] [--old] [--tag t]` first VBlank of
  each image original vs patched + best original frame for each patched frame (`--force` holds the gate open to
  see how an unpatched scene would pace); `period.py <state> <n>` period of a looping animation both builds;
  `menuscan.py <state> "<keys>" <from> <to>` per-update counters in a window; `lrlog.py <state> <func> <n> "<keys>"
  [reg]` LR/register logger with the cave assembled before the core starts. `IE_MENU60=0` = build without menus.
- Session 12: `cst2st.py <in.cst> <out.st>` clean bench state from a Retroid state saved with any mod build;
  `abshot.py` original | patched screenshots at the same VBlanks; `abdump.py` per-VBlank memory dumps of both builds.
- 120 Hz (2026-12-19): `hz120.py <state> <frames> "<script>" [--game 2] [--ram START:LEN]` same state at a 60 and a
  120 Hz emulated VBlank on the azahar-rf core (images, engine delta, RAM diff); states in `out/ie123/hz120/`.
  `scroll120.py <state> <vblanks> <key> [--from N] [--force-words] [--ie2]` field scroll per VBlank (bottom screen,
  phase correlation) while holding a key; `--force-words` writes the current build's words after the load.
- 120 Hz interp, matches and any scene (2026-12-19): `match120.py <state> <n60> "<script>" [--mults 1,2] [--save st]
  [--ram START:LEN] [--show N] [--from N] [--shots DIR]` with `IE_HZ120=1 IE_INTERP120=1`: same real time at mult 1
  and 2 (script and length in 1/60 s units, each step held m VBlanks), patch60 words forced; new images per 1/60 s,
  delta/FLAG patterns, per-VBlank moves of the newest replay-ring ball, the match camera and the sprite nodes
  ([[0x86099E0]+0x28]), heap compare. rf states: `out/ie123/hz120/live_rf.st` (IE1 live play, "touch where to kick"
  prompt; "-*4,touch:120:60*4" kicks), `duel_rf.st` (AI starts a duel 48 VBlanks in, no input).
- `pace.py <state> <n>` per-frame change pattern of both screens; `force.py` same with a word
  forced; `diff12.py dump|cmp` snapshots of bss + heap + linear heap; `watch.py` debug-core
  watchpoint; `fpsobj.py` cSysFPS dump.

## Lessons
- Equal final pictures do not prove a menu: a glow at 4 times its speed passes. Measure the period of what moves by itself.
- A counter gated to skip updates must also skip what hangs on "counter == 0", or that runs once per skipped update.
- Before blaming a change for different pictures, run the same words twice: in matches the bench shows some pictures a refresh sooner or later.
- When a scene drifts, list start and end of each script command in both builds: the command at fault shows at once.
- To know if a blink or a loop is right at 120, count what it is *given* per VBlank by caller, original against mod: one hook on the common step
  function lists every faulty caller at once, also the ones nobody has seen yet. A period read from pictures misled (4x looked like 2x).
- An effect may be several pieces that only together cover the screen: look at where they reach, not at each one's width.
- "As wide as the screen" does not tell a fade from a picture: look at what it draws (its texture) before stretching it.
- A wider view needs its own look for culls in every engine and for every kind of thing drawn: the overworld's scenery is never culled by
  the sides, its characters and the match's players are, at 4:3, and it shows only as players that are
  not there. Compare a list of positions in memory with the picture, or drag a player across the edge.
- The software renderer's threads fight each other over small triangles: a bench core that rasterises on the calling thread
  (`process_scanline()` instead of `sw_workers.QueueWork`, sw_rasterizer.cpp, never committed) is many times faster in 3D scenes, and
  several runs fit side by side. DRAWS (`ie.nodraw`) are constants in compiled code: they need the state out and in again.
- A state or picture that lacks something in the software renderer may be an emulator bug, not the bench: the portraits and the pause
  fade were blank because a shader never writes a W it uses (0 on the CPU, 1 in the generated shaders). Fixed in Azahar 27fae50e0.
- Always check a real cold boot on the device: the bright sides of the pause fade could not be seen on the bench.
- Input that is wiped on draw-only passes may be read one update later: look at every reader of the word, not only at the one that fails.
- A prompt that fails for the player: ask for its exact text and a save next to it first; hours of tests on other prompts proved nothing.
- A bench cave must not share a guest page with data it writes every call (e.g. a ring buffer in the bss tail): the
  JIT sees the store as self-modifying code, recompiles, and the run crawls (minutes per VBlank). Put the cave in dead
  code.bin (patch60 POOL) and the buffer in the bss tail. Likewise compute patch words before the core starts.
- Before patching text spacing, render the glyph bitmaps (`out/ie123/font/tools/bcfnt.py`): a translation's
  "letter gap" can be inside one glyph (v3.2 draws "at", "re", "Ja" as single word-piece glyphs).
- Text that looks "too big and spread out" in a translated Japanese game is usually a fixed per-character pitch made for
  full-width glyphs: log the advance (pitch, glyph width, character, caller) inside the layout loop with an LR-logger
  cave whose `reg` is a small instruction sequence, then give Latin bytes their glyph width. A font switch around one
  call (save/set/restore the manager's fields in a cave that replaces the `blx`, stack untouched) shrinks one box only.
- `hook.word_at` reads ina_main1 unless `CRO=2` is set: a logger hooked in ina_main2 without it re-executes a wrong
  word and hangs the bench. A bench cave in the bss tail must not overlap `hook.BUF` (0x42F800-0x42FA08).
- **A pacing hook on shared engine code needs a scope.** The event script VM serves both story scenes and the match's
  special-move scenes; VM30, meant for the story, broke the special moves. Gate such hooks on the phase they were
  measured in (ADVVB stamp from a phase-only call site) and re-measure every scene type the code serves.
- A scripted walk that "never starts" at 60 is not a timer: dump the actor table of both builds (`abdump.py`), watch
  the actor's state byte, and follow the first divergent branch (debug-core read/write trace of the actor, both builds,
  same update). Here a per-update step length was compared with a fixed "stuck" threshold.
- A story script VM whose waits subtract the delta still runs ahead at 60 when commands yield one update each:
  run the VM on the 30 Hz updates only with a doubled delta (one hook on its delta load), not each wait.
- A cutscene with no character anim (camera-only flyover) can share a screen with gated cutscenes: key the gate on
  the camera anim player (speed and its "segment ended" flag), not on the character anim entries. Check a cutscene
  with and without taps during it: taps can change when it ends in both builds.
- Any fixed threshold on a per-update distance (stuck/slide checks, "moved less than X") breaks when steps are halved:
  scale the measured value, not the threshold literal, so both builds compare the same real-time quantity.
- Screen faders that step once per update are shared by every scene: a parity skip (odd VBlank while delta is 1) at
  each call site fixes all 60 Hz scenes at once. Check every caller (`refs.py`): each phase manager has its own copy.
- A scene whose logic is a script VM: gate the VM to the 30 Hz updates (DEC-style) and halve only the animation dt;
  then skip the input read on the skipped updates, or presses that start on them are lost (edges per read).
- "Which code runs this screen?": every scene is a screen object under a phase manager; read the managers the main
  loop dispatches (log r0 at the dispatch), then [mgr+0x2C]/[mgr+0x30] and name their vtables through the GetName
  stubs. A cave on the manager's dispatcher with a vtable whitelist opens the gate for a whole family of screens.
- CRO vtable slots are rewritten by the relocations at load: hook the function entry (`b cave`, the cave repeats
  the moved instruction and branches back), never the slot.
- Static screens look animated in pace counts: the bottom screen's pixel (359,0) toggles on every buffer swap. Mask
  it before counting new images or looking for animation periods.
- Count-per-update input code (auto-repeat) is easy to miss: hold a direction in a menu and compare repeat VBlanks.
  Making a counter real-time (+ delta, thresholds doubled) needs a cap on delta, or one load hitch fires it.
- Compute patch words (anything that calls `hook.assemble`) before creating the emulator: forking with the core
  loaded is extremely slow.
- A scene that "runs too fast" after a gate change: first list the state sequence of both builds (state byte per
  VBlank), then watch the state byte's write in the original: the writer sits right after the per-update countdown.
- Porting between the IE CROs: once one function pair is known, struct offsets often shift by a constant (IE2
  mgr = IE1 + 0x40 around +0xB40): grep the known IE2 function for the shifted offsets before scanning RAM.
- A scan of "per-player words that change" can land in the next player's entry when sub-structs are packed
  arrays (IE2's 0x20-byte [p+0xE8] entries): check the stride between players before naming a field.
- A scene whose systems already step by the engine delta needs only the gate, but check what it
  polls: loaders that advance once per main-loop pass finish in half the VBlanks at 60. Open the
  gate only once the scene's own content is ready (here: the anim player's speed is nonzero).
- When cave space is gone, rewrite the hooked function's tail in place: leftover `nop`s from the
  port, a tail call turned into `bl` + the existing epilogue, and a cave that answers in the flags
  (`ands`) instead of a register saved 3 words here. FLAG can carry parity: set 2 and 3 in turn
  (the gate takes 1 off per frame), so a per-update tick can run every other update.
- Bench cutscene frames render at ~3 fps in software: compare top-screen snapshots per frame
  (`cut.py --npy`, `cutcmp.py`) instead of PNG screenshots, and run every long measurement in the
  background. Autoplay states need the same taps replayed (`cut.py` phase), or nothing happens.
- IE 1-2-3 is three DS games ported as CROs over a small code.bin "DS platform" layer. The DS
  `OS_WaitVBlankIntr` became a stub (code.bin 0x14A8AC `bx lr`), so the old "delta <= 1 -> wait and
  add 1" in the main loop no longer waits: it only fakes delta = 2. Look for that kind of leftover
  before assuming a frame limiter is gone.
- Hook-logging caves (`notes/hook.py callers`) answer "who calls this with what" in one run; the
  debug-core watchpoint's `lr` is often stale for leaf stores, the cave's LR never is.
- A `bl` from a CRO into a code.bin cave works (same as ORAS), and patched CRO files in
  `load/mods/<tid>/romfs/cro/` are picked up by Azahar.
- `findpos.py`-style scans (monotonic words while walking) found the player in one run; then a
  watchpoint and three disassemblies led to the field's own "steps" multiplier.
- Don't import another game's `notes/` modules (ORAS `build_mod` imports its own `patch60`, which
  then shadows this game's): copy the helper instead.
- `emu3ds` cached the first code page as `code-<tid>.page` reading the title ID from 0x118 of the CCI
  (always zero), so every game shared ORAS's page and the page-table search failed. Fixed: NCSD media
  ID at 0x108.
- Random encounters only happen outdoors (user tip): `encounter.py` found one in ~2700 frames.
- The AI plays matches by itself; Zeus shoots and tackles with special moves, so cutscene states can
  come from `autoplay.py` without driving the touch screen.
- "Unreferenced" is not "dead": in ina_main1 most such functions are entered through a short leaf
  preamble before their `push` (callers branch to the preamble), and code.bin functions are reached
  by name through static.crs exports. Extend functions back to the previous return and include the
  export table, then prove at runtime with traps from power-on (states miss boot-only code).
- Instruction fetches are not seen by the debug core's memory watchpoints; to prove code never runs,
  trap the entry words (`bl TRAP`, LR logged) and re-run excluding hits.
- A fixed-step DS game whose renderer reads a per-update snapshot (here the replay ring) can go to 60
  without touching the logic: run the logic every 2 VBlanks, and on the passes in between only
  render, with the snapshot's positions set to the midpoint of the last two (restored before
  anything else runs). Logic stays bit-identical to the original, so A/B tests are exact.
- To find what the renderer reads: skip the logic on alternate passes, then watch reads (debug core)
  of the logic objects on a skipped pass: nothing read them, the ring was read 443 times.
- Everything that runs per main-loop pass outside the logic must be checked: here input dispatch
  (made presses land an update early) and the sprite manager's "logic ran" flag (anims at half speed).
- A "dead" block must not start right after a live function's return: what follows `pop {..pc}` is
  usually that function's literal pool. Check every `ldr [pc, #]` target from outside the block
  (session 4: the first 0x18 bytes of POOL were live constants, the mod crashed at boot) and always
  boot the built mod (`modboot.py`), bench `apply()` from states does not exercise boot code.
- Porting between the IE CROs: exact instruction sequences of 2-3 words (with literal offsets and
  branch targets left out) find the same sites in another game's CRO in seconds; then read the
  map address from a state (`cros.py`) before writing words, because the CROs overlap in memory.
- Don't put ";" in cave comments: `hook.assemble` splits lines on ";" (use "," or "@" only).
- A fixed-step AI that lets one player decide per update (round robin) doubles the team's decision rate at
  60 Hz even when every timer is right. Gate the whole "who thinks now" section on the 30 Hz updates, not the
  decision function: skipping the decision itself leaves the request pending and the player re-asks next update.
- Compare AI or RNG activity only before the two builds' matches diverge (cumulative counts per 30 VBlanks
  from the same state); totals over 20 s are dominated by divergence (possessions, stoppages).
- A screen whose timing waits on a per-update fader or a sub screen (IE2 title: sub-screen keyframes, the screen
  fader 0xAEA7E0) is not fixed by halving dt in the main screen: find what the visible step WAITS on (the state
  machine's poll, e.g. `vt+0x5C` -> fader busy byte) and skip that per-update step on every other 60 Hz update.
- A method called once per screen (r1 = 0/1) runs twice per update: a counter undo there must check the screen index.
- Before porting a scene, check it has something to gain: `menucmp --force` new images per 60 VBlanks and
  `period.py --force`; a static dialog at 60 adds swaps but no image.
- `until ! pgrep -f name` in a background shell matches its own command line and never ends: wait on a
  file (`until [ -s out ]`) or `pgrep -f "Python.*name"`.
- Text spaced wrong on screen while the layout's x looks right: change the advance and measure the screen step
  (pixel columns of the screenshot). Here "step = dx + 10" showed a per-glyph sprite-slot origin added on top of an
  absolute position, not a width problem.
- Translated text over an untouched video: diff the whole archive.fa against the Japanese dump (sizes + bytes,
  ~1 s with the B123 parser) instead of guessing names. Here the video and its .dat were Japanese and the text
  was a separate bottom-screen picture (`title_movie_bg`) drawn under the movie.
- 120 Hz (azahar-rf core): its state loads put the code of the current boot back (`Loader::BootCode`), so a state from
  a modded boot only works in a modded boot, and the page table can be empty for the first VBlank after a load (read
  through `emu.host()` first). Python's `hash()` of bytes differs between processes: compare images across runs with
  `zlib.crc32`. The game's time unit is the integer VBlank: at a 120 Hz display every delta-driven system runs 2x,
  so 120 Hz is not a re-halving of the 60 fps patch but needs every delta consumer classified as well.
- 120 Hz interp: a function that runs every pass, steps something per call AND draws cannot simply be skipped on
  draw-only passes. Find them by comparing the heap after the same real time (match120.py --ram --show), watch the
  word that runs ahead (debug core, stock state), then gate only the step (MSTEP: 1 on logic passes, 0 on draw-only
  ones). Beware a 0 step before a "== 0 every N" check: skip the whole block instead (BLINK). A "logic ran" flag
  that also selects a default step when the delta is 0 (0xAC2CF8) must be 0 on draw-only passes.
- rf-core state loaded at mult 2 runs its first pass with delta 2: the 120 run ends one logic update ahead of the
  mult 1 run after the same real time. Compare ring entries / logic words with that one-update offset in mind.
- 120 Hz fine mode: every cave that decides on "engine delta == 1" (AFADE, VM30, TDT) breaks when the delta runs
  0, 1, 0, 1: its 1s land on one VBlank parity. Test any new delta gate with D2 (a story scene, idle, at mult 2).
- 120 Hz fine mode: never repoint the literal pools of a CRO global (the engine delta) in a mod: the CRO file holds 0
  there and the loader fills them by relocation (the bench, writing words into RAM, hides this; the build fails with
  "expected 08609B80 ... found 00000000"). Change the value at its single writer instead (here: a virtual
  nngxGetVSyncCount for the main loop's delta read).
- A `bl` in a cave clobbers lr: read the caller's return address from the stack (`push {r4, lr}` ... `ldr r2, [sp,
  #4]`). A thunk hook (`ldr pc, [pc, #-4]` CRO import stub) is a cheap place to filter by caller.
- emu3ds after an rf-core state load can pick a stale page table that lacks the heap: `_find_page_table` now prefers
  the table mapping the most heap pages (0x08000000-0x0FFFFFFF). Write bench words before the first `step()` after a
  load, or the JIT keeps the old blocks.
- ina_main1's freed cave blocks are nearly full; split big caves into cave-only HOOKS entries (addr None) chained
  with `@@name@@`, and keep state in the bss tail (0x42FF80+), not in caves.
- To find what a port draws from, first check whether the screen update itself rebuilds the picture: here a pass
  that skipped the field update re-showed the old image whatever was changed (camera, nodes, DS registers), while
  running the same update with delta 0 rebuilt it from the current state. A draw-only pass = the normal update with
  delta 0 (nothing steps) plus input skipped; then edit the render-facing state after the update (midpoints).
- Greedy cave placement takes the smallest block that fits in HOOKS order: new big caves placed first can starve the
  shipped ones ("no room for cave TITLE"). Put new caves last (reorder HOOKS), keep each under ~60 bytes, and move a
  rare path of a full cave into its own cave (`bne @@AF0@@`) instead of growing it.
- IE2 reaches IE1's FIELD cave through the IE1 hook word (ie2_field.field_cave): a hook moved into an ina_main1
  block is not mapped while IE2 runs. In INTERP120 IE2 has its own FIELDI_2 cave in ina_main2 instead.
- Porting an IE1 cave set to IE2: same DS engine, many helpers are byte-identical. Find the IE2 sites by matching
  IE1's main-loop call sequence (literal globals + `bl` order) and searching IE1 helper bytes in
  `out/ie123/ina_main2.mem`, then check in RAM; rebuild the IE2 caves from `patch60.HOOKS` sources with an address
  substitution (`ie2_match._i2_src`) so later IE1 edits follow, but strip IE1-only chains (RESTM): other sessions
  edit patch60 at the same time.
- A bench walk must stay inside the walkable stretch: field_m2boot.st LEFT stops on an obstacle at VBlank 44
  (mult 1), and the stop looked like a 120 Hz freeze until the mult 1 run showed the same positions.
- `screenrecord` over adb: write to an absolute path in /data/local/tmp. A relative path set off a scan of the whole storage, and the
  game ran at 110 until it ended.
- A main loop may step things by a constant per pass far from any screen's code: after raising the refresh of a new screen, compare the first
  appearance of every picture, not only how many there are.
- Do not skip updates of a dialog screen (EventDummy): the match jumped over the presentation after it. Ask for the refresh only.
- A state only loads in the console mode it was made in (`OLD3DS=1` or 0); the wrong one dies without a message.
- Keep bench tools and states in `out/`, not in the temporary folder: a restart of the computer empties it.
- `gpulog.BUF` is at 0x42F7C0: since the eighth round 0x42F7C0-0x42F93F is the mod's (BAN_SHOWN), so do not log with it over a banner or a duel.
- States do not hold code.bin: a state of the built mod needs a bench save folder with the mod installed (`IE_SAVEDIR=modtest/save_n1|n2`), or
  the shared code is the original's and everything runs at half the rate. `modboot.py` can also lose the page table when it loads its own state
  at the end ("all unmapped"): load that state in a new process and check there.
