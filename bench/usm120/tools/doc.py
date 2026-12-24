import re
def ed(p,rs):
    s=open(p).read()
    for a,b in rs:
        assert a in s,(p,a); s=s.replace(a,b,1)
    open(p,'w').write(s)
p='games/usm120/GAME.md'; s=open(p).read()
a=s.index('## Current status'); b=s.index('## Not checked')
tab=''.join(l for l in open('out/a.txt') if l.startswith('| ') and not l.startswith('| Scene'))
s=s[:a]+'''## Current status
- 967 codes (31 parts). Measured on a computer only, in WideMelon 120's core. **Not tried on the Retroid.**
- The original already runs at 60. The logic keeps its 60 steps a second and an extra real 3D picture is drawn between
  two steps, with everything halfway: camera, models, poses, web line, tentacles, shadows, sprites. The logic is
  **not** run at 120.
- 2026-12-23: buttons are seen sooner, 17 ms on average at ARM9 x4 (first version 34, original 42-59). See "Button delay".
- Checked: the 4 levels a 17 % save opens (football field, suburb, park as Venom, Chinatown). Everything else in "Not checked".

## How it works
- `0x04FFFA80` gets 2 while a level is being drawn (camera list not empty) and only if it reads 2. Otherwise 1: menus,
  comics, loading. The "retry" screen has a 3D character and stays at 120.
- A step has two refreshes. S is the VBlank at which it starts:

| | S | S+1 | S+2 |
|---|---|---|---|
| work | logic, draw lists, halfway picture | whole picture | buttons, next step |
| screen | the step before | halfway | whole |

- The original sends a step's 3D at the start of the next one, so it shows a step two refreshes (of 60) after reading its
  buttons. Here STEP does not send. `blend.s` puts the lists halfway, sends them and restores every word before the first
  VBlank, and the whole lists go in the second refresh.
- **Late buttons**: the emulator renews the buttons when a refresh starts, 71 scanlines after the VBlank that starts a
  step. When the steps of late leave enough time, the code sleeps until then and only then reads them.
- **Not enough time** for the halfway picture: only the whole one, by the second VBlank. If it happens often (ARM9 at
  x1) the order changes to the one of the first version (whole picture of the step before, then halfway) until 2 seconds
  of steps in a row would have had time.
- Things that jump (a cut, a turn of about 50 degrees or a move of 0x1800 in one step, sprites over 24 pixels) are not mixed.
- **Without 120 Hz** the register does not read 2 and the game runs as the original, at 60.

## Button delay
`notes/latency.py`: ms from the press to the start of the first picture where any pixel changes, mean of 8 phases of the
press. At 120 that picture is the halfway one, the whole one comes 8.4 ms later.

| Button | Original x1 | Original x4 | First version x4 | Now x4 | Now x2 | Now x1 |
|---|---|---|---|---|---|---|
| jump | 42.3 | 42.3 | 34.0 | **17.3** | 17.3 | 25.6 |
| attack (fight) | 59.1 | 42.3 | 34.0 | **17.3** | 25.6 | 32.9 |
| web swing | 42.3 | 42.3 | 34.0 | **17.3** | 25.6 | 25.6 |
| change of direction | 42.3 | 42.3 | 34.0 | **17.3** | 17.3 | 25.6 |
| start running | 59.1 | 42.3 | 34.0 | **17.3** | 17.3 | 25.6 |
| web shot (Y) | 42.3 | 42.3 | 34.0 | **25.6** | 25.6 | 25.6 |
| stylus, tap on the lightning | 59.1 | 59.1 | 42.3 | **34.0** | 34.0 | 42.3 |

- 25.6 is the new order alone, 17.3 with the late buttons too. A step with late buttons and one without can follow each
  other: 65-100 % of the steps read late at x4, 16-82 % at x2 (least in fights), none at x1.
- X, Y and the stylus are read by the ARM7 at the VBlank, so waiting does not help them. When A and Y are pressed in the
  same refresh the game may see A one step (1/60 s) before Y.
- The first change is small in some originals (jump at x1: 6 pixels): it writes the pose while it is being sent.
- Lower still would need the logic at 120, see below.

## Measured
**Logic** (`notes/same_state.py`): the game's heap (622,592 words) at the same instant between two steps, same buttons, up
to step 360, at x4, x2 and x1 against the original at x2. Jump, web swing, wall, two levels with random buttons: 0 words
differ. The others:
- walk and Chinatown, 150-180 words: the bones of one character, which the game computes when it sends its 3D. It is sent
  within the step now, so they are ahead by exactly one step. The same values, only for drawing, 0 at step 360 of Chinatown.
- fight, park: 1-9 words. The one traced is a slot of the cartridge cache. 0 again at step 360 of the fight.
- The original at x1 is late now and then and leaves the others, and at x4 differs in 260 words after a load.

**Pictures** (`notes/host_scenes.py`): original at ARM9 x1, this at x4. "Whole": pictures that must be the original's: equal
pixel by pixel, then median and worst number of different pixels (of 49,152). "Halfway": distance to the neighbours over the
distance between them, and pictures further from one neighbour than these are from each other.

| Scene | Steps/s, original / 120 | Different images/s | At 120 Hz | Whole | Halfway |
|---|---|---|---|---|---|
'''+tab+'''
- The step rate reads 0.3 lower at 120 only because the sum starts one step in. Over 55 s: 3,290 steps, 59.8 a second.
- The whole pictures that differ: sprites and labels (in the original one step ahead of the 3D, now with it), textures that
  change every step or so (rings around things to lift, the flash of a blow: one step apart from the 3D, same duration),
  and the web line. Random buttons in the 4 levels: no wrong texture seen.
- Different images a second at x2: 117-119. At x1: 112-117 (the first version: 115 in the fight).
- Sound at 120: no gaps, same loudness second by second. Without the register: 163 of 180 pictures are the original's
  pixel by pixel.
- Random keys, 40 to 70 s each: 8 runs with the interpreter at x4 and x2, 1 at x1, 5 with the JIT (x4, x2, x1), without a
  freeze. They went through deaths, "retry", the menu and entering levels again. Boot from power-on works.

## Would the logic itself at 120 be realistic?
Not worth it. Nothing in this game scales with time: every speed, acceleration, timer, script, animation, camera filter and
enemy decision counts steps of 1/60 s, and there is no common factor to change (Spider-Man 3 has one, a getter with 142 calls,
and it still needed dozens of separate fixes). It would mean finding and rescaling several hundred places among 3,700
functions, level by level, with saves of the whole game to check them: several times the work of Spider-Man 3. The result would no longer be the
original's word by word, so the comparison that found every bug here would be lost. The gain: the press would wait 4 ms on
average instead of 8 for the next step, 13 ms instead of 17.

'''+s[b:]
s=s.replace("The bottom screen's touch gestures (lift, smash) were seen on screen, but not carried out.","The bottom screen's touch gestures (lift, smash) were seen on screen, but not carried out. Only a tap was timed.")
open(p,'w').write(s)
ed('games/usm/GAME.md',[
('The price: the buttons are read 60 times a second. The picture is not later than in the original.','The price: the buttons are read 60 times a second. The picture is not later than in the original, it is sooner.'),
('0x020A1B00-0x020A25BC','0x020A1B00-0x020A2908'),
('| `frame.s` `send_wait`','''| `frame.s` `start_reset`, `start_send` | STEP neither resets nor sends the 3D when it is on the screen | 0x0207D8A4, 0x020833E4 |
| `frame.s` `step_swap` | the halfway picture at the end of the step | 0x0207D890 |
| `frame.s` `send_wait`'''),
('5. In `caves/*.s`','''5. **The loading area uses the matrices the last 3D sending left.** Resetting the 3D engine without sending again changed
   which things the game loads and, in a second, everything else. `start_reset` keeps them.
6. Compare memory only at an instant between two steps (`games/usm120/notes/same_state.py`). Copies at a fixed time
   gave hundreds of false differences, and hid the real ones. Reference: the original at ARM9 x2, at x1 it is late now and then.
7. The buttons change when the emulator starts a refresh (line 0), 71 lines after the VBlank. Reading them just after the VBlank
   wastes a refresh.
8. In `caves/*.s`'''),
('6. Test for minutes','9. Test for minutes')])
ed('games/usm120/game.json',[('"The buttons are still read 60 times a second, as in the original."','"The buttons are still read 60 times a second, but are seen on screen sooner than in the original: 17 to 34 ms instead of 42 to 59.",\n    "Set the emulator\'s ARM9 clock to x2 or more: at x1 buttons take about 8 ms more and a few images a second are lost."')])
