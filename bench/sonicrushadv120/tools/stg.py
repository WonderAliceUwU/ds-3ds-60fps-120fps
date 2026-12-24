# force each stage id from the map: python stg.py id...
exec(open("sra/st.py").read())
def go(i):
    m=SM("map"); m.t=0
    def press(key,t):
        e=m.t+.1
        while m.t<e: m.f(key)
        e=m.t+t
        while m.t<e:
            m.f(0)
    m.w(0x205cd48,0xE3A02000|i)
    press("A",3); press("START",1.5)
    for _ in range(5): press("START",1)
    print(i,"id",m.r(0x213947C)&0xffff,"cam",hex(m.r(0x2133ac8)),"disp",hex(m.r(0x4000000)),hex(m.r(0x4001000)),"bgB",[hex(m.rh(0x4001008+2*j)) for j in range(4)],"hbl",[(hex(m.r(0x213d214+20*j)),m.r(0x213d220+20*j),hex(m.r(0x213d224+20*j))) for j in range(4)],"lag",m.now,flush=True)
    a=m.scr(); 
    ssave(m,"z%02d"%i); return a
if __name__=="__main__":
    ims=[go(int(x)) for x in sys.argv[1:]]
    if ims: np.save("sra/z%s.npy"%sys.argv[1],np.stack(ims))
