# DS and 3DS games at REAL 60 and 120 fps and in widescreen: no frame gen, no stretching

A casual hobby project: getting Claude (Claude Code, with a small suite of agents and tools in this
repo) to automate making 60 fps, 120 fps and widescreen patches for Nintendo DS and 3DS games. It disassembles the game,
finds what is tied to the frame rate or to the size of the screen, writes the patch and measures it in an emulator. The
results are cheat codes and mods that make games run at 60 or 120 fps at the original game speed, and 2D games show more of
the level in 16:9: Action Replay codes for DS games, and Gateway codes or Azahar mods for 3DS ones, played on a Retroid Pocket Duo.

<p align="center">
  <img src="docs/screenshots/widescreen-hero.png" width="860" alt="New Super Mario Bros., the same moment twice: on the left the original picture with black bars, on the right a wider one with more level at both sides">
  <br>
  <sub>New Super Mario Bros., the same moment. Left: the original. Right: widescreen. <a href="#widescreen-game-by-game">See every game in widescreen</a></sub>
</p>

## Which emulator

| You want | Use |
|---|---|
| DS games at 60 fps | any melonDS |
| **DS games at 120 fps or in widescreen** | **[WideMelon 120](https://github.com/WonderAliceUwU/widemelon-120fps)**, for Android: my fork of [WideMelon](https://github.com/pruefsumme/widemelon-android), and the emulator these codes are made and measured for, or any ds emulator with support for 120hz and off limits 2d drawing support for widescreen cheats |
| 3DS games at 60 fps | any Azahar or 3ds emulator that supports 60hz |
| 3DS games in 16:9 | my [Azahar RF 120](https://github.com/WonderAliceUwU/azahar-rf-framegen), for Android with an Adreno GPU |

**60 or 120?** The 60 fps codes work in any melonDS. A DS screen refreshes 60 times a second, so the 120 fps ones
need WideMelon 120, whose emulated screen can refresh at 120 Hz, and a 120 Hz display.

**Widescreen** shows more of the game at the sides, with nothing stretched: see the next section.

## Widescreen, game by game

**What it is.** These consoles have narrow screens, 4:3 on a DS and 5:3 or 4:3 on a 3DS. On a 16:9 display you get black bars, or a stretched
picture. Here the game itself draws more scenery at the left and the right, so the bars go away and everything keeps its shape and size.

**What does not change.** The rules, the speed and the difficulty. Enemies start to act at the same moment as in the original, even if you
now see further.

In all the pictures, the same moment twice: **the original at the left, widescreen at the right**.

### Sonic Rush (DS)

<p align="center">
  <img src="docs/screenshots/sonic-rush-widescreen.png" width="860" alt="Three acts of Sonic Rush, original and widescreen">
</p>

You see what is coming sooner, which helps at Sonic's speed: 43 more pixels of level at each side, 342 x 192 instead of 256 x 192.

- **In widescreen:** the acts. The counters move to the edge of the picture.
- **Still in 4:3:** bosses, special stages, menus and the map.
- **How to turn it on:** the "Widescreen acts" folder in WideMelon 120, with the 120 fps one or alone to play at 60.
- **Get it:** [code and steps](cheats/Sonic%20Rush%20%28USA%29%20for%20WideMelon%20120%2C%20widescreen.md) · [.xml](cheats/Sonic%20Rush%20%28USA%29%20for%20WideMelon%20120%2C%20widescreen.xml)

### New Super Mario Bros. (DS)

<p align="center">
  <img src="docs/screenshots/nsmb-widescreen.png" width="860" alt="A cave, an underwater level and a level in the sky of New Super Mario Bros., original and widescreen">
</p>

43 more pixels of level at each side too. The level is flat and Mario is a 3D figure on top of it, and both fit together in the new parts.

- **In widescreen:** 118 of the game's 177 places, of every kind: overground, caves, water, castles and sky. Coins and time move to the edges, and fades
  cover the whole picture.
- **Still in 4:3:** narrow rooms, levels that go round, the title, the map and the minigames.
- **How to turn it on:** the "Widescreen levels" folder in WideMelon 120, with the 120 fps one or alone to play at 60. Looked at on a computer only, so far.
- **Get it:** [code and steps](cheats/New%20Super%20Mario%20Bros.%20%28USA%29%20for%20WideMelon%20120%2C%20widescreen.md) · [.xml](cheats/New%20Super%20Mario%20Bros.%20%28USA%29%20for%20WideMelon%20120%2C%20widescreen.xml)

### Inazuma Eleven 1 (3DS)

<p align="center">
  <img src="docs/screenshots/inazuma-1-widescreen.png" width="760" alt="A match of Inazuma Eleven 1: the original with the pitch on the small lower screen, and widescreen with the pitch above in 16:9 and the scoreboard below">
</p>

The original plays on the small lower screen. Here **the two screens swap places**: the pitch goes to the big upper one, in 16:9 and with more field at
both sides, and the scoreboard goes below.

- **In widescreen:** the world, story scenes, matches, duels and special moves.
- **Touch:** still works on the pitch, now on the upper screen, to move your players and to pass.
- **Get it:** [the mod and its steps](games3ds/ie123/release/README.md#get-the-mod). It needs Azahar RF 120, which has no ready-made installer yet.

### Inazuma Eleven 2 (3DS)

<p align="center">
  <img src="docs/screenshots/inazuma-2-widescreen.png" width="760" alt="A walk in Inazuma Eleven 2: the original with the map above and the game below, and widescreen with the game above in 16:9 and the map below">
</p>

The same idea, seen here while walking: the world above in 16:9, and the map below.

- **In widescreen:** the world, story scenes, matches, duels and special moves. **Played from start to end on a Retroid Pocket Duo.**
- **Get it:** [the mod and its steps](games3ds/ie123/release/README.md#get-the-mod). It needs Azahar RF 120, which has no ready-made installer yet.

### Inazuma Eleven 3 (3DS)

In progress: the world and the matches are already in 16:9, checked on a computer only. No pictures, to spoil nothing.
[What it covers](games3ds/ie123/release/README.md#inazuma-eleven-3)

### 3D games

They need no code. On DS, WideMelon widens 3D games by itself: turn its widescreen setting on. The table below says which ones were checked.
On 3DS, Azahar RF 120 does it in the games it recognises, such as Monster Hunter 3 Ultimate.

## Cheats

Pick your game in the table and open its "code" or "mod" link: each one explains, step by step,
how to install it.
- **DS games (melonDS):** a cheat. Import the `.xml` in melonDS (Cheats > Import) or copy the code
  parts, then enable **every part** (in WideMelon 120, one switch turns on the whole folder).
- **60 and 120 fps codes of the same game: only one at a time.** Turn one folder off before turning on the other.
- **Widescreen codes** are a folder of their own. Their `.xml` also brings the 120 fps codes, in the right order: import only
  that one, and turn on both folders, or just the widescreen one to play at 60.
- **3DS games (Azahar):** a mod. You copy one folder into Azahar's mods folder
  (`Azahar/load/mods/` on Android; on PC right-click the game > Open Mods Location). Some games need
  a short preparation on a PC first: their page says so.

How releases are packaged and how install pages are written: [`docs/RELEASE.md`](docs/RELEASE.md).

<!-- cheats-table:start (generated by tools/codes.py export) -->
### DS

| Game | 60 fps (any melonDS) | 120 fps (WideMelon 120) | Widescreen (WideMelon 120) | Game ID |
|---|---|---|---|---|
| Ace Attorney Investigations - Miles Edgeworth for WideMelon 120 (USA) | the original already runs at 60 | **85%**<br>[code](cheats/Ace%20Attorney%20Investigations%20-%20Miles%20Edgeworth%20for%20WideMelon%20120%20%28USA%29.md) · [.xml](cheats/Ace%20Attorney%20Investigations%20-%20Miles%20Edgeworth%20for%20WideMelon%20120%20%28USA%29.xml) | — | `C32E 04086E38` |
| Bakugan Battle Brawlers (USA) | the original already runs at 60 | **80%**<br>[code](cheats/Bakugan%20Battle%20Brawlers%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Bakugan%20Battle%20Brawlers%20%28USA%29%20for%20WideMelon%20120.xml) | — | `B6RE 189761DF` |
| Ben 10 Protector of Earth (USA) | the original already runs at 60 | **80%**<br>[code](cheats/Ben%2010%20Protector%20of%20Earth%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Ben%2010%20Protector%20of%20Earth%20%28USA%29%20for%20WideMelon%20120.xml) | — | `AWOE F20C5776` |
| Code Lyoko (USA) | the original already runs at 60 | **85%**<br>[code](cheats/Code%20Lyoko%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Code%20Lyoko%20%28USA%29%20for%20WideMelon%20120.xml) | — | `AL5E 3391BDF5` |
| Mario Kart DS (USA) | the original already runs at 60 | **95%**<br>[code](cheats/Mario%20Kart%20DS%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Mario%20Kart%20DS%20%28USA%29%20for%20WideMelon%20120.xml) | 3D, by the emulator | `AMCE 59604513` |
| New Super Mario Bros. (USA) | the original already runs at 60 | **90%**<br>[code](cheats/New%20Super%20Mario%20Bros.%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/New%20Super%20Mario%20Bros.%20%28USA%29%20for%20WideMelon%20120.xml) | **80%**<br>[code](cheats/New%20Super%20Mario%20Bros.%20%28USA%29%20for%20WideMelon%20120%2C%20widescreen.md) · [.xml](cheats/New%20Super%20Mario%20Bros.%20%28USA%29%20for%20WideMelon%20120%2C%20widescreen.xml) | `A2DE 77DAD131` |
| Pokemon - White Version 2 (USA, Europe) | **75%**<br>[code](cheats/Pokemon%20-%20White%20Version%202%20%28USA%2C%20Europe%29.md) · [.xml](cheats/Pokemon%20-%20White%20Version%202%20%28USA%2C%20Europe%29.xml) | **75%**<br>[code](cheats/Pokemon%20White%20Version%202%20%28USA%2C%20Europe%29%20for%20WideMelon%20120.md) · [.xml](cheats/Pokemon%20White%20Version%202%20%28USA%2C%20Europe%29%20for%20WideMelon%20120.xml) | 3D, by the emulator | `IRDO 012AF769` |
| Pokemon Black (USA, Europe) | **85%**<br>[code](cheats/Pokemon%20Black%20%28USA%2C%20Europe%29.md) · [.xml](cheats/Pokemon%20Black%20%28USA%2C%20Europe%29.xml) | **85%**<br>[code](cheats/Pokemon%20Black%20%28USA%2C%20Europe%29%20for%20WideMelon%20120.md) · [.xml](cheats/Pokemon%20Black%20%28USA%2C%20Europe%29%20for%20WideMelon%20120.xml) | 3D, by the emulator | `IRBO 106820A5` |
| Pokemon Mystery Dungeon - Explorers of Sky for WideMelon 120 (USA) | — | **85%**<br>[code](cheats/Pokemon%20Mystery%20Dungeon%20-%20Explorers%20of%20Sky%20for%20WideMelon%20120%20%28USA%29.md) · [.xml](cheats/Pokemon%20Mystery%20Dungeon%20-%20Explorers%20of%20Sky%20for%20WideMelon%20120%20%28USA%29.xml) | **80%**<br>[code](cheats/Pokemon%20Mystery%20Dungeon%20-%20Explorers%20of%20Sky%20for%20WideMelon%20120%2C%20widescreen%20%28USA%29.md) · [.xml](cheats/Pokemon%20Mystery%20Dungeon%20-%20Explorers%20of%20Sky%20for%20WideMelon%20120%2C%20widescreen%20%28USA%29.xml) | `C2SE 51B02F4C` |
| Pokemon Platinum (USA) | **85%**<br>[code](cheats/Pokemon%20Platinum%20%28USA%29.md) · [.xml](cheats/Pokemon%20Platinum%20%28USA%29.xml) | **93%**<br>[code](cheats/Pokemon%20Platinum%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Pokemon%20Platinum%20%28USA%29%20for%20WideMelon%20120.xml) | 3D, by the emulator | `CPUE D074D1B3` |
| Pokemon Ranger (USA) | the original already runs at 60 | **88%**<br>[code](cheats/Pokemon%20Ranger%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Pokemon%20Ranger%20%28USA%29%20for%20WideMelon%20120.xml) | — | `ARGE 05EE47DF` |
| Pokemon SoulSilver (USA) | **65%**<br>[code](cheats/Pokemon%20SoulSilver%20%28USA%29.md) · [.xml](cheats/Pokemon%20SoulSilver%20%28USA%29.xml) | **90%**<br>[code](cheats/Pokemon%20SoulSilver%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Pokemon%20SoulSilver%20%28USA%29%20for%20WideMelon%20120.xml) | — | `IPGE 2D5118CA` |
| Sonic Chronicles - The Dark Brotherhood (USA) | — | **85%**<br>[code](cheats/Sonic%20Chronicles%20-%20The%20Dark%20Brotherhood%20%28USA%29.md) · [.xml](cheats/Sonic%20Chronicles%20-%20The%20Dark%20Brotherhood%20%28USA%29.xml) | — | `YWSE ACB0DF12` |
| Sonic Rush (USA) | the original already runs at 60 | **90%**<br>[code](cheats/Sonic%20Rush%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Sonic%20Rush%20%28USA%29%20for%20WideMelon%20120.xml) | **85%**<br>[code](cheats/Sonic%20Rush%20%28USA%29%20for%20WideMelon%20120%2C%20widescreen.md) · [.xml](cheats/Sonic%20Rush%20%28USA%29%20for%20WideMelon%20120%2C%20widescreen.xml) | `ASCE 5DAD0049` |
| Sonic Rush Adventure (USA) | the original already runs at 60 | **70%**<br>[code](cheats/Sonic%20Rush%20Adventure%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Sonic%20Rush%20Adventure%20%28USA%29%20for%20WideMelon%20120.xml) | — | `A3YE 84287F32` |
| Spider-Man - Shattered Dimensions (USA) | — | **95%**<br>[code](cheats/Spider-Man%20-%20Shattered%20Dimensions%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Spider-Man%20-%20Shattered%20Dimensions%20%28USA%29%20for%20WideMelon%20120.xml) | — | `B3PE BA2AAFFD` |
| Spider-Man - Web of Shadows (USA) | **95%**<br>[code](cheats/Spider-Man%20-%20Web%20of%20Shadows%20%28USA%29.md) · [.xml](cheats/Spider-Man%20-%20Web%20of%20Shadows%20%28USA%29.xml) | **94%**<br>[code](cheats/Spider-Man%20-%20Web%20of%20Shadows%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Spider-Man%20-%20Web%20of%20Shadows%20%28USA%29%20for%20WideMelon%20120.xml) | 3D, by the emulator | `CS5E 87DEB62E` |
| Spider-Man 2 (USA) | the original already runs at 60 | **95%**<br>[code](cheats/Spider-Man%202%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Spider-Man%202%20%28USA%29%20for%20WideMelon%20120.xml) | 3D, by the emulator | `AS2E C15D283F` |
| Spider-Man 3 (USA) | **85%**<br>[code](cheats/Spider-Man%203%20%28USA%29.md) · [.xml](cheats/Spider-Man%203%20%28USA%29.xml) | **80%**<br>[code](cheats/Spider-Man%203%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Spider-Man%203%20%28USA%29%20for%20WideMelon%20120.xml) | 3D, by the emulator | `AQ3E C38FB991` |
| Spider-Man Friend or Foe (Europe) | **75%**<br>[code](cheats/Spider-Man%20Friend%20or%20Foe%20%28Europe%29.md) · [.xml](cheats/Spider-Man%20Friend%20or%20Foe%20%28Europe%29.xml) | **70%**<br>[code](cheats/Spider-Man%20Friend%20or%20Foe%20%28Europe%29%20for%20WideMelon%20120.md) · [.xml](cheats/Spider-Man%20Friend%20or%20Foe%20%28Europe%29%20for%20WideMelon%20120.xml) | 3D, by the emulator | `YSFP 5C5398FC` |
| Spider-Man: Battle for New York (Europe) | the original already runs at 60 | **90%**<br>[code](cheats/Spider-Man-%20Battle%20for%20New%20York%20%28Europe%29%20for%20WideMelon%20120.md) · [.xml](cheats/Spider-Man-%20Battle%20for%20New%20York%20%28Europe%29%20for%20WideMelon%20120.xml) | — | `AC9P DE182785` |
| SpongeBob SquarePants - The Yellow Avenger (Europe) | **88%**<br>[code](cheats/SpongeBob%20SquarePants%20-%20The%20Yellow%20Avenger%20%28Europe%29.md) · [.xml](cheats/SpongeBob%20SquarePants%20-%20The%20Yellow%20Avenger%20%28Europe%29.xml) | **93%**<br>[code](cheats/SpongeBob%20SquarePants%20-%20The%20Yellow%20Avenger%20%28Europe%29%20for%20WideMelon%20120.md) · [.xml](cheats/SpongeBob%20SquarePants%20-%20The%20Yellow%20Avenger%20%28Europe%29%20for%20WideMelon%20120.xml) | — | `AS9X 92455D59` |
| Ultimate Spider-Man (USA) | the original already runs at 60 | **95%**<br>[code](cheats/Ultimate%20Spider-Man%20%28USA%29%20for%20WideMelon%20120.md) · [.xml](cheats/Ultimate%20Spider-Man%20%28USA%29%20for%20WideMelon%20120.xml) | 3D, by the emulator | `AUSE 09CD33CA` |

### 3DS

| Game | Status | 60 fps (Azahar) | 120 fps (Azahar RF 120) | Widescreen 16:9 (Azahar RF 120) | Game ID |
|---|---|---|---|---|---|
| Apollo Justice: Ace Attorney (USA) | Work in progress<br>120 pictures a second from the game's own 60 steps; trials, investigation, minigames and menus measured on a computer; not tried on a console yet. Movies stay at their own rate | — | **80%**<br>[Azahar mod](games3ds/aa4/release/README.md) | — | `00040000001BD200` |
| Inazuma Eleven 1 (Inazuma Eleven 1-2-3) | Done<br>Field, story scenes, matches, duels, special moves, menus and title screen. In the 60 fps build the dialogs before a match stay at 30, as in the original | **100%**<br>[Azahar mod](games3ds/ie123/release/README.md) | **100%**<br>[Azahar mod](games3ds/ie123/release/README.md#get-the-mod) | **90%**<br>[Azahar mod](games3ds/ie123/release/README.md#get-the-mod) · [what it covers](games3ds/ie123/release/README.md#inazuma-eleven-1) | `00040000000BB800` |
| Inazuma Eleven 2 (Inazuma Eleven 1-2-3) | Done<br>Played from start to end on a Retroid Pocket Duo with the 120 fps and 16:9 build. Field, story scenes, matches, duels, special moves, menus and title screen. In the 60 fps build the dialogs before a match stay at 30, as in the original | **100%**<br>[Azahar mod](games3ds/ie123/release/README.md) | **100%**<br>[Azahar mod](games3ds/ie123/release/README.md#get-the-mod) | **95%**<br>[Azahar mod](games3ds/ie123/release/README.md#get-the-mod) · [what it covers](games3ds/ie123/release/README.md#inazuma-eleven-2) | `00040000000BB800` |
| Inazuma Eleven 3 (Inazuma Eleven 1-2-3) | Work in progress<br>Field, scenes, dialogs and pause menu at 60 and 120; matches, duels and special moves at 120 only (30 in the 60 fps build). Measured on a computer only; not in the 60 fps mod yet | **55%**<br>[not in the 60 fps mod yet](games3ds/ie123/release/README.md) | **80%**<br>[Azahar mod](games3ds/ie123/release/README.md#get-the-mod) | **75%**<br>[Azahar mod](games3ds/ie123/release/README.md#get-the-mod) · [what it covers](games3ds/ie123/release/README.md#inazuma-eleven-3) | `00040000000BB800` |
| Phoenix Wright: Ace Attorney - Dual Destinies (USA) | Work in progress<br>Trials, investigation, menus, saving and losing measured on a computer; not tried on a console yet. Movies stay at 24 | the original already runs at 60 | **85%**<br>[Azahar mod](games3ds/aa5/release/README.md) | — | `00040000000F1400` |
| Phoenix Wright: Ace Attorney - Spirit of Justice (USA) | Work in progress<br>Every scene opened, trials, investigation, minigames and menus measured on a computer; not tried on a console yet. Movies and credits stay at their own rate | — | **88%**<br>[Azahar mod](games3ds/aa6/release/README.md) | — | `000400000018F400` |
| Phoenix Wright: Ace Attorney Trilogy (USA) | Work in progress<br>120 pictures a second from the games' own 60 steps, in the three games; measured on a computer; not tried on a console yet | — | **90%**<br>[Azahar mod](games3ds/aat/release/README.md) | — | `0004000000138F00` |
| Pokemon Omega Ruby (v1.4) | Work in progress<br>Test build. Thanks to Schlemmes: ideas from their [Omega Ruby 1.4 True 60 FPS Patch](https://www.reddit.com/r/PokemonROMhacks/comments/1y5x2ym/omega_ruby_14_true_60_fps_patch_release_1/) | **70%**<br>[Azahar mod](games3ds/oras/release14/README.md) | — | — | `000400000011C400` |
| Pokemon Ultra Moon (v1.0) | Work in progress | **88%**<br>[Azahar mod](games3ds/ultramoon/release/README.md) | — | — | `00040000001B5100` |
| Pokemon Y (v1.0) | Work in progress<br>Test build | **45%**<br>[Azahar mod](games3ds/poky/release/README.md) | — | — | `0004000000055E00` |
| Super Mario 3D Land (EUR) | Work in progress<br>Real 60 at the original speed; World 1-1 checked, rest of the game not yet | **35%**<br>[Azahar mod](games3ds/sm3dl/release/README.md) | — | — | `0004000000053F00` |
<!-- cheats-table:end -->

Unless a game says otherwise, everything here is work in progress: it works, but may still have bugs. The percentage is a rough estimate of how much
of the game already plays right at that rate; some parts may keep the original one. The 120 fps codes cover menus, texts and the
title as well as the game itself, and each game is one single cheat to turn on.
In Web of Shadows and Spider-Man 3 the game itself takes 120 steps a second while you play; in most of the others its own steps stay as they
were and real pictures, drawn by the game, are added between them. In Black and White 2, battles and menus are now part of it: delete
the old add-on folders if you had them.

Most 120 fps codes have only been measured on a computer so far. On a Retroid Pocket Duo, Web of Shadows and
SoulSilver have been measured, and Spider-Man 3, Mario Kart DS, New Super Mario Bros., Bakugan and Sonic Rush, also in widescreen, have been played, some of
them in an earlier version. Each game's page says what was checked and its known issues.

Inazuma Eleven 1 and 2 are finished at 60 and 120 fps, and the third game is being worked on (3DS, 120 fps in our
[Azahar fork](https://github.com/WonderAliceUwU/azahar-rf-framegen)): field, matches, duels and menus, and an optional 16:9 picture of the
field and the matches on the upper screen. [Get the mod](games3ds/ie123/release/README.md#get-the-mod).

## Credits

- **Schlemmes**, for the [Omega Ruby 1.4 True 60 FPS Patch](https://www.reddit.com/r/PokemonROMhacks/comments/1y5x2ym/omega_ruby_14_true_60_fps_patch_release_1/).
  The Omega Ruby v1.4 patch here builds on ideas from it (cutscenes, intro, event scenes). It was
  written from scratch and includes none of their files.

## How it is made

This repository is also the workshop Claude works in: [`CLAUDE.md`](CLAUDE.md) and
[`.claude/agents/`](.claude/agents/) describe the workflow, the method is in [`docs/METHOD.md`](docs/METHOD.md) (60 fps) and [`docs/METHOD-120.md`](docs/METHOD-120.md) (120 fps) and a worked
example in [`games/wos/`](games/wos/). To do the same with your own Claude, start at
[section 7 of the 120 fps method](docs/METHOD-120.md#7-prompt-to-start-a-session): a prompt to paste, with the list that decides when a game is finished. The per-game files in `cheats/` are the ones
to use.
