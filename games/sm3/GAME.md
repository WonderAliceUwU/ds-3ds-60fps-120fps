# Spider-Man 3 at 60 fps

Internal ROM name `SPIDERMAN3DS`, game ID `AQ3E C38FB991`. Codes in `codes.txt`, tests in `tests/`.

## Current status
- **Codes are generated** (2026-12): `notes/build_codes.py 2` builds `codes.txt` (1075 codes, 38 parts) from the
  commented caves `caves/*.s` and its patch list; `notes/build_codes.py 4` builds the 120 fps version for
  WideMelon 120 (`games/sm3120/`). Never edit `codes.txt` by hand. The first commit of the sources
  generated the previous hand-made codes exactly; the changes below came after.
- How it works: the limiter interval is 1 VBlank (`02134C70 00000001`) and the game scales its own physics by it
  (getter 0x02048BA8, 142 calls, all classified: see `caves/interval.s`). `caves/rate.s` decides each step
  how many game steps make an original one, n = 1 << SH (1 in cutscenes and menus, 2 at 60, 4 at 120). Every
  other cave reads SH or the phase PH = G & (n - 1); PH 0 is the last of the n steps.
- **Bugs of the previous 60 fps version fixed at every rate** (found while making the 120 one):
  - enemy attack waits, cooldowns and hit stun lasted twice as long (durations divided by the interval but
    compared with the 30 Hz game clock); the double-tap window was 16 steps instead of 8 (`div_clock`);
  - some 40 counters of +-1 per step ran twice as fast (`caves/once.s`): object stun, health bars, mission
    countdown seconds, blinking, meters, boss aim, web segments, messages, 2D sprite animation, interface fades,
    camera shake, zoom ramp;
  - play time, the mission time on screen and best times counted double (the real limit was right). A best time
    saved with the previous version is twice what it should be;
  - an enemy pushed on contact lost part of its first step (`push_start`, `caves/gate30.s`): from 15 start
    distances, three punches moved the thug 2069 on average in the original, 1746 before, 1989 now (hero 1971 /
    1553 / 2010);
  - jump height with a held button (`caves/jump.s`).
- Measured in `games/sm3120/GAME.md`: original / 60 / 120 in the same scenes, in six boss fights and in real time in
  WideMelon 120's core. The player tried it on the Retroid: right except the held web line, fixed after that (next
  point but one) and not yet tried there.
- **Poses (`caves/pose.s`)**: the hero, the thugs and the bosses are baked models with one whole pose per original step,
  so at 60 the body moved every step and the pose every 2nd (every 4th at 120): that was the jerky animation.
  Position, camera and animation time advance evenly. The steps between two poses now blend them; the last of the n
  steps shows the game's own pose, bit for bit, when the original does. Animation time and hit events are not touched.
- **Web lines (`caves/web.s`)**: the ends of a line held in the hand are points of the hero's animation, one entry per
  original step, added to a position that moves every step. The line went along with him and was put back at each
  entry (x of the far end at 120: 21274, 21405, 21544, then 20766): the jagged line of the swing. The points are now taken between two
  entries, by the quarters of the animation time. Also: a new line waits for its far point (at 60 and 120 a stub from the
  hand to the body was drawn for one original step), and the wave of a flying line moves every step.
  Not seen in a test: two-hand lines and lines to a held enemy (0x0207B044-0x0207B09C, 0x0207B260); same code.
- **Found in the boss fights and fixed (both rates)**:
  - thrown objects burst up to an original step too soon, short of the target, and what they leave (fire, blast)
    pushed him to the other side (`throw_gate`, `caves/gate30.s`);
  - the push of a hit on the ground was cut: 1726 units in the original, 1394 at 60, 970 at 120 (`caves/stagger.s`).
    In one fight the hero then stopped where no enemy reaches him (150344-150492: the same dead zone exists in the
    original) and was beaten in 4 of 10 fights instead of 10 of 10.
- Test failures that remain (`tools/test.py`), all understood:
  - `dodge` px: not a dodge error. State 229 lasts 4 steps and moves ~840 in all versions; the hero runs 1 to 1.5
    steps more because RIGHT is still held when the (sooner) dodge ends.
  - `launch`, `web_retrieve` px: the hero ends ~100 units (2 px) further back, one push-apart substep.
