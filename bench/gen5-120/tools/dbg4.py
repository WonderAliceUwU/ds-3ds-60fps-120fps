from ab import *
c=codefile(); m=M(2,4,"title120",c); m.f(n=9)
mem_on(0x04000540,0x04000544,1); 
for i in range(4):
    m.f(); e=m.events(); buf=np.zeros(5*3000,"<i4"); n=L.wm_polys(m.p,buf.ctypes.data,3000)
    print([(int(x['line']),hex(x['pc'])) for x in e],"dispcnt",hex(m.r(0x04000000)),"cap",hex(m.r(0x04000064)),"pow",hex(m.rh(0x04000304)),"polys",n,hash(buf.tobytes()),"3d",hex(m.r(0x04000060)),"gxstat",hex(m.r(0x04000600)), hash(m.scr()[1].tobytes()))
