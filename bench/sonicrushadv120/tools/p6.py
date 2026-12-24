exec(open("sra/exact.py").read().split('if __name__')[0])
m=SM("z18",2,4,GD+"codes.txt"); r=random.Random(3); s16=lambda v:(v&0xffff)-((v&0x8000)<<1); g=D+0x180
for i in range(400):
    if i%40==0: key=rk(r,0)
    m.f(key)
    if i in range(309,321) or i in range(382,392):
        h=m.r(0x27ffc3c)==m.r(D+4*FI('SV'))-1
        print(i,"half" if h else "real","PRE A y %d sh %d  B y %.2f sh %d"%(m.r(D+0x1e08)>>12,s16(m.r(D+0x1e1c)>>16),m.r(D+0x1e78)/4096,s16(m.r(D+0x1e8c)>>16)),"GP A",[s32(m.r(g+4*q)) for q in(0,1,4,5)],"B",[s32(m.r(g+32+4*q)) for q in(0,1,4,5)],"CAM y %.1f"%(m.r(0x2133ac8+0x78)/4096),"obj",[s32(m.r(0x2139620+4*q))>>12 for q in range(4)],"shk",[s16(m.rh(0x2139600+2*q)) for q in(0,1)])
