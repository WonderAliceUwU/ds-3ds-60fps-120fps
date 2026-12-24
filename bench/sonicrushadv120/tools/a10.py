exec(open("sra/st.py").read())
import collections
# callers of the object drawing function 0x20817xx, found through its lr
T=collections.Counter()
F=int(sys.argv[1],16)
for st in sys.argv[2:]:
    m=SM(st); m.f("RIGHT",n=150); L.wm_evclr(); exec_on(F)
    m.f("RIGHT+A",n=8); m.f("RIGHT",n=8)
    exec_off(); T.update((hex(int(e["lr"])),) for e in m.events())
print(T.most_common(40))
