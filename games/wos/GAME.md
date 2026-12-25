# Spider-Man: Web of Shadows (USA) at 60 fps

Game ID `CS5E 87DEB62E`. Full technical write-up from the Windows work (engine, memory map, caves,
12 lessons): `notes/windows_history.md`. This file only keeps the status and what is new since the
Mac workshop.

## Current status
- Delivered and played on the Retroid (153 codes, 9 parts). Open items in section 6 of
  `notes/windows_history.md`.
- 2026-12-09: migrated to the workshop as the example game. `codes.txt` = the old `codigos_finales.txt`.
  The rebuilt XML has the same 153 codes as the one on the Retroid.
- 2026-12-16: four Retroid reports fixed and measured on the bench (226 codes, 13 parts), pending
  the player's check on the Retroid: symbiote wall climb with repeated held jumps, yoyo + direction
  too fast, crate pickup/throw too fast, enemy jump too high. Details, addresses and tests:
  `notes/retroid_bugs_2.md`.
- 2026-12-16 (round 2, 230 codes, 13 parts): the player's check of 16ff08e found the intro camera
  zoomed in (regression of the camera spring cave) and the symbiote wall still too high. Both
  fixed (camera spring divided after the product, intro camera track nodes counted on even steps,
  wall-jump table values T+0x34/T+0x74/T+0x78 halved). Open: the shadows of the intro still move
  2x fast; the yoyo "first impulse" was not reproduced (needs a state saved before the yoyo).
  Pending the player's check on the Retroid.
- 2026-12-16 (round 3, 242 codes, 14 parts): new player states. Yoyo from the ceiling (rope drop timer, first
  swing impulse T+0xD4) and the web zip / wall run (zip speed T+0x64, web target timers, wall run
  start clamp T+0xC/T+0x18, wall run gravity T+0x278, wall run duration) fixed. Left: the climb over
  the edge still runs 2x fast, zip starts ~1 step early. Details: `notes/retroid_bugs_2.md`.
- 2026-12-16 (round 4, 251 codes): wall run follow-up. Climb over the edge (generic lerp routine
  `0x02073098`, n steps doubled by caves), wall run end threshold T+0x20, zip start one step later.
  The web zip and the wall run now match the original within half a step. Pending Retroid check.
