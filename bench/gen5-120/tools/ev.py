from tour import *
c=S+"/%s_all.txt"%G
for ref in (1,2):
    m=M(ref,4,"field",c if ref==2 else None); st,seq=SC["save"]; i=0
    for k_,t,q in seq[:2]:
        for _ in range(q):
            for h in range(ref):
                if i==14: mem_on(0x04001014,0x04001018,1); mem_on(0x07000420,0x07000424,1); mem_on(0x02146CC8+0x540+0x20,0x02146CC8+0x540+0x24,1); exec_on(0x020051A0,0x020051A4,0x02040618)
                m.f(k_,t)
                if 14<=i<20:
                    for e in m.events(): print(ref,i,h,hex(int(e['pc'])),hex(int(e['lr'])),"line",int(e['line']),hex(int(e['addr'])),hex(int(e['val'])) if e['addr'] else ('r0=%d'%e['r0'] if e['pc']==0x2040618 else ''))
            i+=1
    exec_off(); mem_off(); m.events()
