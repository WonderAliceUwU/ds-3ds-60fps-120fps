exec(open("sra/st.py").read())
CO="<repo>/games/sonicrushadv120/codes.txt"
m=SM(sys.argv[1],refresh=0,codes=CO); m.f("RIGHT",n=int(sys.argv[2])); ims=[]
for i in range(6): m.f("RIGHT"); ims.append(m.scr())
sheet(ims,"sra/trip.png",3)
