import sys,importlib.util,os
s=importlib.util.spec_from_file_location('c1','codes_one.py'); c=importlib.util.module_from_spec(s); s.loader.exec_module(c)
g='../../games/wos120'; codes=c.check(g); P=c.chunked(codes,None,True,True); print('parts',len(P),'lines',[len(p) for p in P])
L=[l if isinstance(l,tuple) else tuple(l) for p in P for l in p]; open('packed.txt','w').write('\n'.join('%08X %08X'%l for l in L)+'\n')
