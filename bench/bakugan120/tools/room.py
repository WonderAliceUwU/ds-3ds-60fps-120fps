import sys
t0,t1,scr=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]); orig=len(sys.argv)>4
s=open('menus_o.py' if orig else 'menus.py').read()
s=s.replace("; Q.append((sm(a),a))","; Q.append((sm(a),a))\n    if t0<=T<=t1: show()",1)
s=s[:s.index("print(sys.argv")]
pre='''
last=[None]; exec_off(); exec_on(0x2020ab4,0x2021350,0x2021128,0x20254f0,0x20275f0)
def show():
    o=m.oam[0x400*scr:0x400*scr+0x400].view('<u2').reshape(-1,4)
    v=[(i,'%04x %04x %04x'%tuple(int(z) for z in q[:3])) for i,q in enumerate(o) if (int(q[0])>>8&3)!=2 and int(q[0])&255!=192]
    g=o[:,3].reshape(-1,4); aff=[tuple(int(x)-65536*(int(x)>>15) for x in r) for r in g[:8]]
    d=[x for x in v if last[0] is None or x not in last[0][0]]; e=[] if last[0] is None else [x for x in last[0][0] if x not in v]
    print([({0x2020ab4:'STEP',0x2021350:'WAIT',0x2021128:'WAIT2',0x20254f0:'Q'}.get(int(x['pc']),hex(x['pc'])),int(x['line'])) for x in m.events()],{k:fld(m,k) for k in('REC','VALID','HREADY','SHOWN')} if not orig else '','%.3f'%T,'ph',fld(m,'PHASE') if not orig else '-','n',len(v),'new',d[:7] if last[0] else '', 'gone',e[:4],'aff',[(k_,a) for k_,a in enumerate(aff) if last[0] and a!=last[0][1][k_]][:4],'%.1f'%(np.abs(Q[-1][0][scr]-Q[-2][0][scr]).mean()))
    last[0]=(v,aff)
'''
sys.argv=['x','12',str(int(t1)+1),'h_city','0']; exec(s.replace("while T<sec:",pre+"\nwhile T<sec:",1))
