import pickle
D=pickle.load(open('o/rooms.pkl','rb')); S=sorted({a for a,_ in D}); b={2:[0]*4,4:[0]*4}
for s in S:
    r={F:D[s,F] for F in (1,2,4)}
    if not all(r.values()): print(s,'none'); continue
    for F in (2,4):
        o,q=r[1][0],r[F][0]; d=[max(abs(x[0]-y[0]),abs(x[1]-y[1]))/4096 for x,y in zip(o,q)]
        for i,T in enumerate((60,130,300)): b[F][i]+=max(d[:T])<=6
        b[F][3]+=max(d)<=20
        dark=sum(1 for x,y in zip(o,q) if x[4]>8 and y[4]<4); p=r[F][2]/r[F][1]; pr=len(q)*F/r[F][3]
        if dark>2 or p<.95 or len(q)<len(o)-5 or max(d)>40 or pr<F*29: print(s,F,'n',len(o),len(q),'max',round(max(d)),'at',next(i for i,x in enumerate(d) if x>=min(max(d),6)),'dark',dark,'pic',round(p,2),'steps/s',round(pr))
print(len(S),'within 6 px for 60/130/300 steps, within 20:',b)
