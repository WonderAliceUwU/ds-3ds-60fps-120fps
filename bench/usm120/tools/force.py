import sys; sys.path.insert(0,'out'); from act import *
def go(n):
    c=f'out/f{n}.txt'; open(c,'w').write(f'02143928 {n:08X}\n'); tag=f'fo{n}'; T_=24
    h.host(tag,T_,'--state-in',h.state('levels'),'--keys',"0.5:1:.15,4:1:.15,6:1:.15,8:1:.15,10:1:.15,12:1:.15,14:1:.15,16:1:.15,18:1:.15,20:1:.15",'--shot',','.join(f'{x:.2f}' for x in (3,6,9,12,15,17,19,21,22.5,23.9)),'--dump','23.8','--state-out',f'{h.OUT}/lev{n}.mln',codes=c,arm9='2',refresh='1')
    f=glob.glob(f'{h.OUT}/{tag}_*.ram')[0]; M=open(f,'rb').read(); os.remove(f); sheet(tag,f'out/usm/{tag}.png',10,.5); return n,actors(M)
N=list(range(*map(int,sys.argv[1:3])))
with T(4) as p:
    for n,r in p.map(go,N): print(n,[(x[3],x[4]) for x in r])
Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/fo{n}.png')) for n in N])).save('out/usm/fo.png')
