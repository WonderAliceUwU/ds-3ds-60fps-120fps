exec(open("sra/st.py").read())
z=sys.argv[1]; m=SM(z); m.f(0,n=200); print("task data",hex(m.r(0x214383c)),"first word",hex(m.r(0x2143838)))
exec_on(0x207fdac,0x207ff2c,0x20795bc,0x2079974,0x2079684,0x2080138,0x207ffd8,0x20802b0,0x2080360,0x20e6a70,0x208019c)
mem_on(0x2143838,0x2143848,1); mem_on(0x4000540,0x4000544,1); mem_on(0x4000000,0x4000004,1); mem_on(0x4001000,0x4001004,1); mem_on(0x4000064,0x4000068,1); mem_on(0x4000304,0x4000306,1); L.wm_evclr()
for j in range(3):
    m.f("RIGHT"); print("--- frame",j)
    for e in m.events(): print("  line",e["line"],"pc",hex(e["pc"]),"lr",hex(e["lr"]),*( (hex(e["addr"]),"=",hex(e["val"])) if e["kind"] else ("exec",)))
