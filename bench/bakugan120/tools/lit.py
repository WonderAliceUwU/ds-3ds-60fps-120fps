import struct,glob,sys,re
d='repo/out/bakugan120/'; lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
fn=[]
for l in open(d+'ghidra/functions.tsv'):
    p=l.split('\t')
    try:
        ov=p[0][:5] if p[0].startswith('ov') else 'arm9'; a=int(p[0].split('_')[-1],16); fn.append((ov,a,int(p[2])))
    except: pass
for l in open(d+'map.txt'):
    n,b,s=l.split(); b=int(b,16); D=open(d+n,'rb').read(); ov=n[:5].replace('arm9.','arm9')
    ov='arm9' if n.startswith('arm9') else n[:5]
    for o in range(0,len(D)-3,4):
        v=struct.unpack_from('<I',D,o)[0]
        if lo<=v<hi:
            a=b+o; f=[x for x in fn if x[0]==ov and x[1]<=a<x[1]+0x3000]; f=max(f,key=lambda x:x[1],default=None)
            print(ov,'%08X=%08X'%(a,v),'fn %08X'%f[1] if f else '')
