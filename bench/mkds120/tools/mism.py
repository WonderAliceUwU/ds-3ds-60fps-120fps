from pix import *
from PIL import Image
c=sys.argv[1]; T=[float(x) for x in np.linspace(8,30,12)]
w=[(x,x+.05) for x in T]
t0,a=clip(c,"original",w); t1,b=clip(c,"120",[(x-.03,y+.02) for x,y in w]); ims=[]
for i in range(len(t0)):
    js=np.nonzero(abs(t1-t0[i])<.03)[0]; e=[(int((b[j][:192]!=a[i][:192]).any(-1).sum()),j) for j in js]; m,j=min(e)
    if m:
        ys,xs=np.nonzero((b[j][:192]!=a[i][:192]).any(-1)); print(round(t0[i],3),"best",m,"max",abs(b[j][:192]-a[i][:192]).max(),"box",xs.min(),ys.min(),xs.max(),ys.max(),"off",round((t1[j]-t0[i])*1e3,1))
        ims.append(np.concatenate([a[i],b[j]],1))
if ims: Image.fromarray(np.concatenate(ims[:3],1).astype(np.uint8)).save(S+f"mism_{c}.png")
