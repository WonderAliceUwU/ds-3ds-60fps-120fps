"""step.py state codes ref a9 secs "taps": game steps per second (0x020D96FC) and the ms variable"""
import sys; from play import *
m=M(int(sys.argv[3]),int(sys.argv[4]),sys.argv[1],None if sys.argv[2]=='-' else sys.argv[2]); ev=eval(sys.argv[6]) if len(sys.argv)>6 else []
exec_on(0x20d96fc); V=[];L.wm_evclr(); c=[]
def cb(m,t): c.append(len(m.events())); V.append(m.r(0x2109b90))
run(m,ev,float(sys.argv[5]),cb); print(sys.argv[1:5],'steps/s %.1f'%(sum(c)/float(sys.argv[5])),'per frame',c[:16],'ms',V[:20])
