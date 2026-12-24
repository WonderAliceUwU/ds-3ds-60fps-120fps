import sys; sys.path.insert(0,'out'); from act import *
A=0x2258f70
def go(a):
    st,k,codes,x=a; tag=f'fl{st}{codes[-7:-4] if codes else "o"}{x}'; mo=f'{h.OUT}/{tag}.mem'
    h.host(tag,4,'--state-in',h.OUT+'/'+st+'.mln','--gkeys',k,'--mem',f'{A:x}:30','--memout',mo,'--shot',','.join(f'{1+i/119.652:.4f}' for i in range(0,150)) if codes else '--shot' and ','.join(f'{1+i/59.826:.4f}' for i in range(75)),codes=codes,arm9=x)
    D=np.fromfile(mo,dtype=[('t','<u4'),('g','<u4'),('q','<u4'),('m','<i4',12)]); os.remove(mo)
    f=sorted(glob.glob(f'{h.OUT}/{tag}_*.ppm')); I=[np.array(Image.open(x))[:192].astype(int) for x in f]; [os.remove(x) for x in f]; return D,I
K='4:800:114,60:40:30'
with T(3) as p: R=list(p.map(go,[('thug0',K,None,'2'),('thug0',K,'out/old.txt','4'),('thug0',K,'out/new.txt','4')]))
def thug(i): # blue uniform pixels above the desk line and moving part
    m=(i[...,2]>90)&(i[...,2]>i[...,0]*2.2)&(i[...,2]>i[...,1]*1.6); return m
for (D,I),n in zip(R,('orig','old','new')):
    g=D['g'].astype(int)-int(D['g'][0]); z=D['m'][:,11]; j=np.unique(g,return_index=True)[1]
    print(n,'root height by step 60..200/10',[int(z[k]) for k in j if g[k]%10==0 and 60<=g[k]<=200],'max',int(z.max()),'at step',int(g[z.argmax()]))
    c=[]
    for i in I:
        m=thug(i); m[:, :0]=0; y,x=np.nonzero(m); c.append((round(float(y.mean()),1),round(float(x.mean()),1)) if len(y) else None)
    print('   centre of blue by picture',[q[0] for q in c[20:70]])
