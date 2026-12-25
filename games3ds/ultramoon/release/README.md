# Pokemon Ultra Moon (v1.0) at 60 fps for Azahar (test build)

The game shows 60 different pictures a second at its normal speed: walking, camera, battles, menus and story scenes.
(The well-known "60FPS" codes make the whole game run twice as fast; this one does not.) Tested on a PC so far, not yet
on a console: please report anything that looks wrong.

## What you need
- Your own copy of **Pokemon Ultra Moon** (3DS, title ID `00040000001B5100`), **without updates** (v1.0).
  It does not work with Ultra Sun, Sun, Moon, or with an update installed.
- The emulator **Azahar** (Android or PC).
- No other 60 fps code for this game: switch it off if you have one.

## Install on Android (Retroid, phones)
1. Download this project: <https://github.com/WonderAliceUwU/ds-3ds-60fps-120fps/archive/refs/heads/main.zip>
   and unzip it. Open `games3ds`, then `ultramoon`, then `release`.
2. Copy the folder `00040000001B5100` to `Azahar/load/mods/` on the device (create the `load` and `mods` folders if they
   don't exist), so that you have `Azahar/load/mods/00040000001B5100/exefs/code.ips`.
3. Start the game and continue from your normal save. Do not load an emulator state made before installing: a state keeps
   the game as it was, without the mod.

## Install on PC
1. Download and unzip the project as in step 1 above.
2. In Azahar, right-click the game > **Open Mods Location**, and copy the folder `00040000001B5100` there.
3. Start the game.

## Check that it works
Walk around and look at the scenery while the camera follows: it moves smoothly, and the character walks as fast as always.

## Uninstall
Delete the folder `00040000001B5100` from `Azahar/load/mods/`. Emulator states made with the mod keep it.

## What runs at 60
- Walking and running, characters, the camera, story scenes *(new)*.
- Battles: Pokemon, moves, effects, camera, bars and menus *(new)*.
- The X menu, party, summary, bag, options, Pokemon Refresh, saving, text boxes, the keyboard *(new)*.
- The title screen, which already was at 60 in the original.

## Known issues
- The game itself still thinks 30 times a second, as in the original: the mod adds the picture in between. That is why
  nothing changes speed. Buttons react as in the original, not faster.
- Letters of a text appear at the original's rhythm. At a change of camera, one picture is repeated instead of mixing both views.
- The emulator draws twice as much. If your device cannot keep up, use a lower internal resolution.

## Files (for the curious)
`00040000001B5100/exefs/code.ips`: our code, 3 KB. No game data is included. Source: [`../src/mid.c`](../src/mid.c).
