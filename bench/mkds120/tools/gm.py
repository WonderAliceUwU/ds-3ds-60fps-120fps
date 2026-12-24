from geom import *
kf=S+"touch.keys"; st=S+"m_class.mln"
O=geom("gmo",st,kf,"original",1.0,1.2); Z=geom("gmz",st,kf,"120",1.0,1.2)
def tag(p): return p["tex"]
for t,s,p in O:
    if len(p)<20: print(round(t,3),"few",len(p)); continue
    out=[]
    for t2,s2,q in Z:
        if len(q)==len(p) and np.array_equal(p["tex"],q["tex"]) and abs(t2-t)<.03:
            dx=q["x"]-p["x"]; dy=q["y"]-p["y"]; dw=q["w"]-p["w"]; 
            out.append((round(t2-t,3),round(float(np.median(dx)),2),round(float(np.median(dy)),2),"max",round(float(np.hypot(dx,dy).max()),2),"n moved",int((np.hypot(dx,dy)>.05).sum()),"of",len(p)))
    print(round(t,3),out)
