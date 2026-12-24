import sys; sys.path.insert(0,'out'); from act import *
P=h.OUT+'/thug.mln'
K={'a':'0:10:1.7,1.9:800:.15,2.5:10:.5,3.1:800:1.9,4.3:40:.5','b':'0:10:1.7,1.9:800:.15,2.4:800:2.4,4.1:40:.5','c':'0:10:1.7,1.9:800:.15,2.5:10:.5,3.1:800:2.6','d':'0:10:1.7,1.9:1:.1,2.4:10:.6,3.1:800:1.9,4:40:.5'}
def go(n):
    h.host('w'+n,6.5,'--state-in',h.OUT+'/lev3.mln','--keys',K[n],'--shot',','.join(f'{x:.2f}' for x in np.arange(2.7,6.4,.16)),arm9='2'); sheet('w'+n,f'out/usm/w{n}.png',12,.6)
with T(4) as p: list(p.map(go,K))
def top(n):
    a=np.array(Image.open(f'out/usm/w{n}.png')); H=230; return np.vstack([a[i*H:i*H+115] for i in range(a.shape[0]//H)])
Image.fromarray(np.vstack([top(n) for n in K])).save('out/usm/web.png')
