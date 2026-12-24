# bot.py game tag vblanks every [state_in] [state_out] : cold.py's machine (built mod MODD, copy of the save), with a player that
# answers whatever a match shows. Logs the screens, the pitch's flag and the clock-like progress; SHOTS=a-b,... shoots every VBlank.
import sys,os,struct,re
g,tag,N,every=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); si=sys.argv[5] if len(sys.argv)>5 else ''; so=sys.argv[6] if len(sys.argv)>6 else ''
SO=so; sys.argv=['x','-*1',str(every),tag,si]
exec(open('out/wide/cold.py').read().split('def gt')[0])
exec('def gt'+open('out/wide/cold.py').read().split('def gt')[1].split('S=steps')[0])
src=open('out/wide/pairs.py').read(); exec(src[src.index('NM={}'):src.rindex('def gt')])
if os.environ.get('PUT'):       # an older state: the build's words over it
    from ie import put_words; import patch60 as P
    w=P.patches() if g=='1' else __import__('ie2_match').bench_patches(); put_words(e,{a:v[1] for a,v in w.items()})
SH=[tuple(map(int,r.split('-'))) for r in os.environ.get('SHOTS','').split(',') if r]; TECH=os.environ.get('TECH')
def seen():     # how the picture is composed: W = bottom screen wide on top, N = each in its place, . = too dark to tell
    d,w,h,pt=e.fb; px=lambda x,y:sum(d[y*pt+x*4:y*pt+x*4+3])>60
    if any(px(x,y) for y in(242,250,258,472,476) for x in range(60,340,8)): return 'N'
    return 'W' if any(px(x,y) for y in range(8,238,8) for x in range(2,398,9)) and any(px(x,y) for y in range(268,460,6) for x in range(44,356,9)) else '.'
import ctypes as C
from ie import DRAWS; nodr=False
def nodraw(e,on):      # the headers are constants in compiled code: the state out and in again, as put_words does
    for a,v in DRAWS.items(): e.write(a,0x222 if on else v,4)
    n=e.lib.retro_serialize_size(); b=C.create_string_buffer(n); assert e.lib.retro_serialize(b,n) and e.lib.retro_unserialize(b,n)

HK=os.environ.get('HOOK'); seen_n=(0,'')
if HK is not None:
    sys.path.insert(0,'out/wide'); import pic_hook as PHK; PHK.hook(e,g,HK or None)
T0=__import__('time').time(); so=SO; prev=None; t=0; ps=''; run=0; hist=[]
for f in range(N):
    if HK is not None:
        h=PHK.hits(e,g)
        if h!=seen_n: seen_n=h; print(f,'PICTURE',h,flush=True)
    if f%100==0: print('  t',f,round(__import__('time').time()-T0),flush=True)
    q=pair(); mn,s=(q[0][1].replace('MainPlayScreen',''),q[0][2].replace('SubPlayScreen','')) if q else ('','')
    on=e.read(0x42F7AC)!=0 and -1<=e.read(0x2B3AFC)-e.read(0x42F7AC)<=8; w=e.read(0x42FA0C); wo=w!=0 and -1<=e.read(0x2B3AFC)-w<=8
    st=(mn,s,on,wo)
    if so and st!=prev and prev and f>1000 and mn=='Formation' and prev[0]=='Action' and not nodr: e.save_state(so.replace('.st',f'_F{f}.st'))
    if so and st!=prev and prev and f>1000 and mn=='Action' and prev[0]=='Formation' and not nodr: e.save_state(so.replace('.st',f'_A{f}.st'))
    if st!=prev: print(f,st,flush=True); prev=st; t=0; e.screenshot(f'out/wide/full_{tag}_{f:06d}.png')
    nd=mn=='Event3D' and t>int(os.environ.get('NDT','24')) and not any(a<=f<=b for a,b in SH)
    if nd!=nodr: nodraw(e,nd); nodr=nd
    k,p=None,None; u=t%130
    if mn=='Formation': p=(60,215) if 60<=u<72 else None
    elif mn=='Action' and s in('Encount','Shoot','AntiShoot'):
        v=t%390
        if TECH: p=(160,222) if 60<=v<72 else (90,222) if 170<=v<182 else (60,222) if 300<=v<312 else None
        else: p=(60,222) if 60<=u<72 else None
    elif mn=='Action': p=((160,120) if t<250 else [(160,158),(-30,30),(345,30),(160,120),(20,200),(300,200)][t//130%6]) if 60<=u<70 else None
    elif q or not wo: k='A' if t%50<4 else 'B' if 25<=t%50<29 else None; p=(290,228) if 60<=u<72 else None
    if os.environ.get('IDLE'): k=p=None
    e.touch=gt(p); e.step(k); t+=1
    z=seen(); hist=(hist+[(f,e.fb,z)])[-3:]
    if z!='.' and z!=ps:
        print(f,'   picture',ps,'->',z,'after',run,'dark' if len(hist)>1 and hist[-2][2]=='.' else 'DIRECT',st,flush=True); ps=z; run=0; e.screenshot(f'out/wide/full_{tag}_{f:06d}.png')
    run+=1
    if f%every==every-1 or any(a<=f<=b for a,b in SH): e.screenshot(f'out/wide/full_{tag}_{f:06d}.png')
    if so and f%2500==2499 and not nodr: e.save_state(so)
if nodr: nodraw(e,False)
if so: e.save_state(so)
print('done',N)
