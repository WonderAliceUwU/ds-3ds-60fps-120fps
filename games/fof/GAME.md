# Spider-Man: Friend or Foe at 60 fps

Internal ROM name `SPIDERMANFOF`, game ID `YSFP 5C5398FC` (Europe). Developer Artificial Mind & Movement
(A2M), mostly Thumb C++ code. Codes in `codes.txt`, caves in `caves/`, tests in `tests/`.

## Current status
- 2026-12-24: menus, mini-games, loading and fades are drawn between steps too (1257 codes): `caves/screen.s`, explained
  in `games/fof120/GAME.md`. With it a fault of both rates: ACT let the actors' "moved" byte (+0x20) be
  cleared between ticks, so an actor placed while loading could stay unsynced (a panel out of view).
- **2026-12-22: the 60 fps codes were rebuilt** (883 codes; before, 349). Commit 18c05d7 moved the
  delivered patch to sources with one rate factor F (`caves/*.s`, `.venv/bin/python
  games/fof/notes/build_codes.py F`; F = 2 -> here, F = 4 -> `games/fof120/`) and proved that F = 2 gave
  the same `codes.txt` byte for byte. After that the bugs below were fixed in the sources for every F,
  so today's codes differ on purpose. Never edit `codes.txt` by hand.
- Not tried on the Retroid since the rebuild. Measured on the Mac: table in `games/fof120/GAME.md`.
- **Design.** The game is fixed step, 20 steps a second (task period 50000 us), no delta time. The logic
  keeps running 20 times a second, on one pass out of every tick of P = 3F/2 steps; physics, animation,
  camera and rendering run on every pass with that pass's exact share of the tick (EX: the shares add up
  to exactly the original amount, no remainder is lost). So timers, AI and scripts need no scaling.
  - `clock.s`: TKM once per main loop pass: length of the pass in VBlanks, which passes are ticks, LAST
    (the pass just before a tick), refresh register at F = 4. RUNG: between ticks only six of the 50000 us
    tasks run (actors, animation, collisions, late update + camera, two renders).
  - `actors.s`: ACT runs an actor's whole update only on ticks. Actors without physics (projectiles,
    bombs, pickups) moved once per tick: their move is spread over the passes (MOVES table).
  - `physics.s`: integrator, impulse decay, contact; collision events reach the game only on the LAST pass.
  - `anim.s`: animation speed, blending, frame getter. `camera.s`: follow weights, transitions, shake.
- Bugs of the earlier 60 fps codes, fixed for every F:
  - Everything counted "one per run" outside the actors' state machines ran 3 times too fast: character
    swap cooldown, HUD fades, 2D sprite animation, countdowns, about 50 actor classes (pickups, webs,
    projectiles, spawners), the hero's position history, spinning objects.
  - The follow camera caught up too fast; camera transitions and shake ran 3 times too fast.
  - Knockback was 13-17 % short, and amounts were truncated each pass.
  - A hit was told to the game up to three times per step, or in the middle of one (at 120 the hero turned
    his back on the enemy after a hit).
  - Two passes in one VBlank (no wait after a long pass) made the game run fast for a moment.
  - **Crash in Survival** with Doc Ock, Green Goblin, Blade or Sandman as partner: the game's heap grew over
    the codes (0x0237EC00-0x0237FFFF, "always zero" until then). Codes and data now live in start-up code
    that never runs again. See "Code caves".
  - **Blows that just reach missed** (the old `punch_time` FAIL, a fault of the codes and not of the test).
    In the original an actor goes a whole step into another one or into the ground before it is pushed out,
    and hits are looked at there. With short passes they hardly overlapped. PU now records the pushes of the
    passes between ticks and IP takes them back in the LAST pass, so hits are looked at where the original
    does. The first punch of the rooftop fight came more than 1 s late at both rates; now within 0.05 s.
  - At the bottom of a boss arena the hero sank 0.3 units and bounced (PIT in IP).