- State 6 only: at 60, touches in the first ~35 frames after loading are ignored (at 30 from frame 1).
- Tutorial thug is invulnerable; use the tutorial lessons (states 2, 6-9) for combat motion and timing,
  and the mission (state 5) for damage and enemy attacks.
- Cutscenes: already 60 fps in the original (the game turns the limiter off: interval 0, enable 0) and
  identical with the patch at the same real times (state 4).

## States (clean savestates, saved with cheats OFF)
| State | What it is |
|---|---|
| 1 | Tutorial start, standing on the street, control free. Up+Right = web-swing, Right = run |
| 2 | Tutorial, first thug next to Spider-Man (combat lesson text on screen) |
| 3 | Mid web-swing to the right (state 1 + Up 8f, Right from f10, saved at f32) |
| 4 | Start of the first mission cutscene (Daily Bugle), right after swiping down on the purple marker |
| 5 | First mission (burning building, inside), control free, Spider-Man dialogue on the bottom screen |
| 6 | Tutorial lesson: launch attack (swipe up next to the thug) |
| 7 | Tutorial lesson: web pull (double-tap toward the thug, then quick swipe toward Spider-Man) |
| 8 | Tutorial lesson: web retrieve (launch, then double-tap the thug in the air) |
| 9 | Tutorial lesson: dodge (swipe down) |
| 10 | First mission, clinging to a vertical wall (state 5, dialogue dismissed, X jump to the ceiling, Right along it to the wall). Player object 0x02296CB0 (Y 0x02296D08, state 0x02296FA4). Double-tap Up = wall jump |

Thug object per state (vtable 0x0210A2B0, X at +0x54, Y at +0x58): states 2 and 6 0x022D1674,
state 7 0x022D4DE4, state 8 0x022D3F4C, state 9 none. Each lesson starts paused on its text: the first
tap dismisses it (resume ~4 steps later). Gestures that work at 30 from these states: punch = right swipe
of 5 steps (3-4 steps are not recognized at 30); launch = up swipe of 5-6 steps 140 px; web pull =
double-tap (2 one-step taps 2 steps apart) then a 3-step left swipe; dodge = down swipe of 5 steps.

The tutorial is the combat test suite (user): punches, throws, launch, web pull/retrieve, dodge, all
against an invulnerable thug. Leave it any time by running right to the purple marker "Carlyle Building"
(X ~42700) and swiping down fast on it (4 frames, y 60 -> 185; slower swipes just dodge).
Bottom-right stylus icon (218,150) advances tutorial text. `notes/nav.py` drives the game by script.

## Engine
Fixed step: one game step per sync call, same per-step distance whatever the VBlank interval.
NitroSDK threads; idle halt at 0x020094FC. `OS_WaitVBlankIntr` = 0x020092E4, called from the sync
function 0x02048A38 (callsite 0x02048A80). After the VBlank wait, if enable (+0x10) is set it spins
`while (vcount < target)` (0x02048AB0-0x02048AB8) then sets `target = vcount + interval` (0x02048AC4-ACC).
Setter 0x02048B6C(r0): r0==1 clears +8/+0xC/+0x10 (limiter off); otherwise interval=r0, enable=1.
Setter callers: 0x02052D58 (r0=2), 0x02053FD4 (r0=2), 0x020567B0 (r0=1), 0x02056AD4 (r0=1).
Other callers of 0x02048A38 (main-loop candidates, unchecked): 0x0204422C, 0x02048508, 0x0204DF58,
0x020448D8, 0x02056648.
**Built-in interval scaling**: `0x02048BA8` returns the interval (0x02134C70, 1 if 0). Movement integrates
`interval` substeps per step (0x020933F8: x += [b+0x10], y += [b+0x28] per substep; 2 x 230 = 460 running),
gravity is per substep (+34 rising, +22 falling), durations are divided by it (0x0200D81C). So with
interval = 1 the game runs natively at 60 with 1 substep per step. Leftover bugs are off-by-one/order
effects where something is applied once per step (see jump).
Jump: takeoff setter 0x0206FB30 sets limit [obj+0x2C4] = counter + [obj+0x320](16)/interval. Boost
0x0206E340: while counter ([obj+0x134]>>2, 0x01FFC6A0) < limit and X held (vfunc +0xE4 -> 0x0207432C,
input action 5), vy -= [obj+0x324](48)*interval once per step; on release limit = counter.

