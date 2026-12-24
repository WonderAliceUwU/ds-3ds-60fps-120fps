import sys; sys.path.insert(0,'out'); from io_ import *
def shots(tag,st,k,t0,n,A='0',codes='out/new.txt',ref=None):
    ts=[t0+i/119.652 for i in range(n)]
    h.host(tag,t0+n/119+.1,'--state-in',h.state(st),*(['--keys',k] if k else []),'--shot',','.join(f'{t:.4f}' for t in ts),arm9=A,codes=codes,refresh=ref)
    f=sorted(glob.glob(f'{h.OUT}/{tag}_*.ppm')); I=[np.array(Image.open(x)).astype(int) for x in f]; [os.remove(x) for x in f]; return I
def shift(a,b,ax,R=12):
    w=lambda i:(i.min(2)>200)
    a,b=w(a),w(b); sl=(slice(R,-R),slice(None)) if ax==0 else (slice(None),slice(R,-R))
    return min(((np.roll(a,d,ax)[sl]!=b[sl]).mean(),abs(d),d) for d in range(-R,R+1))[2]
if __name__=='__main__':
    I=shots('tr','levels','',2.0,40); print('vertical top',[shift(a[:192,:36],b[:192,:36],0) for a,b in zip(I,I[1:])]); print('bottom',[shift(a[192:,:36],b[192:,:36],0) for a,b in zip(I,I[1:])])
    O=shots('tr','levels','',2.0,40,codes=None); print('orig',[shift(a[:192,:36],b[:192,:36],0) for a,b in zip(O,O[1:])])
    I=shots('tr','slots','',2.0,40); print('horiz',[shift(a[:24],b[:24],1) for a,b in zip(I,I[1:])])
    Image.fromarray(np.hstack([x[:,:100] for x in shots('tr','levels','',2.0,10)]).astype('u1')).save('out/usm/tr.png')
