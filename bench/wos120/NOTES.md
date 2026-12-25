# Spider-Man: Web of Shadows at 120 fps (WideMelon 120)

Commits in ds-60fps (not pushed): 0a15f75 (refactor: caves/*.s + notes/build_codes.py, 60 fps codes
byte-identical, checked with `build_codes.py 2 --check`), e9342f5 (games/wos120, folder "120 FPS",
324 codes, public page "... for WideMelon 120", README row). master.xml (local, gitignored) got a
"120 FPS" folder under CS5E; its "60 FPS" folder is unchanged. Nothing sent to the Retroid.

Full results, rounding list and what is not checked: games/wos120/GAME.md.
- Real time in widemelon-120/tools/host: 118-119 game steps/s, 100 % at 120 Hz in gameplay (ARM9 x4;
  x2 also gave 116.8 in the zip scene). Menus/comic stay at 30 (0-4 % at 120 Hz).
- Walk/jump/web zip match the original about as well as the 60 fps code; web swing differs at 60 and 120.
- 120-only fixes: yoyo byte counter overflow; enemy speed ramp, ground friction and enemy walk speed
  (the last three are also wrong in the 60 fps code: follow-up, needs a Retroid round).
- host_scenes.py reproduces everything from the ROM (no bench states): HOST=<host binary>.
- Host build: cmake/ninja as in the task; the scratchpad build is temporary.

## Menus, comics, fades and lower screen at 120 (2026-12-24, branch wos-120-menus, not merged)
- Details, checks and what stays at 30: games/wos120/GAME.md, "Menus and texts". New: caves/screen.c + screenhooks.s.
- MERGE one-cheat FIRST (or together): the new block is one long condition; main's codes.py refuses it. Checked with
  one-cheat's codes.py: 1646 codes, one cheat, 1075 lines. Then run codes.py export / xml (not run here).
- Found and fixed: in play the lower screen ran 4x too fast at 120. The 60 fps codes have it at 2x (not fixed).
- Building codes.txt now needs Apple clang and arm-none-eabi binutils.
- Test scripts: wos-120-tools (they expect the bench folder with libwm, st/ and gl/ next to them).

## Play against the original (2026-12-25, same branch, not merged)
- Results: games/wos120/GAME.md, "Tests". Causes: games/wos/GAME.md, "Shorter steps". Codes: 2176 (120), 1348 (60).
- New tools: `rooms_open.py ids` (any of the 75 rooms from the menu state), `rooms.py` + `roomsum.py` (same keys in each room, three
  versions, 2 min), `multi.py` (fights from many moments; few independent samples), `depth.py` (homing shots), `stuck2.py` (random keys, black screens).

## Difficulty (2026-12-25)
- `hard.py out rooms sets seeds steps [name=codes,...]` + `hardtab.py out`: the same fight many times in every version, same random number per
  decision (`hard.s`). `quiet.py` makes the starting states (no attack, no shot in the air); `traj.py` follows each shot, `moves.py` compares
  the attacks chosen, `hseq.py` / `sdur.py` list the states of the enemies. Needs a `hard.bin` assembled from `hard.s`.
- Results: games/wos120/GAME.md, "Is it as hard as the original?".
