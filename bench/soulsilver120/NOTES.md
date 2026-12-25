# soulsilver-120 (Pokemon SoulSilver, menus, battles, opening, title at 120)
Branch soulsilver-120, worktree ds-60fps-soulsilver-120. All is in games/soulsilver120/GAME.md. Tools: soulsilver-120-tools/ (need
capi.cpp from plat-120-tools built against the core; paths inside are this Mac's).
- Every address guessed by likeness in plat-120.md was right. Exact ones: soulsilver120/caves/menu.h and menuhooks.s.
- The C caves are copies of Platinum's with the addresses in one header, so the two can become one source later.

## Three things found here (all three are in plat-120 since 2026-12-24, see plat-120.md)
1. A menu may clear OAM by itself in the middle of a step and never send a list again: Platinum's sprites_back then puts old sprites
   back and they stay on screen. Fix: `whose` / THEIRS in layers.c. (Same code there; not reproduced in Platinum.)
2. Its VBlank hook is two words at the handler's entry (0x02017728). Here that crashed when codes were switched on at the wrong
   moment (seen with ARM9 x1). Fix: one aligned word after the push (VBL in menuhooks.s).
3. A Pokemon's summary writes the swap register itself, so it stayed at 30. Fix: SUMMARY in menuhooks.s and a line in SITES.

## For other games
- Codes are written in the VBlank: hook interrupt handlers with ONE word, never at the entry.
- NitroSystem of HGSS ignores the interpolation flag of texture animations (kind TA): see `water` in scene3d.c.
- Random touches + final picture against the original (rndt.py) finds what scripted tours miss.

## 2026-12-25: the rest of the overworld, events, evolution
Results are in `games/soulsilver120/GAME.md`. Scripts added: `go.py` (path, speed and pictures of a walk), `acts.py` (every movement action),
`mv2.py` and `sec.py` (events, rates), `cost.py` (lines a redraw takes), `gone.py` (one-refresh flashes), `un.py` (uneven 3D), `sv2.py` (saving),
`dbl.py` (double battle from a single one), `evo.py` (evolution with a Rare Candy).
