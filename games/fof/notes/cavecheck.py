"""Original game (no codes): report writes to the cave area 0x020E2400-0x020E5400. cavecheck.py state frames 'sched'"""
import sys
sys.path.insert(0, "tools")
from ds import Emu
e = Emu("roms/Spider-Man Friend or Foe.nds"); e.load_state(sys.argv[1])
hits = {}
def f(em):
    r = em.regs(); hits[r["r15"]] = hits.get(r["r15"], 0) + 1
e.on_write(0x020E2400, f, 0x3000)
n = int(sys.argv[2]); sched = eval(sys.argv[3]) if len(sys.argv) > 3 else []
e.run(n, [tuple(x) for x in sched])
print("writes:", {hex(k): v for k, v in hits.items()} or "none")
code = open("out/fof/arm9.bin", "rb").read()  # the start-up code must still be there, untouched
print("changed words:", [hex(a) for a in range(0x020E2400, 0x020E5400, 4)
                         if e.read(a) != int.from_bytes(code[a - 0x02000000:a - 0x02000000 + 4], "little")])
