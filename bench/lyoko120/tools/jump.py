"""jump.py from index out "script" [every]: jump to a step of the progression table, then play a script"""
import sys; from wm import *
f,i,o,sc=sys.argv[1:5]; m=M(1,1,f); G=0x02164b50
m.w(G+0xC,int(i)-1); m.w(G+0x60,m.r(G+0x60)|1); m.save("_j"+o)
os.environ.pop("CODES",None)
os.execv(S+"/py",["py",S+"/play.py","_j"+o,o]+sys.argv[4:])
