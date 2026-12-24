# Phoenix Wright: Ace Attorney - Dual Destinies (USA, 00040000000F1400): 120 fps

## Current status (2026-12-24)
- **Patch written** (`release/00040000000F1400/`: `exefs/code.ips` + `refresh` = 2, built by `notes/make_ips.py`).
  Two changes: `mMaxFps` 60 -> 120, and the investigation cursor truncates to half pixels instead of whole ones.
- **Checked on the bench only** (stock core, 60 VBlanks/s, one run each of original, patch and original + old cheat):
  - Updates a second (`mActualFps`): title, episode card and first dialogue 119.7-120.1 with the patch, 60.0 original
    (dips while loading in both). These are game updates; different images on a 120 Hz display are for the device.
  - New Game: original and patch go to mMaxFps 24 and play the movie (24.0 measured), then 60 / 120 comes back at the
    same VBlank. With the old cheat mMaxFps stays 60 and both screens stay black for 900 VBlanks (15 s): cause proven.
  - Speed: the whole intro movie (~3 min) in step with the original; the first two dialogue lines appear letter by
    letter at the same pace (same text at the same moment, constant 0.3 s offset from loading).
  - First 3D scene (courthouse lobby, Apollo talking): same savestate continued with mMaxFps 60 and 120
    (`bench.py --max`, so the limiter value alone, not the IPS file). 59.9 / 119.8 updates a second, the same text at
    the same moment, and the pose change + mouth + white flash run at the same pace (120 is ~2 VBlanks ahead all along,
    it does not grow). Small movements only: no walking camera, trial, investigation, music or timers checked.
- **16:9 top screen**: no game patch needed as far as can be seen without the device. Per-game setting of the
  emulator, see "16:9" below. Not tried on the Retroid yet.
- **Not checked yet: anything on the Retroid** (it was not connected on 2026-12-24). To do there, in Azahar RF 120, with the old
  cheat moved aside: 4+ launches with New Game, intro movie, dialogue; text speed, animations, music and timers
  against the original; frame rate.
