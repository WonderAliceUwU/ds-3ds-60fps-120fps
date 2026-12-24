# pic.py: every picture's registers and sprites (state that the NEXT picture shows)
from tr import *
U=[("disp","<u4"),("cnt","<u2",4),("x","<u2",4),("y","<u2",4),("rx","<i4",2),("ry","<i4",2),("pa","<i2",2),("pb","<i2",2),("pc","<i2",2),("pd","<i2",2),("w0","u1",4),("w1","u1",4),("wc","u1",4),("bc","<u2"),("ba","<u2"),("evy","<u2"),("mb","<u2")]
D=np.dtype([("n","<u4"),("now","<u4"),("vb","<u4"),("st","<u4"),("t","<f8"),("h","<u4",2),("oam","<u2",(2,128,4)),("u",U,2)])
def pic(st,k,secs,v="original",codes=None,b=os.environ.get("BIN",S+"tr/b/host"),extra=()):
    f=f"{S}pic{os.getpid()}_{__import__('threading').get_ident()}.bin"
    if k.startswith("@"): extra=(*extra,"--keysfile",k[1:]); k=""
    host(v,secs,"--state-in",st,"--picout",f,*extra,k=k,binary=b,codes=codes); r=np.fromfile(f,D); os.remove(f); return r
