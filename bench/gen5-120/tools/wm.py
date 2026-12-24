"""The core as a Python object: M(refresh, arm9). Frames, keys, memory, states, codes, hooks."""
import ctypes as C, os, sys, numpy as np
S=os.path.dirname(os.path.abspath(__file__)); L=C.CDLL(S+("/g/b" if os.environ.get("GL") else "/h/b")+"/libwm.dylib")
P=C.c_void_p;U=C.c_uint32
for n,r,a in [("new",P,[C.c_char_p]*2),("cfg",None,[C.c_int]*2),("frame",C.c_int,[P,U,C.c_int,C.c_int]),("fb",P,[P,C.c_int]),*([("gl",C.c_int,[P,C.c_int]),("glread",C.c_int,[P,C.POINTER(P),C.POINTER(P)])] if os.environ.get("GL") else []),("ram",P,[P]),("dtcm",P,[P]),("itcm",P,[P]),("vram",P,[P,C.c_int]),("oam",P,[P]),("pal",P,[P]),("r32",U,[P,U]),("r16",U,[P,U]),("w32",None,[P,U,U]),("regs",P,[P]),("lag",U,[P]),("snd",C.c_long,[P,C.POINTER(P)]),("sndclr",None,[P]),("keyat",None,[C.c_int,U]),("regs2d",None,[P,P]),("polys",C.c_int,[P,P,C.c_int]),("bulk",None,[P,U,P,C.c_int]),("save",C.c_long,[P,C.c_char_p]),("load",C.c_int,[P,C.c_char_p]),("codes",None,[P,P,C.c_int]),("exec",None,[U,C.c_int]),("exec_off",None,[]),("mem",None,[U,U,C.c_int]),("mem_off",None,[]),("events",C.c_long,[C.POINTER(P)]),("evclr",None,[]),("cb",None,[P])]:
    f=getattr(L,"wm_"+n);f.restype=r;f.argtypes=a
KEY=dict(A=1,B=2,SELECT=4,START=8,RIGHT=0x10,LEFT=0x20,UP=0x40,DOWN=0x80,R=0x100,L=0x200,X=0x400,Y=0x800)
EV=np.dtype([(n,"<u4") for n in "pc lr addr val kind line sp r0 r1 r2 r3".split()])
G=os.environ.get("G","black"); B=os.path.abspath(S+"/../.."); ROM="<repo>/roms/"+("Pokemon Black.nds" if G=="black" else "Pokemon - White Version 2.nds"); SAV="<repo>/"+("roms/Pokemon Black.sav" if G=="black" else "../ds-60fps-bw120/out/white2120/advanced.sav")
def k(s):
    return sum(KEY[x] for x in s.split("+")) if s else 0
def arr(p,n,t="u1"): return np.ctypeslib.as_array(C.cast(p,C.POINTER(C.c_uint8)),(n,)).view(t)
class M:
    def __init__(s,refresh=1,arm9=1,state=None,codes=None,sav=SAV):
        s.cfg=(refresh,arm9); L.wm_cfg(refresh,arm9); s.p=L.wm_new(ROM.encode(),(sav or "").encode()); s.t=0.0; s.now=1
        s.ram=arr(L.wm_ram(s.p),0x400000); s.dtcm=arr(L.wm_dtcm(s.p),0x4000); s.itcm=arr(L.wm_itcm(s.p),0x8000)
        s.gl=int(os.environ.get('GL','0'))
        if s.gl: assert L.wm_gl(s.p,s.gl)==0
        if codes: s.codes(codes)
        if state: s.load(state)
    def codes(s,path):
        w=[]
        for l in open(path):
            q=l.split("#")[0].split()
            if len(q)==2:w+=[int(q[0],16),int(q[1],16)]
        a=np.array(w,"<u4"); L.wm_codes(s.p,a.ctypes.data,len(a))
    def f(s,keys=0,touch=None,n=1):
        if isinstance(keys,str):keys=k(keys)
        L.wm_cfg(*s.cfg)
        for _ in range(n):
            s.now=L.wm_frame(s.p,keys,*(touch or(-1,-1))); s.t+=1/(59.8260982880808*s.now)
    def load(s,p):
        if "/" not in p:p=f"{S}/stb/{G}/{p}.mln"
        assert L.wm_load(s.p,p.encode())
    def save(s,p):
        if "/" not in p:p=f"{S}/stb/{G}/{p}.mln"
        L.wm_save(s.p,p.encode())
    def scr(s):
        if s.gl:
            a,b=P(),P(); e=L.wm_glread(s.p,C.byref(a),C.byref(b)); assert e==0,hex(e)
            return arr(b,256*384*4,'<u4').reshape(2,192,256).copy()
        return np.stack([arr(L.wm_fb(s.p,i),256*192*4,"<u4").reshape(192,256).copy() for i in(0,1)])
    def r(s,a): return L.wm_r32(s.p,a)
    def sp(s,a): return int(s.dtcm[a&0x3FFF:(a&0x3FFF)+4].view('<u4')[0]) if a>>14 in(0x27E0000>>14,0x2FE0000>>14) else s.r(a)
    def st(s,a,n=100): return [hex(s.sp(a+4*i)) for i in range(n) if 0x01ff8000<=s.sp(a+4*i)<0x02300000]
    def rh(s,a): return L.wm_r16(s.p,a)
    def w(s,a,v): L.wm_w32(s.p,a,v)
    def regs(s): return arr(L.wm_regs(s.p),64,"<u4")
    def lag(s): return L.wm_lag(s.p)
    def events(s,clear=True):
        q=P();n=L.wm_events(C.byref(q)); a=np.ctypeslib.as_array(C.cast(q,C.POINTER(C.c_uint8)),(n*44,)).copy().view(EV) if n else np.zeros(0,EV)
        if clear:L.wm_evclr()
        return a
    def vram(s,b): return arr(L.wm_vram(s.p,b),([0x20000]*4+[0x10000,0x4000,0x4000,0x8000,0x4000])[b])
    oam=property(lambda s:arr(L.wm_oam(s.p),0x800)); pal=property(lambda s:arr(L.wm_pal(s.p),0x800))
    def shot(s,path,scr=None,z=1):
        from PIL import Image
        a=s.scr() if scr is None else scr; a=np.concatenate(list(a))
        im=Image.fromarray(np.stack([a>>16&255,a>>8&255,a&255],-1).astype("u1"))
        im.resize((256*z,384*z),0).save(path)
def exec_on(*a):
    for x in a:L.wm_exec(x,1)
exec_off=L.wm_exec_off
def mem_on(lo,hi,kinds=1):L.wm_mem(lo,hi,kinds)
mem_off=L.wm_mem_off
def sheet(ims,path,cols=6):
    from PIL import Image
    ims=[np.concatenate(list(a)) for a in ims]; w=Image.new("RGB",(260*min(cols,len(ims)),(ims[0].shape[0]+4)*((len(ims)+cols-1)//cols)))
    for i,a in enumerate(ims): w.paste(Image.fromarray(np.stack([a>>16&255,a>>8&255,a&255],-1).astype("u1")),(i%cols*260,i//cols*(a.shape[0]+4)))
    w.save(path)


