exec(open("sra/st.py").read())
for st in sys.argv[1:]:
    m=SM(st); m.f("RIGHT",n=10); G=0x213d19c
    o=[]
    for h in(8,0x18):   # task lists
        a=m.r(0x213f3c8+h); end=m.r(0x213f3c8+(0x10 if h==8 else 0x14)); n=0; l=[]; a=m.r(a+4)
        while a!=end and n<200: l.append(hex(m.r(a+8))); a=m.r(a+4); n+=1
        o.append(l)
    vb=m.r(0x27ffc3c); m.f("RIGHT",n=10)
    print(st,"wait",m.r(G+0x1c),"flags",hex(m.r(G+4)),"vb",m.r(0x27ffc3c)-vb,"tasks",len(o[0]),"vtasks",o[1][:6],"ov",hex(m.r(0x2152960)),hex(m.r(0x2152970)))
