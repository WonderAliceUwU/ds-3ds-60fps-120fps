# Pokemon White 2: battles at 120 fps (WideMelon 120)

Optional add-on to `games/white2120/` (game ID `IRDO 012AF769`): delivered inside its cheat (`"joins"` in game.json). **Generated** by
`.venv/bin/python games/black/notes/build_battle.py white2` from `games/black/caves/battle.s` and
`games/white2/caves/addr.s`. How it works, memory, traps, what stays at 60 and the figures: `games/black120battle/GAME.md`.

## Current status
- 2026-12-24: rebuilt for the menus folder (`games/white2120menus/`): the overworld, battles and menus folders must come from the
  same build. With that folder the 2D of the touch screen goes half way too.
- 2026-12-22: first version (708 codes, 24 parts). Measured on the Mac only. **Not on the Retroid yet.**
- Only difference from Black: `jnt.s`, which blends the background's joint animation between two frames (Black already
  has it, from the overworld's `anim.s`).

## Tried, at 120 and against the same run at 60 (ARM9 x4)
- Wild battle from the field: 10 moves (earthquake, water, fire, ghost...), switching, each of the six Pokemon
  sent out, a Poke Ball that fails, knocking out, shared experience, running away, field again, soft reset in the battle.
- Trainer battles from the field: double and triple to the end (level up, prize, field again); rotation until the
  trainer is defeated.
- With presses at fixed times the rotation battle takes another course after its second turn. So does the run at 60 if
  the presses come 1/60 s later (and sooner): it is the random numbers' own dependence on time.

## Reaching trainers with a test save
The people of a zone are saved, so a save moved to a zone does not show its trainers. Write the number of a
**neighbour zone of the same matrix** with the wanted position: the first step loads the right zone and its people. Use a
save where those trainers are not defeated. Zone 337 has the three kinds: triple (116, 0, 258), rotation (113, 0, 269),
double (138, 1, 241), stored as zone 348, then a step left and right.

## Not verified
- The Retroid. Wireless, online and Battle Subway battles, tournament. Sound was not compared sample by sample.