Step order (G = global step counter 0x02133CB8): object updates (player first, then other characters;
each object: push-apart, then its substep integration), ... touch sample 0x02048850, G++, VBlank sync.

Character push-apart 0x02087F98(self, other), called from collision callbacks 0x0207335C (player) and
0x0201E5F4 (enemies) while two characters overlap and flag [obj+0x21] bit 5 is set: if the body vx is not
already past it, vx = -/+128 with decel 12 (ramp struct at body+4: +0xC current = vx, +0x10 rate,
+0x14 target; setters 0x02087E00/E08/E10, ramp 0x02087E18 up / 0x02087E50 down). This is what ends a
punch lunge (vx 384 decaying 25 per substep) and starts the thug's knockback; the hit itself sets the thug
vx = 76 (0x02021F60). At 30 the check sees 2 substeps of motion, at 60 one.

Touch pipeline (per step): 0x02048850 (vfunc of the input manager) samples the touch screen
(0x02048694, NitroSDK TP 0x020118D4/0x02011968) and 0x020486EC updates the touch state at mgr+0x18:
+0 x, +4 y (u32), +8 touching, +9 latched press (cleared on release), +0xA release edge, +0xB press edge,
+0xC released counter. The player's gesture manager (player+0x1D4, update vfunc 0x02045708, called
from the player update 0x0206BBE4 via 0x02073B80) runs the stroke tracker 0x0204900C (tracker at
player+0x1F0): per sample, moving if |dx| > [+0x38] or |dy| > [+0x3C]; grace counter [+0x40] = 3
samples; direction smoothing 0x020492B0 (weight 0x1000 - 0x333 per sample); state [+0x34] 0 idle,
1 stroke, 2 ended; direction [+0x14]/[+0x28]. Also a hold counter at mgr+0xA8 and countdowns.
Consumers: player state machine 0x0207C5D0 (vfunc +0xEC), 0x0207C7FC, 0x0207E260 (punch start).
All per sample, so at 60 the same swipe gives twice the samples at half the distance each.

**30 Hz gate** (`caves/gate30.s`, only while the limiter enable byte is set): touch sample on even G,
gesture manager on odd G (so it sees exactly the 30 fps samples), player push-apart on even G, other
characters' push-apart on odd G. The parities follow from the step order: an attack starts in the step
where the gesture manager runs (odd), so the player's check falls at the start of each 30-fps step pair
and the other character's check at its end, like at 30. Other parities were measured and fail
(player-odd: lunge stops one substep early again).

**Dodge** (player state 480): after a wind-up counter [player+0x2DC] reaches 3 (0x02076F50, incremented
by 0x02076F10) a move object is created at player+0x480 (vtable 0x0211C630, ctor 0x0207FD7C, phases
0x020805D0 on +0x22C: 2 = move 0x020807BC, 4 = done 0x02080D00 -> idle). Its embedded mover at obj+0x230
(update 0x02094134: accelerate/decelerate toward a target, +4 accel, +0xC speed, +0x18/+0x1C pos,
+0x20/+0x24 target) gets accel = [0x020CC668](800) * interval (0x0207FDAC, 0x0208075C), applied once per
step: correct scaling would be interval^2. Fix: `020CC668 00000190` (400; only readers 0x0207FDA4,
0x02080754) and `02076F50 E3500006` (wind-up 6 steps). Residual 1 step: the 30-fps profile overshoots.

