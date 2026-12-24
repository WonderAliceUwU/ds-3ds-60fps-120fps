import sys; sys.path.insert(0,'out'); from io_ import *
P=h.OUT+f'/sst{sys.argv[1]}.mln'
for mk,cd in ((sys.argv[1],{'old':'out/old.txt','none':None}[sys.argv[1]]),):
  for st in ('suburb','slots'):
    h.host('ss'+mk,2,'--state-in',h.state(st),'--keys','0.1:10:3','--state-out',P,codes=cd,arm9='0' if cd else '2')
    d=rec('ss'+mk,3,'--state-in',P,'--keys','0.1:10:3',codes='out/new.txt',arm9='0'); t=d['t']/1e6; x=d[t>.5]
    print(mk,st,'at 120 from',t[d['now']==2][:1],'VBlanks/s',(x['vc'][-1]-x['vc'][0])/2.5,'steps/s',(x['g'][-1]-x['g'][0])/2.5,'sprite pictures/s',float((x['oam'][1:]!=x['oam'][:-1]).any((1,2)).sum())/2.5)
