"""Cold boot of the built mod (bench save folder save2, see make_release.py), new game, keys mashed.   coldboot.py [rounds]"""
from um import *
import time
e = boot(save=sys.argv[2] if len(sys.argv) > 2 else "save2"); t = time.time()
for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 6):
    e.triangles(); n = [0]
    def each(e): n[0] += len(e.triangles()) > 0
    c = stats(e)
    play(e, "A*4,NONE*26," * 19 + "A*4,NONE*26", each); s = stats(e)
    print(i, "pictures", n[0], "/ 600  made", s["count"] - c["count"], " skipped", s["skipped"] - c["skipped"], " code", hex(e.read(0x401860)), round(time.time() - t), "s", flush=True)
shot(e, "cold.png")