- `tools/test.py games/fof/tests/`: walk, jump, climb, anim and punch_time OK, also for `games/fof120/`.
- CPU: DeSmuME stays near 20 passes a second in the city (each costs ~38 ms of ARM9 time there). melonDS's
  core reached 60 in the street and the park with the ARM9 at x1.
- Specials, mini-games, saving, all scenes, Survival, wireless: measured for both rates in
  `games/fof120/GAME.md`.

## States (clean savestates, saved with cheats OFF)
| State | What it is |
|---|---|
| 1 | First level (park, New York), control free, Spider-Man standing. RIGHT walks, B jumps |
| 2 | State 1 + RIGHT 1800 frames (UP from 900): by the river wall, tutorial text "jump and stick to the wall" on screen |
| 3 | State 2 + B, UP 300f (climbs the wall), RIGHT 350f: rooftop, combat-tutorial thug next to Spider-Man (Y punch, X kick). Thug actor 0x02261C18 (vt 0x020F77B0), HP +0x18C fx32 (163840 = 40) |
| 4 | 100 % save (Story continue): Mysterio boss fight, hero 0x0217A21C (vt 0x020F9CD8), sidekick 0x022DA8D0, Mysterio 0x0226B594 (HP +0x18C 1433600 = 350) |
| 5 | 100 % save, Free Play, level 1 New York Streets with Black Cat: street thug 0x022437C4 (vt 0x020F77B0, HP 40) up-left of Spider-Man 0x02183780 (vt 0x020F9AB4), Black Cat 0x021865D4. Heavy scene: 20 steps/s |
Boot path (notes/boot.py): from power-on press A/START every 90 frames from frame 300 until ~3400
(main menu -> Story), then A/START every 60 frames ~1150 frames (intro cutscene), then the game was
paused (START): A resumes. `out/fof/st/menu.dst`, `g0.dst` are scratch states (not clean-guaranteed).
States 4-5: the player's 100 % DS save (DeSmuME .dsv, USA, works with this EUR ROM) at `out/fof/full.dsv`
(not in git; re-get it from the player if lost). `notes/bootsave.py` imports it and boots; touch the title,
A = file 1, A = Story (straight into the Mysterio fight); DOWN, A = Free Play -> sidekick (A) -> level
(A, A). `notes/nav.py` auto-explores (picks the direction to the least visited place) and stops when a
new actor runs physics: that found the thug of state 5.

## Engine
**Task scheduler** 0x020935A4 (called once per main loop pass). Task object: +0 vtable (update = vfunc +8),
+8 next, +0xC priority, +0x10 run count, +0x14 cost (OS ticks), +0x18 period us, +0x1C remaining,
+0x20 mask, +0x24 disabled byte. Ctor 0x02093B34(task, prio, mask, period; 0 = default [0x021096B8]
= 50000). 0x021096B4 = 16667 (frame). Per-period timer slots: 0x02099080(mgr, period) returns a slot
(+0 period, +4 value, +0xC fired flag); tasks with equal periods share one. Task list head [0x0210E1C8].
`notes/tasks.py` lists tasks. Profiler wrapper 0x0209354C calls the update and ++task+0x10.
Roles (explorer, partly unverified): input 0x02099EB4/0x02092CE0/0x020D29D0, touch/UI 0x02096200,
HUD/UI many, actor manager task 0x023BC71C upd 0x020C313C (actors list via 0x020C162C, ~28 actors),
AI target 0x02068C1D, render prep 0x02080570, 3D render 0x02088118 (cost ~8900), sound stream fill
0x020CE760 (advances +1016/+512 per run: check audio at 60).
VBlank counter 0x0210E1D8 (+1 per frame, IRQ 0x02097420).

**Physics integrator** 0x02014100 (Thumb, per actor per step; obj base e.g. player 0x021A1D18):
vel (+0xFC..0x104) is a per-step displacement, cleared every step (0x020140E4).
1. if [+0x155]: vel += [+0x114..] (ground stick -1843 in y)
2. if [+0x15A]: vel += (dir[+0x134]*hs[+0x144], dir[+0x138]*vs[+0x140], dir[+0x13C]*hs[+0x144]) >> 12;
   then if k[+0x12C] > 0: vel += dir2[+0x120..]*k >> 12, k -= dk[+0x130] (decaying impulse)
