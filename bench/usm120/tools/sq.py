import sys; sys.argv=['x']; exec(open('out/garb.py').read().split("with T(2)")[0].split("with T(int")[0].replace("codes=sys.argv[1]; J=sys.argv[2:]","codes='out/new.txt'"))
R=[]
for tag,c,a in (('o',None,'2'),('n',codes,'4')):
    raw=f'{h.OUT}/sq{tag}.raw'; h.host('sq'+tag,7.1,'--state-in',h.state('chinatown'),'--gkeys',rk(4,500),'--raw',raw,'--raw0','6.35','--raw1','6.7',codes=c,arm9=a); x=np.fromfile(raw,D); os.remove(raw); R.append(x['s'][:,0,70:190,60:160])
o,n=R; print(len(o),len(n))
Image.fromarray(np.vstack([np.hstack([im(f) for f in o[:16]]),np.hstack([im(f) for f in n[0:32:2]]),np.hstack([im(f) for f in n[1:33:2]])])).save('out/usm/sq.png')
