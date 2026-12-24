exec(open("sra/exact.py").read().split('if __name__')[0])
# mean place of all polygons, picture by picture, with what the picture is
Q=play("z29",3,150,4,GD+"codes.txt")
for j in range(100,124):
    q=Q[j]; p=q["po"]; print(j,"half" if q["vb"]==q["sv"]-1 else "real",len(p),(p[:,3:].mean(0)/256).round(2) if len(p) else "", "cam d",q["d"][:2])
print("----"); Gq,S_,T,tot,sk=analyse(play("z29",3,500,4,GD+"codes.txt")); c=collections.defaultdict(list)
for t in T[0]: c[t[0]].append(t)
for j in sorted(c)[::6]: v=c[j]; bad=[x[5] for x in v if x[1]>.3]; print(j,"polys",len(v),"bad",len(bad),"from",bad[:1],"mv",max(max(map(abs,x[2])) for x in v))
