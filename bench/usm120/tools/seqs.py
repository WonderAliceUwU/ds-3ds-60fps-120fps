import sys; sys.path.insert(0,'out'); from trk import *
from b2j import J
s,_,k=J['pau']
R=[]
R.append(shots('q1',s,k,1.03,12)); R.append(shots('q1',s,k,4.0,1)*0 or shots('q2','slots','0.5:2:.2',2.3,12))
R.append(shots('q3','chinatown',h.random_keys(1,30),18.5,12)); R.append(shots('q4','chinatown',h.random_keys(1,30),19.5,12))
W=[np.hstack([i[:,:] for i in r]) for r in R]; w=min(x.shape[1] for x in W)
im=Image.fromarray(np.vstack([x[:,:w] for x in W]).astype('u1')); im.resize((int(im.width*.55),int(im.height*.55))).save('out/usm/seq.png')
for r in R: print(len(r),[round(float(abs(a-b).mean()),2) for a,b in zip(r,r[1:])])
