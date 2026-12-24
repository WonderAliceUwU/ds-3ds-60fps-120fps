import sys; src=open("mk.py").read().split("sm=lambda")[0]; sys.argv=["x","menu","22","86"]; exec(src)
ims=[]
for a9 in (1,2,4):
    o=M(1,a9,st,"heap.txt")
    for s,po,ro in run(o,K,0):
        if 80<=s<=82: ims+=po; print(a9,s,len(po))
sheet(ims,"o/or.png",8)
