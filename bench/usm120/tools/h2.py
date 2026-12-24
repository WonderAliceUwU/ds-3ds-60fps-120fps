import sys;sys.path.insert(0,'out')
import hang,struct
b=hang.dump('4','19.5','c.txt','19.6'); open('out/usm/hang.bin','wb').write(b)
w=lambda a:struct.unpack_from('<I',b,a-0x2000000)[0]
D=0x20a3000
n=w(D+0x30); print('poses',n)
for i in range(16): print(hex(D+4*i),hex(w(D+4*i)))
print([hex(struct.unpack_from('<I',b,0x400000+0x2e14+4*i)[0]) for i in range(-16,40)])
