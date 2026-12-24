"""strf.py text: address of a string, its literal references in every binary, and the function around"""
import sys,glob,struct,os,re
d='../';fn=sorted(int(x[:8],16) for x in os.listdir(d+'ghidra/fn') if re.match('^[0-9A-F]{8}\.c$',x))
maps={l.split()[0]:int(re.search(r'0[0-9A-Fa-f]{7}',l).group(),16) for l in open(d+'map.txt')}
B={n.split('.')[0]:(a,open(d+n.split('.')[0]+'.bin','rb').read()) for n,a in maps.items()}
def refs(v):
    p=struct.pack('<I',v)
    for n,(a,b) in B.items():
        i=b.find(p)
        while i>=0:
            yield n,a+i; i=b.find(p,i+1)
for t in sys.argv[1:]:
    if re.match('^0x',t): 
        print(t,[(n,hex(x)) for n,x in refs(int(t,16))]);continue
    for n,(a,b) in B.items():
        for m in re.finditer(re.escape(t.encode()),b): print(n,hex(a+m.start()),t,[(q,hex(x)) for q,x in refs(a+m.start())])
