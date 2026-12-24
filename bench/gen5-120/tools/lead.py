from tour import *
c=S+"/%s_all.txt"%G; seq=tap("START",60)+tap("START",500)
m0,a=run("title",seq,4,None,1,0); m1,b=run("title",seq,4,c,2,0)
print("last 200 steps, original pictures not in the 120 run:",[sum(x not in kb for x in [y[s].tobytes() for y in a[-200:]]) for s in(0,1) for kb in [set(y[s].tobytes() for y in b)]])
sheet([a[-1],b[-1]],"see.png",2)
