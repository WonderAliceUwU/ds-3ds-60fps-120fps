import sys; sys.path.insert(0,'out'); from mot import *
seen=set()
for c,i,s,b,w,a,n,q,key in anims():
    t=[struct.unpack_from('<4h',s,w[1]-b+44*k+8) for k in q]
    if key in seen or not(n>=35 and (key[1],key[2]) not in ((0xfff1fff1,0x200020),(0x1ffd0,0x50032)) ): continue
    seen.add(key); F=[frame(s,b,w,a,k)[...,3]>0 for k in q]; F=F+[F[0]]; r=[]
    ver=t[3][3]>100
    for A,B in zip(F,F[1:]):
        P=A[320-94:320+94,300:350] if ver else A[300:340,195:445]; Q=B[320-94:320+94,300:350] if ver else B[300:340,195:445]
        if P.sum()<60 or Q.sum()<60: r.append('-'); continue
        sl=(slice(14,-14),slice(None)) if ver else (slice(None),slice(14,-14))
        best=min((float(np.mean(np.roll(P,d,0 if ver else 1)[sl]!=Q[sl])),abs(d),d) for d in range(-13,14))
        r.append(f'{best[2]}' + ('' if best[0]<.04 else f'?{best[0]:.2f}'))
    print(hex(c),i,'n',n,'vertical' if ver else 'horiz',s[a[6]+20:a[6]+24].hex(),' '.join(r)); print('   ids',[(hex(c2),i2) for c2,i2,*_,k2 in anims() if k2==key], 'bytes', s[a[6]+12:a[6]+24].hex())
