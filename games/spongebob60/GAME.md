# SpongeBob SquarePants: The Yellow Avenger (Europe) at 60 fps

Game ID `AS9X 92455D59`, native 30. `codes.txt` is **generated**: `games/spongebob120/notes/build_codes.py --60`.

## Current status
- 2026-12-24: first version, measured on the Mac only. **Not tried on a device yet.**
- Same caves as `games/spongebob120` built with `T = 1`: a step is two VBlanks, one picture half way and the real one, shown
  when the original shows it. Everything about the method and the addresses is in that game's `GAME.md`.
- Against the original at the same ARM9 speed (random play of 220-260 steps): real pictures and RAM identical in most runs, at x2 and
  at x1; after a slow step or a load a run may take one VBlank more or less and then differ, as the original does between speeds.
- No flashes with the final code. The half-way picture was there in 96-99 % of the steps at x2, 73 % in one stretch of a boss
  fight, 88-97 % at x1.
- Never on together with the 120 codes: same memory, same hooks.
