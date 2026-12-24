# duo.py game state tag vblanks shots(a,b,c) [dump frame] : bot-like player on the Retroid's shapes (16:9 above, RET=1.3333 below).
# Env: CORE, MODD, RET, TOUCHES="f:x:y,..." (else the bot's), PUT=1 words over the state, TECH
import sys,os,re,struct
os.environ.setdefault('RET','1.33333'); g,si,tag,N,shots=sys.argv[1:6]; N=int(N); SH={int(x) for x in shots.split(',') if x}; DF=int(sys.argv[6]) if len(sys.argv)>6 else -1
sys.argv=['x','-*1','999999',tag,si]
src=open('out/wide/cold.py').read().replace("options=dict(OPTIONS)","options=dict(OPTIONS,citra_resolution_factor='3',**({'citra_is_new_3ds':'New 3DS'} if os.environ.get('NEW') else {}))")
src=src.replace("if si: e.load_state(si)",'''if si:      # the state in this core's revision
    import lzma; w=f'out/wide/sv_cold{os.environ.get("SV","")}'; e.save_state(w+'/r.st')
    rd=lambda p: bytearray(lzma.open(p).read() if p.endswith('.xz') else open(p,'rb').read()); fx=lambda p: p if os.path.exists(p) else p+'.xz'
    a=rd(fx(w+'/r.st')); b=rd(fx(si)); i=a.find(b'CST\\x1b'); j=b.find(b'CST\\x1b'); b[j+12:j+32]=a[i+12:i+32]; open(w+'/in.st','wb').write(b); e.load_state(w+'/in.st')''')
exec(src.split('def gt')[0])
def on(a):
    v=e.read(a); return v!=0 and -1<=e.read(0x2B3AFC)-v<=8
def gt(t):
    if not t: return None
    if on(0x42F7AC) or on(0x42FA0C): return (600+(t[0]-160)*675/240-440,t[1]*675/240-720)
    h=720; w=h*float(os.environ['RET']); return ((1200-w)/2+t[0]*w/320-440,t[1]*3)
src=open('out/wide/pairs.py').read(); exec(src[src.index('NM={}'):src.rindex('def gt')])
if os.environ.get('PUT'):
    from ie import put_words; import patch60 as P
    w=P.patches() if g=='1' else __import__('ie2_match').bench_patches(); put_words(e,{a:v[1] for a,v in w.items()})
T={}
for q in os.environ.get('TOUCHES','').split(','):
    if q: f0,x,y=q.split(':'); T.update({int(f0)+i:(float(x),float(y)) for i in range(12)})
prev=None; t=0
for f in range(N):
    q=pair(); mn,s=(q[0][1].replace('MainPlayScreen',''),q[0][2].replace('SubPlayScreen','')) if q else ('','')
    st=(mn,s,on(0x42F7AC),on(0x42FA0C))
    if st!=prev: print(f,st,flush=True); prev=st; t=0
    k,p=None,None; u=t%130
    if T or os.environ.get('IDLE'): p=T.get(f)
    elif mn=='Formation': p=(60,215) if 60<=u<72 else None
    elif mn=='Action' and s in('Encount','Shoot','AntiShoot'):
        v=t%390
        if os.environ.get('TECH'): p=(160,222) if 60<=v<72 else (90,222) if 170<=v<182 else (60,222) if 300<=v<312 else None
        else: p=(60,222) if 60<=u<72 else None
    elif mn=='Action': p=((160,120) if t<250 else [(160,158),(-30,30),(345,30),(160,120),(20,200),(300,200)][t//130%6]) if 60<=u<70 else None
    elif q or not on(0x42FA0C): k='A' if t%50<4 else 'B' if 25<=t%50<29 else None; p=(160,212) if 60<=u<72 else None
    e.touch=gt(p)
    if f==DF: open(f'out/wide/{tag}.dd','w').close(); os.environ['DUMPD']=f'out/wide/{tag}.dd'
    if DF>=0 and f==DF+3: os.environ['DUMPD']=''
    e.step(k); t+=1
    if f in SH: e.screenshot(f'out/wide/duo_{tag}_{f}.png')
if os.environ.get('SAVE'): e.save_state(os.environ['SAVE'])
print('done')