- 2026-12-17 (round 5, 253 codes, 15 parts): dodge (R, action state 53) ran 2x: its two counter limits
  (`020B5958`, `020B5A48`, cmp #8) -> 17.
- 2026-12-17 (round 6): symbiote floor. The slippery-surface ramp multiplier T+0x2C (`02134220`) had
  been halved like a speed: back to 0x800. Jump already matched. `melon_import.py` handles states
  saved in the OS idle thread.

- 2026-12-21: the codes are now built from commented sources: `caves/*.s` (every cave, with F =
  steps per original step as an assembler symbol) and the patch list in `notes/build_codes.py`
  (each of the 73 direct patches classified as speed, acceleration, step limit, hook or other, with
  its original value). `build_codes.py 2` writes `codes.txt`; `--check` compares. At F = 2 the codes
  are identical to the delivered ones. Do not edit `codes.txt` by hand any more.

- 2026-12-21: 120 fps version for WideMelon 120 built from the same sources at F = 4: `games/wos120/`
  (folder "120 FPS"). It found three enemy movements the 60 fps code never scaled, now fixed at
  every F (`caves/enemymove.s`, 321 codes): the enemy speed ramps `0x0209ED18`/`0x0209ED60` (target
  / F, step / F^2, not the hero; the chase cave only caught the 4096 the ramp landed on, and was removed on 2026-12-25), ground
  friction `0x020742C4` (vx / 2 per step -> vx * 2^(-1/F)) and the enemy walk speed after landing
  (`0x020986DC`). `tests/enemy_jump.json`: the enemy now brakes, jumps and walks after landing as in
  the original. Pending the player's check on the Retroid.

- 2026-12-21 (Retroid report on the 120 version, every F): knockdown slide braking T+0x200, wall
  crawl corner lerp (`0x020BF330`, `0x020B9C84`), revive minigame delay (`0x020E2934`), web rope
  shortening with UP (`0x0212E258`) and the air attack lockout + input buffer aging
  (`caves/smtimers.s`: air attacks chained after an uppercut and kept Spider-Man floating).
- 2026-12-21 (same report, second round, 760 codes): uppercut (floating, enemies dying on landing),
  state counters of hero and enemies, projectiles, pickups, lobby button and the revive minigame at
  the full rate. Details and what is left: `notes/retroid_bugs_3.md`. Pending the player's check on
  the Retroid.

- 2026-12-25 (1348 codes): compared again with the original together with the 120 version: swings, jumps, short wall jumps, crates, the whole
  camera (the "fast shadows" of the opening were its roll), every wait kept in memory, enemies' corners, homing shots. Before / after
  tables: `games/wos120/GAME.md`. Pending the player's check on the Retroid.
- 2026-12-25, difficulty (1454 codes): the fights compared with the same random choices in every version; causes below ("Enemies").
  The chase cave (`0x02370600`, hook `0x02070A6C`) is gone: with the ramps corrected it halved the run a second time.

## States
| State | What it is |
|---|---|
| `title.dst` | title screen (made by script) |
| `nav.dst` | start of the tutorial ("Press + to move"), full health (made by script) |
| `ceiling.dst`, `yoyodone.dst`, `wallrun.dst` | the player's melonDS states 1-3 of round 3 (on the ceiling before the yoyo, yoyo done, in front of a wall) |
| `symfloor.dst` | the player's melonDS state of round 6 (whole floor is symbiote; hero `0x022A20D0`) |
| `intro.dst` | right after the opening comic, Spider-Man about to drop on his web (made by script from `title.dst`) |
| `yoyo_ground.dst` | `yoyo.dst` after dropping to the ground (made by script) |
| `symwall.dst`, `yoyo.dst`, `crate.dst`, `enemyjump.dst` | the player's melonDS states 1-4 of 2026-12-16 converted with `notes/melon_import.py` (cheats-off RAM, no sound). See `notes/retroid_bugs_2.md` |

States 1, 2, 7, 9 and 10 from the history were DeSmuME-on-Windows states and are not here.

## New findings (Mac workshop, DeSmuME 0.9.12)
| Address | What it is | How it was found |
|---|---|---|
| `0x022A4D58` | hero object in `nav.dst` (vtable `0x0212E3F0`) | searched RAM for the vtable |
| `0x0237069C` | copy of the step counter G (`caves/gcopy.s`, hook `0x020D2F74`): G is in a heap object and moves between levels, so caves must not use a fixed address | G read as garbage in the training room |
| `0x021329B8` (E1), `0x0213366C` (E2) | enemy physics tables, like T (`0x021341F4`) for the hero | readers of the enemy state handlers |
| enemy +0x7E | byte, steps falling: 0x12 / 0x19 / 0x23 = damage / more damage / death on landing (`0x0209E2A0`) | write watch on the enemy's health |
| `0x02138C54` + type x 0x50 | projectile types 0-10 (+4 life, +0x10 gravity, +0x14 turn, +0x1C thrust, +0x20 speed, +0x24 / +0x28 drag); object vtable `0x0212D8E4`, velocity +0x194 | RAM dumps one step apart: words that grow by a constant |
| `0x0212D13C` | pickup (orb) physics; object vtable `0x0212D510`, velocity +0x114 | same |
| `0x020EAAE0` | revive minigame step (object: +0xC8 orb list, +0xF4 timer) | decompiled |
| hero+`0x148` | x (4.12 fixed point) | diffed the object before and after walking |
| hero+`0x18` | vx per step (6144 original, 3072 with patch) | same |
| `0x02134230` (T+0x3C) | max air speed, back to 0x1800: all readers halve it except `020BF9E8`, now a cave | read hook |
| `0x022A613C` / `0x022A6140` | web-move state (component+0x84) / its step counter (+0x88) | watchpoint |
| `0x0207D4BC` | camera "approach target" controller (object `0x022B2570`) | fastvals.py |
| `0x02139798` | thrown-prop parameter row (gravity +0x24, drag +0x2C) | watchpoint |
| enemy brain +0x7C | AI countdown, now counts on even steps (cave `023707C0`) | watchpoint |
| T+`0x28`/`0x34`/`0x74` | wall-jump apex window: if T+0x28 <= vy <= T+0x34 then vy = T+0x74 (`020BFBD4`, `020BFD6C`); all three must be halved | sweep of jump rhythms + watchpoint |
| T+`0x78` (`0213426C`) | vy of the second chained wall jump (first one: T+0x8C) | watchpoint on vy |
| `0x022A60CC` / `0x022A60C0` | hero action state (15 jump, 30 shoot web, 31 zip, 10 wall run, 8 wall crawl, 7 climb over, 53 dodge) / its step counter | watchpoint |
| `0x02073098` | generic "move position smoothly over n steps" (n = 5th arg, byte render+0x2F0, stepped by `0x02071338`); caves double n for every caller | climb over the edge |
| `0x020B1F40` | per-state gravity switch (vtable+0x64 of the hero physics object); wall run uses T+0x278 | integrator `0x0207069C` |
| path object (class `0x02075718`) | scripted camera track; node duration +0x1C decremented at `02075A8C` (now on even steps) | counter search |
| `0x02370740`-`0x0237084B` | new caves (see `notes/retroid_bugs_2.md`) | |
| hero state machine (class `0x021352A4`, update `0x020B42F8`) | state +0x14, counter +8, input buffer +0x28 (16-byte entries, time to live +4), air attacks this jump +0x80, byte countdowns +0x8A..+0x94 (+0x90 air attack lockout, counted per original step by `caves/smtimers.s`); transitions picked by `0x020B4888` | `notes/retroid_bugs_3.md` |
| `0x023709E0`-`0x02370A17` | cave `smtimers.s` | |

- On DeSmuME 0.9.12 (Mac) the patched tutorial runs at **~43 steps/s, not 60**. The player confirms the
  Retroid reaches 60, so it is a limit of the Mac emulator. **Per game step the physics are correct**:
  `tests/walk_tutorial.json` with `"axis": "steps"` gives a 3.6 % difference in x.

- **melonDS savestates** (`<ROM>.mlN` next to the ROM on the Retroid) can be turned into bench states:
  `notes/melon_import.py` (RAM transplant onto a clean DeSmuME state + fixes, see `notes/retroid_bugs_2.md`).

## Lessons (Mac workshop)
1. **Halving twice through two readers.** T+0x3C (max air speed) is read raw by one site and
   through `asr #1` or CT by the others. Fixing the raw reader by halving the table halved all the
   others twice (symbiote wall climb). Before changing a table value, list ALL its readers with a
   read hook (`emu.mem.register_read`) and scale at the odd reader.
2. **CA only halves.** A ramp step that is not halved in the table ends up ÷2, not ÷4: check every
   step pointer the ramp 0x020C9AD0 receives (T+0x4C and T+0x98 were missing).
3. **Step counters hide in state machines.** A `ldrb [rX,#off]; add; strb; cmp #N` pattern is a
   timer in steps: grep the whole state machine for the same offset and double every N at once.
4. **Search instead of guessing.** `notes/fastvals.py` + `fastcmp.py` record a RAM range per step in
   both versions and list what runs faster with the patch; then `who.py` finds the writer.
5. **Bench states saved at 60 fps carry counters counted at 60.** Reset them (or start fresh)
   before comparing timings.

6. **Divide the product, not the constant.** A small multiplier (FX_Div result 1) divided by 4
   becomes 0. Scale after the multiplication, where the precision still exists.
7. **Sweep the input rhythm.** One input pattern hid the wall bug; a sweep of held-jump rhythms
   (`P`, `H`) showed 981000 vs 540000 at once. Measure max height per rhythm, not one trace.
8. **A value window needs all its edges scaled.** "if lo <= v <= hi then v = c": halving lo only
   moves every fresh value into the window.

9. **State handlers hide step limits.** Action-state transition handlers (table walked by
   `0x020B4A7C`) compare the state counter +8 with small constants (`cmp #4`); find the handler
   that returns the new state by hooking the return of the handler call (`0x020B4AC4`).

10. **Not every move is velocity.** Scripted moves (climb over the edge, snap to a wall) add a
    per-step offset to the render position; watch the position components summed at `0x020743A4`
    to see which one moves, then watch that field.

11. **Not every table value is a speed.** T+0x2C is a dimensionless multiplier (x0.5 on slippery
    floors): halving it made the floor ramp /8. Check how a table value is used (multiply + `lsr #12`)
    before scaling it.

12. **A step limit can overflow its counter.** `cmp r0,#N` after `ldrb/strb` counts in a byte: x2 of
    100 fits, x4 does not (the yoyo hang never ended at 120). Check the counter's width before
    scaling a limit.
13. **A cave that works by coincidence breaks at another factor.** The enemy chase cave halves vx
    only when it is exactly +-4096; at 60 the unscaled ramp lands on 4096 every step, at 120 it does
    not. Scale the source (the ramp) rather than recognise its output.

14. **Gate a countdown, not its whole family.** Counting one byte timer per original step
    (G % F) avoids scaling its several setters. Gating the whole block of the hero state machine's
    countdowns at once broke the web zip at 120: gate only the timer that was measured.
15. **A lost button press can be a timer too.** Input buffers drop entries after a time to live in
    steps; at F a press made during a lockout expired before the lockout ended.

16. **A velocity rewritten every step is not a speed.** If the game writes vy just before gravity on
    every step, what counts is vy - gravity: scale the difference and add the scaled gravity
    (`HOVER`). Dividing it makes the object float.
17. **Scan the readers of a table, not the moves.** Listing every instruction that reads the physics
    tables found about 30 unscaled speeds at once; bug by bug they took a session each.
18. **Moves of other classes have their own tables.** Projectiles, pickups and props each have a type
    table with life, gravity and drag: scaling the table fixes every type, seen or not.
19. **To show a 30 Hz screen at a higher rate, do not scale it: interpolate it.** Run its step once in F
    and move only the sprites in between. No rule or timer can go wrong.

## To do
- See section 6 of `notes/windows_history.md`.
- Open items of `notes/retroid_bugs_3.md`.
- Enemies: check other enemy types against the new ramp scaling (only the chasing enemy of
  `enemyjump.dst` is measured).

16. **Shorter steps are not the same sum.** Scaling every speed by 1/F and every acceleration by 1/F^2 is not enough where the game's
    sum has an error of its own that depends on the step (next section). Work out what the original loses or gains per step before
    "tuning" a value.

17. **A question asked once a step has a delay of one step.** The game sets something and looks at it at the next step: at F that is 1/F
    of the time, so chains of states run early by (F-1)/F a link. Delay the answer, not every counter.

## Shorter steps: falling, the web swing, animations, camera (`caves/motion.c`, F = 2 and 4)
| | Original step | With F steps | Fix |
|---|---|---|---|
| Free fall `0x0207069C` | `v -= g; y += v` | the fall inside a step is short by g (F-1) / 2F: jumps 3-5 % higher | each small step moves g (F-1) / 2 more; the speed does not change |
| Swing `0x020C0EA8` | `P += v`, then P back to the circle: D -> L | that projection scales the speed by L/D, a brake of (v/L)^2 a step, F times weaker in the same time | the missing F-1 parts of (D-L)/L |
| Run-up and braking (same place) | `vx += a; x += vx` | short by vx (F-1) / 2F while the speed changes, half a pixel | the same extra sideways, for changes up to 819 a step |
| Thrown crate (`caves/crate.s`) | same sum | same | taken from its first vy; the launch is the last small step of its original step |
| Animations `0x020131BC` | position += speed; the game asks at the next step (ended? past frame n? rounds?) | answers come (F-1)/F of a step early | the answers (`0x02014030`, `0x02013570`, `0x02014094`) give the last whole step, F-1 small steps late; the picture moves on |
| Jump cut window T+0x28..T+0x34 | the speed falls into it in one step, 3 steps after the jump; button up -> short jump | asked F times, from one step too early | a window one small step wide round 11982 / F |
| Camera `0x0207C6C8` (vtable word `0x02130690`) | four springs: offset, zoom, look-ahead, roll | only the zoom had been scaled; the rest ran F times too fast (the "fast shadows" of the opening scene were the roll) | the untouched update runs once per original step; the eight values it leaves are reached in F even parts |

18. **A wait set inside a step ends inside a step.** n set in the middle holds the n-1 steps after it. Counting only when G % F == 0 adds up to a
    step, and the hero (+0x91) fell through a wall. The last 1 goes at the next small step.

19. **List every `x = x - 1` kept in memory.** The attacks came early because of one wait (enemy brain +0xA8, 12 steps) that no test
    pointed at. The list of all of them found 40 more.

20. **Values not set yet are not a place to come from.** A new camera holds 0x7FFFFFFF: interpolating from there is a black picture.

21. **Twin functions.** Enemies on walls use a copy of the hero's corner function; fixing one means looking for the other.

| Address | What |
|---|---|
| `0x023707C0`, `0x02370A40` | helpers: count down / up one step in F |
| enemy state machine +0x14, +0x8, +0x44 | state, steps in it, object; position [object+0x30]+0x44, +0x48 |
| enemy brain +0xA8 | steps before an attack |
| `0x0209026C` | walk / jump distance, 24.0 units |
| `0x020B3738` | hero takes a hit; +0x94 = 20 steps safe, only after some attacks |
| `0x0209CD98`-`0x0209D0BC` | enemies' corner on a wall, twin of `0x020BF330` |
| `0x0212D8E4` | class of the shots; type rows at `0x02138C54`; homing between two steps (type 6: `0x02138E48`, `0x02138E4C`) |
| `0x020D2864` | room id of a new game (`r1`): the way into any room |

T+0x90 (12 instead of 122/4) had been tuned against the second one; it is 122 / F^2 now, like T+0x5C.
- The radius is the rope's (+0x98 of the web object at hero+0x40 - 4) and not hero+0xDC: when the web bends round a corner the
  anchor (+0x78, +0x7C) and the radius change.
- Free fall is told from states that write vy in every step (hovering, ramps): only a speed that is the one left by the step before.
- The code is in the start-up functions' place (0x02116000, see `games/wos120/GAME.md`), under `5213D87C 00000004`. In the 60 fps codes the
  condition is asked again every 14 words, so that parts of 18 lines still work.

## Enemies: what made the fights differ (2026-12-25, every F)
| What | Where | Fix |
|---|---|---|
| Lunge drawn into the attack animation: the enemy went on at one small step in F, so it stopped short (12 px at 120) | `0x02073A68`: from / to of the animation at `0x02073D18`, `0x02073D2C`; events at `0x02073C44`, `0x02073C84` | the move uses the real position each small step, the events the last whole one (`anim_whole`) |
| Speed left when that animation ends | `0x02075224` | / F |
| Attack out of a run never happened: asks for 8 steps and the full run speed | `0x0208DFE4`, `0x0208E004`; twin `0x020AEFE0`, `0x020AF010` | x F, / F |
| How far ahead it aims when it jumps | `0x0208FCA4`-`0x0208FCC8` | time counted in small steps |
| Homing shot flew up to 9 % faster | thrust `0x02138E50`: each step (v + thrust) x 0.8 | the thrust that keeps the same speed |
| Wall crawling, running jump, group following the hero, wait before one off the screen is replaced | `MOTION_SITES`, `0x02082F54` | / F, one step in F |
| How far touching characters are pushed apart, moving floors | `0x0213046C`, `0x02130474` | / F |

22. **A constant equal to a scaled value gets scaled twice.** The chase cave recognised +-4096; an enemy that runs at 8192 is at 4096 at 60, and was
    halved again.
23. **Compare a speed or a counter: scale the other side too.** `|vx| >= run speed` was never true, and a whole attack was missing without any error.
24. **Thrust and drag balance at another speed with shorter steps.** Solve for the speed that must stay, do not divide by F^2.
