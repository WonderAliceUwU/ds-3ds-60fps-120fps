from wm import *
import glob
m=M(1,1)
for f in ["menu","field","xmenu"]+sorted(glob.glob("../%s120/*.mln"%G)):
    try: m.load(f)
    except Exception as e: print(f,"bad");continue
    z=[]; 
    for a in range(0x3C0000,0x3E0000,0x800):
        z.append('.' if not m.ram[a:a+0x800].any() else '#')
    print(os.path.basename(f)[:12].ljust(12),''.join(z))
