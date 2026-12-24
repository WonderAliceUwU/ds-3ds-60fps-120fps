import sys; sys.path.insert(0,'out'); from lat import *
for n in ('attack','run','jump'):
  for c,a in (('-','1'),('-','2'),('out/old.txt','1'),('out/old.txt','4')):
    b=go((c,a,n,None))[0]; x,p=go((c,a,n,0)); m=min(len(b),len(x))
    print(n,c,a,[(round((x['t'][i]-p)*1e3,1),int((x['s'][i,0]!=b['s'][i,0]).sum()),int((x['s'][i,1]!=b['s'][i,1]).sum())) for i in range(m) if x['t'][i]>p-.001][:12])
