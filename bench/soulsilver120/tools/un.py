"""un.py state keys secs [rf]: where the 3D is uneven: time, polygon, its last places"""
from go import *
st,ks,secs=sys.argv[1],sys.argv[2],float(sys.argv[3]); rf=int(sys.argv[4]) if len(sys.argv)>4 else 2
R,PG,m=run((rf,4),st,ks,secs,CODES if rf==2 else None); n=0
for i in range(len(PG)-2):
    x,y,z=PG[i:i+3]
    for t in x:
        if t in y and t in z and x[t][0]==y[t][0]==z[t][0]:
            mv=max(abs(z[t][q]-x[t][q]) for q in (1,2)); e=max(abs(z[t][q]-2*y[t][q]+x[t][q]) for q in (1,2))
            if 0<mv<24 and e>4 and n<30: n+=1; print(i,round(R[i][0],2),t,[tuple(round(float(v),1) for v in PG[j][t]) for j in range(max(0,i-2),min(len(PG),i+6)) if t in PG[j]])
