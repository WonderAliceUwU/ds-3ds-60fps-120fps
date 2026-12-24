import sys,struct; from ds_ import load
p,pb=load("plat","arm9"); s,sb=load("soulsilver","arm9")
for a in sys.argv[1:]:
    a=int(a,16); w=struct.unpack_from("<16I",p,a-pb); mask=[0xFF000000 if x>>24&0xE==0xA or (x>>16&0xF)==15 else 0xFFFFFFFF for x in w]; best=[]
    for i in range(0,len(s)-64,4):
        v=struct.unpack_from("<16I",s,i); k=sum((x^y)&m==0 for x,y,m in zip(v,w,mask)); best.append((k,i+sb))
    best.sort(reverse=True); print("%08X"%a,[(k,"%08X"%x) for k,x in best[:3]])
