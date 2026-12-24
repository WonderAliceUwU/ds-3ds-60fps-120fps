import sys,re
seed,t0,t1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
s=open('long.py').read()
s=s.replace("cur=(0,None); until=0","CV=[]; cur=(0,None); until=0",1).replace("; Q.append((sm(a),a,T))","; Q.append((sm(a),a,T))\n    if t0<=T<=t1: CV.append((round(T,3),a,[m.r(0x022113C0+4*j) for j in range(12)],fld(m,'PHASE'),fld(m,'MIX'),[hex(m.r(x)&0xffffffff) for x in(0x04000000,0x04000050,0x04000054,0x0400006C)],{k:fld(m,k) for k in('REC','VALID','HREADY','SHOWN','DUAL')},m.r(0x020C1B08)&255,m.r(0x020C1AFC)&255,[(hex(x['pc']),int(x['line']),hex(x['addr']),hex(x['val'])) for x in m.events()]))",1)
s=s[:s.index("print('seed'")]+'''
sg=lambda v:v-(1<<32) if v>>31 else v
for i in range(1,len(CV)):
    c=CV[i]; d=[np.abs(sm(c[1])[j]-sm(CV[i-1][1])[j]).mean().round(1) for j in(0,1)]; print(c[0],'ph',c[3],'mix',c[4],'change',[float(x) for x in d],c[5:],'view',[sg(v) for v in c[2][:3]+c[2][9:]])
sheet([c[1] for c in CV][:9],'o/near.png',9)
'''
sys.argv=['x',seed,str(int(t1)+1)]; exec(s)
