# what starts each overlay: list of scenes in the main program (function, overlay) like Sonic Rush's
import struct,glob
b=open("sra/bin/arm9.bin","rb").read(); w=struct.unpack("<%dI"%(len(b)//4),b[:len(b)//4*4]); B=0x2000000
# records with an overlay number 0-9 next to a pointer into code, in runs
for step in(3,4,5,6,7,8):
    for off_f in range(step):
        for off_o in range(step):
            if off_f==off_o: continue
            i=0
            while i<len(w)-step*6:
                k=0
                while i+k*step+step<len(w) and (0x2000000<w[i+k*step+off_f]<0x2180000 and w[i+k*step+off_f]&3==0) and (w[i+k*step+off_o]<10 or w[i+k*step+off_o]==0xffffffff): k+=1
                if k>=8 and len({w[i+j*step+off_o] for j in range(k)})>4: print(hex(B+4*i),"step",step,"n",k,"f+",off_f*4,"ov+",off_o*4,[(hex(w[i+j*step+off_f]),w[i+j*step+off_o]) for j in range(min(k,60))]); i+=k*step
                i+=1
