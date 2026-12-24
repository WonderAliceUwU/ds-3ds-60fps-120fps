import sys; from PIL import Image
a=[Image.open(f) for f in sys.argv[1:]]; w=Image.new("RGB",(max(x.width for x in a),sum(x.height for x in a))); y=0
for x in a: w.paste(x,(0,y)); y+=x.height
w.save("nn.png")
