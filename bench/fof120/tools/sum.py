"""sum.py state "{frame:key}" frames : totals of what changes (original) and a sheet"""
import sys,re,collections; from what import *
def go(st,ks,n,ev,name):
    m=M(1,1,st); a=snap(m); C=collections.Counter(); ims=[]
    for i in range(n):
        m.f(ks.get(i,ks.get(i-1,0))); b=snap(m); o,p=diff(a,b); a=b
        for x in o: 
            k=re.sub(r'[-\d(].*','',x) if not x.startswith('|') else None
            if k: C[k.strip()]+=1
        C['PIC up']+=(o[-1].split()[2]!='0'); C['PIC low']+=(o[-1].split()[3]!='0')
        if i%ev==0: ims.append(m.scr())
    sheet(ims,f'{S}/o/{name}.png',10); s=n/60
    print(name,' '.join('%s:%.0f/s'%(k,v/s) for k,v in C.most_common(18)))
if __name__=='__main__':
    go(sys.argv[1],eval(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