3. clamp |vel| per axis to [+0x108..]; 4. pos (+0x2C..+0x34) += vel (0x02013CCC at 0x02014296).
Speed setter 0x02013EC8 writes +0x140 (vertical speed).
**Jump** (B): vs[+0x140] script per step: 2458 x4 (lr 0x020385C5), then 2048, 1638 (lr 0x02034BFB),
then 818, 408, -2, ... -410 per step (lr 0x02034B6B) until landing. Gravity g comes from a vfunc in
0x02034B3C / 0x02034BCC (`rsbs r1,r0,#0` after it); the hold is counter [+?] (+1 per step) in
0x02038504 while c*0x1000 < D (vfunc). Not patched: that logic runs at 20 Hz.
**Collisions**: 0x0208179C calls the listeners of a pair ([body+0x48]). For actors with a mover (+0xF8) the
listener 0x02013D00 adds the push (applied by vfunc +0xD8 = 0x02013C78 in the late update, every pass) and
then tells the game (0x02014BC8 -> vfunc +0x38 world, +0x3C actor). Only the second half may be held back.
**Rendering**: with 3D in both screens each screen is drawn on alternate VBlanks, so a full pass takes two:
each screen gets half of the refresh rate, at any F.
**Camera** (vt 0x021017E4, eye +0x50, look +0x5C): moves a fixed fraction of what is left per step, with
weights from the literals 0x02052A4C-58; transitions vt 0x02101910 (time +0x8C, duration +0x94).
**Animation player** 0x020714F8 (ARM, called by anim task 0x02070FA8, per anim object p): frame
[[p+0x10]] fx32 += speed [p+0x18] (or -= if [p+0x20] bit0), loop/clamp by [p+0x20] bits 1-2 against the
frame count; blend ratio [[p+0x10]+4] += [p+0x1C] (0..0x1000); events fire for event frames in
[old, new). Player walk anim object 0x023CD5E4 (frame, state 1).
Walk: hs 1229 per step (0.3).

## Memory map
| Address | What it is | How it was found |
|---|---|---|
| 0x02014D74 | actor state-machine runner (vfunc +0x8C, +0x64, state loop over member-fn ptrs at +0xA0..+0xD4, then vfunc +0x90 = end-of-update, e.g. player 0x02032480 clears requests and tail-jumps to physics 0x020142D4) | stack traces |
| player+0xA8/+0xC0 | current/next state (member-fn ptrs). Idle 0x158, jump 0x2038721 -> 0x17C -> 0x20381B1 -> 0x20380B9 -> 0x203802D, punch 0x2039689 -> 0x2037935 or 0x20395AD | `notes/states.py` |
| player+0x15C | input requests (bit 1 = jump), set by controller 0x02056E54 (player+0x164 controller, vt 0x02101B38) | write hook |
| [0x0210D054]-0x28 | input manager: pressed mask +0x8A (from task 0x02063F94), held checks 0x02063D78 | controller vfuncs |
| 0x020150A8 | anim frame getter (58 callers, `==` frame checks) | attack state 0x02039688 |
| 0x0208179C | collision pair callback dispatch (task 0x02080570 = collision world), hit -> actor vfunc +0x38/+0x3C | damage stack |
| 0x0202A794 | enemy "immune to hit" state check | damage stack |
| 0x021096B8 | default task period 50000 (us) | rom.py find C350, ctor 0x02093B34 |
| 0x021096B4 | 16667 frame period | refs |
| 0x0210E1D8 | VBlank counter | RAM diff, IRQ handler 0x02097420 |
| 0x02134294 | run counter of task 0x02134284 (+1 per logic step): use as step counter G | RAM diff |
| 0x021A1D18 | player actor (state 1), vtable 0x020F9AB4; pos +0x2C/+0x30/+0x34 (fx32, y up) | write hooks |
| 0x021A1EC0 | player +0xF8 attached mover (vt 0x020FAE1C), its delta is added in 0x02013C78 | |

