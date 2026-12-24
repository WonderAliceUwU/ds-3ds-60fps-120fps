import sys; sys.path.insert(0,'out'); from io_ import *
from concurrent.futures import ThreadPoolExecutor as T
# walk right with web shots, original
J=[('suburb','0:10:28,8:800:.1,16:800:.1,24:800:.1'),('suburb','0:20:28'),('chinatown','0:10:28'),('park','0:10:28')]
def go(a):
    i,(s,k)=a; tag=f'en{i}'; h.host(tag,28,'--state-in',h.state(s),'--keys',k,'--shot',','.join(f'{x:.2f}' for x in np.arange(1,28,1.15)),arm9='2'); sheet(tag,f'out/usm/en{i}.png',12,.5)
with T(4) as p: list(p.map(go,enumerate(J)))
Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/en{i}.png')) for i in range(4)])).save('out/usm/en.png')
