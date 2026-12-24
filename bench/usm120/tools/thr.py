import sys; sys.path.insert(0,'out'); from act import *
# threat meter: words that change steadily (any constant ratio) and reset; find slider sprite x over time instead
d=rec('th',30,'--state-in',h.state('suburb'),'--keys','40:1:.1',arm9='2')
o=d['oam'][:,128:]; x=(o[...,0]>>16&511).astype(int); y=(o[...,0]&255).astype(int)
t=d['t']/1e6
ch=[i for i in range(128) if len(set(x[:,i]))>4]; print(ch[:10])
for i in ch[:3]: print(i,[int(v) for v in x[::60,i]],y[0,i])
