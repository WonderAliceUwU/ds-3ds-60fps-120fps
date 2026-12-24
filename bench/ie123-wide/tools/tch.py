exec(open('out/wide/cont.py').read().split("S=steps(script)")[0])
for f in range(20): e.step(None)
g=lambda a:e.read(a)
for f in range(14):
    e.touch=(160,120) if f>=2 else None; e.step(None)
    print(f,'vb%4',e.read(0x2B3AFC)&3,'D',g(0x8609B80),'HALF',g(P.D2+0xC)if 0 else g(0x42FFAC),'key %x'%g(0x861C714),'touched %x'%g(0x861C738),' '.join('%x'%g(0x861C718+4*i) for i in range(9)))
