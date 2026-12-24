# hook(e,g,name): every script picture (gmdn_f02 = foul backdrop, pdn_t01 = chapter title...) becomes `name` (None = only counted). hits(e) -> (count, last name asked for)
import json,struct,glob,ctypes as C
FN={'1':0xAD0A28,'2':0xA3A014}; BL={'1':[0xADEEB4],'2':[0xA4B0D4,0xA51F54]}; ST={}
def hook(e,g,name=None,alt={}):
    c=0x42FD40; ST[g]=c; s=c+4*12; assert all(e.read(c+4*i)==0 for i in range(16)),'in use'
    A=lambda w,v: e.write(w,v,4)
    nm=(name or '').encode().ljust(16,b'\0')[:16]
    # ldr ip,cnt ; add ip,#1 ; str ip,cnt ; str r2,last ; [adr r2,name] ; push ; b fn+4
    pc=lambda k,t:(t-(c+4*k+8))
    A(c+0,0xE59FC000|pc(0,c+4*8)); A(c+4,0xE28CC001); A(c+8,0xE58FC000|pc(2,c+4*8)); A(c+12,0xE58F2000|pc(3,c+4*9))
    A(c+16,(0xE28F2000|pc(4,s)) if name else 0xE1A00000); A(c+20,0xE92D4FFF); A(c+24,0xEA000000|((FN[g]+4-(c+24+8))//4&0xffffff)); A(c+28,0); A(c+32,0); A(c+36,0)
    for k in range(4): A(s+4*k,struct.unpack('<I',nm[4*k:4*k+4])[0])
    assert e.read(FN[g])==0xE92D4FFF,hex(e.read(FN[g])); A(FN[g],0xEA000000|((c-(FN[g]+8))//4&0xffffff))
    n=e.lib.retro_serialize_size(); b=C.create_string_buffer(n); assert e.lib.retro_serialize(b,n) and e.lib.retro_unserialize(b,n)
def hits(e,g):
    c=ST[g]; n=e.read(c+32); p=e.read(c+36)
    return n,(e.read_bytes(p,16).split(b'\0')[0].decode('latin1') if p else '')