**Mover** (second integrator, obj+0xB4, init 0x02089720(m, divisor 16) sets f = 256): used instead of
the physics body when [obj+0x22] bit 3 is set (launch, juggle, web pull/retrieve). 0x0208AAEC calls the
update 0x02089748(m, &pos, gravity flag) once per step, then clears the requests (0x020898BC).
Update: a = [m+0x34]/[m+0x30] (x), [m+0x38]/[m+0x30] (+0x4C if gravity) (y); each axis is a ramp
(x at m+0, y at m+0x18: +0xC v, +0x10 rate, +0x14 target): target = +-0x800 by the sign of a, rate = |a|,
v moves toward the target by rate*f/256; then pos += v*f/256 (f = [m+0x3C]). So a request is a velocity
change, not a displacement. Requests are added by 0x02089850(m, dx, dy): one-shot impulses from the
launch 0x02022B2C (thug state 0x26: 880,-12860, f = 320) and 0x02050B14, hit/pull 0x0208753C, landing
bounce 0x0208A28C (-0.65*vy, after vy = 0); continuous ones every step from 0x0208A1C0 (contact response,
called by 0x0208A01C): ground friction 0x0208A328 (-sign(vx)*0x30*rate_y*k, -973 at 30) and edge
damping 0x0208A428 (-vx/2). Time-factor schedule (thug): launch state 0x26 runs at f = 320 until
vy > -200 (0x02022D74, velocity based: scales by itself); apex hang 0x02022E88 sets f = 128 (state
0x28), then 0x02022EB4 per step: countdown [obj+0x310] (from the attack data) and f -= 10 down to 0
(f = 0 = frozen); when the countdown ends, fall 0x02023048 sets f = 256 (state 0x27).
Fix (`caves/mover.s`; numbers for 60): f/2 in the ramp and position step (F), requests x2 before gravity
(A: one-shots keep their full velocity change), friction and edge damping /2 (H: so they stay x1/2 per
step), hang countdown + f ramp on even steps only (T), gravity term v + dv_g/2 in the y position step (Y:
two semi-implicit Euler half steps give 2vh + 3ah^2 instead of 2vh + 4ah^2: the thug rose ~30 higher
per 30-fps step), floor query box 0x28 lower for movers (S, see Floor contact), player attack hit
check on even steps (P, 0x0207C50C -> 0x02070A38 -> hitbox test 0x01FFC054 -> attack hit vfunc +0x74,
e.g. 0x0207F130 -> launch).

**Floor contact** (characters, vfunc +0x88 = 0x0208AF3C for player and thugs, called from 0x0208AD30
when the box moved down or sideways): broadphase box [y - (p + 0x100), y] via 0x02095338, then
narrowphase 0x0208B2D8 snaps y = surface - 0x28 and sets the contact count [contact+0x20C] (read by
"on ground" vfunc +0x5C = 0x0201AE6C via obj+0x18/+0x1C). A character at rest has y = surface - 0x28, so
the broadphase only finds the floor once it sinks 0x28 below rest. A grounded mover sinks 76 per step at
30 (contact every step) but 19 then 57 at 60 (contact every other step: half friction, twice the slide).

**Animation clock**: 0x0205BA94 (per animated object, per step) = `0x0205BAA4(anim, 4)`: anim time
[anim+0x18] += 4 (quarter frames, frame = time >> 2), end/loop check. Not interval scaled. Player anim
controller at player+0x130. Anim events are read with 0x0205A2F4(anim data, event, -1, frame) (e.g. web
pull wind-up 479 in 0x02079708 waits for event 4). Attack hit windows open at an anim time (launch:
t = 6792, 3 frames after the attack start).

**Randomness**: RNG 0x0209D9A8 (LCG, state 0x021270CC, returns state >> 17). The up-swipe attack is
random: 0x0207CC58 -> 0x0207D014 picks player state 83/84/85 = rand % 3 (seed 0 -> 83, 2 -> 85).

