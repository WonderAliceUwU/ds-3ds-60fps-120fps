"""Set up a new game: copy the ROM from the Retroid if missing and create its folder.

    python tools/new_game.py <short_name> "<Exact ROM name on the Retroid>.nds"

A short name that ends in 120 makes a 120 fps game (docs/METHOD-120.md).

Example:  python tools/new_game.py sonicrush "Sonic Rush.nds"
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codes import gameid  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    slug, romname = sys.argv[1], sys.argv[2]
    rom = os.path.join(ROOT, "roms", romname)
    if not os.path.exists(rom):
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "retroid.py"), "pull-rom", romname], check=True)
    gdir = os.path.join(ROOT, "games", slug)
    if os.path.exists(gdir):
        raise SystemExit(f"games/{slug} already exists")
    shutil.copytree(os.path.join(ROOT, "games", "_template"), gdir)
    for sub in ("states", "recordings", "tests", "notes"):
        os.makedirs(os.path.join(gdir, sub), exist_ok=True)
    import ndspy.rom
    internal = ndspy.rom.NintendoDSRom.fromFile(rom).name.decode(errors="replace").strip()
    g = {"name": os.path.splitext(romname)[0], "rom": f"roms/{romname}",
         "gameid": gameid(rom), "folder": "60 FPS",
         "status": "wip", "summary": "Runs the game at 60 fps instead of 30."}
    fps = 120 if slug.endswith("120") else 60
    if fps == 120:
        g.update(folder="120 FPS", public_name=g["name"] + " for WideMelon 120",
                 summary="Draws the game at 120 pictures a second in WideMelon 120. Its logic is untouched.",
                 bench={"step": "", "native": 60, "skip": [], "fix": []})
    json.dump(g, open(os.path.join(gdir, "game.json"), "w"), indent=2, ensure_ascii=False)
    doc = os.path.join(gdir, "GAME.md")
    text = open(doc).read()
    open(doc, "w").write(text.replace("{NAME}", g["name"]).replace("{GAMEID}", g["gameid"])
                         .replace("{INTERNAL}", internal).replace("{FPS}", str(fps)))
    print(f"games/{slug} created. gameid {g['gameid']}. Next: " + ("docs/METHOD-120.md: find the step, fill in game.json's bench, list the places."
                                                                    if fps == 120 else "play.py to save states."))


if __name__ == "__main__":
    main()
