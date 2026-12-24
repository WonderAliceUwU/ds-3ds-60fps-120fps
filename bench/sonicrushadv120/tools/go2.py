for e,b in(("A",0x04000000),("B",0x04001000)):
    print(e,"mode",m.r(b)&7,"layers",bin(m.r(b)>>8&31))
    for i in range(4):
        c=m.rh(b+8+2*i); aff=i>=2 and (m.r(b)&7) in(3,4,5); z=c>>14
        print("  BG%d cnt %04x"%(i,c),("affine/extended %dpx"%(128<<z)) if aff else "text %dx%d"%((256,512)[z&1],(256,512)[z>>1]))
q=None;d=0
for i in range(240):
    m.f(k("RIGHT") if i>3 else 0); s=m.scr(); d+=q is not None and bool((s!=q).any()); q=s
print("different pictures in 239 refreshes:",d)
for e,b in(("A",0x04000000),("B",0x04001000)):
    print(e,"mode",m.r(b)&7,"layers",bin(m.r(b)>>8&31))
    for i in range(4):
        c=m.rh(b+8+2*i); aff=i>=2 and (m.r(b)&7) in(3,4,5); z=c>>14
        print("  BG%d cnt %04x"%(i,c),("affine/extended %dpx"%(128<<z)) if aff else "text %dx%d"%((256,512)[z&1],(256,512)[z>>1]))
q=None;d=0
for i in range(240):
    m.f(k("RIGHT") if i>3 else 0); s=m.scr(); d+=q is not None and bool((s!=q).any()); q=s
print("different pictures in 239 refreshes:",d)
