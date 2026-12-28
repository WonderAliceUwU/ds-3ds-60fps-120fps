"""Cold boot of the mod folder with a saved game: title, continue, field, a walk; pictures per 100 VBlanks of each part."""
from um import *
import subprocess
e = boot(save="save2"); ps = []
for i, s in enumerate(["NONE*600", "NONE*600", "A*4,NONE*200", "A*4,NONE*200", "A*4,NONE*300", "A*4,NONE*300", "stick:0:1*60,stick:-1:0*60", "X*4,NONE*90"]):
    e.triangles(); n = [0, 0]; c = stats(e)["count"]
    def each(e): n[0] += 1; n[1] += len(e.triangles()) > 0
    play(e, s, each); print(i, s, "pictures %d/%d" % (n[1], n[0]), "made", stats(e)["count"] - c, "app rate", "", flush=True)
    shot(e, f"tmp/t{i}.png"); ps.append(OUT + f"tmp/t{i}.png")
subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/sheet.py", OUT + "title.png"] + ps)
