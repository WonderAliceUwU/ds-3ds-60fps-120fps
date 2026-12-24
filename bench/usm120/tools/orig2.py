import sys; sys.argv=['x']; exec(open('out/garb.py').read().split("with T(2)")[0].replace("codes=sys.argv[1]; J=sys.argv[2:]","codes=None; J=[]").replace("'4')):","'4')):"))
# original at x1 against original at x2 and x4: the first step where the positions part
for st,seed in (('chinatown','4'),('football','1')):
    W={}
    for t,c,a,r in (('o1',None,'1','1'),('o2',None,'2','1'),('o4',None,'4','1'),('old4','out/old.txt','4','0'),('new4','out/new.txt','4','0'),('new2','out/new.txt','2','0')):
        s=h.subprocess.run([h.HOST,h.ROM,'--secs','8','--state-in',h.state(st),'--gkeys',rk(int(seed),500),'--watch','0213CF4C,02145C04,02145C24']+(['--codes',c] if c else []),env=dict(os.environ,REFRESH=r,ARM9X=a),capture_output=True,text=True).stdout
        w=[l.split() for l in s.splitlines() if l.startswith('W ')]; W[t]=[(float(q[1]),int(q[3])) for q in w if q[2]=='0213CF4C']
    print(st,{t:[next((v for x,v in w if x>=T),0)-w[0][1] for T in (1,2,3,4,5,6,7,7.9)] for t,w in W.items()})
