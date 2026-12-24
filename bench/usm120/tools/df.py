import sys; sys.path.insert(0,'games/usm120/notes'); import same_state as S, numpy as np, host_scenes as h
for nm,n in (("levels menu",220),("main menu",340),("pause",220),("pause",340)):
    st,k=S.MENUS[nm]; a=S.heap(st,k,None,n,None,"2"); b=S.heap(st,k,None,n,h.CODES,"4"); i=np.nonzero(a!=b)[0]
    print(nm,n,len(i),[f'{0x2160000+4*x:X}:{a[x]:X}>{b[x]:X}' for x in i[:14]], 'span', hex(0x2160000+4*int(i[-1])), len(set((i//64).tolist())))
