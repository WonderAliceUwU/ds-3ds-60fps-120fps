# Apollo Justice: Ace Attorney at 120 fps (test build)

120 different pictures a second at the game's normal speed: trials, investigation, minigames and menus. The original shows 60. The
movies keep their own rate. **Measured on a computer, not tried on a console yet.**

## What you need
- Your own copy of the **USA** version, `00040000001BD200`.
- **[Azahar RF 120](https://github.com/WonderAliceUwU/azahar-rf-framegen)** and a 120 Hz screen. Other emulators do not read the
  mod's `refresh` file, so do not use the mod there.

## Install
1. **Turn off any 60 fps cheat you had for this game** (long press on the game, Cheats).
2. Copy the folder `00040000001BD200`, next to this page, into the emulator's mods folder: `load/mods/` inside the folder you
   chose for the emulator (often called `Azahar`). You should end up with `load/mods/00040000001BD200/exefs/code.ips` and
   `load/mods/00040000001BD200/refresh`.
3. Start the game and go in from its own save, not from an old save state. No cheat needed.

## Check that it works
Turn a piece of evidence in 3D, or open the court record: movement is much smoother, and the text appears at the usual pace.

## Uninstall
Delete the folder `00040000001BD200` from `load/mods/`.

## Not checked yet
Anything on a console, the sound, 16:9, and each scene beyond its first seconds. What was measured is in [`GAME.md`](../GAME.md).
