exec(open("sra/st.py").read())
for st in sys.argv[2:]:
    m=SM(st); m.f("RIGHT",n=60); L.wm_evclr(); exec_on(*[int(x,16) for x in sys.argv[1].split(",")]); m.f("RIGHT",n=2); exec_off()
    print(st,[(hex(int(e["pc"])),hex(int(e["lr"])),hex(int(e["r0"]))) for e in m.events()])