## Memory map
| Address | What it is | How it was found |
|---|---|---|
| 0x02134C64 | limiter block base (BSS, just past arm9.bin) | static + boot hooks |
| 0x02134C68 | VBlank counter, ++ at 0x0204899C | boot hook, 1191 at frame 1199 |
| 0x02134C6C | next allowed frame (target) | static |
| 0x02134C70 | interval in VBlanks | static |
| 0x02134C74 | limiter enable (byte): 1 in gameplay, 0 in boot, menus, title and scenes (60 steps/s) | boot hook, survey of every screen |
| 0x02133CB8 | global step counter (+1 per game step, BSS) | RAM diff: +10/20 frames at 30, +20 with limiter off |
| 0x02134730 | player X (s32), also at 0x0225B570 (heap object). Running = 460/step | RAM diff while holding Right, state 1 |
| 0x02134C70 | limiter interval; the code sets it to 1 | static + substep loop |
| 0x02136FC0 | stat 0x18, mission time in steps; limit at 0x02136FB4 (stat 0x17); shown as steps / [world+0x20] (30) | 0x0204D52C, 0x020834B0 |
| 0x02137164 | play time of the save, in steps | 0x0204D5A4 |
| 0x021A2284 | world object: +0x18 elapsed steps, +0x1C countdown, +0x20 steps per second (30) | 0x0204D52C |
| 0x02137244 | step counter of 2D sprite animation and script waits | 0x0209CEFC |
| 0x0225B51C | player object (vtable 0x0211C08C). +0x54/+0x58 = X/Y, +0x134 anim counter (>>2), +0x2C4 jump boost limit, +0x320 boost duration (16), +0x324 boost per interval (48) | write hooks on X, vy |
| 0x022D1674 | tutorial thug object (state 2), vtable 0x0210A2B0, same layout (+0x54/+0x58 X/Y, +0x134 counter) | RAM search near player |
| 0x0225B574 | player Y (s32, up is negative). Physics body vy at 0x0226A588 | RAM diff |
| 0x01FF80CC | main loop callsite of sync 0x02048A38 (ITCM, lr=0x01FF80D0) | on_exec in states 1-3 |
| 0x0225B810 | player state id (+0x2F4): 215 idle, 176/229/448/449 various, 480 dodge, 85/83/84 launch attack, 476/478/479 web pull (479 = pull wind-up, ends on an anim event), 83 also the pull itself | write hook, states 7-9 |
| player+0x1D4 / +0x1F0 | gesture manager / stroke tracker (see Engine "Touch pipeline") | stack trace from punch start |
| player+0x480 | move object during dodge (vtable 0x0211C630), phase +0x22C (4 = done) | 0x02074D34 |
| obj+0xB0 / obj+0xB4 | physics body (substeps) / mover (once per step, unscaled) | 0x0208AAEC |
| 0x02087F98 | character push-apart (ends the punch lunge) | write hook on player vx |
| 0x02045708 / 0x0204900C | gesture manager update / stroke tracker | stack trace + Ghidra |
| 0x02048850 / 0x020486EC | touch sample / touch state update (state at input mgr+0x18) | NitroSDK TP refs |
| m = obj+0xB4 | mover: +0 x ramp, +0x18 y ramp (+0xC v, +0x10 rate, +0x14 target), +0x30 divisor (16), +0x34/+0x38 requests, +0x3C time factor f | disassembly 0x02089748, `notes/mover_probe.py` |
| 0x02089850 | add a mover request (m, dx, dy) | exec hook with lr |
| obj+0x310 | thug apex-hang countdown (thug state 0x28, 0x02022EB4) | disassembly |
| 0x022D7658 / 0x022D0ED4 | thug mover in state 7 / state 6 | probe |
| 0x0205BA94 / 0x0205BAA4 | animation update wrapper (+4 per step) / advance; anim time at anim+0x18 | write hook on anim+0x18 |
| player+0x130 | player animation controller (time at +0x18) | 0x02079708 |
| player+0x3C4 | player state step counter (reset on state change) | RAM diff, state 7 |
| 0x02137224 | game clock: +1 per step in the world update 0x0204D52C (r2 at 0x0204D54C); "now" for timestamp windows (70+ readers) | write hook |
| 0x020CC620.. | player tuning table (e.g. 0x020CC640 = 7, wall double-tap window in clock ticks, read only by 0x02071980) | refs |
| 0x02071980 / 0x02071B54 | player wall state 148 update (after the first Up tap) / start wall jump 453 | state write hook |
| 0x0205B2E4 / 0x02058634 | baked model layer update (hero, thugs, bosses; layer vtable 0x02119814) / pose offset in the file (time >> 2) * size, 0x200-aligned, read from the card one step ahead | read hook on anim time |
| 0x020584E0 | applies a pose: r0 = model, r1 = matrices, r2 = pose, r3 = size (call 0x0205B4AC, r10 = layer) | exec hook |
| 0x02088B64 / 0x02088D18 | web line: constructor / update. End A (hand) +0x1E4/+0x1E8, end B +0x1FC/+0x200, set by 0x02088F8C / 0x02088FE0; +0x214 wave counter, +0x224 shape (0 straight, 1 wave), +0x22C kind (1 held, 2 flying, 6 pull, 8 released); 0x02089304 builds its bones | exec hooks |
| player+0x44C / +0x450 | line of the first / second hand; made and moved by 0x0207AFA0 (swing: point 4 = hand, 5 = far end) and 0x0207B260 (held enemy) | exec hook |
| player+0x480 | also the line object of pulls and wall zips, which hold the hero (0x02078B08) | exec hook |
| 0x01FFC37C | attachment point (out, object, point, index) = position + matrix +0x154 * entry of the frame (time >> 2); table lookup 0x0205A2F4 (first word = how many). The swing's hand is bone 6 | fit of 40 steps, error < 1 unit |
| 0x021197B8 / 0x01FF8B78 | layer vtable / ITCM sampler of keyframed models (background objects), which do interpolate | disassembly |
| 0x02136EA0 | hero health (0 = defeated); stats block: +0xA8 threat, +0x120 mission time, +0x114 its limit | RAM diff in five fights |
| 0x0212D904 / 0x0212DD10 | sprite lists, upper / lower screen: +0 OAM address, +4 count, +8 matrices, +0xC 128 sprites | disassembly, watchpoints |
| 0x02015FB0 / 0x02014AA8 / 0x02013F50 | add a sprite / draw a drawing (r2 = its place) / draw a letter | stack traces |
| 0x0207C0C8 | web sight: place = touch state (x, y) + offset | watchpoint on the sprite's place |
| 0x02137134 / 0x02137140 | stage group / mission to load; forced while a save loads they start any level (0x02137138, 0x0213713C = 0) | RAM, `notes/bosses.py` of sm3120 |
| 0x020C9E04 | mission table, 0x38 per row, 53 rows | disassembly |
| 0x02118448 | vtable of thrown objects; created by 0x020510F0; +0x54/+0x58 X/Y, +0x1E4 state, +0x1E8 life; contact check 0x02051A34 | RAM |
| 0x02070004 / 0x0206EE18 | hit on the ground: start (animation 395, hero logical state +0x38 = 0x32) / update; 0x02070228 starts a fall (animation 31, vertical speed 0) | disassembly |
| 0x02136F48 | mission threat value (meter, 1000 = mission failed; icon turns red); added by 0x02081EE0 (base 0x02136EA0, type 0xE) | write hook |
| 0x020981D0 | threat source update (vtable 0x02124FA0): [obj+0x50] countdown, reload [obj+0x4C] (30), add [obj+0x48] (5) | write hook on 0x02136F48 |
| 0x021270CC | RNG state (LCG 0x0209D9A8) | 0x0207D014 |
| 0x0208AF3C / 0x0208B2D8 | character floor check (vfunc +0x88): broadphase / narrowphase snap | y write hooks |
| 0x0207C50C | player vs target per step: attack hit check (0x02070A38) | stack trace from the launch |

