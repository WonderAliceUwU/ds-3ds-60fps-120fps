import sys; sys.path.insert(0,'out'); from io_ import *
h.host('an',3.3,'--state-in',h.state('slots'),'--dump','3.0',codes='out/new.txt',arm9='0')
f=glob.glob(f'{h.OUT}/an_*.ram')[0]; M=open(f,'rb').read()[:0x400000]; os.remove(f); open('out/an.bin','wb').write(M)
