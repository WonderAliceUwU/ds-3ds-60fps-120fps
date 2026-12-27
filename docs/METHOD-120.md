# Method: a DS game at a real 120 fps, and when it is finished

Read `docs/METHOD.md` first for codes, caves and the 60 fps case. This page is about 120 pictures a second in
[WideMelon 120](https://github.com/WonderAliceUwU/widemelon-120fps) and, above all, about **how to know that a game is done**. Section 5
applies to 60 fps patches as well. Worked example: `games/nsmb120/`. Lessons and scripts of every game: `bench/`.

## 1. The three mistakes that make a bad patch look finished
1. **"The counter says 120."** Codes that only ask for 120 Hz also give 120 new pictures a second, with the game at double
   speed. New pictures a second (`bench120.py rate`) is the first check, never the last.
2. **"It boots and the title is fine."** The title proves that the codes do not crash at start. Faults live in the second area, in
   the boss with two 3D screens, in the menu opened during a fade, in the save made with another weapon.
3. **"I looked at some pictures."** One wrong picture in 120 is seen by the player as a flicker, and never in a screenshot taken by
   hand. Compare all pictures, by program, and then look at the ones it reports.

A place nobody visited is **not checked**. It is never "should work", and the report says so.

## 2. Design: what runs at 120
"120" can mean two things, and the report must say which one each part has:

| | A. The game itself takes 120 steps a second | B. The logic keeps its steps, and pictures are added between them |
|---|---|---|
| Examples | play in Web of Shadows and Spider-Man 3, all of SpongeBob | Pokemon, New Super Mario Bros., menus of nearly all |
| What the player gets | moves, physics and buttons answer at 120 | the same smooth picture; buttons are read once per original step |
| How | speeds / n, accelerations / n^2, durations x n, counters advance in one of n | a mix of the last two steps is drawn |
| Risk | one missed value changes speed or difficulty | things that must not be mixed; about a step of delay for the picture |
| Proof | step k of the original against step n*k, value by value | memory equal step by step |

**The goal is A for play, above all in games that run at 20 or 30**, where the buttons are felt most. Order of work:
1. Look for what makes A cheap: a time step the engine already multiplies by (Spider-Man 3 scales its own physics), a 60 fps patch in `games/`
   that already divides (its factor F goes from 2 to 4), one limiter, one table of speeds.
2. If it is there, do A in play. Menus, texts, maps and fades use B: there is nothing to gain in their logic.
3. If the logic counts steps everywhere, mixes them with real time (Friend or Foe; SpongeBob looked so, and the exceptions were a dozen: list them before giving up) or takes whole VBlanks only (Code Lyoko), do B and
   write in GAME.md **why A was not possible**, with what was tried. "It was easier" is not a reason. A middle way is fine: Friend or
   Foe's decisions stay at 20 a second, while its physics, animation and camera advance in every picture.
4. A game that already takes 60 steps a second: B is the normal answer, with the buttons read as late as possible; A only if it is cheap.

In both, speed and difficulty are the original's. For A that has to be proved in each place: distance and time of walks and jumps, enemies'
speed and waits, damage, windows to react, timers. The `logic` and `same` checks compare equal steps, so for A they apply to menus and
scenes only; play needs its own table original / 120, as in `games/wos120/GAME.md` and `games/sm3120/GAME.md`.

| Original | At 120 Hz | With B, pictures added per step |
|---|---|---|
| 60 steps a second | a step every 2 refreshes | 1, half way |
| 30 | every 4 | 3: 1/4, 2/4, 3/4 |
| 20 | every 6 | 5 |

How to get a picture in between, from least to most work:
- **The game draws from objects with one function** (Code Lyoko, Ben 10): put half-way places in the objects, call the game's own draw,
  put the real ones back.
- **The game sends one 3D list and one sprite list** (SpongeBob at first, commit d7e77e0): keep what it sends, pair the pieces of two steps, send the mix.
- **All the 2D goes through one "build the sprites" function and a VBlank queue** (Ranger): hook both, and every menu is done at once.

Register `0x04FFFA80`: write 2 to ask for 120 Hz; it reads 2 only where it can be had. If it does not read 2, the game must be the original.

### Traps already paid for
- **Camera**: never average a view matrix word by word. Average the camera's place and turn, and build the matrix again: otherwise
  things near the camera shake 1-2 px, mostly in slow moves.
- **Round everything alike**: layers and sprites of the same step must round the same way, or the player shakes over the ground.
- **Streamed ground**: the scroll register often holds only `camera & 7` and the rest is in the map. Half a scroll without half a map
  puts the ground 8 px off at each tile.
- **What must not be averaged**: things born in this step, recycled objects, digits, cursors that jump, camera cuts, warps. Set a limit
  of distance, and require a big move to go on from the last one.
- **Drawing twice is not free of effects**: draw functions count, animate, or empty a list. Save and restore what they change, or
  text falls twice as fast. Comparing memory finds it.
- **Touch and buttons**: at 120 Hz the stylus is sampled twice as often and a press may count twice. One press, one action.
- **Text, blinking cursors, fades and waits** tied to the VBlank run at double speed: divide them. Two ways to find them all, also the ones
  nobody has seen: scan memory for words that move by exactly 1 in every step (Sonic Chronicles), and hook the common "advance the
  animation" function and add up what each caller gives it per second, original against codes (Inazuma: the mark on a map ran 4 times too fast,
  and reading the rate from pictures said 2).
