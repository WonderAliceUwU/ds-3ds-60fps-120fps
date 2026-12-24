import sys; from PIL import Image
w=[Image.open(f'o/{n}.png') for n in sys.argv[1:]]
im=Image.new('RGB',(max(x.width for x in w),sum(x.height for x in w)));y=0
for x in w: im.paste(x,(0,y));y+=x.height
im.save('o/all.png')
