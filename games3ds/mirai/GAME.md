# Hatsune Miku: Project Mirai DX (USA, CTR-P-BRXE, 0004000000148C00): 120 Hz check

Not our mod: the 60 fps patch the player runs is Kuro3901's (github.com/Kuro3901/project-mirai-60fps,
`patches/mirai-60fps-v3-camera.ips`, 188 bytes; the copy in `load/mods/0004000000148C00/exefs/code.ips` on the
Retroid is byte-identical to v3, the newest as of 2026-11-24). This folder only holds the 120 Hz check.

## Current status (2026-12-19)
- **On the Retroid (2026-12-19 08:55)**: "Azahar RF 120" APK installed next to azahar-rf; the 120 IPS (`make-fps-ips.py 120`; on a 60 Hz display the PV runs at half speed, so Miku is for the RF 120 app only now) pushed to the shared `/sdcard/Azahar/load/mods/0004000000148C00/` with a `refresh` file (`2`), md5 checked. Previous device files backed up in `out/retroid_backup_20261219/`. **Player check 2026-12-19: perfect at 120 on the Retroid.**
- **120 Hz is viable and needs no new reverse engineering.** The engine is tick-driven end to end (the upstream
  findings): v3 changes two constants that scale with the tick rate, and upstream ships a generator,
  `tools/make-fps-ips.py <fps>`: at N ticks/s 0x2ED4C4 = 900/N (layout/UI step, 15.0 at 60, 7.5 at 120) and
  0x32DCBC = 30/N (AnimFrameCtrl::Step factor, 0.5 at 60, 0.25 at 120). The other records (one VSync wait per pass
  at 0x10DBC8, the camera-cut caves) do not depend on the rate. `make-fps-ips.py 120` reproduces v3 exactly at 60
  (checked byte for byte) and gives the 120 IPS (188 bytes).
- **Bench** (azahar-rf libretro core, docs/3DS.md "120 Hz bench"; `notes/bench.py`, `notes/abcmp.py`): cold boot with
  v3 at mult 1, mashing A, reaches a rhythm game ("Finder", tap mode) by VBlank ~5000; state `out/mirai/b60_6000.st`
  (not in git; rf core). From that state, 10 s of the song:

  | Run | new top images per 60 VBlanks | top-screen difference vs v3 at 60 Hz, same real time (mean abs, 0-255) |
  |---|---|---|
  | v3 (60 IPS) at 60 Hz, 600 VBlanks | 60 | (reference) |
  | 120 IPS at 120 Hz, 1200 VBlanks | 60 (= 120 images/s) | 9.3 (same pose and camera at every sample; the rest is sub-frame phase) |
  | v3 at 120 Hz (control) | 60 | 55.2 (the PV runs 2x: Miku ahead of the music) |

  The emulated CPU keeps up (an image every 1/120 s, no missed VBlank) in this song. Not checked: the other song
  modes (button mode, harder charts), menus at 120, judgement timing (notes are audio-timed upstream, so they stay
  on the music), heavier PVs.
- **Device**: the stock azahar-rf APK runs the emulated display at 120 only for its built-in mods (`refresh = 2` in
  an APK `bundled_mods/<tid>/<mod>/mod.ini`); this mod is external (`load/mods/<tid>/exefs/code.ips`). Same blocker
  and same routes as Inazuma (games3ds/ie123/GAME.md, "120 Hz", "Device route"); the fork that reads a
  `load/mods/<tid>/refresh` file covers both games (see docs/3DS.md). Then the 120 IPS replaces v3 in
  `load/mods/0004000000148C00/exefs/code.ips` and a `refresh` file with `2` goes in `load/mods/0004000000148C00/` (next to `exefs/`). With the 120 IPS on a
  60 Hz emulated display the PV runs at half speed: the IPS and the refresh must always be paired.

## Tools (notes/)
- `bench.py <ips|none> <frames> "<script>" [--shots N] [--load ST] [--save ST] [--tag T]`: installs the IPS in a
  bench save dir `out/mirai/save_<tag>`, cold boots or loads a state, follows a drive-style script, screenshots
  every N VBlanks to `out/mirai/<tag>/`, prints new top images per 60 VBlanks. Env `EMU3DS_CORE=rf
  EMU3DS_VBLANK_MULT=1|2`.
- `abcmp.py <dirA> <stepA> <dirB> <stepB>`: pairs screenshots by real time and prints the mean top-screen difference.
- The IPS files come from a clone of the upstream repo (`python tools/make-fps-ips.py 120`); not copied here (not
  ours).