- **Walls**: a half step can enter a wall and be put back for ever, and the player trembles. Walk INTO walls, and look for picture n+2 being
  nearer to n than n+1.
- **A faster processor changes the game too**: videos that read the card in the background can hang with a fast ARM9 (Sonic Chronicles, first
  tutorial). Start a new game from power-on at the speed the player uses, not only from states.
- **Two 3D screens** alternate by a parity: the added picture must keep it.
- **A slow step** can leave the clock one refresh off, and the game stays at 60 for ever. Count pictures second by second after loads.
- **Input delay**: read the buttons as late as possible in the refresh; the result must be under the original's.
- **ARM9 speed**: at 120 Hz each refresh has half the time. Works at automatic (x4); at x1 it must fall back cleanly.
- **Free memory**: "zero in every dump" is not free. Prove it with a write hook over long play, loads included.

## 3. Reach every place without playing the game
**Never play the game through.** No session plays levels one after another, follows the story, learns to beat a boss or writes a bot that
wins. A place is opened directly, measured for some seconds and left; nobody has to finish it. Tokens go to the patch, not to progress.

How much to check, so that it ends:
- **Every place, short**: load it by program, about 10 seconds of the same buttons on the original and on the codes, one script over the
  whole list, one table. Look only at the places the script reports.
- **One place of each kind, in depth** (one level of each engine or camera, one boss, one menu, one minigame): the whole list of section 5.
  Levels that run the same code do not need it again.
- **Three tries.** If a place does not open after three different ways of the list below, write it under "Not checked" with what was tried,
  and go on. That is a correct result, not a failure. If a story step is the only way in, it goes there too.

Do not stop where the player's save ends, and do not ask the player to play up to a place that a program can open. Ways in, in this order:
1. **The level loader.** Find the function that loads a level (it takes world/area/entry; `rom.py find`, Ghidra, or a hook on the
   card reads while a level loads) and call it with other numbers, or change its arguments. New Super Mario Bros: 96 first
   areas; Friend or Foe: 44 scenes.
2. **A door.** Rewrite where the next door leads (SpongeBob), or the "go to the next one" index of the progress table (Code Lyoko).
3. **The game's own debug menu, level select, or attract demo.** The demo is also a free logic test: same input, always.
4. **State by hand.** Health, lives, power-up, party, weapon, unlock flags, the boss's health at 1 to see its end.
5. **A bot**, to look for crashes, not to advance. Random buttons and touches with a fixed seed from several states: it opens menus, dies, pauses in bad moments. It found
   crashes that guided tours missed. Use at least three seeds: one seed proves little.
