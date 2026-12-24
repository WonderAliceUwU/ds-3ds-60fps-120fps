import sys;sys.path.insert(0,'out')
import ramcmp as r,subprocess,os,struct,bisect,glob
P=lambda t0,n,k="1",d=0.35,l=.1:",".join(f"{t0+d*i:.2f}:{k}:{l}" for i in range(n))
KV="0.3:10:23,"+P(0.7,18,"2",1.3,0.2)+","+P(1.0,18,"2",1.3,0.2)+","+P(3,40,"1",.5)
def dump(a='4',t='21',codes='c.txt',secs='21.2',keys=KV,st='L2',tag='hh'):
    for f in glob.glob(f'out/usm/{tag}_*'): os.remove(f)
    c=[r.HOST,r.R+"/roms/Ultimate Spiderman.nds","--secs",secs,"--keys",keys,"--dump",t,"--out",r.R+"/out/usm/"+tag,"--save",r.R+"/out/usm/w.sav","--state-in",f"{r.R}/out/usm/{st}.mln","--codes",r.R+'/out/'+codes]
    o=subprocess.run(c,env=dict(os.environ,REFRESH='0',ARM9X=a,REP=secs),capture_output=True,text=True).stdout
    print([l for l in o.splitlines() if l.startswith('t ')])
    n=sorted(glob.glob(f'out/usm/{tag}_*'))[-1]; b=open(n,'rb').read(); os.remove(n); return b
F=sorted(int(l.split('\t')[0],16) for l in open('out/gh2/g/functions.tsv') if l[:1] in '0')
itcm=open('out/usm/itcm.bin','rb').read()
def show(b):
    R=struct.unpack_from('<16I',b,0x404000); print([hex(v) for v in R]); D=b[0x400000:0x404000]
    w=lambda a:struct.unpack_from('<I',b,a-0x2000000)[0] if a>=0x2000000 else struct.unpack_from('<I',itcm,a-0x1ff8000)[0]
    for a in range(0x23c2c00,0x23c3f80,4):
        v=struct.unpack_from('<I',D,a-0x23c0000)[0]
        if (0x2000004<=v<0x2100000 or 0x1ff8004<=v<0x2000000) and v%4==0:
            i=w(v-4)
            if (i>>24)&0xf==0xb or (i&0x0ffffff0)==0x012fff30: print(hex(a),hex(v),'in',hex(F[bisect.bisect_right(F,v)-1]))
    print('DATA',[hex(w(0x20a3000+4*i)) for i in range(16)])
if __name__=='__main__': show(dump(*sys.argv[1:]))
