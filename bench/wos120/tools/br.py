from steps import *
import sys
st,sc,n,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
for o in (1,0):
    V,_=run(o,st,sc,n); print('orig' if o else '120 ',[(round(T),v) for T,v in V['bright '+(sys.argv[6] if len(sys.argv)>6 else 'up')] if a<=T<=b])