6. **The player's save**, for places only a story reaches. Ask for the exact place once, with everything you need from it.

Make the list of places first, from the game's own tables (levels, menus, minigames, bosses), so "all" is a number:

    .venv/bin/python tools/bench120.py <game> state boss1 "_*300" --from level1 --poke 02123456:0000000A --at 5

Save the state with the codes off, look at its picture, and keep it in `out/<game>/st/`. Do not describe story scenes to a player who has
not finished the game: name places by number.

## 4. The bench
It needs WideMelon 120's repository (branch `android-120hz`, with submodules) cloned as `../widemelon-120`, cmake, ninja and an Android NDK
(only for Vulkan's headers).

`tools/wm120/build.sh --gl` builds WideMelon 120's core once (about 10 seconds to a minute). `tools/wm.py` drives it from Python, with hooks on
code and memory; `tools/bench120.py` compares the original with the codes in any game:

| Command | Question | A good answer |
|---|---|---|
| `rate` | are there new pictures? | about twice (or 4 times) the original's while things move, at x4 and x2 |
| `same` | is every picture of the original still there? | all, pixel by pixel, in order |
| `shake` | do things that move together move together in between? | 0 groups that disagree |
| `logic` | is the game the same game? | 0 unequal steps, or only what `--self 2` shows in the original too |
| `random` | does it survive? | same steps, no longer stop, no more flashes, never stuck at 60 |
| `delay` | does it answer sooner? | less than the original |
| `gl` | is it right with the renderer the player uses? | same pictures, no errors |
| `look` | what does it look like? | open the image and look |

`all <states>` runs most of them, several at a time. Rules that make the numbers true:
- Original and codes from the **same state, same buttons, same ARM9 speed**. Give buttons by step, not by time.
- Before blaming the codes, compare the **original with itself** (`--self 2`). Before excusing them, do the same.
- **Test the test**: run it once with codes that are wrong on purpose. `04FFFA80 00000002` alone passes `rate` and must fail `same`.
- Each `skip` range in game.json needs its reason in GAME.md. A long skip list hides faults.
- When a report comes from the player, reproduce it **first**, and keep that case as a check.

## 5. Definition of done
Copy this list to the game's `GAME.md` and fill it in. "Done" needs every line checked, or moved to "Not checked" with a reason.

- [ ] List of places taken from the game's tables, each with a state: levels, bosses, menus, title, pause, dialogue, map, shop, minigames.
- [ ] `rate`, `same`, `shake`, `logic` in every place that opens by program, about 10 seconds each, from one script (section 3).
- [ ] `random` with 3 seeds in one place of each kind, one minute each. The lines below also need one place of each kind, not all.
- [ ] Both screens. Menus, title, texts, cursors and fades too, not only gameplay.
- [ ] Changes between places: loads, doors, death, game over, pause, menu opened and closed fast, during a fade.
- [ ] Speeds in real time equal the original's: text, blinking, timers, music, animations, waits.
- [ ] One press counts once, one touch counts once. `delay` not worse than the original.
- [ ] Difficulty: enemies' speed, damage, windows to react, random numbers. Equal memory proves it; otherwise measure each one.
- [ ] ARM9 automatic, x2 and x1. Display at 60 Hz: exactly the original.
- [ ] Codes on from power-on, and turned on in the middle of play. Reset. Save and load in the game; emulator states.
- [ ] `gl` in one place of each kind.
- [ ] One long run (10 minutes of random buttons, by script, once per game) without a stop, with memory use steady.
- [ ] `codes.py check` passes; delivered as one cheat.
- [ ] GAME.md has the four lists below.

The last answer of a session, and `GAME.md`, always have:
1. **Done**: what changes for the player, and which parts take 120 steps a second (A) and which only show 120 pictures (B).
2. **Coverage**: a table with place, checks, result. Numbers, not adjectives ("96 of 96 areas", not "all tested").
3. **What stays at the original rate, and why** (nothing between two animation frames, a hardware limit, not found yet).
4. **Not checked**: always there. "The device" is on it until the player has played it.

Then stop. When the list is complete, do not invent more rounds of checks: a fixed list, one final pass over the final files, and deliver.
If a file changes after the final pass, the pass is repeated on that file.

## 6. Working habits
- **Write the plan as places and checks**, not as "make it 120 and test it".
- Work in this order: measure the original, a first cave in one place, all places, menus, edges, delivery. Commit at each point that works.
- Keep findings in files as they come: status, addresses, lessons, how to run the checks. A session can be cut at any moment.
- One problem at a time: reproduce, find the cause with a hook, fix the cause, run the check that failed, run them all.
- A fix by trial that "seems to work" is not a fix. Write the cause in one sentence, or keep looking.
- Checks are scripts of about a minute, run in parallel. No waiting in front of a long one.
- Before starting a game, read `bench/<similar game>/NOTES.md`: most traps repeat.
- What helps every game goes to `tools/`; what helps one goes to `bench/<game>/` or `games/<g>/notes/`.

## 7. Prompt to start a session
What matters most is the end condition: a list of places, a comparison with the original in each, and a report that
has to say what was not visited.

Paste it, with the names changed. The limits and the end condition are what stop a session from ending at the title screen.

> Make `<game>` run at a real 120 fps in WideMelon 120, following `docs/METHOD-120.md`. Read `CLAUDE.md`, that file and
> `bench/<similar game>/NOTES.md` first.
> - Play itself runs at 120 steps a second where the engine allows it (section 2, way A), with the original's speed and difficulty, measured.
>   Where it does not, say why, and add pictures between steps. Menus, title, texts and both screens at 120 too.
> - Before writing codes, list every place of the game from its own tables and open each one directly: level loader, doors,
>   pokes. Do not stop at the title or the first level, and do not ask me to play up to a place you can open yourself.
> - Never play the game through: no advancing level by level, no following the story, no bot that wins. About 10 seconds in each place, in
>   depth in one of each kind. After three failed ways into a place, put it under "Not checked" and go on.
> - Run `tools/bench120.py` against the original in every place that opens, from one script, and look at the images of what it reports.
> - It is finished when the list in section 5 is complete. End with Done, Coverage, What stays at the original rate, Not checked.
> - Work in your own worktree and branch, commit at each good point, do not push or merge. No ROMs, saves or states in git.
> - No spoilers of the story.

If the session answers "it works at 120" without the coverage table, do not discuss it: ask for the table of section 5 and the list "Not checked".

## 8. 3DS games and widescreen
The same method and the same definition of done apply. What changes:
- **3DS at 120**: a mod for our Azahar fork with a `refresh` file next to `exefs/`; bench and emulator in `docs/3DS.md` ("120 Hz bench"), example
  `games3ds/ie123/GAME.md`, scripts in `bench/ie123/` and `bench/ie123-wide/`. First hide every other VBlank from the game, so that it is right at 60 and at 120;
  then let one scene after another really draw at 120.
- **Emulator states carry the code of the mod they were made with.** To judge a new build, start the game cold and load its own save. Tell the player too.
- **Try the exact action of the player** on the final files: a touch, a duel, a menu opened by hand. "It loads and is 120" missed a touch prompt that took no touches.
- **Widescreen, what to look at** in every kind of scene:
  - characters and objects that appear late at the sides: the game skips what is outside its old picture; widen that limit, for drawing only;
  - pieces of the interface that belong to a side (bag, menus) go to that side, and the touch goes with them; dialogs stay centred;
  - fades must cover everything, but pictures, titles and grounds keep their shape. "As wide as the screen" does not tell them apart: plain colour is
    a fade, a texture is a picture;
  - a 4:3 display must give exactly the pictures it gave before.
- **Emulator builds**: build the APK from scratch and check that the commit written inside is the one delivered.
