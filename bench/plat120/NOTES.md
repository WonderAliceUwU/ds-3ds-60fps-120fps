# plat-120 (Pokemon Platinum, overworld at 120)
Branch plat-120, worktree ds-60fps-plat120, commit 3b1de46 on top of b630175. Not merged, not pushed.
- Build: games/plat/notes/build_codes.py 2 | 4 (F=2 is byte-identical to the old codes.txt). Docs: games/plat120/GAME.md.
- Test: games/plat120/notes/host_scenes.py (and: moves), env HOST ROM SAVES.
- To do by whoever merges: tools/codes.py export (cheats/ page + README row for plat120) was NOT run; xml neither.
- Reusable for SoulSilver/HGSS: keep waits at the original rate (STEP % F), throttle non-motion tasks, and convert walks
  that cross a rate change (field120.s, walk): without it an NPC mid-step holds a dialogue back 4x.
- 60 fps codes, not fixed: game-made steps in events take 0.50 s instead of 0.23; ledge jumps, NPC pauses, banner, fades 2x.

## 2026-12-22, second round
- Three faults found and fixed; other games made with the same method can have them:
  1. Throttled tasks that DRAW (Poketch sprites here): the sprite list is emptied every step, so a task that fills it must
     run every step and only its animation clock be slowed (throttle120.s, pktick).
  2. Any movement in progress that crosses a change of rate must be converted, not only walks (cross120.s).
  3. Large cities do not fit in 120 with the ARM9 at x2 (half speed): load fallback to 30 (load120.s). At x4 all fit.
- 60 fps codes, not fixed: bicycle up to twice as fast (7 tiles ahead after 1 s), mud slopes, weather at double speed,
  characters wander 1.5 times as much, a trainer who sees the player walks at half speed.
- Any map can be reached without a save: PLACES in games/plat120/notes/host_scenes.py.

## 2026-12-22, third round (advanced save)
- Card reads do not get faster with the ARM9: a small read at the end of every tile lost one image per tile. Look for
  NARC reads per tile in other Pokemon games too (caves/itemcache120.s keeps them in RAM).
- notes/host_actions.py forces every movement action on the player and compares it with the original: it checks moves
  nobody can reach. It found 2 families at 4x speed here. May be worth porting to HGSS.

## 2026-12-24, fourth round: menus, dialogue, opening, title, transitions, battles
Commits on plat-120 after cfd9ef3. How it works and what was measured: games/plat120/GAME.md, "Outside the free overworld".
In short: logic stays at 30, the game hears of every second VBlank, refreshes 1-3 show the last step on its way to this
one, refresh 4 is the game's own picture. C caves: games/plat/caves/{menu,layers,scene3d}.c + menuhooks.s.
Bench: plat-120-tools/ (wm.py = the core as a Python object, needs capi.cpp built against the core; cmp.py original
against codes, fl.py flashes, rnd.py/long.py random keys, glp.sh + glc.py OpenGL). ONE emulator at a time per process.

### What carries over to SoulSilver
Found with games/soulsilver/notes/sigfind.py (score 1.00 = same bytes). The match is of code shape only: nothing was run.
| What | Platinum | SoulSilver | score |
|---|---|---|---|
| VBlank interrupt handler | 02017728 | 0201A08C | 0.92 |
| Bg_SetOffset, inside (+1C) | 020191A0 | 0201BCA8 | 1.00 |
| Bg_RunScheduledUpdates, inside (+8) | 0201C2C0 | 0201EEBC | 0.93 |
| scroll registers from the mask | 0201C3D0 | 0201EFCC | 1.00 |
| ParticleSystem_DrawAll / UpdateAll | 0201469C / 020146C0 | 0201543C / 02015460 (by order, same shape) | 0.94 |
| ParticleSystem_Draw | 02014638 | 020153D8 | 0.75, check |
| Pokemon sprites: draw, uploads x2, animation | 02007768, 02008B78, 02008FC8, 020087DC | 02008120, 020094FC, 0200994C, 02009160 | 0.90-1.00 |
| Easy3D draw model | 0201CA74 | 0201F554 | 0.82 |
| ask for swap / do it | 020241BC / 020241CC | 02026E50 / 02026E60 | 0.90 / 1.00 |
| ExecScreenFade, BrightnessController | 0200F27C, 0200ABF0 | 0200FB2C, 0200B594 | 0.90, 0.70 check |
| curtain: line interrupt, its line function | 0200F61C, 020107D8 | 0200FECC, 02011130 | 1.00, 0.97 |
| activate camera | 020203EC | 02023154 | 0.90 |
| battle draw task | ov16 0223CF48 | ov12 02239810 | 0.80 |
| battle buttons sliding: VBlank task, line interrupt | ov16 0226BA88, 0226BB94 | ov12 02269668, 02269774 | 0.90, 0.88 |
Still to find there: globals (gSystem, OAM lists, particle table, swap struct), the two waits and the ExecTasks call of the main
loop, OS_WaitIrq / MI_WaitDma / G3X_Reset / soft-sprite camera, free memory (Platinum uses 023C0000-023DED00), the swap
callers for SITES (opening and title are different scenes). Check that the structures (BgConfig, sprite 0xAC, particle 0x44,
emitter 0x9C, manager 0x4C) are the same before using the C files.
Two differences to expect: arm9 is compressed there (guard 020041C8), and its 120 codes use another overworld gate.
The C files have Platinum's addresses inside: move them to a header per game first, then both build from one source.

## 2026-12-24, three fixes brought from SoulSilver
Details in games/plat120/GAME.md, "fifth round". Hang on switching the codes on: reproduced (1 of 168, ARM9 x1), fixed. Summary at
30: reproduced, fixed except its condition page. Sprites left by a menu: the situation happens but no visible trace could be
reproduced; fix in as a precaution. `same.py` compares two versions of the codes picture by picture: the quickest check that a fix
changes nothing else.

## 2026-12-25: events, evolution, wrong pictures
Results are in `games/plat120/GAME.md`. Scripts added: `go.py` (path, speed and pictures of a walk; the others use it), `evcmp.py` (15 events, original,
before and now), `sweep.py` (one-refresh flashes in many states), `owreg.py` (codes of before against now, many places), `cost.py` (lines a redraw takes),
`evo.py` (evolution with a Rare Candy), `dbl.py` (double battle from a trainer's).
