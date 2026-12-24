from tour import *; from scn import SC2
codefile()
for n in sys.argv[1:]:
    st,seq=SC2[n]; m,a=run(st,seq,4); sheet(a[::max(1,len(a)//16)][:16],"sc_%s_%s.png"%(G,n),16)
