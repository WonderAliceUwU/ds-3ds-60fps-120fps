# Inazuma Eleven 1-2-3 at 60 and 120 fps and in widescreen

Inazuma Eleven 1 and 2 are finished at 60 and 120 fps, at their normal speed. The third game is a work in progress. There is also a
real 16:9 picture for the three of them.

| | 60 fps | 120 fps | Widescreen 16:9 |
|---|---|---|---|
| [Inazuma Eleven 1](#inazuma-eleven-1) | 100% | 100% | 90% |
| [Inazuma Eleven 2](#inazuma-eleven-2) | 100% | 100% | 95% |
| [Inazuma Eleven 3](#inazuma-eleven-3) | 55% | 80% | 75% |

## Get the mod

**[Mod maker](inazuma-mod-maker.html)**: open that link, press the download button ("Download raw file") and open the file in your browser.
It makes the mod from your own game file, in a few seconds and with nothing to install. Your game file never leaves your device.

Why it is not a ready-made download: the mod changes some of the game's own files, and those cannot be shared. The mod maker only carries our
changes.

| Mod | Games | Emulator |
|---|---|---|
| **60 fps** | 1 and 2 | any [Azahar](https://azahar-emu.org/), on Android or PC |
| **120 fps and widescreen** | 1, 2 and 3 | **Azahar RF 120** on Android, `wide-field` branch, with a 120 Hz screen |

**Azahar RF 120 has no ready-made installer yet**: it has to be built from
[its code](https://github.com/WonderAliceUwU/azahar-rf-framegen/tree/wide-field). Until there is one, most people will want the 60 fps mod.

## What you need
- Your own copy of **Inazuma Eleven 1-2-3** (3DS, title ID `00040000000BB800`): the decrypted game file you open in the emulator (`.3ds` or `.cci`).
- An up to date browser: Chrome, Edge, Firefox or Safari. A PC is the most comfortable, as the game file is about 2 GB.

## Install
1. In the mod maker, choose the mod and your game file, and press **Make the mod**. You get a zip.
2. Unzip it. Inside there is a folder called `00040000000BB800`.
3. Copy that folder into `load/mods/`, inside the emulator's own folder (on PC: right-click the game > **Open Mods Location** takes you to the folder
   `00040000000BB800` itself, so copy in what is inside).
4. **Only for 120 fps and widescreen:** in the emulator, open the game's **Mods**, and under **External mods** turn on **one** of the three:
   - *120 fps*
   - *120 fps + world in 16:9*
   - *120 fps + world and matches in 16:9*
5. Start the game and go in from its own save, **not from an old save state**: a state keeps the code of the mod it was made with.

Do not keep the 60 fps mod and a 120 fps one at the same time: delete the 60 fps files (`exefs` and `romfs` inside `00040000000BB800`) first,
unless they belong to another mod, such as a translation.

## Check that it works
Walk around in Inazuma Eleven 1 or 2: the characters and the camera move smoothly instead of the
usual choppy 30 fps, and the game keeps its normal speed.

## Uninstall
- **60 fps:** delete `exefs/code.ips` and `romfs/cro/` from `load/mods/00040000000BB800/`.
- **120 fps and widescreen:** turn the switch off, or delete the folder `external/` in the same place.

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

**120 fps: 100%**
- The same places, with real pictures drawn by the game.

**Widescreen 16:9: 90%**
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

**120 fps: 100%**
- Played from start to end on a Retroid Pocket Duo.

**Widescreen 16:9: 95%**
- Played from start to end on a Retroid Pocket Duo, with the world and the matches in 16:9.
- The half-time sign does not reach the edges: it is a closed box in the original too.
- Not checked: penalties.

### Inazuma Eleven 3

Measured on a computer only. The 120 fps mod has it; the 60 fps mod of this page does not, so with that one this game runs at its original 30.

**60 fps: 55%**
- World, scenes, dialogs and pause menu. Matches, duels and special moves stay at 30.

**120 fps: 80%**
- World, scenes, dialogs, pause menu, matches, duels and special moves.

**Widescreen 16:9: 75%**
- World, scenes, dialogs, menus and matches, with fouls, half time and a penalty against you.
- Not checked: a penalty for you, a penalty shoot-out and the end of an eleven-a-side match.

## Known issues of the 60 fps mod
- A clash between two special moves may look faster than the original (not investigated yet).
- Dialog boxes open about 0.1 s faster than the original.
- Goal replays are shorter (1.5 s instead of 3 s).
- Loading screens between maps are a little shorter, so a scene can start a fraction of a second earlier.

## Files (for the curious)
- `inazuma-mod-maker.html`: the page above. All its code is inside, and it works without internet.
- `patches120/<mod>/`: the three 120 fps mods: our code (`exefs/code.ips`), settings, and patches (`.bps`) for the game's modules.
- `00040000000BB800/exefs/code.ips` and `patches/cro/*.bps`: the same for the 60 fps mod.
- `make_mod.py`: makes the 60 fps mod without a browser: `python make_mod.py "your game file.3ds"` (Python 3).

The page is made by [`notes/make_page.py`](../notes/make_page.py), and [`notes/test_page.mjs`](../notes/test_page.mjs) runs its code with a real game file. The
result is the same, byte by byte, as the mod in use on the Retroid, but for the names shown in the list of mods.
