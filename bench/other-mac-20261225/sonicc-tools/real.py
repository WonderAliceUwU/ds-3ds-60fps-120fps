# real.py NAME STATE T0 T1 KEYS : steps/s, 3D draws/s, distinct geometry/s, distinct images/s in 3 modes
import subprocess,os,sys
S=os.environ['S']; n,st,t0,t1,keys=sys.argv[1:6]; t0=float(t0);t1=float(t1); ps=[]
for tag,x in(('o1',[]),('o2',['--x','2']),('p',['--r','2','--x','0','--codes'])):
    ps.append((tag,subprocess.Popen([sys.executable,S+'/h.py','re'+tag+n,str(t1),'--in',st,'--keys',keys,'--quiet']+x,env=dict(os.environ,REAL='1'))))
for tag,p in ps:
    p.wait(); R=[l.split() for l in open(f'{S}/r/re{tag}{n}.log') if l.startswith('R ')]; R=[r for r in R if float(r[1])>=t0]; T=float(R[-1][1])-float(R[0][1]); N=len(R)
    c=lambda f:sum(f(a,b) for a,b in zip(R,R[1:]))/T
    print(f'{n:9}{tag:3} steps {(int(R[-1][2])-int(R[0][2]))/T:6.1f} draws {c(lambda a,b:a[3]!=b[3]):6.1f} geometry {c(lambda a,b:a[4]!=b[4]):6.1f} images {c(lambda a,b:b[6]!="0" or b[7]!="0"):6.1f} bottom {c(lambda a,b:b[7]!="0"):6.1f} | step but same image {c(lambda a,b:a[2]!=b[2] and b[7]=="0"):.1f}')
