exec(open("sra/st.py").read())
import glob,collections
sts=sorted(os.path.basename(x)[:-4] for x in glob.glob("sra/st/*.mln")); 
z=np.ones(0x400000//0x1000,bool)
for st in sts:
    m=SM(st); r=m.ram.reshape(-1,0x1000); z&=(r==r[:,:1]).all(1)
    if st in("z00","z20","map"): print(st,"arena",[hex(m.r(0x027FFDA0+4*i)) for i in range(20)])
run=None
for i in range(len(z)+1):
    a=i<len(z) and z[i]
    if a and run is None: run=i
    if not a and run is not None:
        if i-run>=4: print("constant in all states",hex(0x2000000+run*0x1000),hex(0x2000000+i*0x1000))
        run=None
