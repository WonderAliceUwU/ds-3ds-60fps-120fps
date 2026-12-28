# Pokemon Ultra Moon (3DS, 00040000001B5100, v1.0): 60 fps

## Current status (review of 2026-12-28, on the bench, against the player's dump)
**The mod in `release/` works in every place opened; it still has to be tried on a console.** The game keeps its 30 steps a second; `src/mid.c` draws
the picture halfway between two of its frames. The four patched places hold the expected original bytes in the player's dump, and the
released `code.ips` itself was tested (`SHIPPED=1`, no compiler needed), also from a cold boot as a mod folder.

| Place (`check.py`) | Pictures, original -> mod | Game's own pictures the same |
|---|---|---|
| Language menu, three intro scenes, title, island view, house | 50 % -> 99 % of VBlanks | all |
| Bedroom, living room, terrace, street, tall grass: walking | 50 % -> 99 % | all |
| X menu, options | 50 % -> 99 % | all |
| Clothes scene, grass scene, choosing the first Pokemon | 50 % -> 99 % | all |
| Wild battle: opening, choosing a move, a whole turn | 50 % -> 99 % | all, or as many as the original against itself |
| Door between rooms (a loading) | 96 -> 172 of 180 | 91 of 96 (the original against itself: 94 of 95) |

Random buttons (2 x 1500 VBlanks indoors): no stall, 1.00 pictures per VBlank.

## Not checked
On a console (speed: the GPU draws twice as much), trainer battles, bag, party, summary, Refresh and saving in this review (an earlier session had
them in `notes/places.txt`), Mantine Surf, Ultra Warp Ride, Festival Plaza, Rotom Dex, Z moves, totem battles.

## How to get a bench state from nothing
Mash A; the name keyboard needs touches (Q = `touch:40:110`, enter = `touch:256:110`). In the bed the game waits for the stick (`stick:0:1`).
Then: the coat rack for the clothes, the front door (towards the camera beside the kitchen; the other door is the terrace), left along the road,
up to Route 1, along the right side into the grass. After the first Pokemon, walk in the grass on the left for a wild battle.

## Lessons
- The bench is not always repeatable at loadings, in battles or with many processes at once. Before blaming the patch run `CONTROL=1`
  (original against original) more than once, then repeat the comparison.
- `notes/pixdiff.py` tells how far a picture is from the original's, in pixels.
- On recent macOS run `games3ds/tools/prepare_core.py` on the core first.
