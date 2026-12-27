# goto.py state codes|- refresh arm9 Name:id... : the door near the player leads to id; then trip.py's numbers and a picture
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *; import heapw
st,c,ref,a9=sys.argv[1:5]
for t in sys.argv[5:]:
    n,i=t.split(":"); i=int(i)
    mm=M("spongebob120",refresh=int(ref),arm9=int(a9),sav="out/sb/rb.sav",state=st,codes=None if c=="-" else c)
    p=0x23af960
    for e in range(mm.r(p+12),mm.r(p+16),24):
        if mm.r(e+8)==7 and i!=7: mm.w(e+8,i); mm.w(e+12,0); mm.w(e+16,0)
    assert mm.r(0x23a909c)==7
    if i!=7: mm.w(0x23a909c,i); mm.w(0x23a90a0,0)
    F=(0x206cee0,0x206cee4,0x206c244,0x206c248); old=[mm.r(x) for x in F]
    m=mm.ram.view("<u4"); r=lambda a:int(m[(a-0x2000000)>>2]); K=[9e9,9e9]; fail=[]; k=[0]; last=[0]
    def f(pc,q):
        if pc in (0x20b79a4,0x20b79cc): fail.append(last[0]); return
        last[0]=int(q[0]); k[0]+=1
        if k[0]%8==0 or last[0]>1024:
            try: fr,us,e=heapw.blocks(r,0x21847c0)
            except (SystemExit,IndexError): return
            K[0]=min(K[0],sum(x[0] for x in fr)); K[1]=min(K[1],max(fr or [(0,0)])[0])
    # away from the door and back, so that it is read again
    fr=2 if mm.now==2 or c!="-" else 1
    def go(k_,s,tp=None):
        e=mm.t+s
        while mm.t<e: mm.f(k_,tp)
    go(0,.3)
    if i!=7:
        for x,v in zip(F,(0xE3A00000,0xE12FFF1E,0xE3A00001,0xE12FFF1E)): mm.w(x,v)
    cb=CALLBACK(f); wm.exec_on(0x20b7990,0x20b79b8,0x20b79a4,0x20b79cc); L.wm_cb(C.cast(cb,C.c_void_p))
    res="no load"; t0=mm.t; tl=t0; l=mm.r(0x217116C); steps=0; gap=0; j=0
    while mm.t-t0<16:
        tt=mm.t-t0; j+=1
        ph=tt%0.8
        mm.f(0,(226,170) if res=="no load" and .55<ph<.65 else None)
        x=mm.r(0x217116C)
        if x!=l:
            if mm.t-tl>0.4: res="loaded"; tload=mm.t; steps=0
            tl=mm.t; l=x; steps+=1
        if res=="loaded" and mm.t-tload>4: break
    wm.hooks_off(); wm.events()
    for x,v in zip(F,old): mm.w(x,v)
    print(f"{n:20s} {res:8s} least free {K[0]/1024:5.0f}K biggest {K[1]/1024:5.0f}K fail {fail[:2]} steps/s {steps/max(mm.t-(tload if res=='loaded' else t0),.1):.0f} now {mm.now} stuck {mm.t-tl:.1f}",flush=True)
    mm.shot(f"out/sb/gt_{n}.png"); mm.save("gt"+n)