## Code caves (free memory in use)
One block at 0x023DF000 (END 0x023DFF00) with every cave, assembled together; variables at 0x023DEFE0 (0x20 bytes,
never written by the codes). The labels and addresses are decided by the build; the patched sites, with their
original instructions, are in `notes/build_codes.py` and repeated as comments in `codes.txt`.
| Source | What |
|---|---|
| `rate.s` | SH, n - 1 and the phase of each step; WideMelon 120's register (F = 4 build) |
| `interval.s` | helpers for the 142 users of the interval: durations, clock durations, speeds, accelerations, camera smoothing |
| `half.c`, `halfhooks.s` | F = 4 only, block of their own at 0x023D4000-0x023D7000: half-way pictures of the menus and scenes; sight at the stylus |
| `body.s` | physics body at half a tick per step (120) |
| `jump.s` | jump hold boost: onset, amount and release |
| `anim.s` | animation time per step |
| `pose.s` | blend of the baked poses; 12 slots at 0x023D7000 (0xA20 each) and the blended pose at 0x023DE980 (0x500) |
| `web.s` | ends of the web lines and the enemy held in the hands between two animation frames; start of a line; its wave |
| `stagger.s` | push of a hit on the ground |
| `threat.s`, `clock.s` | mission threat meter; game clock 0x02137224 at 30 Hz |
| `gate30.s` | touch sample, gesture manager and push-apart once per original step; first step of a push; contact of thrown objects |
| `dodge.s` | dodge wind-up |
| `mover.s` | launched and pulled characters, floor query box, player hit check |
| `once.s` | counters of one per original step |

