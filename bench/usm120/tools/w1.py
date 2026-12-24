import sys; sys.path.insert(0,'out'); from act import *
KEY='0:10:102,114:1:6,144:10:36,186:800:114'
h.host('d1',5,'--state-in',h.OUT+'/lev3.mln','--gkeys',KEY+',240:40:30','--dump','2.3,2.317,2.334,3.9,3.917,3.934,4.9,4.917,4.934','--shot','2.6,3,3.3,3.6,3.9,4.1,4.2,4.3,4.4,4.6,4.8,4.95',arm9='2')
sheet('d1','out/usm/d1.png',12,.6)
for f in sorted(glob.glob(f'{h.OUT}/d1_*.ram')):
    M=open(f,'rb').read(); os.remove(f); print(f[-11:-4],struct.unpack_from('<I',M,0x13CF4C)[0]); [print('  ',a) for a in actors(M)]
