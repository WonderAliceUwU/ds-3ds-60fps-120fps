import struct
R=open('roms/Ultimate Spiderman.nds','rb').read()
fnt,fntl,fat,fatl=struct.unpack_from('<4I',R,0x40)
files={}
def walk(d,path):
    o,first,_=struct.unpack_from('<IHH',R,fnt+8*(d&0xfff)); p=fnt+o; i=first
    while R[p]:
        n=R[p]&127; nm=R[p+1:p+1+n].decode('latin1')
        if R[p]&128: walk(struct.unpack_from('<H',R,p+1+n)[0],path+nm+'/'); p+=3+n
        else: files[path+nm]=struct.unpack_from('<2I',R,fat+8*i); i+=1; p+=1+n
walk(0,'')
if __name__=='__main__':
    print(len(files)); 
    for f,(a,b) in list(files.items())[:40]: print(f,b-a)
    M=open('out/a1.bin','rb').read()
    for base in (0x21bcc74,): 
        k=M[base+0x4000-0x2000000:base+0x4040-0x2000000]; k2=M[0x222d844+8-0x2000000:][:32]
        i=R.find(k); j=R.find(k2); print(hex(i),hex(j),[f for f,(a,b) in files.items() if a<=i<b], [f for f,(a,b) in files.items() if a<=j<b], [hex(a) for f,(a,b) in files.items() if a<=i<b])
