# IE 1-2-3 at 120, round 3 (branch ie123-120)
Commits: f5e584e, e8bddb5, f5a49e1, acc06d7, 57c2c29. Mod to install: out/ie123/mod120 (rebuilt after f5a49e1). Details: games3ds/ie123/GAME.md "120 Hz, third round".
- Fixed: double characters when running (IE1, IE2), one A press counting twice in dialogs (IE1 and IE2, only at 120), IE1 goal shot
  (120 build and default 60 build, 6 words), matches = original logic update by update.
- Default 60 build: only those 6 words changed. out/ie123/mod is rebuilt with them.
- DECISION for the player: 60 build matches are slightly easier than the original (IE1: rivals 3.6 % slower). The mod120 files on a
  60 Hz screen fix that (field identical), at the price of duel prompt/gauges and celebration at 30. Not switched.
- Not verified: anything on the Retroid; IE2 goal shot start, IE1 pre-match flight, IE1 story scenes; IE2 60 build over many matches.
- Do not load emulator states made inside a match with an older build (players move at half speed). In-game saves are fine.

## 2026-12-23, fourth round (commit 905e705, branch ie123-120, not pushed)
- Cause of the blur: our CALC shortcut on draw-only passes (camera 120, matrices 60). Removed; plus SLIDE (sliding stage in special moves).
- To install after the player's yes: out/ie123/mod120/00040000000BB800 (code.ips d99a0653, ina_main1.cro 2cf7a737, ina_main2.cro af62e756, refresh).
- Do not load emulator states saved with an earlier build of the mod (old hooks stay in memory: frozen scene in IE1, hang in IE2). In-game saves are fine.
- Details and numbers: GAME.md, "120 Hz, fourth round".

## 2026-12-23, fifth round (commit 1ffd3d4, branch ie123-120, not pushed)
- Matches: lines, arrow, players, shadows, ball, ground sprites now move on every picture (were 30 a second in whole pixels). Shot prompt (match state 13)
  30 -> 120: that was the duel at 30 in the recording. Fades in 32 steps instead of 8, same length. IE2 fades into duels ran 4x too fast: fixed.
- Still 30: loading behind a black screen at the start of a 3D scene (0.7 s IE1, 1.3 s IE2), as in the original.
- Carrier stops: same as the original with the same touches (16-31/60 s when lines follow each other or a rival is near). Not a fault of the build.
- To install after the player's yes: out/ie123/mod120/00040000000BB800 (code.ips bc5e3b42, ina_main1.cro 194638d9, ina_main2.cro 409c79e9, refresh 7448d879).
- To check on the device: a shot at goal (prompt at 120), a goalkeeper prompt, fades around a duel, drawing a line while the pitch scrolls.
- Do not load emulator states saved with an earlier build of the mod. In-game saves are fine.
- Details and numbers: GAME.md, "120 Hz, fifth round".
- INSTALLED on the Retroid 2026-12-23 with the player's yes, checksums match. Copy of the previous files (905e705): out/ie123/hz120/retroid_backup_905e705. Not played yet.

## 2026-12-23, sixth round (commit e9562ff, branch ie123-120, not pushed)
- After the player's play of round five. Fixed: finished line throbbing in the first pass, dialogs / VS banner / portraits before a duel or match 30 -> 120,
  menus 60 -> 120, VS lightning (IE2) that ran 4x too fast in the 120 build.
- Not a fault: drops around fades = the game's own loading (0.17 + 0.10 s, same in the original). Emulated CPU at 200 % in Azahar shortens them.
- Stays at 60: hexagon game selector.
- compact.py now leaves alone six functions that the Spanish v3.2 translation changes or jumps into. Remake the list for another translation version.
- To install after the player's yes: out/ie123/mod120/00040000000BB800 (md5 code.ips 7acffe7b, unchanged; ina_main1.cro 6a00b779; ina_main2.cro b8eb4997;
  refresh 26ab0db9). Copy of the installed round five: out/ie123/bench6/mod120_r5. INSTALLED on the Retroid 2026-12-23 with the player's yes, checksums match; not played yet.
- Do not load emulator states saved with an earlier build of the mod. In-game saves are fine.
- Bench tools and states now in out/ie123/bench6 (the temporary folder was emptied by a restart of the Mac).

## 2026-12-23, seventh round: touch before a story match (FIX = commit a9e81fd, branch ie123-120, not pushed, not merged)
- "Take out your stylus" never took a touch at 120 (reproduced from the player's IE2 save; IE1 has the same fault). Cause: hook INPUTI wiped the text window's
  touched mark on draw-only passes; now it is kept in 0x42FFC8 and put back before the next read. Only patch60.py (INPUTI) and one count in ie2_match.py change.
- ie-wide-field: mod120w has the same fault until rebuilt with this commit. 0x42FFC8 is now in use.
- To install after the player's yes: out/ie123/mod120/00040000000BB800 (code.ips 7acffe7b, unchanged; ina_main1.cro 3a371ad9; ina_main2.cro 7f25c2c4;
  refresh 26ab0db9, unchanged). NOT installed. The Retroid uses the external mods layout: do not use build_mod.py --push.
- Do not load emulator states saved with an earlier build of the mod. In-game saves are fine.
- Not checked: the picture itself in IE1, IE3, the 16:9 build, the Retroid.

## 2026-12-23, eighth round (merge c77641a plus the commit after it, which repairs a wrong jump of the merge, on branch ie123-widefield, not pushed, not merged into ie123-120)
- Special moves buttons scattered in a duel (IE1 and IE2): hook BAN (IE_INTRO120) put old places over elements the game had just replaced. Reproduce: IE1 state
  duel1, tap the lightning at 160,222. Fix in BAN/BANL/BANE, new words BAN_SHOWN 0x42F7C0-0x42F93F. Same with 16:9 and plain 120.
- One touch fix only: TOUCHED from a9e81fd. ie2_match cache key now has every IE_* switch.
- Final builds and zip: ds-60fps-ie123-widefield/out/wide/release/ie123-120fps-20261223.zip (md5 b4a81782c13186121a45f6d6843c337f). NOT installed. This replaces the "Two match bugs" paragraph in ie123-widefield.md.
