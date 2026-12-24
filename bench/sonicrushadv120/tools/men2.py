src=open("sra/men.py").read(); import sys; st=sys.argv[1]; res=[]
for sd in sys.argv[3:]:
    sys.argv=["x",st,sys.argv[2],"r"+sd]; exec(src[:src.index("o,io,no=run(None)")])
    try:
        o,io,no=run(None); p,ip,np_=run(CO)
    except SystemExit: continue
    ks=[i for i in o if i in p and i>2]; bad=[i for i in ks if (o[i]!=p[i]).any()]
    # a load of another length: the same picture a few steps away
    odd=[i for i in bad if not any(i+k_ in o and (p[i]==o[i+k_]).all() for k_ in range(-14,15))]
    fr=sum(v[0] for v in np_.values()); res.append("seed %s: steps %d frames %d at120 %d%% new %d (orig %d) differ %d, not even shifted %d %s"%(sd,len(ks),fr,sum(v[2] for v in np_.values())*100//fr,sum(v[1] for v in np_.values()),sum(v[1] for v in no.values()),len(bad),len(odd),[(i,int((o[i]!=p[i]).sum())) for i in odd[:3]]))
print(st,*res,sep="\n    ",flush=True)
