from PIL import Image; import os,sys
L=[x for x in sys.argv[1:]]; w=Image.new("RGB",(260*8,388*((len(L)+7)//8)))
for i,x in enumerate(L):
    if os.path.exists(f"o/lv{x}.png"): w.paste(Image.open(f"o/lv{x}.png"),(i%8*260,i//8*388))
w.save("o/lvs.png")