| 0x0210495C / 0x0210927C | vtables of the front-end menu manager and of the mini-games' task | task list |
| 0x02101928 | vtable of the menu path camera (update 0x02055B2C; path walker 0x020C492C; eye +0x50, target +0x5C, state +0x114) | camera writes |
| 0x0206AFA0 | 2D task: touch, layouts and fades. Screens at task +0x25D4 / +0x25D8: fade level +0x12C4, speed +0x12C0, brightness byte +0x1C | writes to 0x0400006C |
| 0x0208F190 | sprite list -> OAM copy (+0x1050), from task 0x0210935C. Managers [0x0210E174], nodes made by 0x0208FD1C (shapes) and 0x0208FB54 (letters) | OAM copy 0x020907EC |

## Code caves (free memory in use)
| Address | Purpose | Patched site |
|---|---|---|
| 0x020E2400-0x020E37FF | code, `caves/clock.s`, `actors.s`, `physics.s`, `anim.s`, `camera.s`, `screen.s` (ends near 0x020E35C0; `build_codes.py F --labels` prints every label, and it stops if the code does not fit) | `sites()` in `notes/build_codes.py`; each cave's comment names its sites and what they were |
| 0x020E3800-0x020E53FF | data, never written by a code: names in `caves/data.s` | |
Why there: 0x020E2194-0x020E836B is the code of the C++ static initializers (`.init`, table 0x020F02E8, called
once by 0x020A2AF0 before main). It is part of the program, outside the heap, and nothing reads or writes it
again: unchanged in 104 states of all scenes. Before use:
- The codes wait for 0x0210FEA8 = 0x020CFDB0 (PXI callback 7, set for good by SND_Init, after the initializers).
- The data block holds old code, so TKM clears it on its first pass and sets READY; the codes that call the
  other caves wait for READY.
- Each delivered part carries both conditions and one D2. `game.json` "guard" is not used: a D0 inside a false
  condition turns on the codes that follow (melonDS), and the game crashed at power-on.
Abandoned: 0x0237EC00-0x0237FFFF (heap in Survival), 0x023DFC00 (heap tail).

## To do
- [x] Find the limiter (task periods)
- [x] Fixed or variable step? Fixed (20 Hz)
- [x] Walk speed (integrator /3)
- [x] Jump gravity and rise hold (JG, JH). [ ] Hold-B higher jump? double jump? web swing?
- [x] Animation clock (AS, AB)
- [x] Combat and enemies (tutorial thug, street thug, Mysterio), menus/cutscenes, cave area safety, CPU budget (big levels CPU bound)
- [ ] Try on the Retroid (frame rate in big levels)

## Lessons for this game
1. The frame rate is set per task (period in us), not by a VBlank-count limiter: look for a scheduler
   when no `cmp rX,#2` around the VBlank wait exists. Check the rate first: here 20 steps/s, not 30.
2. AR 32-bit writes must be 4-aligned: a Thumb BL/BLX at 4n+2 goes out as two 16-bit codes (1XXXXXXX).
3. Input latency shows up as a FAIL at the first moving step in "steps" tests: the patch polls input
   every 1/60 s and reacts up to 2 patch steps (2/3 orig step) earlier. `walk` and `jump` FAIL only on
   that (speeds, peak and landing match): judge them on the detail table, or start inputs right after a
   step boundary. A per-version input offset in test.py would make them pass cleanly.
4. Animation frames were found only by scanning ALL of the heap (0x02100000-0x023E0000) for +4096 per
   step while walking (anim objects live at 0x023CDxxx, far from the actor). A narrower scan found nothing.
