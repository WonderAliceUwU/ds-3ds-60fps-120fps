# Pokemon Y at 60 fps for Azahar (work in progress)

The game runs at 60 fps at its normal speed: walking, battles and menus are smooth, and nothing is faster or harder than before.
This is a first test build. Save inside the game often, and keep a copy of your save file.

## What you need
- Your own copy of **Pokemon Y** (3DS, title ID `0004000000055E00`), **without updates installed** (version 1.0).
- The emulator **Azahar** (Android or PC).
- No other 60 fps mod or cheat for this game.

## Install on Android (Retroid, phones)
1. Download this project: <https://github.com/WonderAliceUwU/ds-3ds-60fps-120fps/archive/refs/heads/main.zip>
   and unzip it. Open `games3ds`, then `poky`, then `release`.
2. Copy the folder `0004000000055E00` to the device, into `Azahar/load/mods/` (create the `load` and `mods` folders if they don't
   exist). You should end up with `Azahar/load/mods/0004000000055E00/exefs/code.ips` and
   `Azahar/load/mods/0004000000055E00/romfs_ext/`.
3. Start the game. That's all: no cheat to switch on.

## Install on PC
1. Download and unzip the project as in step 1 above.
2. In Azahar, right-click the game > **Open Mods Location**, and copy the folder `0004000000055E00` there.
3. Start the game.

## Check that it works
Walk around: the character and the camera move smoothly, at the normal speed.

## Uninstall
Delete the folder `0004000000055E00` from `Azahar/load/mods/`.

## What runs at 60
- **Walking and running** in towns and routes, doors and dialogues *(new)*.
- **Wild battles**: the start, the menus, attacks, HP bars, texts, experience and level ups *(new)*.
- Everything not listed has not been checked yet.

## Known issues
- A battle appears a little earlier than in the original, because it loads faster. The fight itself goes at the original pace.
- Not checked yet: trainer battles, captures, evolutions, story scenes, shops, boxes, bicycle, skates, taxis, Super Training and Amie.
  Please report anything that looks twice as fast or twice as slow.
- Heavy scenes may not reach 60 on weaker devices: the game then runs slower, never faster.

## Files (for the curious)
- `0004000000055E00/exefs/code.ips`: our code (a patch of the game's program; no game data).
- `0004000000055E00/romfs_ext/*.cro.bps`: patches for two game modules. Azahar applies them to your own files when the game starts.
