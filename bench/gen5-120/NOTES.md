# Pokemon Black and White 2 at 120 fps
Branch bw-120 (worktree ../ds-60fps-bw120), not merged or pushed. Details: games/black120/GAME.md, games/white2120/GAME.md.
- Technique worth reusing when the 60 fps patch INTERPOLATES (Black, White 2): nothing is divided. Keep the game's
  main loop at 60 turns/s and draw once more inside its VBlank wait (0x04FFFA80 = 2). Dialogue, fades, menus and
  events keep their speed with no patches. Falls back to the 60 fps behaviour if the register does not read 2.
- Soft reset drops the caves with the register still at 2: write 1 when L+R+START+SELECT is held.
- games/black120/notes/host_scenes.py: consecutive 120 Hz pictures from the host (several runs with shifted phases),
  compared pixel by pixel with the original's.
- Pending at merge: `codes.py export` / `codes.py xml` for both (they rewrite README, cheats/ and master.xml).
- An empty worktree/branch gen5-120 exists (ds-60fps-worktrees/gen5-120); not used by this work.

## Second round (2026-12-22)
- No fault found, codes unchanged. White 2 and Black measured in ~20 more scenes; tables in both GAME.md files.
- games/white2120/notes/make_save.py puts the player of a Gen 5 save in any zone (edits position, team, items and
  fixes the checksums): the game loads it with CONTINUE. Good for any Gen 5 scene without a save.
- When a comparison differs, run the ORIGINAL with the ARM9 at x2 too: random NPCs, water phase and loading times change
  from the faster CPU alone. Three apparent differences here were that or the test's own keys.

## Third round (2026-12-22): a real fault, in the 60 fps codes too
- Particles moved one step per DRAW, so 2x at 60 and about 4x at 120 (seen in Fly). Fixed in field.s for Black and White 2:
  **games/black/codes.txt and games/white2/codes.txt (60 fps) changed**, so the exports and the Retroid's copy are old.
- Other DS games drawn more than once per step may have the same fault: compare a field move with particles.
- A Black 2 save loads in White 2 as it is (no version byte change); see games/white2120/GAME.md.

## Battles at 120 (2026-12-22)
Branch bw-120, commit 777e82b. New optional folders games/black120battle and games/white2120battle (need the overworld 120 codes on).
Overworld 60 and 120 codes unchanged. Export and README table not run. Notes: games/black120battle/GAME.md.
Then commit 46eb44d: Black's bag, switching, level up, rotation and triple (up to the orders) also tried; codes unchanged.

## Menus, dialogs and title at 120 (2026-12-24)
Branch bw-120, on top of main cfd9ef3; not merged or pushed. New folders games/black120menus and games/white2120menus (add-on, need the
overworld folder). **The overworld and battles 120 codes changed too** (new addresses, slots): deliver the three folders of a game
together. 60 fps codes identical. Export / README table / master.xml not run. Details, figures, gaps: games/black120menus/GAME.md.
- Reusable idea when a game sends all its 2D after its VBlank wait: at VBlank A write half-way scroll and OAM from the game's own copies, put them back
  before its work at B. No game code to patch per menu; the picture at B is the original's.
- Pair sprites by drawing, not by index; small change = half way, big change only with the layer that moves the same.
- Layers rounded up, sprites down: no shaking between them. Tested by grouping what moves alike in a step.
- A title made with display capture (old and new picture mixed) needs its weights changed at twice the pictures.
- Two AR conditions in a row need two D0000000 (tools/codes.py check catches it).
- Savestates made with an older build of the codes can crash after an update: use the in-game save.

### Second round (2026-12-24): OpenGL, more screens
Only games/black120menus and games/white2120menus changed since daff213 (overworld, battles and 60 fps codes identical).
- OpenGL gives the same pictures as software on 2D screens and changes at the same pictures. Naming, PC boxes, shop, town map, Pokedex entry: at 120.
- Fault found and fixed, invisible to "do things move alike": layers with zoom, and layers moved INSIDE the VBlank work, flickered between two places.
  New test for any game: count how often each layer (place and size) and sprite turns back, against the original; and pictures unlike two neighbours that are alike.
- OpenGL as a Python library: mkds-120-tools/opengl-host/mac_gl.h plus a capi.cpp with wm_gl / wm_glread (read the texture as GL_RGBA; the lower screen
  starts at row 194). Mine is in the bw-120 worktree, out/menu/g/ (git-ignored).