5. Fixed-step 20 Hz engines: running everything at 60 and rescaling each script (jump gravity, hold
   counters, attack frames, AI) is endless. Better: keep the actor state machines at 20 Hz (gate the
   runner on a real-time tick) and run only motion (integrator) and animation at 60 scaled by dt/3.
   Then every timer, AI decision and script is identical to the original for free.
6. With a 20 Hz logic tick, everything that produces one-step events must also run on the tick:
   input tasks (pressed mask), the controller that turns them into requests, and whatever clears
   the requests (here the end-of-update vfunc +0x90). Find them by write-hooking the request word.
7. A leaf getter (no `push lr`) cannot be patched with blx: the return address is lost and it loops.
   Use a jump without link (Thumb `ldr r2,[pc]; bx r2` or `bx pc` + ARM `ldr pc,[pc,#-4]`).
8. Cave data words (counters, state) must not appear in codes.txt, or the cheat engine resets them
   every frame (build_codes.py keeps data in its own block). And emitted ranges must
   cover the literal pools: a rng() that stopped short left RUNG's vtable list at zero (silent bug).
9. With logic at 20 Hz and physics at 60, any per-step value that physics/collision rewrites and the
   logic sets only on ticks breaks between ticks: contact flags must keep the original per-step clear
   (an OR over 3 substeps fired a ledge transition), and logic-set inputs to physics (move direction)
   must be restored on off-tick substeps (the wall grab rose 1/3). Find them by write-hooking the
   field (`Emu.on_write` with a 4-aligned word; a u16 hook at +2 did not fire) and comparing writers
   per frame orig vs patch.
10. Time-based schedulers + 20 Hz tasks kept at 20 Hz drift: in a heavy scene (a pass every 3 VBlanks
   but ~49.9 ms of timer) a 50000 us input task ran only every 3rd pass and button presses were lost.
   Better: run every task at 60 and gate the ones that must be 20 Hz on the logic tick, with the tick
   computed once at the top of the main loop (before any task).
11. Check the rate in every new kind of scene (`rate` per frame: actor-manager runs). "Stuck at 20"
   may be CPU, not a limiter: the scheduler's task cost field (+0x14, us) sums to the step time.
12. A full save (player's .dsv) + Free Play + an auto-explorer is the fast way to real fights; blind
   boot scripts get stuck at level gates.
13. Gating the runner is not enough: actor classes do per-step logic in their update wrappers around
   it (counters of steps in a state, perception, timers). Find them by diffing state durations in real
   time with no input (notes/states.py) and write-hooking the counter that ends the state.
14. dt/3 by truncation loses 1/4096 per tick: logic that compares anim frames on ticks then sees the
   previous frame and restarts anims. Split each step exactly (cumulative shares, EX).
15. Menus are usually not dt-aware. First version: detect the front-end (a task only it has) and run it as original.
   Better (now): gate its logic on the ticks like the rest and spread only what is drawn.
   build_codes.py now refuses cave words outside the emitted ranges (a short rng() hid literal pools twice).
16. Look for forgotten counters by machine: `notes/rates.py` compares the pace of every word of RAM in the
   original and the patch at the same emulated times. `notes/taskdiff.py` does it per task.
17. Order matters as much as rate: in the original a step is logic, movement, collision. An event told in
   the middle of a tick is read together with moves that had not happened yet. Tell it just before the tick.
18. Know which tests see it: DeSmuME samples inside a pass, so a height that dips 0.15 units before the
   ground pushes back looked like an error (`walk` does not watch the height any more).
19. Sprites between steps: match nodes by shape in the same place of the list first, then the nearest. A bar made of
   equal pieces was matched with its neighbours and slid sideways; counting new pictures did not show it, comparing
   each sprite's share with the 3D clock did. Two digits that swap are not a move: check that the old place is empty.
- "Zero in every dump" does not make memory free: load every scene and every character first, or use memory
  the game cannot hand out (start-up code). Scenes can be loaded directly: `games/fof120/GAME.md`.
- Test delivered codes from power-on, in their packed form, after any change of conditions.
