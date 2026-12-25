"""wfight.py state script n [versions]: hero's health by original step, and a picture sheet"""
from phys import *
from PIL import Image
def pic(m):
    a=m.scr()[0]; return Image.fromarray(np.stack([(a>>16)&255,(a>>8)&255,a&255],-1).astype(np.uint8))
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); V=sys.argv[4].split(',') if len(sys.argv)>4 else ['o','60','120']
for v in V:
    F=F_(v); m=M(0 if F==4 else 1,4,st,path(v)); K=keys(sc,n) if sc!='-' else [0]*n; m.f(0); P=m.r(0x02145C5C); g=P+0x18; g0=m.r(g); h=s32(m.r(P+0x84)); h0=h; ev=[]; stall=0; ims=[]
    for i in range(n):
        c=0
        while (m.r(g)-(g0+(i+1)*F))&0x80000000 and c<60:
            m.f(K[i]); c+=1; q=s32(m.r(P+0x84))
            if q!=h: ev.append((round((m.r(g)-g0)/F,2),q-h)); h=q
        if c>=60: stall=i; break
        if i%(n//6)==0: ims.append(pic(m))
    s=Image.new('RGB',(256*len(ims),192)); [s.paste(q.resize((256,192)),(256*j,0)) for j,q in enumerate(ims)]; s.save(f'o/wf_{st}_{v[:6]}.png')
    print(f"{st} {v:5} '{sc}' health {h0}->{h} stall {stall}:",*[f"{a}:{b}" for a,b in ev][:14],flush=True)
