import sys; sys.argv=["x"]; exec(open("sra/cmp_.py").read().split("ex=collections")[0])
import capstone; md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM)
def dis(F,a):
    f=[f for f in F if f[1]==a][0]; o=[]
    for i,w in enumerate(f[2]):
        q=list(md.disasm(struct.pack("<I",w),a+4*i)); o.append((q[0].mnemonic+" "+q[0].op_str) if q else ".word %x"%w)
    return o
def side(a,b,lo=0,hi=999):
    x,y=dis(FA,a),dis(FB,b); m=lambda s:re.sub(r"0x[0-9a-f]{6,}|\b(r\d+|sb|sl|fp|ip|lr)\b","*",s)
    s=difflib.SequenceMatcher(None,[m(v) for v in x],[m(v) for v in y],autojunk=False); print("==",hex(a),hex(b),"alike ignoring registers %.2f"%s.ratio())
    return x,y
x,y=side(0x233b684,0x200895c)
for i in range(0,175): print("%-38s| %s"%(x[i],y[i]))
for a,b in((0x2032d2c,0x208067c),(0x2032480,0x2080b5c),(0x2032c8c,0x2081560)):
    x,y=side(a,b); f=lambda q:[v for v in q if re.search(r"#0x(100|c0)$|#-?0x?(100|c0)\b",v)]; print(f(x)[:10],f(y)[:10])
