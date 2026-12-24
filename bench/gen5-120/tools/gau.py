from glb import *
st,seq=SC["pre"]
def ycol(z,x): # height where the white line of the gauge is
    v=z[0][100:150,x]; return "".join("#" if (int(p)>>8&255)>200 else "." for p in v)
b=go(st,seq,c,2,0); o=go(st,seq,None,1,0)
for i in range(1308,1326): print(i,ycol(b[i],200))
for i in range(648,664): print("o",i,ycol(o[i],200))
