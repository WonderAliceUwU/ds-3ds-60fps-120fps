# sprites with an odd place in z12, ground of z18
exec(open("sra/exact.py").read().split('if __name__')[0])
Q=play("z12",3,196,4,GD+"codes.txt")
for j in range(169,181): print(j,"half" if Q[j]["vb"]==Q[j]["sv"]-1 else "real",Q[j]["d"][:2],[s for s in Q[j]["sp"][0] if s[2:] in((39,2,0,0),(47,2,0,0),(45,2,0,0),(36,2,0,0))])
Q=play("z18",3,322,4,GD+"codes.txt")
for j in range(311,321): r=Q[j]["rg"][17:34]; print(j,"half" if Q[j]["vb"]==Q[j]["sv"]-1 else "real",Q[j]["d"],"ref",[int(x)>>8 for x in r[13:]],"map",[hash(g.tobytes())&0xffff for g in Q[j]["g"][1]])
