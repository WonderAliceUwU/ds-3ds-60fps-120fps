import pickle,struct,numpy as np
G=pickle.load(open('out/gob.pkl','rb'))
TS=[(8,8),(16,16),(32,32),(64,64),(16,8),(32,8),(32,16),(64,32),(8,16),(8,32),(16,32),(32,64)]
S={}
for c,s in G.items():
    if len(s)<0x40: continue
    w=struct.unpack_from('<6I',s); b=w[0]
    if not(0<w[3]<500 and 0<w[4]<5000 and 0x18<w[1]-b<len(s) and 0x18<w[2]-b<len(s) and (w[0]&3)==0): continue
    if w[2]-b+24*w[3]>len(s) or w[1]-b+44*w[4]>len(s): continue
    S[c]=(s,b,w)
if __name__=='__main__':
    print(len(S),sum(w[3] for _,_,w in S.values()),sum(w[4] for _,_,w in S.values()))
    import collections
    L=collections.Counter()
    for c,(s,b,w) in S.items():
        for i in range(w[3]): L[s[w[2]-b+24*i+21]]+=1
    print(sorted(L.items()))
    s,b,w=next(v for v in S.values() if v[2][4]==0xbc); print(hex(b),[hex(x) for x in w])
    for i in range(w[3]): print([hex(x) for x in struct.unpack_from('<6I',s,w[2]-b+24*i)])
    f=struct.unpack_from('<11I',s,w[1]-b); print([hex(x) for x in f]); p=f[5]-b; print(hex(p),[hex(x) for x in struct.unpack_from('<4I',s,p)],hex(len(s)))
