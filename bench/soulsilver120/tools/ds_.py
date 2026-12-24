"""dis.py FILE:ADDR n [a]: from the extracted binaries"""
import sys,struct; from capstone import *
O="<repo>/out/"
def load(g,f): 
    b={l.split()[0]:int(l.split()[1],16) for l in open(O+g+"/map.txt")}[f+".bin"]; return open(O+g+"/"+f+".bin","rb").read(),b
def dis(g,f,a,n,arm=0):
    d,B=load(g,f); c=Cs(CS_ARCH_ARM,CS_MODE_ARM if arm else CS_MODE_THUMB); c.skipdata=True; r=lambda p: struct.unpack_from("<I",d,p-B)[0] if 0<=p-B<len(d)-3 else 0
    for i in list(c.disasm(d[a-B:a-B+n*4],a))[:n]:
        x=""
        if "[pc" in i.op_str and "#" in i.op_str: x="; =%08X"%r(((i.address+(8 if arm else 4))&~3)+int(i.op_str.split("#")[1].rstrip("]"),0))
        print("%08X %s %s %s"%(i.address,i.mnemonic,i.op_str,x))
if __name__=="__main__":
    f,a=(sys.argv[1].split(":") if ":" in sys.argv[1] else ("arm9",sys.argv[1])); dis("soulsilver",f,int(a,16),int(sys.argv[2]),len(sys.argv)>3)
