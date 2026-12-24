import sys; sys.path.insert(0,'<repo>/.venv/lib'); from wm import *
import capstone
def dis(m,a,n,thumb):
    md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB if thumb else capstone.CS_MODE_ARM)
    b=bytes(m.ram[a-0x2000000:a-0x2000000+n]) if a>=0x2000000 else bytes(m.itcm[a&0x7fff:(a&0x7fff)+n])
    for i in md.disasm(b,a):
        x=''
        if '[pc' in i.op_str:
            try:
                o=int(i.op_str.split('#')[1].rstrip(']').split(']')[0],16) if '#' in i.op_str else 0; t=((i.address+(4 if thumb else 8))&~3)+o; x='  ; =%08X'%m.r(t)
            except Exception: pass
        print('%08X %-8s %s%s'%(i.address,i.mnemonic,i.op_str,x))
if __name__=='__main__':
    m=M(1,1,sys.argv[1]); 
    for q in sys.argv[2:]:
        a,n=q.split(':'); a=int(a,16); print('---',hex(a)); dis(m,a&~1,int(n,16),a&1)
