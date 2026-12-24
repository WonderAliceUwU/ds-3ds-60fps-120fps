"""`bench120.py nsmb120 logic` with buttons only: python games/nsmb120/notes/logic_keys.py <state> <seed ...> [--arm9 2] [--secs 12]

At 120 Hz a touch is seen one step earlier (known, see GAME.md), so with the bench's own random play every step of a touch
counts as unequal and hides what matters. Without touches all of RAM has to be equal."""
import os
import sys

sys.path.insert(0, os.path.abspath(__file__ + "/../../../../tools"))
import bench120  # noqa: E402

play = bench120.chance
bench120.chance = lambda seed, n: [(k, None) for k, _ in play(seed, n)]
sys.argv[1:1] = ["nsmb120", "logic"]
bench120.main()
