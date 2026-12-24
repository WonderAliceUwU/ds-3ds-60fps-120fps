import exact; from exact import *
exact.G0=g0('football'); NS=[150,185,192,196,200,230]
with T(2) as p: R=list(p.map(one,[('fight',n,None,'1','1') for n in NS]+[('fight',n,'out/new.txt','4','0') for n in NS]+[('fight',n,'out/old.txt','4','0') for n in NS]))
for i,n in enumerate(NS):
    for k,t in enumerate(('orig','new','old')): print(n,t,[f'{int(v):X}' for v in R[i+k*6][0x1B25C0//4:0x1B2620//4]])