Free area: 0x023AA700-0x023DFF00 is zero in states 1-3; 0x023DEFE0-0x023DFF00 stays zero after 200 frames of play
without codes in states 1, 4, 5, 7 and 10. 0x023D7000-0x023DFF00 also stays zero in 16 levels, bosses included (highest
word the game used: 0x023AA6BC).

## To do
- [x] Find the frame limiter (static; confirm in gameplay)
- [x] Clean states (1-3)
- [x] Confirm 30 fps in gameplay
- [x] Fixed or variable step? Fixed.
- [x] Run speed source (460/step): 2 substeps of 230, scaled by the interval
- [x] Jump and gravity (jump hold boost cave)
- [x] Punch lunge and knockback, touch gestures at 30 Hz (gate30 cave, `punch` OK)
- [x] Mover at 2x (mover cave): `web_pull` OK, thug OK in `launch` / `web_retrieve`
- [ ] Player end position after the launch hit: one extra push-apart substep (px FAIL in `launch`, `web_retrieve`)
- [x] Animations at 2x, dodge arc and wind-up, web swing (`swing_start`, `swing_mid`: same path at 30, 60 and 120)
- [ ] On the Retroid: animation speed, launch arc, web pull, enemy attack rhythm
- [x] Bosses, projectiles and thrown objects against the original (six fights, `games/sm3120/notes/bosses.py`)
- [ ] Later missions: played to the end by a person
- [ ] State 6: touches ignored for ~35 frames after load at 60 (check whether it happens in normal play)

## To do (climbing)
- Hanging at the wall/ceiling corner, Y seemed to alternate by 1800 units on odd steps at 60. It is a measuring artefact:
  DeSmuME's frame ends in the middle of a game step there. At the end of every step Y is the same.

## Lessons for this game
<!-- Numbered. What was hard to find and must not be repeated. -->
1. The tutorial waits for touch actions (double-tap to web, swipes to attack); `Emu` has no touch helper,
   use `e.e.input.touch_set_pos(x, y)` / `touch_release()` (see `notes/strip.py`).
2. Only one `Emu` per Python process: creating a second one ends the process without an error.
   Reuse it with `load_state`.
3. Before rescaling anything, check whether the game reads the limiter interval (here 0x02048BA8): it
   was designed for it, so setting the interval to 1 did almost everything.
4. Jump hold boost: a fixed extra of half a 30-fps boost at every hold length points to an onset/offset
   error, not a wrong magnitude. Shortening the window end (first try) only fixed the long hold; the
   fix was delaying the first boost. Measure peak height for several hold lengths, not one.
5. A 1-step tap at 30 equals 2 steps at 60; the game checks "held" on the step after takeoff, so the
   test compares at most 1-orig-step taps for the minimum jump.
6. Combat inputs are touch swipes: `test.py` supports `"touch": [[start, dur, x0, y0, x1, y1]]`.
   Per-object counter [obj+0x134] (>>2 = +1 per step) is NOT interval-scaled; the code divides durations
   by the interval instead, so off-by-one errors on phase starts/ends are the typical leftover.
7. "Phase lasts one substep less" was not a duration: the punch lunge is ended by a collision check
   (push-apart) that runs once per step. At 30 it sees two substeps of motion, so the lunge penetrates
   one substep further. Look for the event that ends a phase (write hook on the velocity, then stack)
   before assuming a timer.
8. Touch gestures are sampled per game step and judged per sample (speed threshold, grace counts,
   smoothing). Rescaling each constant is fragile; running the whole touch pipeline at 30 Hz (sample on
   one parity, gesture manager on the other) reproduces the original exactly, and attacks then start
   on a known parity.
9. A 30 Hz gate needs the step order: an object's check sees the objects updated before it in the same
   step. Measure both parities per object (here player and others need opposite parities); the
   "obvious" uniform parity left the lunge one substep short.
10. Check a gesture is recognized in the ORIGINAL first: 3-4 step swipes are ignored at 30, so a test
    with them compares a punch against nothing. Each tutorial lesson starts paused on its text: tap first.
