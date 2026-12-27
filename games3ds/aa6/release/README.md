# Phoenix Wright: Ace Attorney - Spirit of Justice at 120 fps (test build)

The whole game at 120 fps at its normal speed: trials, investigation, minigames and menus. The original runs at 30. The movies and
the credits keep their own rate. **Measured on a computer, not tried on a console yet.**

## What you need
- Your own copy of the **USA** version, `000400000018F400`.
- **[Azahar RF 120](https://github.com/WonderAliceUwU/azahar-rf-framegen)** and a 120 Hz screen. Other emulators do not read the
  mod's `refresh` file, so do not use the mod there.

## Install
1. **Turn off any 60 fps cheat you had for this game** (long press on the game, Cheats, untick `[60 FPS]` and `[30 FPS (original)]`).
   Those cheats write the same number as the mod all the time: with one of them on, the game does not reach 120.
2. Copy the folder `000400000018F400`, next to this page, into the emulator's mods folder: `load/mods/` inside the folder you
   chose for the emulator (often called `Azahar`). You should end up with `load/mods/000400000018F400/exefs/code.ips` and
   `load/mods/000400000018F400/refresh`.
3. Start the game and go in from its own save, not from an old save state. No cheat needed.

## Check that it works
Move the cursor or open a menu: movement is much smoother and the text appears at the usual pace.

## Uninstall
Delete the folder `000400000018F400` from `load/mods/`.

## Not checked yet
Anything on a console, the sound, 16:9, the locks of a witness's secrets, and each scene beyond its first seconds. What was measured is in [`GAME.md`](../GAME.md).
