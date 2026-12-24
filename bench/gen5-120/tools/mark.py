# markers of the town map: distance on screen from their place on the map layer, per picture, original and 120
from tour import *
T=6164 if G=="black" else 6198
c=codefile(); st,seq=SC["map"]; aff=[0x04001020,0x04001030]
def go(rf):
    m=M(rf,4,st,c if rf==2 else None); cur={}; o=[]; mem_on(0x04000020,0x04000040); mem_on(0x04001020,0x04001040)
    for k_,t,s in seq:
        for _ in range(rf*s):
            m.f(k_,t)
            for e in m.events(): 
                if e['kind']==4: cur[int(e['addr'])]=int(e['val'])
            q=m.oam.view('<u2').reshape(-1,4); g=[(int(a),int(q[a,1]&511),int(q[a,0]&255)) for a in range(256) if int(q[a,2])&0x3ff==T&0x3ff and (q[a,0]>>8&3)!=2 and (q[a,0]&255)<190 and (q[a,1]&511)<256]
            o.append((dict(cur),g))
    mem_off(); return o
s16=lambda v:((v&0xffff)^0x8000)-0x8000; s32=lambda v:(v^0x80000000)-0x80000000
o,b=go(1),go(2)
eng=0x1000 if sum(a>=128 for _,g in o for a,_,_ in g)>sum(a<128 for _,g in o for a,_,_ in g) else 0
best=None
for l in (0x20,0x30):
    B=0x04000000+eng+l
    def tex(cu,g): 
        pa=s16(cu[B]); X=s32(cu[B+8]);Y=s32(cu[B+12]); return pa,[((X+pa*(x+4))/256,(Y+pa*(y+4))/256) for _,x,y in g]
    ref=np.array(tex(*o[280])[1])
    if not len(ref): print("no markers",l); continue
    for nm,S_ in (("orig",o),("120 ",b)):
        d=[];w=[]
        for i,(cu,g) in enumerate(S_):
            if B not in cu or not g or i<280*len(S_)//len(o): continue
            pa,t=tex(cu,g); 
            for p in t: 
                e=float(np.abs(ref-np.array(p)).max(1).min())*256/pa
                if e<40: d.append(e); w.append((round(e,1),i))
        print(G,hex(l),nm,"markers",len(d),"mean %.2f"%np.mean(d),"p99 %.1f"%np.percentile(d,99),"max",sorted(w)[-4:],"over 3 px",sum(x>3 for x in d))