11. Not everything goes through the substep physics body: launched/pulled characters use the mover
    (obj+0xB4), which runs once per step unscaled. When a whole trajectory plays at 2x, find which
    integrator writes the position (write hook on X/Y, then the function's callers).
12. Check the animation clock early (write hook on the anim time, here anim+0x18 via player+0x130): it
    advanced 1 frame per step unscaled, so every animation and every animation-timed state (web-pull
    wind-up, dodge follow-up 229, hit windows) ran at 2x. Several "durations that do not scale" were this
    one bug. A state that lasts N steps at both rates with no counter compare is probably anim-timed.
13. A once-per-step integrator with a time factor (here the mover) is fixed by halving dt, but then
    sort its inputs: one-shot impulses must be doubled, continuous per-step requests must not. List every
    caller of the "add request" function with lr and classify it. Also check what reads the motion: the
    floor broadphase needed a minimum sink per step (0x28) that a half step no longer reached, and
    semi-implicit Euler at half dt loses a*h^2 per 30-fps step (fixed with v + dv/2 in the position step).
14. Gate parities are a joint tuning: with the animation fix, flipping the touch/gesture parity, the
    push-apart parity or the hit-check parity (alone or together) made `punch`, `launch` or `web_pull`
    worse. Keep gesture odd, player push-apart even, others odd, player hit check even.
15. Random branches diverge at 60 because the RNG is called once per step by many objects: the launch
    attack is rand % 3 (83/84/85). A test that compares a random choice must fix the seed
    (`"poke_on_exec"` in test.py: write the RNG state when the chooser runs, in both runs).
16. Not everything that counts steps is physics: mission timers and periodic ticks (threat meter, 0x020981D0)
    use plain per-step countdowns. Look for meters/timers that must last a real-time duration and measure
    them per real second (`tests/threat.json`). The value can be found by RAM diff over minutes of play
    and confirmed by poking it (the HUD icon reacts; the bar itself is animated toward the value).
17. Look for global step clocks used as "now" (here 0x02137224): one cave on the increment fixes every
    timestamp window at once (input double-taps, AI cooldowns). Measure input windows in real frames: the
    largest gap between two taps that still triggers the move, original vs patch.
18. Baked per-frame poses (offset = (t >> 2) * size) are not a limit: quaternions and positions per bone can be
    blended where the pose is applied. Reach the new pose in n steps instead of reading ahead, so whole
    steps stay identical. Check which models are baked: thugs and bosses were too, not only the hero.
19. "x / interval" is only right for a counter that runs once per game step. When it is added to a clock kept at
    30 Hz it must stay x / 2: look at what the result is compared with, not at the division.
20. After fixing the scaled values, list every `ldr / add #1 / str` in the game and classify it: the counters the
    engine never scaled do not show in any test until the scene that uses them.
21. Compare from many start positions, not one. A single punch test passed by luck while the average knockback was
    16 % short; the bias pointed to one lost substep (what a step does after the check that starts a movement).
22. A check that runs in the last of n steps and starts a movement must also give the movement of the other n - 1
    steps: at 30 it had the whole step ahead.
23. Extending a contact box helps characters that rest on the floor and breaks those that graze it (a web swing at
    its lowest point): limit it to who needs it.
24. A finer step finds a contact sooner. Same path and speed, but the original looks every 1024 units and overshoots
    the target's centre, and a push away from the centre changes side. Check the contact at whole original steps.
25. Contact bits can be one step old: at 30 that is a whole original step. Note them in the step that sees the
    whole place, or n = 4 differs from n = 2.
26. An average over fights hides a systematic error behind "the AI is random". List the times of every hit per start:
    0 of 10 against 6 of 10 was not chance. Then look for the first value that differs, not for the last effect.
27. A save state made without codes in the middle of a throw is out of phase when the codes start: do not read a
    rate bug in it. Look at what begins after the load.
28. A position that moves every step plus an offset that changes every nth step gives a saw, worse than a value held for n
    steps. Look for tables read by animation frame (time >> 2) and take the point between two entries.
29. The steps between two original ones show moments the original never draws (a line whose far end does not exist
    yet). Look at the first and last steps of whatever appears, not only at the middle.
30. A value that is drawn and also moves somebody: going on past its last entry moved the end of the web pull by 1100
    units. Extrapolate only what is just drawn.
31. Half-way pictures of sprites: the tiles in VRAM belong to the last step, so show the LAST sprites moved forward, never
    the new ones moved back. Match them by who drew them, and move a drawing by its own place, not part by part.
32. A pointer can be read at the original's rate by the gestures and in every step by what is drawn.
