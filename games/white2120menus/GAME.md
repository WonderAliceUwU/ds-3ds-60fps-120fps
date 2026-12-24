# Pokemon White 2: menus, dialogs and title at 120 fps (WideMelon 120)

Optional add-on to `games/white2120/` (game ID `IRDO 012AF769`): delivered inside its cheat (`"joins"` in game.json), from the same build.
**Generated** by `.venv/bin/python games/black/notes/build_menu.py white2` from `games/black/caves/menu.s`, `jnt.s` and
`games/white2/caves/addr.s`. How it works, figures of both games, what stays and what is not verified:
`games/black120menus/GAME.md`.

## Current status
- 2026-12-24, second round: checked in OpenGL on the Mac, and in the naming screen, PC boxes, shops, town map and Pokedex entry; flicker of zooming
  layers fixed. **Not on the Retroid yet.**

## Differences from Black
- The library is Thumb: the layer setter is 0x02044D28, hooked at 0x02044D44 with a call (work pointer 0x0214194C).
- Title: function 0x0219D74C, models at 0x021A1650, the third model has the two animations. Its camera track (0x02015C78)
  moves **outside** that function, before the draw, so the half way camera is the mean of the last one and the new one
  (`T_SEP`); a change above 1.0 is a cut and is not mixed.
- Joints between two frames: `jnt.s`, shared with the battles folder.