- **The 120 must be real** (player's requirement): the game updates and draws 120 different images a second at the
  original speed. Frame generation off while measuring (`frame_gen_screens = 0` in the per-game ini); VBlanks or
  presents a second do not count, repeated images do not count. Measure different images and game updates a second in
  scenes that always move, and list the scenes that stay below 120. Movies have their own rate (the game sets 24).
- `tools/codes.py export` not run (not published).

## How the game keeps time (MT Framework, `sMain`)
`sMain` is at `*0x57AE38` (heap, 0x08B80DE0 in every boot seen). Field names come from the property table at 0x3BF1B0.

| Offset | Name | Value | Notes |
|---|---|---|---|
| +0x2C | mFps | 30.0 | unit of the delta time: delta 1.0 = 1/30 s. Many functions read it as "frames per second" |
| +0x30 | mMaxFps | 60.0 | limiter; 24.0 while a movie plays |
| +0x34 | mActualFps | measured | updates per second, averaged over 1 s or more (0x3BFB7C) |
| +0x56 | fixed-step flag | 0 | when set, delta is always 1 |
| +0x5C | mDeltaTime | 0.5 at 60 | objects get it scaled at +0x1C |
| +0x60 | mDeltaTimeBorder | 20 | above it the delta becomes 1 (hitch) |
| +0x64 | mDeltaTimeLimite | 3 | clamp |

- Set once in the constructor 0x26C718 (`vldr` at 0x26CD50/54, literals 0x26CFA0 = 30.0 and 0x26CFA4 = 60.0).
- Limiter and delta: 0x3BFF1C..0x3C00F4. It sleeps until `elapsed * mFps >= mFps / mMaxFps`, then
  `mDeltaTime = elapsed * mFps`, all from the system tick. So the game already runs at a variable rate, and raising
  mMaxFps keeps the speed wherever code uses the delta.
- 0x38E90C (60.0 or 30.0) is **not** the limiter: 0x39F750 divides that value (+0x10C of an object) by mFps to get a
  playback rate for it.

## Why the old cheat goes black after New Game
The cheat writes 60.0 to 0x08B80E10, which is `sMain.mMaxFps`, over and over. The movie player's state machine
(0x203800; states jump table at 0x203874) does this before every movie:
1. state 2 (0x203A7C): saves mMaxFps in +0x238 and sets it to **24.0**;
2. state 3 (0x203B70): **waits until |mActualFps - 24| <= 1**, and only then starts the movie;
3. at the end (0x2036D4) it puts the saved mMaxFps back.

With the cheat rewriting 60, the measured rate stays near 60 and step 2 never ends: black screen. It gets through only
if the rate happens to measure 23-25 at that moment, which fits it being intermittent (failed 4/4 in regular Azahar RF,
1/4 in RF 120). Seen on the bench (`bench.py --cheat`). The patch changes the initial value
only, so the movie still gets its 24 and 120 comes back afterwards.

## The patch
- 0x26CFA4: 60.0 -> 120.0.
- 0x2F47E0 (cursor move, called from the investigation code 0x29652C) -> cave at 0x26C734. The original does
  `pos += int(stick * delta)`: truncating at 120 loses up to a pixel twice as often. The cave does
  `int(2 * stick * delta) / 2`, the same speed at delta 0.25 as the original at 0.5.
- The cave sits in a run of 39 no-ops (`mov r0, r0`, 0x26C730..0x26C7C8) inside the constructor, now jumped over.
- Must be used with `refresh` = 2: without it the display has only 60 VBlanks a second.

## 16:9
The Azahar forks have a 16:9 top screen (`[Layout] wide_top_screen = true`, Vulkan only) that can be set for one game
in `config/custom/00040000000F1400.ini`. It finds the game's projection in the shader uniforms, squeezes the scene by
15/16 so that more of it shows at the sides, and keeps flat (w = 1) drawing in proportion.
- The game's cameras (uCamera: near +0x30, far +0x34, aspect +0x38, fov +0x3C) use aspect 5/3 by default (0x2809D8);
  every perspective matrix is made by 0x41E838(near, far, fov, aspect).
- The matrix reaches the GPU already multiplied by the camera, x y z w reversed, in float uniforms c0-c3. That is the
  form the fork recognises since its commit 45de9bb (made for Monster Hunter 3 Ultimate, the same engine).
  `notes/projscan.py` runs the fork's test on the command lists of a savestate: on the title, every top screen matrix
  is found with ratio 1.6667 and the bottom screen ones have 1.3333, which the fork leaves alone.
- In the 3D lobby scene the scene camera (another matrix than the title's) is also found with ratio 1.6667.
- To look at on the device: things that vanish at the new side strips (the game culls for 5:3), backgrounds and fades
  drawn as a flat 400x240 picture (bars or stretching), and that the installed build includes 45de9bb.

## Tools (notes/)
- `make_ips.py OUT.ips [--code code.bin]`: builds the patch, checks the original bytes. `--base 15 --max 60` gives the
  120 fps delta on a 60 VBlank emulator, everything at half speed.
- `bench.py TAG VBLANKS [--ips F] [--keys 700:A] [--cheat] ...`: runs it, logs sMain, screenshots. The page table search
  of `emu3ds` takes 15-35 s per boot or state load in this game.

- `projscan.py STATE`: finds the projection matrices in a savestate's GPU command lists (16:9).
- The first movie made the core's software renderer write out of range and crash (all builds, original too);
  `games3ds/tools/swguard.c` now skips such stores as well as loads.

## Lessons
- A heap address in someone else's cheat can be an engine field: read the property registration table first. MT
  Framework registers its fields by name (`mFps`, `mMaxFps`, `mDeltaTime`), with inline strings.
- Do not force a limiter from a cheat when the game changes it itself; change the initial value in the code.
- Look for `vcvt.s32` right after a multiplication by the delta: truncating per update depends on the frame rate.
  Of ~90 candidates here nearly all were vertex packing; only the cursor was real.
