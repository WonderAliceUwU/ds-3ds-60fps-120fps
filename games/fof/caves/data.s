@ Spider-Man Friend or Foe: shared names for the caves (first file of the assembly).
@ notes/build_codes.py defines, from the rate factor F (2 = 60 fps, 4 = 120 fps):
@   P       steps per logic tick: the original's 50000 us step in units of 1/60 s (3) or 1/120 s (6)
@   SHARE   1/P in 1/65536, rounded up
@
@ The engine is a time-based task scheduler (0x020935A4): each task has a period in microseconds at
@ task+0x18 and the gameplay tasks run every 50000 us (20 Hz) with a fixed step. The patch runs them every
@ VBlank. What decides things (states, AI, input, timers, counters) runs on one pass of every P, the
@ "tick"; what moves (physics, animation, camera) runs every pass with its exact share of a tick.
@
@ DATA block (0x020E3800-0x020E53FF, everything below included): old start-up code, see GAME.md. TKM clears it the first
@ time and sets READY; the codes that call the other caves wait for READY. Never written by a code.
    .equ DATA,    0x020E3800
    .equ DATASZ,  0x1C00
    .equ PREVV,   0x00          @ VBlank counter at the previous pass
    .equ DT,      0x04          @ this pass's length in steps (1/60 s or 1/120 s), 0..P
    .equ R,       0x08          @ steps since the last tick boundary, after this pass (0..P)
    .equ RP,      0x0C          @ the same before this pass
    .equ N,       0x10          @ 1 if this pass crossed a tick boundary
    .equ TICK,    0x14          @ 1 if the logic runs in this pass (= N)
    .equ STAMP,   0x18          @ tick counter
    .equ ACC,     0x1C          @ steps done since the tick pass began, this pass included (1..P)
    .equ ACCB,    0x20          @ the same before this pass (0 on the tick pass)
    .equ GAME,    0x24          @ VBlank counter when the actors or the front-end menu last ran
    .equ HZ,      0x2C          @ 2 while the display refreshes at 120 Hz, else 1
    .equ NACT,    0x30          @ actors in ACTORS
    .equ CUR,     0x34          @ where the search in ACTORS starts
    .equ CAMDT,   0x38          @ DT the camera weights were written for
    .equ LAST,    0x3C          @ 1 if this is the last pass before a tick: collision events are given now
    .equ CARRY,   0x40          @ steps moved to the next pass, so that LAST never misses (signed)
    .equ ACTORS,  0x44          @ 44 words: actors with physics that ran on the last tick, in order
    .equ MAXACT,  44
    .equ REST,    0xF4          @ on ticks: how much of the current actor's y displacement is still to come
    .equ READY,   0xF8          @ 1 once the block has been cleared
    .equ DIRS,    0x100         @ 4 x {actor, STAMP, x, y, z, -, -, -}: movement directions (CR)
    .equ MOVES,   0x180         @ 14 x {actor, STAMP, last xyz, target xyz, delta xyz}: see ACT
    .equ MOVESZ,  44
    .equ MAXMOVE, 14
    .equ PUSH,    DATA + 0x400     @ 24 x {actor, STAMP, x, y, z}: contact pushes since the last LAST pass (PU, IP)
    .equ MAXPUSH, 24            @ (0x1E0 bytes)
    .equ FADES,   DATA + 0x5E0     @ fade levels of the two screens before and after the last tick (FADE)
    .equ CAMS,    DATA + 0x600     @ menu camera (CAMP): object, then eye and target
    .equ COLD,    0x04          @   at the last tick
    .equ CNEW,    0x1C          @   after its step
    .equ CSHOWN,  0x34          @   as shown
    .equ OBJDATA, DATA + 0x680     @ sprites (OBJ), a block per screen:
    .equ OBJSZ,   0xA00
    .equ ONMOV,   0x00          @   nodes that moved
    .equ OSIDE,   0x04          @   which list is the newest
    .equ ONUM,    0x08          @   nodes in it
    .equ OSHAD,   0x0C          @   the OAM copy it was built into
    .equ OMOV,    0x10          @   MAXMOV x {entry | entries << 8, step, taken off now}
    .equ MAXMOV,  32
    .equ OLIST,   0x200         @   2 x 128 x {shape, x | y << 16}
@ Game
    .equ VBLANKS,   0x0210E1D8  @ VBlank counter
    .equ FRAMEUS,   0x021096B4  @ main loop period in us (16667)
    .equ REFRESH,   0x04FFFA80  @ WideMelon 120: reads 2 where 120 Hz can be asked for, 0 elsewhere
    .equ EMPTY,     0x4770      @ `bx lr`: vfunc +0x90 (physics) of an actor without physics starts with it
