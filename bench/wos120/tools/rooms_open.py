from lib import *
from multiprocessing import Pool
def go(N):
    m=M(1,4,'menu'); P=m.r(0x02145C5C); done=0; last=None
    for j,x in enumerate((0xE1A06001,0xE59FC004,0xE586C000,0xEA000000|(((0x20d2868-0x237100C-8)>>2)&0xFFFFFF),N)): m.w(0x02371000+4*j,x)
    # ldr r12,[pc,#4]: 0x237100C+... literal at +0x10
    m.w(0x020D2864,0xEA000000|(((0x02371000-0x020D2864-8)>>2)&0xFFFFFF))
    for i in range(1100):
        m.f(k('A') if i%40<4 or (i>300 and i%20<3) else (k('START') if i%60 in(30,31,32) and 200<i<235 else 0))
        P=m.r(0x02145C5C)
        
    w=m.ram.view('<u4')[0x200000//4:0x2F0000//4]; T={0x2133368:'En',0x21338c4:'En2',0x21340e8:'En3',0x21338e4:'MegaVenom',0x2133bb0:'Sp',0x21352a4:'Spidey',0x2133c18:'MiniBoss',0x2134128:'Venom'}
    c={v:int((w==q).sum()) for q,v in T.items() if (w==q).any()}; m.save(f'lv{N:02x}'); return N,done,hex(m.r(P)),c,m.scr()
if __name__=='__main__':
    ids=[int(x,16) for x in sys.argv[1:]]; ims=[]
    with Pool(8,maxtasksperchild=1) as p:
        for N,d,q,c,a in p.imap(go,ids): print(hex(N),d,q,c,flush=True); ims.append(a)
    sheet=np.concatenate([np.concatenate(list(a)) for a in ims],1)
    from PIL import Image
    Image.fromarray(np.stack([sheet>>16&255,sheet>>8&255,sheet&255],-1).astype('u1')).save('o/lvl2.png')
