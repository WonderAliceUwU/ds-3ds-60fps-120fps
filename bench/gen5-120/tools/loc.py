from ab import *
import glob
ims=[]; nm=[]
for p in sorted(glob.glob(S+"/../%s120/*.mln"%G)):
    m=M(1,4,p); m.f(n=30); ims.append(m.scr()); nm.append(os.path.basename(p))
print(list(enumerate(nm))); sheet(ims,"loc_%s.png"%G,8)
