# overlay(e): the CRO words of MODD over those of the mod a state was made with
import numpy as np,os
def overlay(e):
    M='out/ie123/%s/00040000000BB800/romfs/cro/%s'; best=None
    for cro,base in(('ina_main1.cro',0xA89000),('ina_main2.cro',0x9EC000)):
        new=np.fromfile(M%(os.environ['MODD'],cro),'<u4')
        for old in('mod120w','mod120wm','n120w_a','n120wm_a'):
            if not os.path.exists(M%(old,cro)): continue
            o=np.fromfile(M%(old,cro),'<u4'); n=min(len(o),len(new)); d=np.nonzero(o[:n]!=new[:n])[0]
            if not len(d): continue
            try: bad=sum(e.read(base+4*int(i)) not in(int(o[i]),int(new[i])) for i in d)
            except Exception: continue
            if best is None or bad<best[0]: best=(bad,cro,old,base,d,new)
    bad,cro,old,base,d,new=best; print('overlay',cro,old,len(d),'words, unexpected',bad)
    assert bad<=6
    for i in d: e.write(base+4*int(i),int(new[i]),4)
