exec(open("sra/exact.py").read().split('if __name__')[0])
Q=play("f28",3,60,4,GD+"codes.txt")
for j in range(40,52):
    p=Q[j]["po"]; print(j,"half?" if Q[j]["vb"]==Q[j]["sv"]-1 else "real?",len(p),[(p[i,3]/256).round(2) for i in(100,200,300,380,410,420,422,430,427)])
