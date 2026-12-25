# Inazuma Eleven 1-2-3 at 60 and 120 fps and in widescreen

Inazuma Eleven 1 and 2 are finished at 60 and 120 fps, at their normal speed. The third game is a work in progress. There is also a
real 16:9 picture for the three of them.

| | 60 fps | 120 fps | Widescreen 16:9 |
|---|---|---|---|
| [Inazuma Eleven 1](#inazuma-eleven-1) | 100% | 100% | 90% |
| [Inazuma Eleven 2](#inazuma-eleven-2) | 100% | 100% | 95% |
| [Inazuma Eleven 3](#inazuma-eleven-3) | 55% | 80% | 75% |

**What you can install from this page today is the 60 fps mod of Inazuma Eleven 1 and 2.** The 120 fps and 16:9 ones are made and in use, but
there is not released yet. They need [Azahar RF 120](https://github.com/WonderAliceUwU/azahar-rf-framegen).

## What you need
- Your own copy of **Inazuma Eleven 1-2-3** (3DS, title ID `00040000000BB800`): the game file you
  open in Azahar (`.3ds` or `.cci`).
- The emulator **Azahar** (Android or PC).
- **For this game only: a PC with Python 3, once**, to prepare the mod from your game file. The mod
  has to be made from your own copy because it changes two of the game's files, and game files
  can't be shared. After that you just copy one folder.

## Prepare the mod (on a PC, once)
1. Install Python 3 if you don't have it: <https://www.python.org/downloads/> (on Windows, tick
   "Add python.exe to PATH" in the installer).
2. Download this project: <https://github.com/WonderAliceUwU/ds-3ds-60fps-120fps/archive/refs/heads/main.zip>
   and unzip it.
3. Open the unzipped folder, then `games3ds`, then `ie123`, then `release`. Put your game file in
   this `release` folder.
4. Open a terminal in that folder (Windows: click the address bar of the folder window, type `cmd`
   and press Enter) and run, with your game file's name:

   ```bash
   python make_mod.py "Inazuma Eleven 1-2-3.3ds"
   ```

   On Windows, if `python` is not found, use `py` instead. When it says `done`, a new folder
   `00040000000BB800` appears next to the file: that folder is the mod.

## Install on Android (Retroid, phones)
1. Copy the folder `00040000000BB800` to the device, into `Azahar/load/mods/` (create the
   `load` and `mods` folders if they don't exist). You should end up with
   `Azahar/load/mods/00040000000BB800/exefs/code.ips`.
2. Start the game. No cheat needed.

## Install on PC
1. In Azahar, right-click the game > **Open Mods Location**.
2. Copy the folder `00040000000BB800` there.
3. Start the game. No cheat needed.

## Check that it works
Walk around in Inazuma Eleven 1 or 2: the characters and the camera move smoothly instead of the
usual choppy 30 fps, and the game keeps its normal speed.

## Uninstall
Delete the folder `00040000000BB800` from `Azahar/load/mods/`.

## Each game

**How the 16:9 works, in the three games:** the game moves to the upper screen and shows more field at both sides, with nothing stretched, and
the map or the scoreboard goes to the lower one, in 4:3. It comes with the 120 fps mod, in two versions: only the world, or the world and
the matches.

### Inazuma Eleven 1

<p align="center">
  <img src="../../../docs/screenshots/inazuma-1-widescreen.png" width="700" alt="A match of Inazuma Eleven 1, original and widescreen">
  <br>
  <sub>Left: the original. Right: widescreen.</sub>
</p>

**60 fps: 100%**
- World, dialogs, buildings, random encounters, story scenes, matches, duels, special moves, goals, the pause menu, the title and the
  game selector.
- Still at 30: the dialogs and scenes before a match or a duel.

**120 fps: 100%** (not released yet)
- The same places, with real pictures drawn by the game.

**Widescreen 16:9: 90%** (not released yet)
- World: walking, story scenes, dialogs, fades, the bag and the pause menu.
- Matches: the pitch, duels, special moves and touching the pitch to move or pass.
- Not played from start to end in 16:9.

### Inazuma Eleven 2

<p align="center">
  <img src="../../../docs/screenshots/inazuma-2-widescreen.png" width="700" alt="A walk in Inazuma Eleven 2, original and widescreen">
  <br>
  <sub>Left: the original. Right: widescreen.</sub>
</p>

**60 fps: 100%**
- Everything listed for the first game, and the flight over the stadium before a match.
- Still at 30: the conversation and the panels before a match or a duel.

**120 fps: 100%** (not released yet)
- Played from start to end on a Retroid Pocket Duo.

**Widescreen 16:9: 95%** (not released yet)
- Played from start to end on a Retroid Pocket Duo, with the world and the matches in 16:9.
- The half-time sign does not reach the edges: it is a closed box in the original too.
- Not checked: penalties.

### Inazuma Eleven 3

Measured on a computer only. Not in the 60 fps package of this page: with it, this game runs at its original 30.

**60 fps: 55%**
- World, scenes, dialogs and pause menu. Matches, duels and special moves stay at 30.

**120 fps: 80%** (not released yet)
- World, scenes, dialogs, pause menu, matches, duels and special moves.

**Widescreen 16:9: 75%** (not released yet)
- World, scenes, dialogs, menus and matches, with fouls, half time and a penalty against you.
- Not checked: a penalty for you, a penalty shoot-out and the end of an eleven-a-side match.

## Known issues of the 60 fps mod
- A clash between two special moves may look faster than the original (not investigated yet).
- Dialog boxes open about 0.1 s faster than the original.
- Goal replays are shorter (1.5 s instead of 3 s).
- Loading screens between maps are a little shorter, so a scene can start a fraction of a second earlier.

## Files (for the curious)
- `00040000000BB800/exefs/code.ips`: our code (a patch of the game's program; no game data).
- `patches/cro/ina_main1.cro.bps`, `patches/cro/ina_main2.cro.bps`: patches for the two game modules
  of IE1 and IE2. Azahar can patch game files by itself only when they are at the top level of the
  game's data, and these two are in a subfolder, so `make_mod.py` applies them to your copy instead.
- `make_mod.py`: builds the mod folder from your game file (Python 3, nothing to install).

Without Python: dump the game's RomFS with Azahar on PC, apply the two `.bps` files to
`cro/ina_main1.cro` and `cro/ina_main2.cro` with any BPS patcher (for example Rom Patcher JS), and put
the results in `load/mods/00040000000BB800/romfs/cro/` next to `exefs/code.ips`.
