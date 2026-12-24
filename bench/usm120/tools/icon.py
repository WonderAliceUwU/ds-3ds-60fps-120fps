import sys,numpy as np
z=np.load('out/usm/'+sys.argv[1]+'.npz')
for v in ('ob','xb'):
    a=z[v]; g=((a>>8)&255>200)
    m=[(int(((f>>8)&255>240).sum()) if 0 else int((((f>>8)&255)>235).astype(int)[((f>>16)&255)<40].sum())) for f in a]
    print(v,m[::max(1,len(m)//40)])
